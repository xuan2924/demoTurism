"""附近设施查询API"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.algorithm.facility import (
    Facility,
    get_facility_categories,
    get_nearby_facilities,
)
from Backend.config.db_config import get_db
from Backend.crud.navigation import load_navigation_id_by_name
from Backend.utils.response import success_response

router = APIRouter()


def _facility_to_dict(fac: Facility) -> dict:
    """将Facility对象转换为字典"""
    return {
        "id": fac.id,
        "name": fac.name,
        "category": fac.category,
        "categoryLabel": fac.category_label,
        "categoryGroup": fac.category_group,
        "lat": fac.lat,
        "lon": fac.lon,
        "distance": fac.distance,
        "duration": fac.duration,
        "roadNodeId": fac.road_node_id,
    }


def _format_duration(seconds: int) -> str:
    """格式化时间为可读字符串"""
    if seconds < 60:
        return f"{seconds}秒"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes}分钟"
    hours = minutes // 60
    remaining_minutes = minutes % 60
    if remaining_minutes == 0:
        return f"{hours}小时"
    return f"{hours}小时{remaining_minutes}分钟"


def _format_distance(meters: float) -> str:
    """格式化距离为可读字符串"""
    if meters < 1000:
        return f"{int(meters)}m"
    return f"{meters / 1000:.1f}km"


@router.get("/facilities")
async def query_facilities(
    spotId: int = Query(..., description="景区/校园ID"),
    category: Optional[str] = Query(None, description="设施类别过滤（如 food, shopping, service）"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    limit: int = Query(50, ge=1, le=200, description="返回数量限制"),
    maxDistance: float = Query(5000.0, ge=100, le=20000, description="最大搜索距离（米）"),
    lat: Optional[float] = Query(None, description="用户当前位置纬度"),
    lon: Optional[float] = Query(None, description="用户当前位置经度"),
):
    """查询景区内附近设施

    根据选中的景区，找出附近一定范围内的设施，按步行距离排序。
    支持按类别过滤和关键词搜索。
    """
    try:
        facilities = get_nearby_facilities(
            navigation_id=spotId,
            reference_lat=lat,
            reference_lon=lon,
            category=category,
            keyword=keyword,
            limit=limit,
            max_distance=maxDistance,
        )

        # 获取景区名称
        from Backend.crud.navigation import load_navigation_json_by_id
        try:
            data = load_navigation_json_by_id(spotId)
            # 从数据中提取景区名称（如果有）
            spot_name = f"景区{spotId}"
        except Exception:
            spot_name = f"景区{spotId}"

        # 转换为字典列表
        facility_list = [_facility_to_dict(f) for f in facilities]

        # 添加格式化后的距离和时间
        for fac in facility_list:
            fac["distanceText"] = _format_distance(fac["distance"])
            fac["durationText"] = _format_duration(fac["duration"])

        return success_response(data={
            "spotId": spotId,
            "spotName": spot_name,
            "category": category or "all",
            "keyword": keyword or "",
            "total": len(facility_list),
            "facilities": facility_list,
            "algorithm": "dijkstra-shortest-path",
        })

    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="景区数据不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@router.get("/facilities/categories")
async def get_categories(
    spotId: int = Query(..., description="景区/校园ID"),
):
    """获取景区中可用的设施类别

    返回该景区中实际存在的设施类别及其数量。
    """
    try:
        categories = get_facility_categories(spotId)
        return success_response(data={
            "spotId": spotId,
            "categories": categories,
        })
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="景区数据不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@router.get("/facilities/by-name")
async def query_facilities_by_name(
    spotName: str = Query(..., description="景区/校园名称"),
    category: Optional[str] = Query(None, description="设施类别过滤"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    limit: int = Query(50, ge=1, le=200, description="返回数量限制"),
    maxDistance: float = Query(5000.0, ge=100, le=20000, description="最大搜索距离（米）"),
    db: AsyncSession = Depends(get_db),
):
    """通过景区名称查询附近设施"""
    try:
        spot_id = await load_navigation_id_by_name(spotName, db)
        if spot_id is None:
            raise HTTPException(status_code=404, detail=f"景区 '{spotName}' 不存在")

        facilities = get_nearby_facilities(
            navigation_id=spot_id,
            category=category,
            keyword=keyword,
            limit=limit,
            max_distance=maxDistance,
        )

        # 转换为字典列表
        facility_list = [_facility_to_dict(f) for f in facilities]

        # 添加格式化后的距离和时间
        for fac in facility_list:
            fac["distanceText"] = _format_distance(fac["distance"])
            fac["durationText"] = _format_duration(fac["duration"])

        return success_response(data={
            "spotId": spot_id,
            "spotName": spotName,
            "category": category or "all",
            "keyword": keyword or "",
            "total": len(facility_list),
            "facilities": facility_list,
            "algorithm": "dijkstra-shortest-path",
        })

    except HTTPException:
        raise
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="景区数据不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")
