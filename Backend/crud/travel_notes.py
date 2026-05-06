from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.model.navigation import Navigation
from Backend.model.travel_note import SpotReview, TravelNote
from Backend.model.user import User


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
) -> dict:
    return {
        "id": note.id,
        "author": _serialize_author(author_user_id, author_nickname),
        "title": note.title,
        "coverImage": note.cover_image,
        "intro": note.get_intro_text(),
        "outro": note.get_outro_text(),
        "createdAt": note.created_at,
        "reviews": reviews,
    }


def _serialize_travel_note_summary(
    *,
    note_id: int,
    title: str,
    cover_image: str | None,
    created_at: datetime,
    spot_count: int,
    author_user_id: int | None = None,
    author_nickname: str | None = None,
) -> dict:
    payload = {
        "id": note_id,
        "title": title,
        "coverImage": cover_image,
        "spotCount": spot_count,
        "createdAt": created_at,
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


def _validate_review_payloads(reviews: list[dict]) -> None:
    if not reviews:
        raise ValueError("请至少添加一个景点段落")

    spot_ids = [review["spotId"] for review in reviews]
    if len(set(spot_ids)) != len(spot_ids):
        raise RuntimeError("同一篇游记内同一景点只能添加一次")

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
    )


async def list_user_travel_notes(db: AsyncSession, user_id: int, page: int, page_size: int) -> dict:
    total_result = await db.execute(
        select(func.count(TravelNote.id)).where(TravelNote.user_id == user_id)
    )
    total = total_result.scalar_one()

    review_count_subquery = (
        select(
            SpotReview.travel_note_id.label("travel_note_id"),
            func.count(SpotReview.id).label("spot_count"),
        )
        .group_by(SpotReview.travel_note_id)
        .subquery()
    )

    stmt = (
        select(
            TravelNote.id,
            TravelNote.title,
            TravelNote.cover_image,
            TravelNote.created_at,
            func.coalesce(review_count_subquery.c.spot_count, 0).label("spot_count"),
        )
        .outerjoin(review_count_subquery, review_count_subquery.c.travel_note_id == TravelNote.id)
        .where(TravelNote.user_id == user_id)
        .order_by(desc(TravelNote.created_at), desc(TravelNote.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)

    items = [
        _serialize_travel_note_summary(
            note_id=row.id,
            title=row.title,
            cover_image=row.cover_image,
            created_at=row.created_at,
            spot_count=row.spot_count,
        )
        for row in result.all()
    ]
    return {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": items,
    }


async def list_public_travel_notes(db: AsyncSession, page: int, page_size: int) -> dict:
    total_result = await db.execute(select(func.count(TravelNote.id)))
    total = total_result.scalar_one()

    review_count_subquery = (
        select(
            SpotReview.travel_note_id.label("travel_note_id"),
            func.count(SpotReview.id).label("spot_count"),
        )
        .group_by(SpotReview.travel_note_id)
        .subquery()
    )

    stmt = (
        select(
            TravelNote.id,
            TravelNote.title,
            TravelNote.cover_image,
            TravelNote.created_at,
            User.id.label("author_user_id"),
            User.nickname.label("author_nickname"),
            func.coalesce(review_count_subquery.c.spot_count, 0).label("spot_count"),
        )
        .join(User, User.id == TravelNote.user_id)
        .outerjoin(review_count_subquery, review_count_subquery.c.travel_note_id == TravelNote.id)
        .order_by(desc(TravelNote.created_at), desc(TravelNote.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)

    items = [
        _serialize_travel_note_summary(
            note_id=row.id,
            title=row.title,
            cover_image=row.cover_image,
            created_at=row.created_at,
            spot_count=row.spot_count,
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


async def get_travel_note_detail(db: AsyncSession, note_id: int) -> dict | None:
    note_result = await db.execute(
        select(TravelNote, User.id.label("author_user_id"), User.nickname.label("author_nickname"))
        .join(User, User.id == TravelNote.user_id)
        .where(TravelNote.id == note_id)
    )
    row = note_result.first()
    if row is None:
        return None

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
    return _serialize_travel_note_detail(
        row.TravelNote,
        author_user_id=row.author_user_id,
        author_nickname=row.author_nickname,
        reviews=reviews,
    )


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
