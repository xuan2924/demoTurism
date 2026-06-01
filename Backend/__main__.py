from __future__ import annotations

import os

import uvicorn


def main() -> None:
    host = os.getenv("TRIP_BACKEND_HOST", "0.0.0.0").strip() or "0.0.0.0"
    port = int((os.getenv("TRIP_BACKEND_PORT", "8001").strip() or "8001"))
    reload_enabled = os.getenv("TRIP_BACKEND_RELOAD", "1").strip().lower() not in {"0", "false", "no"}

    uvicorn.run(
        "Backend.main:app",
        host=host,
        port=port,
        reload=reload_enabled,
    )


if __name__ == "__main__":
    main()
