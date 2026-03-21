"""
日记管理服务：CRUD、压缩存储、全文检索
"""

from typing import List, Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from models.tables import Diary, User, Place
from algorithms.huffman import compress_to_bytes, decompress_from_bytes
from algorithms.search import InvertedIndex, search_diaries_by_content
import json
import logging

logger = logging.getLogger(__name__)

# 全局搜索索引
_search_index: Optional[InvertedIndex] = None

def initialize_search_index(db: Session):
    """初始化全文搜索索引"""
    global _search_index
    
    _search_index = InvertedIndex()
    
    # 将所有日记加载到索引中
    diaries = db.query(Diary).all()
    for diary in diaries:
        add_to_search_index(diary)
    
    logger.info(f"搜索索引初始化完成，共 {_search_index.get_document_count()} 篇日记")

def get_search_index() -> Optional[InvertedIndex]:
    """获取全局搜索索引"""
    return _search_index

def add_to_search_index(diary: Diary):
    """将日记添加到搜索索引"""
    global _search_index
    
    if _search_index:
        _search_index.add_document(
            diary.id,
            diary.title,
            diary.content
        )

def create_diary(
    db: Session,
    user_id: int,
    title: str,
    content: str,
    place_id: Optional[int] = None,
    media_urls: List[str] = None
) -> Dict:
    """
    创建日记
    
    自动对内容进行哈夫曼压缩并存储
    """
    try:
        # 压缩内容
        compressed_data, encoding_table = compress_to_bytes(content)
        
        # 创建日记记录
        diary = Diary(
            user_id=user_id,
            place_id=place_id,
            title=title,
            content=content,
            compressed_data=compressed_data.hex(),  # 转为16进制字符串便于存储
            compress_map=encoding_table,
            media_urls=media_urls or [],
            created_at=datetime.now()
        )
        
        db.add(diary)
        db.flush()
        
        # 添加到搜索索引
        add_to_search_index(diary)
        
        db.commit()
        
        logger.info(f"创建日记 {diary.id}，压缩率: {len(compressed_data) / len(content.encode('utf-8')) * 100:.1f}%")
        
        return {
            "id": diary.id,
            "user_id": diary.user_id,
            "title": diary.title,
            "place_id": diary.place_id,
            "created_at": diary.created_at.isoformat(),
            "compression_ratio": f"{len(compressed_data) / len(content.encode('utf-8')) * 100:.1f}%"
        }
    
    except Exception as e:
        db.rollback()
        logger.error(f"创建日记失败: {e}")
        raise

def get_diary(db: Session, diary_id: int) -> Optional[Dict]:
    """
    获取日记详情
    
    自动解压缩内容
    """
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    
    if not diary:
        return None
    
    # 解压缩内容
    content = diary.content  # 先使用明文，如果需要可以解压
    if diary.compressed_data and diary.compress_map:
        try:
            compressed_bytes = bytes.fromhex(diary.compressed_data)
            content = decompress_from_bytes(compressed_bytes, diary.compress_map)
        except Exception as e:
            logger.warning(f"解压缩日记 {diary_id} 失败: {e}")
    
    # 增加浏览次数
    diary.views += 1
    db.commit()
    
    # 获取作者和地点信息
    user = db.query(User).filter(User.id == diary.user_id).first()
    place = db.query(Place).filter(Place.id == diary.place_id).first() if diary.place_id else None
    
    return {
        "id": diary.id,
        "user": {
            "id": user.id,
            "username": user.username
        } if user else None,
        "place": {
            "id": place.id,
            "name": place.name
        } if place else None,
        "title": diary.title,
        "content": content,
        "views": diary.views,
        "rating": diary.rating,
        "rating_count": getattr(diary, 'rating_count', 0),
        "media_urls": diary.media_urls or [],
        "created_at": diary.created_at.isoformat(),
        "updated_at": diary.updated_at.isoformat() if diary.updated_at else None
    }

def update_diary(
    db: Session,
    diary_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    place_id: Optional[int] = None,
    media_urls: Optional[List[str]] = None
) -> Optional[Dict]:
    """
    更新日记
    """
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    
    if not diary:
        return None
    
    try:
        if title:
            diary.title = title
        
        if content:
            diary.content = content
            # 重新压缩
            compressed_data, encoding_table = compress_to_bytes(content)
            diary.compressed_data = compressed_data.hex()
            diary.compress_map = encoding_table
        
        if place_id is not None:
            diary.place_id = place_id
        
        if media_urls is not None:
            diary.media_urls = media_urls
        
        diary.updated_at = datetime.now()
        
        # 更新搜索索引
        add_to_search_index(diary)
        
        db.commit()
        
        return get_diary(db, diary_id)
    
    except Exception as e:
        db.rollback()
        logger.error(f"更新日记失败: {e}")
        raise

