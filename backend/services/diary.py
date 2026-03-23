"""
日记管理服务：CRUD、压缩存储、全文检索
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session

from algorithms.huffman import compress_to_bytes, decompress_from_bytes
from algorithms.search import InvertedIndex, search_diaries_by_content
from models.tables import Diary, ScenicArea, User

logger = logging.getLogger(__name__)
_search_index: Optional[InvertedIndex] = None


def initialize_search_index(db: Session):
    global _search_index
    _search_index = InvertedIndex()
    for diary in db.query(Diary).all():
        add_to_search_index(diary)


def add_to_search_index(diary: Diary):
    global _search_index
    if _search_index:
        _search_index.add_document(diary.id, diary.title, diary.content)


def _get_content_snippet(diary: Diary, max_length: int = 100) -> str:
    content = diary.content or ""
    return content[:max_length] + "..." if len(content) > max_length else content


def _scenic_dict(area: Optional[ScenicArea]) -> Optional[Dict]:
    if not area:
        return None
    return {"id": area.id, "name": area.name}


def create_diary(
    db: Session,
    user_id: int,
    title: str,
    content: str,
    scenic_id: Optional[int] = None,
    media_urls: Optional[List[str]] = None,
) -> Dict:
    compressed_data, encoding_table = compress_to_bytes(content)
    diary = Diary(
        user_id=user_id,
        scenic_id=scenic_id,
        title=title,
        content=content,
        compressed_data=compressed_data.hex(),
        compress_map=encoding_table,
        media_urls=media_urls or [],
        created_at=datetime.now(),
    )
    db.add(diary)
    db.flush()
    add_to_search_index(diary)
    db.commit()
    return {
        "id": diary.id,
        "user_id": diary.user_id,
        "title": diary.title,
        "scenic_id": diary.scenic_id,
        "created_at": diary.created_at.isoformat(),
    }


def get_diary(db: Session, diary_id: int) -> Optional[Dict]:
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        return None

    content = diary.content
    if diary.compressed_data and diary.compress_map:
        try:
            content = decompress_from_bytes(bytes.fromhex(diary.compressed_data), diary.compress_map)
        except Exception as exc:
            logger.warning("解压缩日记失败 %s: %s", diary_id, exc)

    diary.views += 1
    db.commit()

    user = db.query(User).filter(User.id == diary.user_id).first()
    scenic = db.query(ScenicArea).filter(ScenicArea.id == diary.scenic_id).first() if diary.scenic_id else None
    return {
        "id": diary.id,
        "user": {"id": user.id, "username": user.username} if user else None,
        "scenic": _scenic_dict(scenic),
        "title": diary.title,
        "content": content,
        "views": diary.views,
        "rating": diary.rating,
        "rating_count": getattr(diary, "rating_count", 0),
        "media_urls": diary.media_urls or [],
        "created_at": diary.created_at.isoformat(),
        "updated_at": diary.updated_at.isoformat() if diary.updated_at else None,
    }


def update_diary(
    db: Session,
    diary_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    scenic_id: Optional[int] = None,
    media_urls: Optional[List[str]] = None,
) -> Optional[Dict]:
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        return None

    if title:
        diary.title = title
    if content:
        diary.content = content
        compressed_data, encoding_table = compress_to_bytes(content)
        diary.compressed_data = compressed_data.hex()
        diary.compress_map = encoding_table
    if scenic_id is not None:
        diary.scenic_id = scenic_id
    if media_urls is not None:
        diary.media_urls = media_urls
    diary.updated_at = datetime.now()
    add_to_search_index(diary)
    db.commit()
    return get_diary(db, diary_id)


def delete_diary(db: Session, diary_id: int) -> bool:
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        return False
    db.delete(diary)
    db.commit()
    return True


def get_user_diaries(db: Session, user_id: int, skip: int = 0, limit: int = 20) -> List[Dict]:
    diaries = (
        db.query(Diary)
        .filter(Diary.user_id == user_id)
        .order_by(desc(Diary.created_at))
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        {
            "id": diary.id,
            "title": diary.title,
            "scenic_id": diary.scenic_id,
            "views": diary.views,
            "rating": diary.rating,
            "created_at": diary.created_at.isoformat(),
            "snippet": _get_content_snippet(diary),
        }
        for diary in diaries
    ]


def search_diaries(db: Session, query: str, use_heat: bool = False, top_k: int = 10) -> List[Dict]:
    global _search_index
    if not _search_index:
        return []

    diary_heat = {}
    if use_heat:
        diary_heat = {d.id: d.views for d in db.query(Diary).all()}

    results = search_diaries_by_content(
        _search_index, query, diary_heat, top_k=top_k, use_heat=use_heat
    )
    final_results = []
    for diary_id, title, score in results:
        diary = db.query(Diary).filter(Diary.id == diary_id).first()
        if not diary:
            continue
        user = db.query(User).filter(User.id == diary.user_id).first()
        final_results.append(
            {
                "id": diary_id,
                "title": title,
                "username": user.username if user else "Unknown",
                "views": diary.views,
                "rating": diary.rating,
                "relevance_score": score,
                "snippet": _get_content_snippet(diary),
            }
        )
    return final_results


def get_place_diaries(db: Session, scenic_id: int, skip: int = 0, limit: int = 20) -> List[Dict]:
    diaries = (
        db.query(Diary)
        .filter(Diary.scenic_id == scenic_id)
        .order_by(desc(Diary.views))
        .offset(skip)
        .limit(limit)
        .all()
    )
    result = []
    for diary in diaries:
        user = db.query(User).filter(User.id == diary.user_id).first()
        result.append(
            {
                "id": diary.id,
                "title": diary.title,
                "username": user.username if user else "Unknown",
                "views": diary.views,
                "rating": diary.rating,
                "created_at": diary.created_at.isoformat(),
                "snippet": _get_content_snippet(diary),
            }
        )
    return result


def rate_diary(db: Session, diary_id: int, rating: float) -> Optional[Dict]:
    if not 0 <= rating <= 5:
        raise ValueError("评分必须在0-5之间")
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        return None
    new_count = diary.rating_count + 1
    diary.rating = (diary.rating * diary.rating_count + rating) / new_count
    diary.rating_count = new_count
    db.commit()
    return {"id": diary.id, "rating": diary.rating, "rating_count": diary.rating_count}


def get_trending_diaries(db: Session, limit: int = 10) -> List[Dict]:
    diaries = db.query(Diary).order_by(desc(Diary.views)).limit(limit).all()
    result = []
    for diary in diaries:
        user = db.query(User).filter(User.id == diary.user_id).first()
        result.append(
            {
                "id": diary.id,
                "title": diary.title,
                "username": user.username if user else "Unknown",
                "views": diary.views,
                "rating": diary.rating,
                "snippet": _get_content_snippet(diary),
            }
        )
    return result
