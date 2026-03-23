import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

AMAP_API_KEY       = os.getenv("AMAP_API_KEY", "dummy-key-for-import")
AMAP_TEXT_SEARCH   = os.getenv("AMAP_TEXT_SEARCH",  "https://restapi.amap.com/v3/place/text")
AMAP_AROUND_SEARCH = os.getenv("AMAP_AROUND_SEARCH", "https://restapi.amap.com/v3/place/around")
OVERPASS_API_URL   = os.getenv("OVERPASS_API_URL",   "https://overpass-api.de/api/interpreter")

POI_SEARCH_RADIUS = int(os.getenv("POI_SEARCH_RADIUS", "2000"))
REQUEST_DELAY     = float(os.getenv("REQUEST_DELAY",    "0.3"))
OVERPASS_DELAY    = float(os.getenv("OVERPASS_DELAY",   "2.0"))

_BASE    = Path(__file__).parent
DATA_DIR = str(_BASE / "data")
POIS_DIR = str(_BASE / "data" / "pois")
ROADS_DIR = str(_BASE / "data" / "roads")
FINAL_DIR = str(_BASE / "data" / "final")
