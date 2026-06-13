from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import bindparam, case, delete, desc, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.model.navigation import Navigation
from Backend.model.travel_note import SpotReview, TravelNote, TravelNoteLike, TravelNoteRating
from Backend.model.user import User
from Backend.utils.huffman import decode_text_from_binary


def _utcnow_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _serialize_author(user_id: int, nickname: str) -> dict:
    return {
        "userId": user_id,
        "nickname": nickname,
    }


def _serialize_spot_review(review: SpotReview, spot_name: str) -> dict:
    return {
        "id": review.id,
        "spotId": review.spot_id,
        "spotName": spot_name,
        "navigationId": review.navigation_id,
        "internalPointId": review.internal_point_id,
        "internalPointName": review.internal_point_name,
        "score": review.score,
        "content": review.get_content_text(),
        "images": list(review.images or []),
        "displayOrder": review.display_order,
        "createdAt": review.created_at,
        "updatedAt": review.updated_at,
    }


def _serialize_travel_note_detail(
    note: TravelNote,
    *,
    author_user_id: int,
    author_nickname: str,
    reviews: list[dict],
    like_count: int,
    liked_by_me: bool,
    rating_avg: float = 0.0,
    rating_count: int = 0,
    view_count: int = 0,
    my_rating: int = 0,
) -> dict:
    return {
        "id": note.id,
        "author": _serialize_author(author_user_id, author_nickname),
        "title": note.title,
        "coverImage": note.cover_image,
        "intro": note.get_intro_text(),
        "outro": note.get_outro_text(),
        "outroVideo": note.outro_video or "",
        "createdAt": note.created_at,
        "likeCount": like_count,
        "likedByMe": liked_by_me,
        "ratingAvg": rating_avg,
        "ratingCount": rating_count,
        "viewCount": view_count,
        "myRating": my_rating,
        "reviews": reviews,
    }


def _serialize_travel_note_summary(
    *,
    note_id: int,
    title: str,
    cover_image: str | None,
    created_at: datetime,
    spot_count: int,
    like_count: int,
    liked_by_me: bool,
    rating_avg: float = 0.0,
    rating_count: int = 0,
    view_count: int = 0,
    author_user_id: int | None = None,
    author_nickname: str | None = None,
) -> dict:
    payload = {
        "id": note_id,
        "title": title,
        "coverImage": cover_image,
        "spotCount": spot_count,
        "createdAt": created_at,
        "likeCount": like_count,
        "likedByMe": liked_by_me,
        "ratingAvg": rating_avg,
        "ratingCount": rating_count,
        "viewCount": view_count,
    }
    if author_user_id is not None and author_nickname is not None:
        payload["author"] = _serialize_author(author_user_id, author_nickname)
    return payload


async def _load_spot_name_map(db: AsyncSession, spot_ids: list[int]) -> dict[int, str]:
    if not spot_ids:
        return {}

    result = await db.execute(
        select(Navigation.id, Navigation.name).where(Navigation.id.in_(spot_ids))
    )
    return {row.id: row.name for row in result.all()}


async def _travel_note_exists(db: AsyncSession, note_id: int) -> bool:
    result = await db.execute(
        select(TravelNote.id).where(TravelNote.id == note_id)
    )
    return result.scalar_one_or_none() is not None


def _build_spot_count_subquery():
    return (
        select(
            SpotReview.travel_note_id.label("travel_note_id"),
            func.count(SpotReview.id).label("spot_count"),
        )
        .group_by(SpotReview.travel_note_id)
        .subquery()
    )


def _build_like_count_subquery():
    return (
        select(
            TravelNoteLike.travel_note_id.label("travel_note_id"),
            func.count(TravelNoteLike.id).label("like_count"),
        )
        .group_by(TravelNoteLike.travel_note_id)
        .subquery()
    )


def _build_liked_note_subquery(current_user_id: int | None):
    if current_user_id is None:
        return None

    return (
        select(
            TravelNoteLike.travel_note_id.label("liked_travel_note_id"),
        )
        .where(TravelNoteLike.user_id == current_user_id)
        .subquery()
    )


