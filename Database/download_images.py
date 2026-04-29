from __future__ import annotations

import argparse
import csv
import json
import mimetypes
import re
import time
import urllib.parse
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "id2name.csv"
JSON_DIR = ROOT / "json"
IMG_DIR = ROOT / "img"

USER_AGENT = (
    "trip-image-fetcher/1.1 "
    "(downloads one reference image per attraction for a local coursework project)"
)


def normalize_title(text: str) -> str:
    return (
        text.replace("（", "(")
        .replace("）", ")")
        .replace("·", "")
        .replace(" ", "")
        .strip()
        .lower()
    )


def score_title(query: str, candidate: str) -> int:
    q = normalize_title(query)
    c = normalize_title(candidate)
    if not c:
        return -10_000
    score = 0
    if q == c:
        score += 1000
    if q in c:
        score += 300
    if c in q:
        score += 200
    if q.split("(")[0] == c.split("(")[0]:
        score += 100
    score -= abs(len(q) - len(c))
    return score


def request_json(session: requests.Session, url: str, *, params: dict, retries: int = 4) -> dict | None:
    delay = 1.0
    for attempt in range(retries):
        try:
            response = session.get(url, params=params, timeout=30)
            if response.status_code == 200:
                return response.json()
            if response.status_code in {429, 500, 502, 503, 504}:
                time.sleep(delay)
                delay = min(delay * 2, 12)
                continue
            return None
        except requests.RequestException:
            if attempt == retries - 1:
                return None
            time.sleep(delay)
            delay = min(delay * 2, 12)
    return None


def load_rows() -> list[dict[str, str]]:
    with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def iter_elements_with_tags(data: dict) -> list[dict]:
    return [element for element in data.get("elements", []) if isinstance(element.get("tags"), dict)]


def extract_local_hint(attraction_id: str, name: str) -> dict[str, str] | None:
    path = JSON_DIR / f"{attraction_id}.json"
    if not path.exists():
        return None

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

    exact_matches: list[dict[str, str]] = []
    for element in iter_elements_with_tags(data):
        tags = element["tags"]
        possible_names = [
            tags.get("name"),
            tags.get("name:zh"),
            tags.get("official_name"),
            tags.get("short_name"),
        ]
        if name not in [value for value in possible_names if isinstance(value, str)]:
            continue

        hint: dict[str, str] = {}
        for key in ("image", "wikidata", "wikipedia", "wikimedia_commons"):
            value = tags.get(key)
            if isinstance(value, str) and value.strip():
                hint[key] = value.strip()
        if hint:
            exact_matches.append(hint)

    if exact_matches:
        preferred = max(
            exact_matches,
            key=lambda item: (
                "image" in item,
                "wikidata" in item,
                "wikipedia" in item,
                "wikimedia_commons" in item,
            ),
        )
        return preferred

    return None


def batched(items: list[str], size: int) -> list[list[str]]:
    return [items[index : index + size] for index in range(0, len(items), size)]


def fetch_wikidata_image_map(session: requests.Session, qids: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for chunk in batched(sorted(set(qids)), 40):
        data = request_json(
            session,
            "https://www.wikidata.org/w/api.php",
            params={
                "action": "wbgetentities",
                "format": "json",
                "ids": "|".join(chunk),
                "props": "claims",
            },
        )
        if not data:
            continue

        for qid in chunk:
            entity = data.get("entities", {}).get(qid, {})
            images = entity.get("claims", {}).get("P18") or []
            if not images:
                continue
            filename = images[0]["mainsnak"]["datavalue"]["value"]
            result[qid] = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(
                filename, safe=""
            )
        time.sleep(0.2)
    return result


def wikipedia_url_from_tag(tag_value: str) -> str | None:
    if ":" not in tag_value:
        return None
    lang, title = tag_value.split(":", 1)
    if not lang or not title:
        return None
    return f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title, safe='')}"


