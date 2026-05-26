from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Path
from pydantic import BaseModel, Field, StrictStr
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.config.db_config import get_db
from Backend.crud import users
from Backend.crud.navigation import get_nearest_spot, load_navigation_id_by_name
from Backend.model.user import User
from Backend.utils.auth import get_current_user
from Backend.utils.response import success_response
from Backend.utils.security import get_password_hash, verify_password

router = APIRouter()

INTEREST_TAG_CANDIDATES = (
    "自然风光",
    "人文历史",
    "城市漫游",
    "休闲放松",
    "亲子出游",
    "美食探店",
    "购物逛街",
    "运动健身",
    "观光打卡",
    "摄影出片",
    "学习参观",
    "娱乐体验",
    "社交聚会",
    "深度探索",
    "轻松随行",
)
INTEREST_TAG_SET = set(INTEREST_TAG_CANDIDATES)


class RegisterReq(BaseModel):
    phone: str = Field(pattern=r"^\d{11}$")
    password: str = Field(min_length=6, max_length=64)


class LoginReq(BaseModel):
    phone: str = Field(pattern=r"^\d{11}$")
    password: str = Field(min_length=6, max_length=64)


class UpdateTagsReq(BaseModel):
    tags: list[StrictStr] = Field(min_length=1, max_length=len(INTEREST_TAG_CANDIDATES))


class UpdateProfileReq(BaseModel):
    nickname: StrictStr = Field(min_length=1, max_length=16)
    phone: str = Field(pattern=r"^\d{11}$")


class ChangePasswordReq(BaseModel):
    currentPassword: str = Field(min_length=6, max_length=64)
    newPassword: str = Field(min_length=6, max_length=64)


class DeleteAccountReq(BaseModel):
    password: str = Field(min_length=6, max_length=64)


class CheckInReq(BaseModel):
    lat: float
    lon: float


def _serialize_datetime(value: datetime | str | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "phone": user.phone,
        "nickname": user.nickname,
        "tag": user.tag if user.tag is not None else [],
        "visitedSpots": user.visited_spots or [],
        "lastLoginAt": _serialize_datetime(user.last_login_at),
    }


def _build_auth_payload(user: User, token_value: str, expired_at) -> dict:
    return {
        "token": token_value,
        "expiredAt": _serialize_datetime(expired_at),
        "userInfo": _serialize_user(user),
    }


def _dedupe_tags(tags: list[str]) -> list[str]:
    seen: set[str] = set()
    deduped: list[str] = []
    for tag in tags:
        if tag in seen:
            continue
        seen.add(tag)
        deduped.append(tag)
    return deduped


def _validate_interest_tags(tags: list[str]) -> list[str]:
    normalized_tags = _dedupe_tags(tags)
    if any(tag not in INTEREST_TAG_SET for tag in normalized_tags):
        raise HTTPException(status_code=400, detail="兴趣标签不合法")
    return normalized_tags


def _dedupe_spot_ids(spot_ids: list[int]) -> list[int]:
    seen: set[int] = set()
    deduped: list[int] = []
    for spot_id in spot_ids:
        if spot_id in seen:
            continue
        seen.add(spot_id)
        deduped.append(spot_id)
    return deduped


@router.post("/register")
async def register(req: RegisterReq, db: AsyncSession = Depends(get_db)):
    existing = await users.get_user_by_phone(db, req.phone)
    if existing is not None:
        raise HTTPException(status_code=400, detail="手机号已注册")

    user = await users.create_user(db, req.phone, get_password_hash(req.password))
    token = await users.create_token(db, user.id)
    return success_response(data=_build_auth_payload(user, token.token, token.expired_at))


@router.post("/login")
async def login(req: LoginReq, db: AsyncSession = Depends(get_db)):
    user = await users.get_user_by_phone(db, req.phone)
    if user is None or not verify_password(req.password, user.password):
        raise HTTPException(status_code=401, detail="手机号或密码错误")

    await users.update_last_login_at(db, user.id)
    user = await users.get_user_by_id(db, user.id)
    if user is None:
        raise HTTPException(status_code=500, detail="查询用户信息失败")

    token = await users.create_token(db, user.id)
    return success_response(data=_build_auth_payload(user, token.token, token.expired_at))


@router.get("/me")
async def me(current_user: User = Depends(get_current_user)):
    return success_response(data=_serialize_user(current_user))


