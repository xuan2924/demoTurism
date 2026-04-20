# -*- coding: utf-8 -*-
"""
Overpass API batch extractor for POIs listed in Database/id2name.csv.

Output: Database/json/{id}.json
Fail log: Database/failed.log
"""

from __future__ import annotations

import csv
import json
import math
import random
import re
import sys
import time
from pathlib import Path
from typing import Any

import requests
from tqdm import tqdm


def _log(msg: str) -> None:
    tqdm.write(msg)


BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "id2name.csv"
OUT_DIR = BASE_DIR / "json"
FAIL_LOG = BASE_DIR / "failed.log"

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.openstreetmap.ru/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

REQUEST_HEADERS = {"User-Agent": "trip-data-extractor/1.0 (OSM Overpass client)"}

CLUSTER_RADIUS_KM = 2.0
REQUEST_TIMEOUT = 240
SLEEP_BETWEEN = 3.0
DISAMBIG_TIMEOUT = 90
RETRIES_PER_ENDPOINT = 3
RETRY_BACKOFF_SEC = 4.0
RATE_LIMIT_MAX_WAITS = 6
RATE_LIMIT_CAP_SEC = 120.0
STATUS_TIMEOUT = 15


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _parse_retry_after(resp: requests.Response) -> float | None:
    v = resp.headers.get("Retry-After")
    if not v:
        return None
    v = v.strip()
    try:
        return max(0.0, float(v))
    except ValueError:
        pass
    try:
        from email.utils import parsedate_to_datetime
        import datetime as _dt

        dt = parsedate_to_datetime(v)
        if dt is None:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=_dt.timezone.utc)
        delta = (dt - _dt.datetime.now(_dt.timezone.utc)).total_seconds()
        return max(0.0, delta)
    except Exception:
        return None


def _query_status_wait(endpoint: str) -> float | None:
    status_url = endpoint.rsplit("/", 1)[0] + "/status"
    try:
        r = requests.get(status_url, timeout=STATUS_TIMEOUT, headers=REQUEST_HEADERS)
        if r.status_code != 200:
            return None
        text = r.text
    except requests.RequestException:
        return None
    if re.search(r"slots? available now", text, re.IGNORECASE):
        return 0.0
    waits = [int(m) for m in re.findall(r"in\s+(\d+)\s+seconds", text, re.IGNORECASE)]
    if waits:
        return float(min(waits))
    m = re.search(r"Rate limit:\s*(\d+)", text)
    if m and int(m.group(1)) == 0:
        return 0.0
    return None


def _rate_limit_wait(resp: requests.Response, endpoint: str, attempt: int) -> float:
    ra = _parse_retry_after(resp)
    if ra is not None:
        base = ra
    else:
        sw = _query_status_wait(endpoint)
        base = sw if sw is not None else RETRY_BACKOFF_SEC * (2 ** (attempt - 1))
    base = min(base, RATE_LIMIT_CAP_SEC)
    return base + random.uniform(0.5, 2.0)


def post_overpass(ql: str, timeout: int = REQUEST_TIMEOUT) -> dict[str, Any]:
    last_err: Exception | None = None
    payload = {"data": ql.encode("utf-8")}
    for ep in OVERPASS_ENDPOINTS:
        host = ep.split("//", 1)[-1].split("/", 1)[0]
        rate_waits = 0
        fail_attempt = 0
        while True:
            t0 = time.time()
            try:
                resp = requests.post(
                    ep,
                    data=payload,
                    timeout=timeout,
                    headers=REQUEST_HEADERS,
                )
                dt = time.time() - t0
                if resp.status_code == 200:
                    try:
                        return resp.json()
                    except ValueError as e:
                        last_err = RuntimeError(f"{ep} non-JSON: {e}")
                        _log(f"  [{host}] non-JSON {dt:.1f}s, switch mirror")
                        break
                if resp.status_code == 429:
                    rate_waits += 1
                    if rate_waits > RATE_LIMIT_MAX_WAITS:
                        last_err = RuntimeError(f"{ep} HTTP 429 exhausted")
                        _log(f"  [{host}] 429 exhausted after {rate_waits - 1} waits, switch mirror")
                        break
                    wait = _rate_limit_wait(resp, ep, rate_waits)
                    _log(f"  [{host}] 429 {dt:.1f}s, wait {wait:.1f}s (#{rate_waits})")
                    time.sleep(wait)
                    continue
                if resp.status_code in (502, 503, 504):
                    if resp.status_code == 503:
                        wait = _rate_limit_wait(resp, ep, fail_attempt + 1)
                    else:
                        wait = RETRY_BACKOFF_SEC * (fail_attempt + 1) + random.uniform(0, 1.0)
                    fail_attempt += 1
                    if fail_attempt > RETRIES_PER_ENDPOINT:
                        last_err = RuntimeError(f"{ep} HTTP {resp.status_code}")
                        _log(f"  [{host}] HTTP {resp.status_code} retries exhausted, switch mirror")
                        break
                    _log(f"  [{host} try{fail_attempt}] HTTP {resp.status_code} {dt:.1f}s, wait {wait:.1f}s")
                    time.sleep(wait)
                    continue
                last_err = RuntimeError(f"{ep} HTTP {resp.status_code}: {resp.text[:200]}")
                _log(f"  [{host}] HTTP {resp.status_code} {dt:.1f}s, switch mirror")
                break
            except (requests.ConnectionError, requests.Timeout, requests.RequestException) as e:
                dt = time.time() - t0
                last_err = e
                fail_attempt += 1
                if fail_attempt > RETRIES_PER_ENDPOINT:
                    _log(f"  [{host}] {type(e).__name__} retries exhausted, switch mirror")
                    break
                wait = RETRY_BACKOFF_SEC * fail_attempt + random.uniform(0, 1.0)
                _log(f"  [{host} try{fail_attempt}] {type(e).__name__} {dt:.1f}s, wait {wait:.1f}s")
                time.sleep(wait)
                continue
    raise RuntimeError(f"all mirrors failed: {last_err}")