def delete_diary(db: Session, diary_id: int) -> bool:
    """删除日记"""
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    
    if not diary:
        return False
    
    try:
        db.delete(diary)
        db.commit()
        logger.info(f"删除日记 {diary_id}")
        return True
    
    except Exception as e:
        db.rollback()
        logger.error(f"删除日记失败: {e}")
        raise

def get_user_diaries(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20
) -> List[Dict]:
    """获取用户的日记列表"""
    diaries = db.query(Diary).filter(
        Diary.user_id == user_id
    ).order_by(desc(Diary.created_at)).offset(skip).limit(limit).all()
    
    result = []
    for diary in diaries:
        result.append({
            "id": diary.id,
            "title": diary.title,
            "place_id": diary.place_id,
            "views": diary.views,
            "rating": diary.rating,
            "created_at": diary.created_at.isoformat(),
            "snippet": _get_content_snippet(diary)
        })
    
    return result

def search_diaries(
    db: Session,
    query: str,
    use_heat: bool = False,
    top_k: int = 10
) -> List[Dict]:
    """
    搜索日记
    
    参数：
        db: 数据库会话
        query: 查询字符串
        use_heat: 是否考虑日记热度（浏览量）
        top_k: 返回前K个结果
    
    返回：
        搜索结果列表
    """
    global _search_index
    
    if not _search_index:
        logger.warning("搜索索引未初始化")
        return []
    
    # 构建日记热度字典
    diary_heat = {}
    if use_heat:
        diaries = db.query(Diary.id, Diary.views).all()
        diary_heat = {d[0]: d[1] for d in diaries}
    
    # 执行搜索
    results = search_diaries_by_content(
        _search_index,
        query,
        diary_heat,
        top_k=top_k,
        use_heat=use_heat
    )
    
    # 补充额外信息
    final_results = []
    for diary_id, title, score in results:
        diary = db.query(Diary).filter(Diary.id == diary_id).first()
        if diary:
            user = db.query(User).filter(User.id == diary.user_id).first()
            final_results.append({
                "id": diary_id,
                "title": title,
                "username": user.username if user else "Unknown",
                "views": diary.views,
                "rating": diary.rating,
                "relevance_score": score,
                "snippet": _get_content_snippet(diary)
            })
    
    return final_results

def get_place_diaries(
    db: Session,
    place_id: int,
    skip: int = 0,
    limit: int = 20
) -> List[Dict]:
    """获取某个地点的日记"""
    diaries = db.query(Diary).filter(
        Diary.place_id == place_id
    ).order_by(desc(Diary.views)).offset(skip).limit(limit).all()
    
    result = []
    for diary in diaries:
        user = db.query(User).filter(User.id == diary.user_id).first()
        result.append({
            "id": diary.id,
            "title": diary.title,
            "username": user.username if user else "Unknown",
            "views": diary.views,
            "rating": diary.rating,
            "created_at": diary.created_at.isoformat(),
            "snippet": _get_content_snippet(diary)
        })
    
    return result

def rate_diary(
    db: Session,
    diary_id: int,
    rating: float
) -> Optional[Dict]:
    """
    对日记评分
    
    参数：
        db: 数据库会话
        diary_id: 日记ID
        rating: 评分（0-5）
    
    返回：
        更新后的日记信息
    """
    if not 0 <= rating <= 5:
        raise ValueError("评分必须在0-5之间")
    
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    
    if not diary:
        return None
    
    # 计算新的平均评分
    new_count = diary.rating_count + 1
    new_rating = (diary.rating * diary.rating_count + rating) / new_count
    
    diary.rating = new_rating
    diary.rating_count = new_count
    
    db.commit()
    
    return {
        "id": diary.id,
        "rating": diary.rating,
        "rating_count": diary.rating_count
    }

def _get_content_snippet(diary: Diary, max_length: int = 100) -> str:
    """获取日记内容的摘要"""
    content = diary.content or ""
    if len(content) > max_length:
        return content[:max_length] + "..."
    return content

def get_trending_diaries(
    db: Session,
    limit: int = 10
) -> List[Dict]:
    """获取热门日记（按浏览量排序）"""
    diaries = db.query(Diary).order_by(
        desc(Diary.views)
    ).limit(limit).all()
    
    result = []
    for diary in diaries:
        user = db.query(User).filter(User.id == diary.user_id).first()
        result.append({
            "id": diary.id,
            "title": diary.title,
            "username": user.username if user else "Unknown",
            "views": diary.views,
            "rating": diary.rating,
            "snippet": _get_content_snippet(diary)
        })
    
    return result