def _normalize_tag_list(raw_tags: object) -> list[str]:
    if not isinstance(raw_tags, list):
        return []

    normalized: list[str] = []
    seen: set[str] = set()
    for tag in raw_tags:
        if not isinstance(tag, str):
            continue
        value = tag.strip()
        if not value or value in seen:
            continue
        seen.add(value)
        normalized.append(value)

    return normalized


def _build_author_tag_match_expression(current_user_tags: list[str] | None):
    normalized_tags = _normalize_tag_list(current_user_tags)
    if not normalized_tags:
        return None

    match_clauses = []
    for index, tag in enumerate(normalized_tags):
        tag_param = bindparam(f"current_user_tag_{index}", tag)
        match_clauses.append(
            case(
                (
                    func.json_contains(
                        func.coalesce(User.tag, func.json_array()),
                        func.json_quote(tag_param),
                    ) == 1,
                    1,
                ),
                else_=0,
            )
        )

    match_sum = match_clauses[0]
    for clause in match_clauses[1:]:
        match_sum = match_sum + clause
    return match_sum.label("matching_tag_count")


def _validate_review_payloads(reviews: list[dict]) -> None:
    if not reviews:
        raise ValueError("请至少添加一个景点段落")

    plain_spot_ids = [
        review["spotId"]
        for review in reviews
        if review.get("internalPointId") is None
    ]
    if len(set(plain_spot_ids)) != len(plain_spot_ids):
        raise RuntimeError("同一篇游记内同一景点只能添加一次")

    internal_keys = [
        (review.get("navigationId") or review["spotId"], review.get("internalPointId"))
        for review in reviews
        if review.get("internalPointId") is not None
    ]
    if len(set(internal_keys)) != len(internal_keys):
        raise RuntimeError("同一篇游记内同一内部点位只能添加一次")

    display_orders = [review["displayOrder"] for review in reviews]
    if len(set(display_orders)) != len(display_orders):
        raise ValueError("displayOrder 不能重复")


async def create_travel_note(db: AsyncSession, current_user: User, payload: dict) -> dict:
    reviews_payload = list(payload["reviews"])
    _validate_review_payloads(reviews_payload)

    spot_name_map = await _load_spot_name_map(db, [review["spotId"] for review in reviews_payload])
    if len(spot_name_map) != len(reviews_payload):
        raise LookupError("景点不存在")

    now = _utcnow_naive()
    note = TravelNote(
        user_id=current_user.id,
        title=payload["title"].strip(),
        cover_image=payload["coverImage"].strip(),
        outro_video=(payload.get("outroVideo") or "").strip() or None,
        created_at=now,
    )
    note.set_intro_text(payload["intro"].strip())
    note.set_outro_text(payload["outro"].strip())
    db.add(note)
    await db.flush()

    review_entities: list[SpotReview] = []
    serialized_reviews: list[dict] = []
    for review_payload in sorted(reviews_payload, key=lambda item: item["displayOrder"]):
        review = SpotReview(
            travel_note_id=note.id,
            spot_id=review_payload["spotId"],
            navigation_id=review_payload.get("navigationId"),
            internal_point_id=review_payload.get("internalPointId"),
            internal_point_name=review_payload.get("internalPointName"),
            score=review_payload["score"],
            images=list(review_payload["images"]),
            display_order=review_payload["displayOrder"],
            created_at=now,
            updated_at=now,
        )
        review.set_content_text(review_payload["content"].strip())
        db.add(review)
        review_entities.append(review)

    await db.flush()

    for review in review_entities:
        serialized_reviews.append(_serialize_spot_review(review, spot_name_map[review.spot_id]))

    return _serialize_travel_note_detail(
        note,
        author_user_id=current_user.id,
        author_nickname=current_user.nickname,
        reviews=serialized_reviews,
        like_count=0,
        liked_by_me=False,
        rating_avg=0.0,
        rating_count=0,
        view_count=0,
        my_rating=0,
    )