def element_coord(el: dict[str, Any]) -> tuple[float, float] | None:
    if el.get("type") == "node":
        lat, lon = el.get("lat"), el.get("lon")
        if lat is not None and lon is not None:
            return float(lat), float(lon)
    c = el.get("center")
    if isinstance(c, dict) and c.get("lat") is not None and c.get("lon") is not None:
        return float(c["lat"]), float(c["lon"])
    return None


def type_rank(t: str) -> int:
    return {"relation": 3, "way": 2, "node": 1}.get(t, 0)


def pick_representative(elements: list[dict[str, Any]]) -> dict[str, Any]:
    return max(
        elements,
        key=lambda e: (type_rank(e.get("type", "")), len(e.get("tags") or {})),
    )


def cluster_elements(elements: list[dict[str, Any]]) -> list[dict[str, Any]]:
    clusters: list[dict[str, Any]] = []
    for el in elements:
        coord = element_coord(el)
        if coord is None:
            continue
        lat, lon = coord
        placed = False
        for c in clusters:
            if haversine_km(lat, lon, c["lat"], c["lon"]) <= CLUSTER_RADIUS_KM:
                c["elements"].append(el)
                n = len(c["elements"])
                c["lat"] = (c["lat"] * (n - 1) + lat) / n
                c["lon"] = (c["lon"] * (n - 1) + lon) / n
                placed = True
                break
        if not placed:
            clusters.append({"lat": lat, "lon": lon, "elements": [el]})
    for c in clusters:
        c["representative"] = pick_representative(c["elements"])
    return clusters


def disambiguation_query(name: str) -> str:
    safe = name.replace('"', '\\"')
    return (
        f'[out:json][timeout:{DISAMBIG_TIMEOUT}];\n'
        f'nwr["name"="{safe}"];\n'
        f'out tags center;\n'
    )


def build_main_query_by_name(name: str) -> str:
    safe = name.replace('"', '\\"')
    region = f'area["name"="{safe}"]->.region;'
    boundary = f'nwr["name"="{safe}"]->.boundary;'
    return _main_query(region, boundary)


def build_main_query_by_elements(els: list[dict[str, Any]]) -> str:
    if not els:
        raise ValueError("no elements selected")
    region_parts: list[str] = []
    boundary_parts: list[str] = []
    for el in els:
        t = el.get("type")
        raw_id = el.get("id")
        if raw_id is None:
            raise ValueError("element missing id")
        oid = int(raw_id)
        if t == "relation":
            region_parts.append(f"area(id:{3600000000 + oid});")
            boundary_parts.append(f"rel(id:{oid});")
        elif t == "way":
            region_parts.append(f"area(id:{2400000000 + oid});")
            boundary_parts.append(f"way(id:{oid});")
        elif t == "node":
            coord = element_coord(el)
            if coord is None:
                raise ValueError("node element missing coord")
            lat, lon = coord
            region_parts.append(
                f"node(around:500,{lat},{lon});"
                f"way(around:500,{lat},{lon});"
                f"rel(around:500,{lat},{lon});"
            )
            boundary_parts.append(f"node(id:{oid});")
        else:
            raise ValueError(f"unknown element type: {t}")
    region = "(" + "".join(region_parts) + ")->.region;"
    boundary = "(" + "".join(boundary_parts) + ")->.boundary;"
    return _main_query(region, boundary)


def _main_query(region_clause: str, boundary_clause: str) -> str:
    return (
        "[out:json][timeout:90];\n"
        f"{region_clause}\n"
        f"{boundary_clause}\n"
        "(\n"
        "  .boundary;\n"
        '  way(area.region)["highway"]["highway"!="elevator"];\n'
        '  way(area.region)["building"];\n'
        '  rel(area.region)["building"];\n'
        '  node(area.region)["amenity"];\n'
        '  node(area.region)["tourism"];\n'
        '  node(area.region)["historic"];\n'
        '  node(area.region)["leisure"];\n'
        ");\n"
        "out body;\n"
        ">;\n"
        "out skel qt;\n"
    )