@router.patch("/me/profile")
async def update_profile(
    req: UpdateProfileReq,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    normalized_nickname = req.nickname.strip()
    if not normalized_nickname:
        raise HTTPException(status_code=400, detail="昵称不能为空")

    normalized_phone = req.phone.strip()
    if normalized_phone != current_user.phone:
        existing_user = await users.get_user_by_phone(db, normalized_phone)
        if existing_user is not None and existing_user.id != current_user.id:
            raise HTTPException(status_code=400, detail="手机号已注册")

    user = await users.update_user_profile(db, current_user.id, normalized_nickname, normalized_phone)
    if user is None:
        raise HTTPException(status_code=500, detail="更新用户资料失败")
    return success_response(data=_serialize_user(user))


@router.patch("/me/password")
async def change_password(
    req: ChangePasswordReq,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not verify_password(req.currentPassword, current_user.password):
        raise HTTPException(status_code=400, detail="当前密码错误")

    await users.update_user_password(db, current_user.id, get_password_hash(req.newPassword))
    return success_response(message="密码修改成功", data=None)


@router.post("/logout")
async def logout(
    authorization: str | None = Header(None, alias="Authorization"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    del current_user
    if not authorization:
        raise HTTPException(status_code=401, detail="无效的令牌或已经过期的令牌")
    revoked = await users.revoke_token(db, authorization)
    if not revoked:
        raise HTTPException(status_code=401, detail="无效的令牌或已经过期的令牌")
    return success_response(data=None)


@router.delete("/me")
async def delete_account(
    req: DeleteAccountReq,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not verify_password(req.password, current_user.password):
        raise HTTPException(status_code=400, detail="密码错误")

    deleted = await users.delete_user(db, current_user.id)
    if not deleted:
        raise HTTPException(status_code=500, detail="注销账号失败")
    return success_response(message="账号已注销", data=None)


@router.post("/me/tags")
async def add_interest_tags(
    req: UpdateTagsReq,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    request_tags = _validate_interest_tags(req.tags)
    existing_tags = current_user.tag or []
    merged_tags = _dedupe_tags([*existing_tags, *request_tags])
    user = await users.update_user_tags(db, current_user.id, merged_tags)
    if user is None:
        raise HTTPException(status_code=500, detail="更新用户兴趣标签失败")
    return success_response(data=_serialize_user(user))


@router.post("/me/checkins")
async def add_checkin(
    req: CheckInReq,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    spot_name = await get_nearest_spot(req.lat, req.lon, db)
    if not spot_name:
        raise HTTPException(status_code=404, detail="您当前不在支持的景区中")

    spot_id = await load_navigation_id_by_name(spot_name, db)
    if spot_id is None:
        raise HTTPException(status_code=404, detail="您当前不在支持的景区中")

    existing_spots = _dedupe_spot_ids(current_user.visited_spots or [])
    already_checked_in = spot_id in existing_spots
    user = current_user

    if not already_checked_in:
        user = await users.update_user_visited_spots(db, current_user.id, [*existing_spots, spot_id])
        if user is None:
            raise HTTPException(status_code=500, detail="更新用户打卡记录失败")

    return success_response(
        data={
            "spotId": spot_id,
            "spotName": spot_name,
            "alreadyCheckedIn": already_checked_in,
            "userInfo": _serialize_user(user),
        }
    )


@router.delete("/me/checkins/{spot_id}")
async def remove_checkin(
    spot_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    existing_spots = _dedupe_spot_ids(current_user.visited_spots or [])
    next_spots = [item for item in existing_spots if item != spot_id]
    removed = len(next_spots) != len(existing_spots)
    user = current_user

    if removed:
        user = await users.update_user_visited_spots(db, current_user.id, next_spots)
        if user is None:
            raise HTTPException(status_code=500, detail="鏇存柊鐢ㄦ埛鎵撳崱璁板綍澶辫触")

    return success_response(
        data={
            "spotId": spot_id,
            "removed": removed,
            "userInfo": _serialize_user(user),
        }
    )


@router.delete("/me/tags")
async def remove_interest_tags(
    req: UpdateTagsReq,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    request_tags = set(_validate_interest_tags(req.tags))
    existing_tags = current_user.tag or []
    remaining_tags = [tag for tag in existing_tags if tag not in request_tags]
    user = await users.update_user_tags(db, current_user.id, remaining_tags)
    if user is None:
        raise HTTPException(status_code=500, detail="更新用户兴趣标签失败")
    return success_response(data=_serialize_user(user))