async def list_user_travel_notes(
    db: AsyncSession,
    user_id: int,
    page: int,
    page_size: int,
    current_user_id: int | None = None,
) -> dict:
    total_result = await db.execute(
        select(func.count(TravelNote.id)).where(TravelNote.user_id == user_id)
    )
    total = total_result.scalar_one()

    spot_count_subquery = _build_spot_count_subquery()
    like_count_subquery = _build_like_count_subquery()
    liked_note_subquery = _build_liked_note_subquery(current_user_id)

    stmt = (
        select(
            TravelNote.id,
            TravelNote.title,
            TravelNote.cover_image,
            TravelNote.created_at,
            TravelNote.rating_avg,
            TravelNote.rating_count,
            TravelNote.view_count,
            func.coalesce(spot_count_subquery.c.spot_count, 0).label("spot_count"),
            func.coalesce(like_count_subquery.c.like_count, 0).label("like_count"),
        )
        .outerjoin(spot_count_subquery, spot_count_subquery.c.travel_note_id == TravelNote.id)
        .outerjoin(like_count_subquery, like_count_subquery.c.travel_note_id == TravelNote.id)
        .where(TravelNote.user_id == user_id)
        .order_by(desc(TravelNote.created_at), desc(TravelNote.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    if liked_note_subquery is not None:
        stmt = stmt.add_columns(liked_note_subquery.c.liked_travel_note_id).outerjoin(
            liked_note_subquery,
            liked_note_subquery.c.liked_travel_note_id == TravelNote.id,
        )

    result = await db.execute(stmt)

    items = [
        _serialize_travel_note_summary(
            note_id=row.id,
            title=row.title,
            cover_image=row.cover_image,
            created_at=row.created_at,
            spot_count=row.spot_count,
            like_count=row.like_count,
            liked_by_me=bool(
                current_user_id is not None
                and getattr(row, "liked_travel_note_id", None) is not None
            ),
            rating_avg=float(row.rating_avg),
            rating_count=row.rating_count,
            view_count=row.view_count,
        )
        for row in result.all()
    ]
    return {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": items,
    }


async def list_liked_travel_notes(
    db: AsyncSession,
    user_id: int,
    page: int,
    page_size: int,
    current_user_id: int | None = None,
) -> dict:
    total_result = await db.execute(
        select(func.count(TravelNoteLike.id)).where(TravelNoteLike.user_id == user_id)
    )
    total = total_result.scalar_one()

    spot_count_subquery = _build_spot_count_subquery()
    like_count_subquery = _build_like_count_subquery()
    liked_note_subquery = _build_liked_note_subquery(current_user_id)

    stmt = (
        select(
            TravelNote.id,
            TravelNote.title,
            TravelNote.cover_image,
            TravelNote.created_at,
            TravelNote.rating_avg,
            TravelNote.rating_count,
            TravelNote.view_count,
            User.id.label("author_user_id"),
            User.nickname.label("author_nickname"),
            func.coalesce(spot_count_subquery.c.spot_count, 0).label("spot_count"),
            func.coalesce(like_count_subquery.c.like_count, 0).label("like_count"),
        )
        .join(TravelNoteLike, TravelNoteLike.travel_note_id == TravelNote.id)
        .join(User, User.id == TravelNote.user_id)
        .outerjoin(spot_count_subquery, spot_count_subquery.c.travel_note_id == TravelNote.id)
        .outerjoin(like_count_subquery, like_count_subquery.c.travel_note_id == TravelNote.id)
        .where(TravelNoteLike.user_id == user_id)
        .order_by(desc(TravelNoteLike.created_at), desc(TravelNoteLike.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    if liked_note_subquery is not None:
        stmt = stmt.add_columns(liked_note_subquery.c.liked_travel_note_id).outerjoin(
            liked_note_subquery,
            liked_note_subquery.c.liked_travel_note_id == TravelNote.id,
        )

    result = await db.execute(stmt)

    items = [
        _serialize_travel_note_summary(
            note_id=row.id,
            title=row.title,
            cover_image=row.cover_image,
            created_at=row.created_at,
            spot_count=row.spot_count,
            like_count=row.like_count,
            liked_by_me=bool(
                current_user_id is not None
                and getattr(row, "liked_travel_note_id", None) is not None
            ),
            rating_avg=float(row.rating_avg),
            rating_count=row.rating_count,
            view_count=row.view_count,
            author_user_id=row.author_user_id,
            author_nickname=row.author_nickname,
        )
        for row in result.all()
    ]
    return {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": items,
    }


async def list_public_travel_notes(
    db: AsyncSession,
    page: int,
    page_size: int,
    current_user_id: int | None = None,
    current_user_tags: list[str] | None = None,
) -> dict:
    total_result = await db.execute(select(func.count(TravelNote.id)))
    total = total_result.scalar_one()

    spot_count_subquery = _build_spot_count_subquery()
    like_count_subquery = _build_like_count_subquery()
    liked_note_subquery = _build_liked_note_subquery(current_user_id)
    matching_tag_expression = _build_author_tag_match_expression(current_user_tags)
    like_count_expression = func.coalesce(like_count_subquery.c.like_count, 0).label("like_count")

    select_columns = [
        TravelNote.id,
        TravelNote.title,
        TravelNote.cover_image,
        TravelNote.created_at,
        TravelNote.rating_avg,
        TravelNote.rating_count,
        TravelNote.view_count,
        User.id.label("author_user_id"),
        User.nickname.label("author_nickname"),
        func.coalesce(spot_count_subquery.c.spot_count, 0).label("spot_count"),
        like_count_expression,
    ]
    if matching_tag_expression is not None:
        select_columns.append(matching_tag_expression)

    stmt = (
        select(*select_columns)
        .join(User, User.id == TravelNote.user_id)
        .outerjoin(spot_count_subquery, spot_count_subquery.c.travel_note_id == TravelNote.id)
        .outerjoin(like_count_subquery, like_count_subquery.c.travel_note_id == TravelNote.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    order_by_columns = []
    if matching_tag_expression is not None:
        order_by_columns.append(matching_tag_expression.desc())
    order_by_columns.extend(
        [
            desc(TravelNote.view_count),  # 热度（浏览量）
            desc(TravelNote.rating_avg),  # 评分
            desc(TravelNote.created_at),
            desc(TravelNote.id),
        ]
    )
    stmt = stmt.order_by(*order_by_columns)

    if liked_note_subquery is not None:
        stmt = stmt.add_columns(liked_note_subquery.c.liked_travel_note_id).outerjoin(
            liked_note_subquery,
            liked_note_subquery.c.liked_travel_note_id == TravelNote.id,
        )

    result = await db.execute(stmt)

    items = [
        _serialize_travel_note_summary(
            note_id=row.id,
            title=row.title,
            cover_image=row.cover_image,
            created_at=row.created_at,
            spot_count=row.spot_count,
            like_count=row.like_count,
            liked_by_me=bool(
                current_user_id is not None
                and getattr(row, "liked_travel_note_id", None) is not None
            ),
            rating_avg=float(row.rating_avg),
            rating_count=row.rating_count,
            view_count=row.view_count,
            author_user_id=row.author_user_id,
            author_nickname=row.author_nickname,
        )
        for row in result.all()
    ]
    return {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": items,
    }


async def get_travel_note_detail(
    db: AsyncSession,
    note_id: int,
    current_user_id: int | None = None,
) -> dict | None:
    note_result = await db.execute(
        select(TravelNote, User.id.label("author_user_id"), User.nickname.label("author_nickname"))
        .join(User, User.id == TravelNote.user_id)
        .where(TravelNote.id == note_id)
    )
    row = note_result.first()
    if row is None:
        return None

    # 增加浏览量
    await increment_travel_note_view_count(db, note_id)

    review_result = await db.execute(
        select(SpotReview, Navigation.name.label("spot_name"))
        .join(Navigation, Navigation.id == SpotReview.spot_id)
        .where(SpotReview.travel_note_id == note_id)
        .order_by(SpotReview.display_order.asc(), SpotReview.id.asc())
    )
    reviews = [
        _serialize_spot_review(review_row.SpotReview, review_row.spot_name)
        for review_row in review_result.all()
    ]

    like_state = await get_travel_note_like_state(db, note_id, current_user_id, check_note_exists=False)
    rating_state = await get_travel_note_rating_state(db, note_id, current_user_id, check_note_exists=False)

    return _serialize_travel_note_detail(
        row.TravelNote,
        author_user_id=row.author_user_id,
        author_nickname=row.author_nickname,
        reviews=reviews,
        like_count=like_state["likeCount"],
        liked_by_me=like_state["likedByMe"],
        rating_avg=rating_state["ratingAvg"],
        rating_count=rating_state["ratingCount"],
        view_count=row.TravelNote.view_count,
        my_rating=rating_state["myRating"],
    )


async def get_travel_note_like_state(
    db: AsyncSession,
    note_id: int,
    current_user_id: int | None = None,
    *,
    check_note_exists: bool = True,
) -> dict | None:
    if check_note_exists and not await _travel_note_exists(db, note_id):
        return None

    like_count_result = await db.execute(
        select(func.count(TravelNoteLike.id)).where(TravelNoteLike.travel_note_id == note_id)
    )
    like_count = int(like_count_result.scalar_one())

    liked_by_me = False
    if current_user_id is not None:
        liked_result = await db.execute(
            select(TravelNoteLike.id).where(
                TravelNoteLike.travel_note_id == note_id,
                TravelNoteLike.user_id == current_user_id,
            )
        )
        liked_by_me = liked_result.scalar_one_or_none() is not None

    return {
        "noteId": note_id,
        "likeCount": like_count,
        "likedByMe": liked_by_me,
    }


async def like_travel_note(db: AsyncSession, note_id: int, current_user: User) -> dict | None:
    if not await _travel_note_exists(db, note_id):
        return None

    await db.execute(
        text(
            """
            INSERT IGNORE INTO TravelNoteLike (travel_note_id, user_id, created_at)
            VALUES (:travel_note_id, :user_id, :created_at)
            """
        ),
        {
            "travel_note_id": note_id,
            "user_id": current_user.id,
            "created_at": _utcnow_naive(),
        },
    )
    await db.flush()
    return await get_travel_note_like_state(db, note_id, current_user.id, check_note_exists=False)


async def unlike_travel_note(db: AsyncSession, note_id: int, current_user: User) -> dict | None:
    if not await _travel_note_exists(db, note_id):
        return None

    await db.execute(
        delete(TravelNoteLike).where(
            TravelNoteLike.travel_note_id == note_id,
            TravelNoteLike.user_id == current_user.id,
        )
    )
    await db.flush()
    return await get_travel_note_like_state(db, note_id, current_user.id, check_note_exists=False)


async def get_travel_note_rating_state(
    db: AsyncSession,
    note_id: int,
    current_user_id: int | None = None,
    *,
    check_note_exists: bool = True,
) -> dict | None:
    if check_note_exists and not await _travel_note_exists(db, note_id):
        return None

    note_result = await db.execute(
        select(TravelNote.rating_avg, TravelNote.rating_count).where(TravelNote.id == note_id)
    )
    note_row = note_result.first()
    if note_row is None:
        return None

    rating_avg = float(note_row.rating_avg)
    rating_count = int(note_row.rating_count)

    my_rating = 0
    if current_user_id is not None:
        rating_result = await db.execute(
            select(TravelNoteRating.score).where(
                TravelNoteRating.travel_note_id == note_id,
                TravelNoteRating.user_id == current_user_id,
            )
        )
        rating_row = rating_result.scalar_one_or_none()
        if rating_row is not None:
            my_rating = int(rating_row)

    return {
        "noteId": note_id,
        "ratingAvg": rating_avg,
        "ratingCount": rating_count,
        "myRating": my_rating,
    }


async def rate_travel_note(db: AsyncSession, note_id: int, current_user: User, score: int) -> dict | None:
    if not await _travel_note_exists(db, note_id):
        return None

    now = _utcnow_naive()

    # 使用 INSERT ... ON DUPLICATE KEY UPDATE 实现插入或更新
    await db.execute(
        text(
            """
            INSERT INTO TravelNoteRating (travel_note_id, user_id, score, created_at, updated_at)
            VALUES (:travel_note_id, :user_id, :score, :now, :now)
            ON DUPLICATE KEY UPDATE score = :score, updated_at = :now
            """
        ),
        {
            "travel_note_id": note_id,
            "user_id": current_user.id,
            "score": score,
            "now": now,
        },
    )

    # 重新计算平均评分
    avg_result = await db.execute(
        select(func.avg(TravelNoteRating.score), func.count(TravelNoteRating.id))
        .where(TravelNoteRating.travel_note_id == note_id)
    )
    avg_row = avg_result.one()
    new_avg = float(avg_row[0]) if avg_row[0] is not None else 0.0
    new_count = int(avg_row[1])

    # 更新 TravelNote 表
    await db.execute(
        text(
            """
            UPDATE TravelNote SET rating_avg = :rating_avg, rating_count = :rating_count
            WHERE id = :note_id
            """
        ),
        {"rating_avg": round(new_avg, 1), "rating_count": new_count, "note_id": note_id},
    )

    await db.flush()
    return await get_travel_note_rating_state(db, note_id, current_user.id, check_note_exists=False)


async def delete_travel_note_rating(db: AsyncSession, note_id: int, current_user: User) -> dict | None:
    if not await _travel_note_exists(db, note_id):
        return None

    result = await db.execute(
        delete(TravelNoteRating).where(
            TravelNoteRating.travel_note_id == note_id,
            TravelNoteRating.user_id == current_user.id,
        )
    )
    if result.rowcount == 0:
        return None

    # 重新计算平均评分
    avg_result = await db.execute(
        select(func.avg(TravelNoteRating.score), func.count(TravelNoteRating.id))
        .where(TravelNoteRating.travel_note_id == note_id)
    )
    avg_row = avg_result.one()
    new_avg = float(avg_row[0]) if avg_row[0] is not None else 0.0
    new_count = int(avg_row[1])

    # 更新 TravelNote 表
    await db.execute(
        text(
            """
            UPDATE TravelNote SET rating_avg = :rating_avg, rating_count = :rating_count
            WHERE id = :note_id
            """
        ),
        {"rating_avg": round(new_avg, 1), "rating_count": new_count, "note_id": note_id},
    )

    await db.flush()
    return await get_travel_note_rating_state(db, note_id, current_user.id, check_note_exists=False)


async def increment_travel_note_view_count(db: AsyncSession, note_id: int) -> None:
    await db.execute(
        text(
            """
            UPDATE TravelNote SET view_count = view_count + 1 WHERE id = :note_id
            """
        ),
        {"note_id": note_id},
    )
    await db.flush()


async def list_spot_reviews(db: AsyncSession, spot_id: int, page: int, page_size: int) -> dict | None:
    spot_exists_result = await db.execute(
        select(Navigation.id).where(Navigation.id == spot_id)
    )
    if spot_exists_result.scalar_one_or_none() is None:
        return None

    total_result = await db.execute(
        select(func.count(SpotReview.id)).where(SpotReview.spot_id == spot_id)
    )
    total = total_result.scalar_one()

    result = await db.execute(
        select(
            SpotReview,
            TravelNote.id.label("travel_note_id"),
            TravelNote.title.label("travel_note_title"),
            TravelNote.cover_image.label("travel_note_cover_image"),
            User.id.label("author_user_id"),
            User.nickname.label("author_nickname"),
        )
        .join(TravelNote, TravelNote.id == SpotReview.travel_note_id)
        .join(User, User.id == TravelNote.user_id)
        .where(SpotReview.spot_id == spot_id)
        .order_by(desc(SpotReview.created_at), desc(SpotReview.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    items = []
    for row in result.all():
        review = row.SpotReview
        items.append(
            {
                "id": review.id,
                "travelNoteId": row.travel_note_id,
                "travelNoteTitle": row.travel_note_title,
                "travelNoteCoverImage": row.travel_note_cover_image,
                "author": _serialize_author(row.author_user_id, row.author_nickname),
                "score": review.score,
                "content": review.get_content_text(),
                "images": list(review.images or []),
                "displayOrder": review.display_order,
                "createdAt": review.created_at,
            }
        )

    return {
        "spotId": spot_id,
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": items,
    }


async def list_travel_notes_by_spot(
    db: AsyncSession,
    spot_id: int,
    page: int,
    page_size: int,
    current_user_id: int | None = None,
) -> dict | None:
    """按目的地搜索旅游日记，根据热度（点赞数）和游记评分排序"""
    # 检查景点是否存在
    spot_exists_result = await db.execute(
        select(Navigation.id).where(Navigation.id == spot_id)
    )
    if spot_exists_result.scalar_one_or_none() is None:
        return None

    # 构建子查询
    spot_count_subquery = _build_spot_count_subquery()
    like_count_subquery = _build_like_count_subquery()
    liked_note_subquery = _build_liked_note_subquery(current_user_id)

    # 统计总数
    total_result = await db.execute(
        select(func.count(func.distinct(SpotReview.travel_note_id)))
        .where(SpotReview.spot_id == spot_id)
    )
    total = total_result.scalar_one()

    # 查询包含该景点的游记，使用游记本身的评分
    stmt = (
        select(
            TravelNote.id,
            TravelNote.title,
            TravelNote.cover_image,
            TravelNote.created_at,
            TravelNote.rating_avg,
            TravelNote.rating_count,
            TravelNote.view_count,
            User.id.label("author_user_id"),
            User.nickname.label("author_nickname"),
            func.coalesce(spot_count_subquery.c.spot_count, 0).label("spot_count"),
            func.coalesce(like_count_subquery.c.like_count, 0).label("like_count"),
        )
        .join(SpotReview, SpotReview.travel_note_id == TravelNote.id)
        .join(User, User.id == TravelNote.user_id)
        .outerjoin(spot_count_subquery, spot_count_subquery.c.travel_note_id == TravelNote.id)
        .outerjoin(like_count_subquery, like_count_subquery.c.travel_note_id == TravelNote.id)
        .where(SpotReview.spot_id == spot_id)
        .group_by(TravelNote.id)
        .order_by(
            desc(TravelNote.view_count),  # 热度（浏览量）
            desc(TravelNote.rating_avg),  # 评分
            desc(TravelNote.created_at),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    if liked_note_subquery is not None:
        stmt = stmt.add_columns(liked_note_subquery.c.liked_travel_note_id).outerjoin(
            liked_note_subquery,
            liked_note_subquery.c.liked_travel_note_id == TravelNote.id,
        )

    result = await db.execute(stmt)

    items = [
        _serialize_travel_note_summary(
            note_id=row.id,
            title=row.title,
            cover_image=row.cover_image,
            created_at=row.created_at,
            spot_count=row.spot_count,
            like_count=row.like_count,
            liked_by_me=bool(
                current_user_id is not None
                and getattr(row, "liked_travel_note_id", None) is not None
            ),
            rating_avg=float(row.rating_avg),
            rating_count=row.rating_count,
            view_count=row.view_count,
            author_user_id=row.author_user_id,
            author_nickname=row.author_nickname,
        )
        for row in result.all()
    ]
    return {
        "spotId": spot_id,
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": items,
    }


def _build_text_search_score(keyword: str) -> int:
    """计算文本相关性分数（简单的关键词匹配）"""
    keyword_lower = keyword.lower()
    return keyword_lower


def _match_text(text: str, keyword: str) -> bool:
    """检查文本是否包含关键词（不区分大小写）"""
    return keyword.lower() in text.lower()


def _calculate_relevance_score(text: str, keyword: str) -> float:
    """计算文本与关键词的相关性分数（基于BM25思想简化版）"""
    text_lower = text.lower()
    keyword_lower = keyword.lower()

    # 完全匹配
    if keyword_lower in text_lower:
        # 计算关键词出现次数
        count = text_lower.count(keyword_lower)
        # 关键词长度占比
        ratio = len(keyword_lower) / len(text_lower) if text_lower else 0
        return count * (1 + ratio)

    return 0.0


async def search_travel_notes(
    db: AsyncSession,
    keyword: str,
    page: int,
    page_size: int,
    current_user_id: int | None = None,
) -> dict:
    """全文检索旅游日记（解压Huffman后搜索）"""
    spot_count_subquery = _build_spot_count_subquery()
    like_count_subquery = _build_like_count_subquery()
    liked_note_subquery = _build_liked_note_subquery(current_user_id)

    # 获取所有游记（需要解压后搜索，无法在SQL层面完成）
    stmt = (
        select(
            TravelNote.id,
            TravelNote.title,
            TravelNote.cover_image,
            TravelNote.created_at,
            TravelNote.intro,
            TravelNote.outro,
            TravelNote.rating_avg,
            TravelNote.rating_count,
            TravelNote.view_count,
            User.id.label("author_user_id"),
            User.nickname.label("author_nickname"),
            func.coalesce(spot_count_subquery.c.spot_count, 0).label("spot_count"),
            func.coalesce(like_count_subquery.c.like_count, 0).label("like_count"),
        )
        .join(User, User.id == TravelNote.user_id)
        .outerjoin(spot_count_subquery, spot_count_subquery.c.travel_note_id == TravelNote.id)
        .outerjoin(like_count_subquery, like_count_subquery.c.travel_note_id == TravelNote.id)
    )

    if liked_note_subquery is not None:
        stmt = stmt.add_columns(liked_note_subquery.c.liked_travel_note_id).outerjoin(
            liked_note_subquery,
            liked_note_subquery.c.liked_travel_note_id == TravelNote.id,
        )

    result = await db.execute(stmt)
    all_notes = result.all()

    # 解压并搜索
    matched_notes = []
    for row in all_notes:
        # 检查标题
        title_match = _match_text(row.title, keyword)

        # 检查作者名
        author_match = _match_text(row.author_nickname, keyword)

        # 解压并检查intro
        intro_text = decode_text_from_binary(row.intro)
        intro_match = _match_text(intro_text, keyword)

        # 解压并检查outro
        outro_text = decode_text_from_binary(row.outro)
        outro_match = _match_text(outro_text, keyword)

        # 获取该游记的所有review内容和景点名称
        review_result = await db.execute(
            select(SpotReview.content, Navigation.name.label("spot_name"))
            .join(Navigation, Navigation.id == SpotReview.spot_id)
            .where(SpotReview.travel_note_id == row.id)
        )
        review_rows = review_result.all()
        review_contents = [decode_text_from_binary(r.content) for r in review_rows]
        spot_names = [r.spot_name for r in review_rows]

        # 检查review内容
        review_match = any(_match_text(content, keyword) for content in review_contents)

        # 检查目的地名称
        spot_match = any(_match_text(name, keyword) for name in spot_names)

        # 如果任何字段匹配
        if title_match or author_match or intro_match or outro_match or review_match or spot_match:
            # 计算相关性分数
            relevance = 0.0
            if title_match:
                relevance += _calculate_relevance_score(row.title, keyword) * 2  # 标题权重更高
            if author_match:
                relevance += _calculate_relevance_score(row.author_nickname, keyword) * 1.5  # 作者名权重
            if spot_match:
                relevance += 3.0  # 目的地名称匹配加高分
            if intro_match:
                relevance += _calculate_relevance_score(intro_text, keyword)
            if outro_match:
                relevance += _calculate_relevance_score(outro_text, keyword)
            for content in review_contents:
                relevance += _calculate_relevance_score(content, keyword)

            matched_notes.append({
                "row": row,
                "relevance": relevance,
                "liked_by_me": bool(
                    current_user_id is not None
                    and getattr(row, "liked_travel_note_id", None) is not None
                ),
            })

    # 按相关性排序，然后按热度排序
    matched_notes.sort(key=lambda x: (x["relevance"], x["row"].like_count), reverse=True)

    # 分页
    total = len(matched_notes)
    start = (page - 1) * page_size
    end = start + page_size
    paginated_notes = matched_notes[start:end]

    items = [
        _serialize_travel_note_summary(
            note_id=note["row"].id,
            title=note["row"].title,
            cover_image=note["row"].cover_image,
            created_at=note["row"].created_at,
            spot_count=note["row"].spot_count,
            like_count=note["row"].like_count,
            liked_by_me=note["liked_by_me"],
            rating_avg=float(note["row"].rating_avg),
            rating_count=note["row"].rating_count,
            view_count=note["row"].view_count,
            author_user_id=note["row"].author_user_id,
            author_nickname=note["row"].author_nickname,
        )
        for note in paginated_notes
    ]

    return {
        "keyword": keyword,
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": items,
    }


async def delete_travel_note_for_user(db: AsyncSession, user_id: int, note_id: int) -> dict | None:
    result = await db.execute(
        select(TravelNote).where(
            TravelNote.id == note_id,
            TravelNote.user_id == user_id,
        )
    )
    note = result.scalar_one_or_none()
    if note is None:
        return None

    await db.delete(note)
    await db.flush()
    return {
        "id": note_id,
        "deleted": True,
    }
