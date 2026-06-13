from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware

from .routers import agent
from .routers import auth, router as route_router
from .routers import facilities
from .routers import food
from .routers import home
from .routers import indoor
from .routers import spots
from .routers import travel_notes
from .routers import trips
from .utils.exception_handlers import register_exception_handlers

app = FastAPI()
COMMENT_IMAGE_DIR = Path(__file__).resolve().parents[1] / "Database" / "comment-img"
COMMENT_VIDEO_DIR = Path(__file__).resolve().parents[1] / "Database" / "comment-video"
SPOT_IMAGE_DIR = Path(__file__).resolve().parents[1] / "Data" / "img"
COMMENT_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
COMMENT_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
SPOT_IMAGE_DIR.mkdir(parents=True, exist_ok=True)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(spots.router, prefix="/api/spots", tags=["spots"])
app.include_router(home.router, prefix="/api/home", tags=["home"])
app.include_router(food.router, prefix="/api/food", tags=["food"])
app.include_router(facilities.router, prefix="/api", tags=["facilities"])
app.include_router(indoor.router, prefix="/api/indoor", tags=["indoor"])
app.include_router(route_router.router, prefix="/api/route", tags=["route"])
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(travel_notes.router, tags=["travel-notes"])
app.include_router(trips.router, tags=["trips"])
app.include_router(agent.router, tags=["agent"])
app.mount("/comment-img", StaticFiles(directory=str(COMMENT_IMAGE_DIR)), name="comment-img")
app.mount("/comment-video", StaticFiles(directory=str(COMMENT_VIDEO_DIR)), name="comment-video")
app.mount("/img", StaticFiles(directory=str(SPOT_IMAGE_DIR)), name="img")


@app.get("/")
async def root():
    return {
        "code": 200,
        "msg": "ok",
        "data": {
            "message": "欢迎使用个性化旅游系统API",
            "version": "1.0.0",
            "docs": "/docs",
        },
    }