def fetch_wikipedia_summary_image(session: requests.Session, summary_url: str) -> str | None:
    delay = 1.0
    for attempt in range(4):
        try:
            response = session.get(summary_url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return data.get("originalimage", {}).get("source") or data.get("thumbnail", {}).get("source")
            if response.status_code in {429, 500, 502, 503, 504}:
                time.sleep(delay)
                delay = min(delay * 2, 12)
                continue
            return None
        except requests.RequestException:
            if attempt == 3:
                return None
            time.sleep(delay)
            delay = min(delay * 2, 12)
    return None


def baike_name_candidates(name: str) -> list[str]:
    candidates = [name]
    trimmed = re.sub(r"[（(].*?[）)]", "", name).strip()
    if trimmed and trimmed not in candidates:
        candidates.append(trimmed)
    if name.endswith("遗址公园"):
        candidates.append(name.removesuffix("遗址公园"))
    if name.endswith("风景区"):
        candidates.append(name.removesuffix("风景区"))
    return candidates


def fetch_baike_image(session: requests.Session, name: str) -> str | None:
    for candidate in baike_name_candidates(name):
        url = "https://baike.baidu.com/item/" + urllib.parse.quote(candidate, safe="")
        delay = 1.0
        for attempt in range(3):
            try:
                response = session.get(url, timeout=30)
                if response.status_code == 200:
                    match = re.search(
                        r'<meta[^>]+name="image"[^>]+content="([^"]+)"',
                        response.text,
                        flags=re.IGNORECASE,
                    )
                    if match:
                        return match.group(1)
                    break
                if response.status_code in {429, 500, 502, 503, 504}:
                    time.sleep(delay)
                    delay = min(delay * 2, 12)
                    continue
                break
            except requests.RequestException:
                if attempt == 2:
                    break
                time.sleep(delay)
                delay = min(delay * 2, 12)
    return None


def search_wikipedia_image(session: requests.Session, name: str) -> tuple[str, str] | None:
    data = request_json(
        session,
        "https://zh.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": name,
            "gsrlimit": 5,
            "prop": "pageimages|info",
            "piprop": "original|name",
            "inprop": "url",
        },
    )
    if not data:
        return None

    pages = data.get("query", {}).get("pages", {})
    candidates: list[tuple[int, str, str]] = []
    for page in pages.values():
        original = page.get("original", {})
        source = original.get("source")
        title = page.get("title", "")
        if source:
            candidates.append((score_title(name, title), source, f"wikipedia:{title}"))

    if not candidates:
        return None

    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1], candidates[0][2]


def search_wikidata_qid(session: requests.Session, name: str) -> str | None:
    data = request_json(
        session,
        "https://www.wikidata.org/w/api.php",
        params={
            "action": "wbsearchentities",
            "format": "json",
            "language": "zh",
            "uselang": "zh",
            "type": "item",
            "limit": 5,
            "search": name,
        },
    )
    if not data:
        return None

    results = data.get("search", [])
    if not results:
        return None

    best = max(results, key=lambda item: score_title(name, item.get("label", "")))
    return best.get("id")


def infer_extension(response: requests.Response) -> str:
    content_type = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
    if content_type:
        guessed = mimetypes.guess_extension(content_type) or ""
        if guessed:
            return guessed.lower()

    ext = Path(urllib.parse.urlparse(response.url).path).suffix.lower()
    return ext or ".jpg"


def remove_old_variants(base: Path) -> None:
    for existing in base.parent.glob(base.name + ".*"):
        existing.unlink()


def download_binary(session: requests.Session, url: str, destination_base: Path) -> Path | None:
    delay = 1.0
    for attempt in range(4):
        try:
            response = session.get(url, timeout=60, stream=True, allow_redirects=True)
            if response.status_code == 200:
                ext = infer_extension(response)
                destination = destination_base.with_suffix(ext)
                with destination.open("wb") as handle:
                    for chunk in response.iter_content(chunk_size=1024 * 64):
                        if chunk:
                            handle.write(chunk)
                return destination
            if response.status_code in {429, 500, 502, 503, 504}:
                time.sleep(delay)
                delay = min(delay * 2, 12)
                continue
            return None
        except requests.RequestException:
            if attempt == 3:
                return None
            time.sleep(delay)
            delay = min(delay * 2, 12)
    return None