def format_context(tags: dict[str, Any]) -> str:
    if not tags:
        return ""
    keys_priority = [
        "name:en",
        "addr:country",
        "addr:province",
        "addr:state",
        "addr:city",
        "addr:district",
        "addr:street",
        "is_in",
        "is_in:province",
        "is_in:city",
        "place",
        "tourism",
        "historic",
        "amenity",
        "leisure",
        "admin_level",
        "boundary",
    ]
    parts = []
    for k in keys_priority:
        v = tags.get(k)
        if v:
            parts.append(f"{k}={v}")
    return " | ".join(parts)


def prompt_user_choice(name: str, clusters: list[dict[str, Any]]) -> list[int] | None:
    _log(f"\n[ambiguous] '{name}' matched {len(clusters)} distinct locations:")
    for i, c in enumerate(clusters):
        rep = c["representative"]
        tags = rep.get("tags") or {}
        ctx = format_context(tags)
        _log(
            f"  [{i}] {rep.get('type')}/{rep.get('id')}  "
            f"({c['lat']:.5f}, {c['lon']:.5f})  cluster_size={len(c['elements'])}"
            + (f"  {ctx}" if ctx else "")
        )
    _log("  [s] skip this POI  (multi-select: e.g. 0,2)")
    while True:
        ans = input("choose index: ").strip().lower()
        if ans == "s":
            return None
        parts = [p.strip() for p in ans.replace(" ", ",").split(",") if p.strip()]
        if parts and all(p.isdigit() for p in parts):
            idxs = [int(p) for p in parts]
            if all(0 <= i < len(clusters) for i in idxs):
                seen: set[int] = set()
                uniq = [i for i in idxs if not (i in seen or seen.add(i))]
                return uniq
        _log("invalid input, try again.")


def log_failure(scenic_id: str, name: str, reason: str) -> None:
    FAIL_LOG.parent.mkdir(parents=True, exist_ok=True)
    with FAIL_LOG.open("a", encoding="utf-8") as f:
        f.write(f"{scenic_id}\t{name}\t{reason}\n")


def process_one(scenic_id: str, name: str) -> None:
    out_path = OUT_DIR / f"{scenic_id}.json"
    if out_path.exists():
        _log(f"[{scenic_id}] {name} already exists, skip")
        return
    _log(f"[{scenic_id}] {name} -> disambiguation query...")
    try:
        disamb = post_overpass(disambiguation_query(name), timeout=DISAMBIG_TIMEOUT + 60)
    except Exception as e:
        _log(f"[{scenic_id}] {name} disambig failed: {e}")
        log_failure(scenic_id, name, f"disambig_error: {e}")
        return

    elements = disamb.get("elements") or []
    if not elements:
        _log(f"[{scenic_id}] {name} no matching OSM element")
        log_failure(scenic_id, name, "not_found")
        return

    clusters = cluster_elements(elements)
    if not clusters:
        _log(f"[{scenic_id}] {name} elements found but no coord")
        log_failure(scenic_id, name, "no_coord")
        return

    if len(clusters) == 1:
        ql = build_main_query_by_name(name)
        _log(f"[{scenic_id}] {name} unique match, fetching full data...")
    else:
        idxs = prompt_user_choice(name, clusters)
        if idxs is None:
            _log(f"[{scenic_id}] {name} skipped")
            log_failure(scenic_id, name, "user_skipped")
            return
        reps = [clusters[i]["representative"] for i in idxs]
        ql = build_main_query_by_elements(reps)
        _log(f"[{scenic_id}] {name} chose clusters {idxs}, fetching full data...")

    try:
        data = post_overpass(ql, timeout=REQUEST_TIMEOUT)
    except Exception as e:
        _log(f"[{scenic_id}] {name} main query failed: {e}")
        log_failure(scenic_id, name, f"main_error: {e}")
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    n_el = len(data.get("elements") or [])
    _log(f"[{scenic_id}] {name} OK -> {out_path.name} (elements={n_el})")


def load_pairs() -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sid = (row.get("id") or "").strip()
            name = (row.get("name") or "").strip()
            if sid and name:
                pairs.append((sid, name))
    return pairs


def main() -> None:
    pairs = load_pairs()
    args = sys.argv[1:]
    if args:
        wanted = set(args)
        pairs = [p for p in pairs if p[0] in wanted]
        if not pairs:
            _log("no id matched.")
            return

    _log(f"processing {len(pairs)} POIs, output dir: {OUT_DIR}")
    for sid, name in tqdm(pairs, desc="extract", unit="poi"):
        try:
            process_one(sid, name)
        except KeyboardInterrupt:
            _log("\nuser interrupted.")
            break
        except Exception as e:
            _log(f"[{sid}] {name} unexpected error: {e}")
            log_failure(sid, name, f"unexpected: {e}")
        time.sleep(SLEEP_BETWEEN)


if __name__ == "__main__":
    main()
