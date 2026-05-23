from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import case, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.model.navigation import Navigation
from Backend.model.trip import Trip, TripSegment, TripStop


def _utcnow_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _serialize_stop(stop: TripStop) -> dict:
    return {
        "id": stop.id,
        "segmentId": stop.segment_id,
        "internalPointId": stop.internal_point_id,
        "internalPointName": stop.internal_point_name,
        "displayOrder": stop.display_order,
        "checkedIn": bool(stop.checked_in),
        "checkedInAt": stop.checked_in_at,
    }


def _serialize_segment(segment: TripSegment, stops: list[TripStop]) -> dict:
    return {
        "id": segment.id,
        "spotId": segment.spot_id,
        "spotName": segment.spot_name,
        "displayOrder": segment.display_order,
        "stops": [_serialize_stop(stop) for stop in sorted(stops, key=lambda item: item.display_order)],
    }


def _serialize_detail(
    trip: Trip,
    spot_name: str,
    stops: list[TripStop],
    segments: list[TripSegment] | None = None,
) -> dict:
    ordered_stops = sorted(stops, key=lambda item: (item.display_order, item.id or 0))
    ordered_segments = sorted(segments or [], key=lambda item: (item.display_order, item.id or 0))
    stops_by_segment: dict[int | None, list[TripStop]] = {}
    for stop in ordered_stops:
        stops_by_segment.setdefault(stop.segment_id, []).append(stop)

    serialized_segments = [
        _serialize_segment(segment, stops_by_segment.get(segment.id, []))
        for segment in ordered_segments
    ]
    if not serialized_segments and ordered_stops:
        serialized_segments = [
            {
                "id": None,
                "spotId": trip.spot_id,
                "spotName": spot_name,
                "displayOrder": 1,
                "stops": [_serialize_stop(stop) for stop in ordered_stops],
            }
        ]

    return {
        "id": trip.id,
        "title": trip.title,
        "spotId": trip.spot_id,
        "spotName": spot_name,
        "source": trip.source,
        "strategy": trip.strategy,
        "status": trip.status,
        "totalDistance": trip.total_distance,
        "totalDuration": trip.total_duration,
        "createdAt": trip.created_at,
        "updatedAt": trip.updated_at,
        "stops": [_serialize_stop(stop) for stop in ordered_stops],
        "segments": serialized_segments,
    }


def _serialize_summary(row) -> dict:
    return {
        "id": row.id,
        "title": row.title,
        "spotName": row.spot_name,
        "status": row.status,
        "source": row.source,
        "strategy": row.strategy,
        "stopCount": row.stop_count,
        "checkedInCount": row.checked_in_count,
        "totalDistance": row.total_distance,
        "totalDuration": row.total_duration,
        "createdAt": row.created_at,
        "updatedAt": row.updated_at,
    }


async def _navigation_exists(db: AsyncSession, spot_id: int) -> bool:
    result = await db.execute(select(Navigation.id).where(Navigation.id == spot_id))
    return result.scalar_one_or_none() is not None


def _validate_stops(stops: list[dict]) -> None:
    if not stops:
        raise ValueError("请至少添加一个行程点")

    point_ids = [stop["internalPointId"] for stop in stops]
    if len(set(point_ids)) != len(point_ids):
        raise ValueError("行程点不能重复")

    display_orders = [stop["displayOrder"] for stop in stops]
    if len(set(display_orders)) != len(display_orders):
        raise ValueError("displayOrder 不能重复")


def _normalize_segments(payload: dict) -> list[dict]:
    segments = payload.get("segments")
    if segments:
        return list(segments)
    return [
        {
            "spotId": payload["spotId"],
            "spotName": payload["spotName"],
            "displayOrder": 1,
            "stops": list(payload["stops"]),
        }
    ]


def _validate_segments(segments: list[dict]) -> None:
    if not segments:
        raise ValueError("请至少添加一个景区段")

    display_orders = [segment["displayOrder"] for segment in segments]
    if len(set(display_orders)) != len(display_orders):
        raise ValueError("景区段 displayOrder 不能重复")

    for segment in segments:
        stops = list(segment["stops"])
        if stops:
            _validate_stops(stops)


