from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import delete, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.algorithm.navigation import navigate
from Backend.crud.agent import extract_internal_points
from Backend.model.navigation import Navigation
from Backend.model.trip import Trip, TripSegment, TripStop
from Backend.model.user import User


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


def _serialize_segment(segment: TripSegment, stops: list[TripStop], visited_spot_ids: set[int] | None = None) -> dict:
    return {
        "id": segment.id,
        "spotId": segment.spot_id,
        "spotName": segment.spot_name,
        "displayOrder": segment.display_order,
        "checkedIn": segment.spot_id in (visited_spot_ids or set()),
        "stops": [_serialize_stop(stop) for stop in sorted(stops, key=lambda item: item.display_order)],
    }


def _compute_stops_route_total(spot_id: int, stops: list[TripStop]) -> tuple[int, int] | None:
    ordered_stops = sorted(stops, key=lambda item: item.display_order)
    if len(ordered_stops) < 2:
        return 0, 0
    try:
        route = navigate(
            spot_id,
            ordered_stops[0].internal_point_id,
            ordered_stops[-1].internal_point_id,
            [stop.internal_point_id for stop in ordered_stops[1:-1]][:5],
            "distance",
        )
    except (KeyError, ValueError, NotImplementedError):
        return None

    return int(route.get("totalDistance") or 0), int(route.get("totalDuration") or 0)


def _compute_route_totals(segments: list[TripSegment], stops_by_segment: dict[int | None, list[TripStop]]) -> tuple[int, int]:
    total_distance = 0
    total_duration = 0

    for segment in segments:
        computed = _compute_stops_route_total(segment.spot_id, stops_by_segment.get(segment.id, []))
        if computed is None:
            continue

        distance, duration = computed
        total_distance += distance
        total_duration += duration

    return total_distance, total_duration


def _serialize_detail(
    trip: Trip,
    spot_name: str,
    stops: list[TripStop],
    segments: list[TripSegment] | None = None,
    visited_spot_ids: set[int] | None = None,
) -> dict:
    ordered_stops = sorted(stops, key=lambda item: (item.display_order, item.id or 0))
    ordered_segments = sorted(segments or [], key=lambda item: (item.display_order, item.id or 0))
    stops_by_segment: dict[int | None, list[TripStop]] = {}
    for stop in ordered_stops:
        stops_by_segment.setdefault(stop.segment_id, []).append(stop)

    serialized_segments = [
        _serialize_segment(segment, stops_by_segment.get(segment.id, []), visited_spot_ids)
        for segment in ordered_segments
    ]
    if not serialized_segments and ordered_stops:
        serialized_segments = [
            {
                "id": None,
                "spotId": trip.spot_id,
                "spotName": spot_name,
                "displayOrder": 1,
                "checkedIn": trip.spot_id in (visited_spot_ids or set()),
                "stops": [_serialize_stop(stop) for stop in ordered_stops],
            }
        ]

    total_distance = trip.total_distance
    total_duration = trip.total_duration
    if (total_distance is None or total_duration is None) and ordered_segments:
        computed_distance, computed_duration = _compute_route_totals(ordered_segments, stops_by_segment)
        total_distance = computed_distance if total_distance is None else total_distance
        total_duration = computed_duration if total_duration is None else total_duration
    elif (total_distance is None or total_duration is None) and ordered_stops:
        computed = _compute_stops_route_total(trip.spot_id, ordered_stops)
        if computed is not None:
            computed_distance, computed_duration = computed
            total_distance = computed_distance if total_distance is None else total_distance
            total_duration = computed_duration if total_duration is None else total_duration

    return {
        "id": trip.id,
        "title": trip.title,
        "spotId": trip.spot_id,
        "spotName": spot_name,
        "source": trip.source,
        "strategy": trip.strategy,
        "status": trip.status,
        "totalDistance": total_distance,
        "totalDuration": total_duration,
        "createdAt": trip.created_at,
        "updatedAt": trip.updated_at,
        "stops": [_serialize_stop(stop) for stop in ordered_stops],
        "segments": serialized_segments,
    }


def _serialize_summary(row) -> dict:
    def read(name: str):
        if isinstance(row, dict):
            return row[name]
        return getattr(row, name)

    return {
        "id": read("id"),
        "title": read("title"),
        "spotName": read("spot_name"),
        "status": read("status"),
        "source": read("source"),
        "strategy": read("strategy"),
        "stopCount": read("stop_count"),
        "checkedInCount": read("checked_in_count"),
        "totalDistance": read("total_distance"),
        "totalDuration": read("total_duration"),
        "createdAt": read("created_at"),
        "updatedAt": read("updated_at"),
    }


async def _navigation_exists(db: AsyncSession, spot_id: int) -> bool:
    result = await db.execute(select(Navigation.id).where(Navigation.id == spot_id))
    return result.scalar_one_or_none() is not None


