from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.model.user import Token, User

TOKEN_TTL_DAYS = 7


async def get_user_by_phone(db: AsyncSession, phone: str) -> User | None:
    result = await db.execute(select(User).where(User.phone == phone))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_token(db: AsyncSession, token: str) -> User | None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    stmt = (
        select(User)
        .join(Token, Token.user_id == User.id)
        .where(
            Token.token == token,
            Token.revoked_at.is_(None),
            Token.expired_at > now,
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, phone: str, password_hash: str) -> User:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    user = User(
        phone=phone,
        password=password_hash,
        nickname=phone,
        tag=None,
        visited_spots=[],
        created_at=now,
        updated_at=now,
        last_login_at=now,
    )
    db.add(user)
    await db.flush()
    return user


async def update_last_login_at(db: AsyncSession, user_id: int) -> None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    await db.execute(
        update(User)
        .where(User.id == user_id)
        .values(last_login_at=now, updated_at=now)
    )


async def update_user_tags(db: AsyncSession, user_id: int, tags: list[str]) -> User | None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    await db.execute(
        update(User)
        .where(User.id == user_id)
        .values(tag=tags or None, updated_at=now)
    )
    return await get_user_by_id(db, user_id)


async def update_user_profile(db: AsyncSession, user_id: int, nickname: str, phone: str) -> User | None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    await db.execute(
        update(User)
        .where(User.id == user_id)
        .values(
            nickname=nickname,
            phone=phone,
            updated_at=now,
        )
    )
    return await get_user_by_id(db, user_id)


async def update_user_password(db: AsyncSession, user_id: int, password_hash: str) -> None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    await db.execute(
        update(User)
        .where(User.id == user_id)
        .values(
            password=password_hash,
            updated_at=now,
        )
    )


async def update_user_visited_spots(db: AsyncSession, user_id: int, visited_spots: list[int]) -> User | None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    await db.execute(
        update(User)
        .where(User.id == user_id)
        .values(visited_spots=visited_spots, updated_at=now)
    )
    return await get_user_by_id(db, user_id)


async def delete_user(db: AsyncSession, user_id: int) -> bool:
    result = await db.execute(
        delete(User).where(User.id == user_id)
    )
    return bool(result.rowcount)


async def create_token(db: AsyncSession, user_id: int) -> Token:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    token = Token(
        user_id=user_id,
        token=str(uuid4()),
        expired_at=now + timedelta(days=TOKEN_TTL_DAYS),
        revoked_at=None,
        created_at=now,
    )
    db.add(token)
    await db.flush()
    return token


async def revoke_token(db: AsyncSession, token: str) -> bool:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    result = await db.execute(
        update(Token)
        .where(
            Token.token == token,
            Token.revoked_at.is_(None),
            Token.expired_at > now,
        )
        .values(revoked_at=now)
    )
    return bool(result.rowcount)