async def create_trip(db: AsyncSession, user_id: int, payload: dict) -> dict:
    segments_payload = _normalize_segments(payload)
    _validate_segments(segments_payload)

    for segment_payload in segments_payload:
        if not await _navigation_exists(db, segment_payload["spotId"]):
            raise LookupError("景区不存在")

    first_segment = min(segments_payload, key=lambda item: item["displayOrder"])

    now = _utcnow_naive()
    trip = Trip(
        user_id=user_id,
        spot_id=first_segment["spotId"],
        title=payload["title"].strip(),
        source=payload["source"],
        strategy=payload.get("strategy"),
        status="planned",
        total_distance=payload.get("totalDistance"),
        total_duration=payload.get("totalDuration"),
        created_at=now,
        updated_at=now,
    )
    db.add(trip)
    await db.flush()

    segments: list[TripSegment] = []
    stops: list[TripStop] = []
    for segment_payload in sorted(segments_payload, key=lambda item: item["displayOrder"]):
        segment = TripSegment(
            trip_id=trip.id,
            spot_id=segment_payload["spotId"],
            spot_name=segment_payload["spotName"].strip(),
            display_order=segment_payload["displayOrder"],
            created_at=now,
            updated_at=now,
        )
        db.add(segment)
        segments.append(segment)
        await db.flush()

        for stop_payload in sorted(segment_payload["stops"], key=lambda item: item["displayOrder"]):
            stop = TripStop(
                trip_id=trip.id,
                segment_id=segment.id,
                internal_point_id=stop_payload["internalPointId"],
                internal_point_name=stop_payload["internalPointName"].strip(),
                display_order=stop_payload["displayOrder"],
                checked_in=False,
                checked_in_at=None,
                created_at=now,
                updated_at=now,
            )
            db.add(stop)
            stops.append(stop)

    await db.flush()
    return _serialize_detail(trip, first_segment["spotName"].strip(), stops, segments)


async def list_user_trips(db: AsyncSession, user_id: int, page: int, page_size: int) -> dict:
    total_result = await db.execute(select(func.count(Trip.id)).where(Trip.user_id == user_id))
    total = total_result.scalar_one()

    stop_counts = (
        select(
            TripStop.trip_id.label("trip_id"),
            func.count(TripStop.id).label("stop_count"),
            func.sum(case((TripStop.checked_in == True, 1), else_=0)).label("checked_in_count"),
        )
        .group_by(TripStop.trip_id)
        .subquery()
    )

    result = await db.execute(
        select(
            Trip.id,
            Trip.title,
            Navigation.name.label("spot_name"),
            Trip.status,
            Trip.source,
            Trip.strategy,
            Trip.total_distance,
            Trip.total_duration,
            Trip.created_at,
            Trip.updated_at,
            func.coalesce(stop_counts.c.stop_count, 0).label("stop_count"),
            func.coalesce(stop_counts.c.checked_in_count, 0).label("checked_in_count"),
        )
        .join(Navigation, Navigation.id == Trip.spot_id)
        .outerjoin(stop_counts, stop_counts.c.trip_id == Trip.id)
        .where(Trip.user_id == user_id)
        .order_by(desc(Trip.updated_at), desc(Trip.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    return {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": [_serialize_summary(row) for row in result.all()],
    }


async def get_trip_detail_for_user(db: AsyncSession, trip_id: int, user_id: int) -> dict | None:
    result = await db.execute(
        select(Trip, Navigation.name.label("spot_name"))
        .join(Navigation, Navigation.id == Trip.spot_id)
        .where(Trip.id == trip_id, Trip.user_id == user_id)
    )
    row = result.first()
    if row is None:
        return None

    stops_result = await db.execute(
        select(TripStop)
        .where(TripStop.trip_id == trip_id)
        .order_by(TripStop.display_order.asc(), TripStop.id.asc())
    )
    segments_result = await db.execute(
        select(TripSegment)
        .where(TripSegment.trip_id == trip_id)
        .order_by(TripSegment.display_order.asc(), TripSegment.id.asc())
    )
    return _serialize_detail(
        row.Trip,
        row.spot_name,
        list(stops_result.scalars().all()),
        list(segments_result.scalars().all()),
    )


async def update_trip_stop_checkin(
    db: AsyncSession,
    trip_id: int,
    stop_id: int,
    user_id: int,
    checked_in: bool,
) -> dict | None:
    result = await db.execute(
        select(TripStop, Trip)
        .join(Trip, Trip.id == TripStop.trip_id)
        .where(TripStop.id == stop_id, TripStop.trip_id == trip_id, Trip.user_id == user_id)
    )
    row = result.first()
    if row is None:
        return None

    now = _utcnow_naive()
    stop = row.TripStop
    trip = row.Trip
    stop.checked_in = checked_in
    stop.checked_in_at = now if checked_in else None
    stop.updated_at = now
    trip.updated_at = now
    await db.flush()
    return _serialize_stop(stop)


async def delete_trip_for_user(db: AsyncSession, user_id: int, trip_id: int) -> dict | None:
    result = await db.execute(select(Trip).where(Trip.id == trip_id, Trip.user_id == user_id))
    trip = result.scalar_one_or_none()
    if trip is None:
        return None

    await db.delete(trip)
    await db.flush()
    return {
        "id": trip_id,
        "deleted": True,
    }