def _validate_internal_points(spot_id: int, stops: list[dict]) -> None:
    valid_points = extract_internal_points(spot_id)
    valid_ids = {p["id"] for p in valid_points}
    for stop in stops:
        if stop["internalPointId"] not in valid_ids:
            raise ValueError(
                f"小景点 {stop.get('internalPointName', stop['internalPointId'])} 不属于该景区"
            )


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
        if segment_payload["stops"]:
            _validate_internal_points(segment_payload["spotId"], segment_payload["stops"])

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


async def update_trip(db: AsyncSession, trip_id: int, user_id: int, payload: dict) -> dict | None:
    result = await db.execute(select(Trip).where(Trip.id == trip_id, Trip.user_id == user_id))
    trip = result.scalar_one_or_none()
    if trip is None:
        return None

    segments_payload = _normalize_segments(payload)
    _validate_segments(segments_payload)

    for segment_payload in segments_payload:
        if not await _navigation_exists(db, segment_payload["spotId"]):
            raise LookupError("景区不存在")
        if segment_payload["stops"]:
            _validate_internal_points(segment_payload["spotId"], segment_payload["stops"])

    first_segment = min(segments_payload, key=lambda item: item["displayOrder"])
    now = _utcnow_naive()

    trip.spot_id = first_segment["spotId"]
    trip.title = payload["title"].strip()
    trip.source = payload["source"]
    trip.strategy = payload.get("strategy")
    trip.total_distance = payload.get("totalDistance")
    trip.total_duration = payload.get("totalDuration")
    trip.updated_at = now

    await db.execute(delete(TripStop).where(TripStop.trip_id == trip_id))
    await db.execute(delete(TripSegment).where(TripSegment.trip_id == trip_id))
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

    result = await db.execute(
        select(
            Trip,
            Navigation.name.label("spot_name"),
        )
        .join(Navigation, Navigation.id == Trip.spot_id)
        .where(Trip.user_id == user_id)
        .order_by(desc(Trip.updated_at), desc(Trip.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = result.all()
    trip_ids = [row.Trip.id for row in rows]

    segments_by_trip: dict[int, list[TripSegment]] = {trip_id: [] for trip_id in trip_ids}
    stops_by_trip_segment: dict[int, dict[int | None, list[TripStop]]] = {trip_id: {} for trip_id in trip_ids}
    if trip_ids:
        segments_result = await db.execute(
            select(TripSegment)
            .where(TripSegment.trip_id.in_(trip_ids))
            .order_by(TripSegment.trip_id.asc(), TripSegment.display_order.asc(), TripSegment.id.asc())
        )
        for segment in segments_result.scalars().all():
            segments_by_trip.setdefault(segment.trip_id, []).append(segment)

        stops_result = await db.execute(
            select(TripStop)
            .where(TripStop.trip_id.in_(trip_ids))
            .order_by(TripStop.trip_id.asc(), TripStop.display_order.asc(), TripStop.id.asc())
        )
        for stop in stops_result.scalars().all():
            stops_by_trip_segment.setdefault(stop.trip_id, {}).setdefault(stop.segment_id, []).append(stop)

    user_result = await db.execute(select(User.visited_spots).where(User.id == user_id))
    visited_spot_ids = set(user_result.scalar_one_or_none() or [])

    items = []
    for row in rows:
        trip = row.Trip
        segments = segments_by_trip.get(trip.id, [])
        stops_by_segment = stops_by_trip_segment.get(trip.id, {})
        total_distance = trip.total_distance
        total_duration = trip.total_duration
        if (total_distance is None or total_duration is None) and segments:
            computed_distance, computed_duration = _compute_route_totals(segments, stops_by_segment)
            total_distance = computed_distance if total_distance is None else total_distance
            total_duration = computed_duration if total_duration is None else total_duration
        elif (total_distance is None or total_duration is None) and stops_by_segment.get(None):
            computed = _compute_stops_route_total(trip.spot_id, stops_by_segment.get(None, []))
            if computed is not None:
                computed_distance, computed_duration = computed
                total_distance = computed_distance if total_distance is None else total_distance
                total_duration = computed_duration if total_duration is None else total_duration

        segment_count = len(segments) or (1 if stops_by_segment.get(None) else 0)
        checked_segment_count = sum(1 for segment in segments if segment.spot_id in visited_spot_ids)
        if not segments and trip.spot_id in visited_spot_ids and segment_count:
            checked_segment_count = 1

        items.append(
            _serialize_summary(
                {
                    "id": trip.id,
                    "title": trip.title,
                    "spot_name": row.spot_name,
                    "status": trip.status,
                    "source": trip.source,
                    "strategy": trip.strategy,
                    "stop_count": segment_count,
                    "checked_in_count": checked_segment_count,
                    "total_distance": total_distance,
                    "total_duration": total_duration,
                    "created_at": trip.created_at,
                    "updated_at": trip.updated_at,
                }
            )
        )

    return {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "items": items,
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
    user_result = await db.execute(select(User.visited_spots).where(User.id == user_id))
    visited_spot_ids = set(user_result.scalar_one_or_none() or [])
    return _serialize_detail(
        row.Trip,
        row.spot_name,
        list(stops_result.scalars().all()),
        list(segments_result.scalars().all()),
        visited_spot_ids,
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