def resolve_image_url(
    session: requests.Session,
    name: str,
    local_hint: dict[str, str] | None,
    local_qid_image_map: dict[str, str],
    fallback_qid_cache: dict[str, str | None],
) -> tuple[str, str] | None:
    baike_image = fetch_baike_image(session, name)
    if baike_image:
        return baike_image, "baike"

    if local_hint:
        direct_image = local_hint.get("image")
        if direct_image and direct_image.startswith("http"):
            return direct_image, "local:image"

        qid = local_hint.get("wikidata")
        if qid and qid in local_qid_image_map:
            return local_qid_image_map[qid], f"local:wikidata:{qid}"

        wikipedia_tag = local_hint.get("wikipedia")
        if wikipedia_tag:
            summary_url = wikipedia_url_from_tag(wikipedia_tag)
            if summary_url:
                image_url = fetch_wikipedia_summary_image(session, summary_url)
                if image_url:
                    return image_url, f"local:wikipedia:{wikipedia_tag}"

    wikipedia_result = search_wikipedia_image(session, name)
    if wikipedia_result:
        return wikipedia_result

    if name not in fallback_qid_cache:
        fallback_qid_cache[name] = search_wikidata_qid(session, name)

    qid = fallback_qid_cache[name]
    if qid:
        if qid not in local_qid_image_map:
            local_qid_image_map.update(fetch_wikidata_image_map(session, [qid]))
        image_url = local_qid_image_map.get(qid)
        if image_url:
            return image_url, f"search:wikidata:{qid}"

    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Download one image for each attraction into Database/img.")
    parser.add_argument("--overwrite", action="store_true", help="re-download files even if they already exist")
    parser.add_argument("--delay", type=float, default=0.15, help="seconds to sleep between items")
    parser.add_argument("--ids", nargs="*", help="only process the specified attraction ids")
    args = parser.parse_args()

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    rows = load_rows()
    if args.ids:
        selected = set(args.ids)
        rows = [row for row in rows if row["id"] in selected]

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    local_hints = {row["id"]: extract_local_hint(row["id"], row["name"]) for row in rows}
    local_qids = [hint["wikidata"] for hint in local_hints.values() if hint and "wikidata" in hint]
    qid_image_map = fetch_wikidata_image_map(session, local_qids)
    fallback_qid_cache: dict[str, str | None] = {}

    success = 0
    skipped = 0
    failed: list[tuple[str, str]] = []

    for row in rows:
        attraction_id = row["id"].strip()
        name = row["name"].strip()
        base = IMG_DIR / attraction_id

        if not args.overwrite and list(IMG_DIR.glob(f"{attraction_id}.*")):
            skipped += 1
            continue

        image_info = resolve_image_url(
            session,
            name,
            local_hints.get(attraction_id),
            qid_image_map,
            fallback_qid_cache,
        )
        if not image_info:
            failed.append((attraction_id, name))
            print(f"[FAIL] {attraction_id} {name}: no image source")
            time.sleep(args.delay)
            continue

        if args.overwrite:
            remove_old_variants(base)

        image_url, source_name = image_info
        saved = download_binary(session, image_url, base)
        if not saved:
            failed.append((attraction_id, name))
            print(f"[FAIL] {attraction_id} {name}: download failed from {source_name}")
            time.sleep(args.delay)
            continue

        success += 1
        print(f"[OK]   {attraction_id} {name} -> {saved.name} ({source_name})")
        time.sleep(args.delay)

    print(f"done: success={success}, skipped={skipped}, failed={len(failed)}")
    if failed:
        print("failed ids:", ", ".join(item[0] for item in failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
