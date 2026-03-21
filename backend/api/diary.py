"""
日记API - 包含全文搜索、压缩存储、评分等功能
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from models.database import get_db
from models.tables import Diary, User, Place
from schemas.dto import APIResponse, DiaryCreate, DiaryUpdate, DiaryResponse, PaginatedResponse
from services import diary as diary_service
from api.auth import get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/diary", tags=["diary"])

# 在应用启动时初始化搜索索引
def initialize_search_index(db: Session):
    """初始化全文搜索索引"""
    diary_service.initialize_search_index(db)

@router.post("/", response_model=APIResponse)
async def create_diary(
    diary_data: DiaryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建日记
    
    自动进行哈夫曼压缩存储
    """
    try:
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="未登录"
            )
        
        # 验证景点是否存在
        if diary_data.place_id:
            place = db.query(Place).filter(Place.id == diary_data.place_id).first()
            if not place:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="景点不存在"
                )
        
        result = diary_service.create_diary(
            db,
            user_id=current_user.id,
            title=diary_data.title,
            content=diary_data.content,
            place_id=diary_data.place_id,
            media_urls=diary_data.media_urls
        )
        
        return APIResponse(
            code=201,
            msg="日记创建成功",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建日记失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建日记失败"
        )

@router.get("/{diary_id}", response_model=APIResponse)
async def get_diary_detail(
    diary_id: int,
    db: Session = Depends(get_db)
):
    """获取日记详情"""
    try:
        result = diary_service.get_diary(db, diary_id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="日记不存在"
            )
        
        return APIResponse(
            code=200,
            msg="获取日记成功",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取日记失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取日记失败"
        )

@router.put("/{diary_id}", response_model=APIResponse)
async def update_diary(
    diary_id: int,
    diary_data: DiaryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新日记"""
    try:
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="未登录"
            )
        
        # 验证权限
        diary = db.query(Diary).filter(Diary.id == diary_id).first()
        if not diary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="日记不存在"
            )
        
        if diary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改他人日记"
            )
        
        result = diary_service.update_diary(
            db,
            diary_id,
            title=diary_data.title,
            content=diary_data.content,
            place_id=diary_data.place_id,
            media_urls=diary_data.media_urls
        )
        
        return APIResponse(
            code=200,
            msg="日记更新成功",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新日记失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新日记失败"
        )

@router.delete("/{diary_id}", response_model=APIResponse)
async def delete_diary(
    diary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除日记"""
    try:
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="未登录"
            )
        
        # 验证权限
        diary = db.query(Diary).filter(Diary.id == diary_id).first()
        if not diary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="日记不存在"
            )
        
        if diary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除他人日记"
            )
        
        success = diary_service.delete_diary(db, diary_id)
        
        return APIResponse(
            code=200,
            msg="日记删除成功",
            data={"success": success}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除日记失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除日记失败"
        )

@router.get("/search/content", response_model=APIResponse)
async def search_diaries(
    query: str = Query(..., description="搜索关键词"),
    use_heat: bool = Query(False, description="是否按热度排序"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    全文搜索日记
    
    支持：
    - 关键词搜索（标题和内容）
    - 热度排序
    """
    try:
        result = diary_service.search_diaries(
            db,
            query,
            use_heat=use_heat,
            top_k=limit
        )
        
        return APIResponse(
            code=200,
            msg="搜索成功",
            data=result
        )
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索失败"
        )

@router.get("/trending", response_model=APIResponse)
async def get_trending_diaries(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取热门日记"""
    try:
        result = diary_service.get_trending_diaries(db, limit)
        
        return APIResponse(
            code=200,
            msg="获取热门日记成功",
            data=result
        )
    except Exception as e:
        logger.error(f"获取热门日记失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取热门日记失败"
        )

@router.get("/user/{user_id}", response_model=APIResponse)
async def get_user_diaries(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取用户的日记列表"""
    try:
        result = diary_service.get_user_diaries(db, user_id, skip, limit)
        
        return APIResponse(
            code=200,
            msg="获取日记列表成功",
            data=result
        )
    except Exception as e:
        logger.error(f"获取日记列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取日记列表失败"
        )

@router.get("/place/{place_id}", response_model=APIResponse)
async def get_place_diaries(
    place_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取某个地点的日记"""
    try:
        result = diary_service.get_place_diaries(db, place_id, skip, limit)
        
        return APIResponse(
            code=200,
            msg="获取地点日记成功",
            data=result
        )
    except Exception as e:
        logger.error(f"获取地点日记失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取地点日记失败"
        )

@router.post("/{diary_id}/rate", response_model=APIResponse)
async def rate_diary(
    diary_id: int,
    rating: float = Query(..., ge=0, le=5),
    db: Session = Depends(get_db)
):
    """对日记评分"""
    try:
        result = diary_service.rate_diary(db, diary_id, rating)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="日记不存在"
            )
        
        return APIResponse(
            code=200,
            msg="评分成功",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"评分失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="评分失败"
        )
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
    sort: str = Query("latest", pattern="^(latest|oldest|popular)$"),
    db: Session = Depends(get_db)
):
    """获取日记列表（分页）"""
    query = db.query(Diary)
    
    # 过滤条件
    if place_id:
        query = query.filter(Diary.place_id == place_id)
    if user_id:
        query = query.filter(Diary.user_id == user_id)
    
    # 排序
    if sort == "latest":
        query = query.order_by(desc(Diary.created_at))
    elif sort == "oldest":
        query = query.order_by(Diary.created_at)
    elif sort == "popular":
        query = query.order_by(desc(Diary.views))
    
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
    current_user: User = Depends(get_current_user)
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
    current_user: User = Depends(get_current_user)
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
