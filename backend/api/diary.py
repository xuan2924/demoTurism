from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
from typing import List, Optional
from models.database import get_db
from models.tables import Diary, User, Place
from schemas.dto import (
    DiaryResponse, DiaryCreate, DiaryUpdate, APIResponse, 
    PaginatedResponse
)
from algorithms.huffman import compress_text, decompress_text
from algorithms.search import InvertedIndex, search_diaries
from datetime import datetime
import json

router = APIRouter(prefix="/diary", tags=["diary"])

# 全局倒排索引实例
inverted_index = InvertedIndex()

def get_current_user_placeholder():
    """临时占位符，后续可以替换为真实的用户认证"""
    return None

def initialize_search_index(db: Session):
    """初始化搜索索引"""
    global inverted_index
    diaries = db.query(Diary).all()
    
    for diary in diaries:
        # 添加到倒排索引
        words = diary.title.split() + diary.content.split()
        for word in words:
            if word not in inverted_index:
                inverted_index[word] = []
            inverted_index[word].append({
                "diary_id": diary.id,
                "title": diary.title,
                "content_snippet": diary.content[:100] + "..." if len(diary.content) > 100 else diary.content
            })

@router.post("/", response_model=APIResponse)
async def create_diary(
    diary_data: DiaryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_placeholder)
):
    """创建日记"""
    # 验证景点是否存在
    if diary_data.place_id:
        place = db.query(Place).filter(Place.id == diary_data.place_id).first()
        if not place:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="关联景点不存在"
            )
    
    # 哈夫曼压缩
    compressed_data, compress_map = compress_text(diary_data.content)
    
    diary = Diary(
        user_id=current_user.id,
        title=diary_data.title,
        content=diary_data.content,
        compressed_data=json.dumps(compressed_data) if compressed_data else None,
        compress_map=compress_map,
        place_id=diary_data.place_id,
        media_urls=diary_data.media_urls or []
    )
    
    db.add(diary)
    db.commit()
    db.refresh(diary)
    
    # 更新搜索索引
    words = diary.title.split() + diary.content.split()
    for word in words:
        if word not in inverted_index:
            inverted_index[word] = []
        inverted_index[word].append({
            "diary_id": diary.id,
            "title": diary.title,
            "content_snippet": diary.content[:100] + "..." if len(diary.content) > 100 else diary.content
        })
    
    diary_response = DiaryResponse.from_orm(diary)
    return APIResponse(data=diary_response.dict())

@router.get("/", response_model=APIResponse)
async def get_diaries(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    place_id: Optional[int] = Query(None),
    user_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """获取日记列表（分页）"""
    query = db.query(Diary)
    
    # 过滤条件
    if place_id:
        query = query.filter(Diary.place_id == place_id)
    if user_id:
        query = query.filter(Diary.user_id == user_id)
    
    # 按创建时间倒序
    query = query.order_by(desc(Diary.created_at))
    
    # 计算总数
    total = query.count()
    
    # 分页
    offset = (page - 1) * page_size
    diaries = query.offset(offset).limit(page_size).all()
    
    diary_responses = [DiaryResponse.from_orm(diary) for diary in diaries]
    
    paginated_response = PaginatedResponse(
        items=diary_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )
    
    return APIResponse(data=paginated_response.dict())

@router.get("/{diary_id}", response_model=APIResponse)
async def get_diary_detail(diary_id: int, db: Session = Depends(get_db)):
    """获取日记详情"""
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日记不存在"
        )
    
    # 增加浏览量
    diary.views += 1
    db.commit()
    
    diary_response = DiaryResponse.from_orm(diary)
    return APIResponse(data=diary_response.dict())

@router.put("/{diary_id}", response_model=APIResponse)
async def update_diary(
    diary_id: int,
    diary_update: DiaryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_placeholder)
):
    """更新日记"""
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日记不存在"
        )
    
    # 检查权限
    if diary.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限修改他人日记"
        )
    
    update_data = diary_update.dict(exclude_unset=True)
    
    # 如果更新了内容，重新压缩
    if "content" in update_data:
        compressed_data, compress_map = compress_text(update_data["content"])
        update_data["compressed_data"] = json.dumps(compressed_data) if compressed_data else None
        update_data["compress_map"] = compress_map
    
    # 验证景点是否存在
    if "place_id" in update_data and update_data["place_id"]:
        place = db.query(Place).filter(Place.id == update_data["place_id"]).first()
        if not place:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="关联景点不存在"
            )
    
    for field, value in update_data.items():
        setattr(diary, field, value)
    
    diary.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(diary)
    
    diary_response = DiaryResponse.from_orm(diary)
    return APIResponse(data=diary_response.dict())

@router.delete("/{diary_id}", response_model=APIResponse)
async def delete_diary(
    diary_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_placeholder)
):
    """删除日记"""
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日记不存在"
        )
    
    # 检查权限
    if diary.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限删除他人日记"
        )
    
    db.delete(diary)
    db.commit()
    
    return APIResponse(data={"message": "日记删除成功"})

@router.get("/search", response_model=APIResponse)
async def search_diaries_fulltext(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """全文搜索日记"""
    # 使用倒排索引搜索
    search_results = search_diaries(inverted_index, q)
    
    # 获取完整的日记信息
    diary_ids = [result["diary_id"] for result in search_results]
    diaries = db.query(Diary).filter(Diary.id.in_(diary_ids)).all()
    
    # 构建响应数据
    result = []
    diary_dict = {diary.id: diary for diary in diaries}
    
    for search_result in search_results:
        if search_result["diary_id"] in diary_dict:
            diary = diary_dict[search_result["diary_id"]]
            diary_data = DiaryResponse.from_orm(diary).dict()
            diary_data["search_score"] = search_result.get("score", 0.0)
            diary_data["content_snippet"] = search_result.get("content_snippet", "")
            result.append(diary_data)
    
    # 分页处理
    total = len(result)
    start = (page - 1) * page_size
    end = start + page_size
    paginated_result = result[start:end]
    
    paginated_response = PaginatedResponse(
        items=paginated_result,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )
    
    return APIResponse(data=paginated_response.dict())

@router.put("/{diary_id}/rating", response_model=APIResponse)
async def rate_diary(
    diary_id: int,
    rating: float = Query(..., ge=0, le=5),
    db: Session = Depends(get_db)
):
    """日记评分"""
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日记不存在"
        )
    
    # 更新加权评分（简化实现，实际应该记录每个用户的评分）
    total_score = diary.rating * diary.rating_count + rating
    diary.rating_count += 1
    diary.rating = total_score / diary.rating_count
    
    db.commit()
    
    return APIResponse(data={
        "rating": diary.rating,
        "rating_count": diary.rating_count
    })

@router.get("/user/{user_id}", response_model=APIResponse)
async def get_user_diaries(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取指定用户的日记列表"""
    query = db.query(Diary).filter(Diary.user_id == user_id).order_by(desc(Diary.created_at))
    
    # 计算总数
    total = query.count()
    
    # 分页
    offset = (page - 1) * page_size
    diaries = query.offset(offset).limit(page_size).all()
    
    diary_responses = [DiaryResponse.from_orm(diary) for diary in diaries]
    
    paginated_response = PaginatedResponse(
        items=diary_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )
    
    return APIResponse(data=paginated_response.dict())
