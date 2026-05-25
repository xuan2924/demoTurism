from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable, Literal

from Backend.algorithms.heap import MinHeap

SortBy = Literal["popularity", "rating", "distance"]

FOOD_DATA_PATH = Path(__file__).resolve().parents[2] / "Data" / "food" / "foods.json"
DEFAULT_SPOT_NAME = "北京邮电大学"


def _normalize_text(value: object) -> str:
    return re.sub(r"\s+", "", str(value or "")).lower()


def _text_terms(value: str) -> set[str]:
    text = _normalize_text(value)
    if not text:
        return set()
    terms = {text}
    terms.update(text[index : index + 1] for index in range(len(text)))
    terms.update(text[index : index + 2] for index in range(max(len(text) - 1, 0)))
    return {term for term in terms if term}


def _parse_price(value: object) -> int:
    if isinstance(value, (int, float)):
        return int(value)
    match = re.search(r"\d+", str(value or ""))
    return int(match.group(0)) if match else 0


def _normalize_food(raw: dict) -> dict:
    tags = raw.get("tags") if isinstance(raw.get("tags"), list) else []
    keywords = raw.get("keywords") if isinstance(raw.get("keywords"), list) else []
    location = str(raw.get("location") or raw.get("restaurant") or "")
    restaurant = str(raw.get("restaurant") or location or "景区美食点")
    window = str(raw.get("window") or location or restaurant)
    popularity = int(raw.get("popularity") or raw.get("ratingCount") or raw.get("rating_count") or 0)
    rating_count = int(raw.get("ratingCount") or raw.get("rating_count") or max(popularity // 4, 1))
    rating = float(raw.get("rating") or min(4.95, 4.1 + popularity / 6000))
    distance = int(raw.get("distanceMeters") or raw.get("distance") or 250 + (abs(hash(raw.get("id"))) % 850))
    avg_price = int(raw.get("avgPrice") or _parse_price(raw.get("price")) or 20)
    cuisine = str(raw.get("cuisine") or "特色美食")

    search_fields = [
        raw.get("name"),
        cuisine,
        restaurant,
        window,
        raw.get("description"),
        *tags,
        *keywords,
    ]

    return {
        "id": str(raw.get("id")),
        "name": str(raw.get("name") or "未命名美食"),
        "spotName": str(raw.get("spotName") or raw.get("placeName") or DEFAULT_SPOT_NAME),
        "placeId": str(raw.get("placeId") or ""),
        "imageUrl": str(raw.get("imageUrl") or raw.get("image") or ""),
        "cuisine": cuisine,
        "restaurant": restaurant,
        "window": window,
        "popularity": popularity,
        "rating": round(rating, 1),
        "ratingCount": rating_count,
        "distanceMeters": distance,
        "description": str(raw.get("description") or ""),
        "avgPrice": avg_price,
        "price": str(raw.get("price") or f"{avg_price}元"),
        "tags": [str(tag) for tag in tags],
        "keywords": [str(keyword) for keyword in keywords if str(keyword or "").strip()],
        "signature": bool(raw.get("signature", False)),
        "_searchText": _normalize_text(" ".join(str(field or "") for field in search_fields)),
    }


def _score_food(food: dict, sort_by: SortBy) -> float:
    popularity = float(food["popularity"])
    rating = float(food["rating"])
    rating_count = float(food["ratingCount"])
    distance = float(food["distanceMeters"])
    if sort_by == "rating":
        return rating * 100000 + rating_count * 10 + popularity / 100 - distance / 1000
    if sort_by == "distance":
        return -distance * 100000 + rating * 1000 + popularity / 100
    return popularity * 100 + rating * 1000 + rating_count - distance / 1000


def _public_food(food: dict, score: float | None = None) -> dict:
    public = {key: value for key, value in food.items() if not key.startswith("_")}
    if score is not None:
        public["score"] = round(score, 3)
    return public


class FoodCatalog:
    def __init__(self, foods: Iterable[dict]):
        self.foods = [_normalize_food(food) for food in foods]
        self.by_spot: dict[str, set[str]] = {}
        self.by_cuisine: dict[str, set[str]] = {}
        self.by_term: dict[str, set[str]] = {}
        self.by_id = {food["id"]: food for food in self.foods}
        for food in self.foods:
            self.by_spot.setdefault(_normalize_text(food["spotName"]), set()).add(food["id"])
            self.by_cuisine.setdefault(_normalize_text(food["cuisine"]), set()).add(food["id"])
            for field in (food["name"], food["cuisine"], food["restaurant"], food["window"], food["description"]):
                for term in _text_terms(field):
                    self.by_term.setdefault(term, set()).add(food["id"])
            for keyword in [*food["tags"], *food["keywords"]]:
                for term in _text_terms(keyword):
                    self.by_term.setdefault(term, set()).add(food["id"])

    def cuisines_for_spot(self, spot_name: str | None = None) -> list[str]:
        foods = self._candidate_foods(spot_name=spot_name)
        return sorted({food["cuisine"] for food in foods})

    def _candidate_ids(self, spot_name: str | None = None, cuisine: str | None = None) -> set[str]:
        candidate_ids = set(self.by_id)
        normalized_spot = _normalize_text(spot_name)
        if normalized_spot:
            candidate_ids &= self.by_spot.get(normalized_spot, set())
        normalized_cuisine = _normalize_text(cuisine)
        if normalized_cuisine and normalized_cuisine != "all":
            candidate_ids &= self.by_cuisine.get(normalized_cuisine, set())
        return candidate_ids

    def _candidate_foods(self, spot_name: str | None = None, cuisine: str | None = None) -> list[dict]:
        return [self.by_id[food_id] for food_id in self._candidate_ids(spot_name, cuisine)]

    def search_ids(self, keyword: str, spot_name: str | None = None, cuisine: str | None = None) -> set[str]:
        candidate_ids = self._candidate_ids(spot_name, cuisine)
        normalized_keyword = _normalize_text(keyword)
        if not normalized_keyword:
            return candidate_ids
        query_terms = _text_terms(normalized_keyword)
        indexed_ids: set[str] = set()
        for term in query_terms:
            indexed_ids.update(self.by_term.get(term, set()))
        return {
            food_id
            for food_id in candidate_ids & indexed_ids
            if normalized_keyword in self.by_id[food_id]["_searchText"]
            or any(term in self.by_id[food_id]["_searchText"] for term in query_terms if len(term) > 1)
        }


def load_food_catalog(path: Path = FOOD_DATA_PATH) -> FoodCatalog:
    with path.open("r", encoding="utf-8-sig") as file:
        foods = json.load(file)
    if not isinstance(foods, list):
        raise ValueError("foods.json 必须是数组")
    return FoodCatalog([food for food in foods if isinstance(food, dict)])


def top_k_foods(foods: Iterable[dict], top_k: int, sort_by: SortBy) -> list[dict]:
    food_list = list(foods)
    heap = MinHeap(capacity=top_k)
    for food in food_list:
        heap.push((_score_food(food, sort_by), food["id"]))
    ranked_ids = heap.to_sorted_list(desc=True)
    by_id = {food["id"]: food for food in food_list}
    return [_public_food(by_id[food_id], score) for score, food_id in ranked_ids]


def get_food_recommendations(
    catalog: FoodCatalog,
    spot_name: str | None,
    cuisine: str | None = None,
    sort_by: SortBy = "popularity",
    top_k: int = 10,
) -> list[dict]:
    foods = catalog._candidate_foods(spot_name=spot_name, cuisine=cuisine)
    return top_k_foods(foods, top_k=top_k, sort_by=sort_by)


def search_foods(
    catalog: FoodCatalog,
    keyword: str,
    spot_name: str | None = None,
    cuisine: str | None = None,
    sort_by: SortBy = "popularity",
    top_k: int = 10,
) -> list[dict]:
    matched_ids = catalog.search_ids(keyword, spot_name=spot_name, cuisine=cuisine)
    return top_k_foods((catalog.by_id[food_id] for food_id in matched_ids), top_k=top_k, sort_by=sort_by)
