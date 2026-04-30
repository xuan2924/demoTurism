from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from .routers import auth, router as route_router
from .routers import home
from .routers import spots
from .utils.exception_handlers import register_exception_handlers

app = FastAPI()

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
app.include_router(route_router.router, prefix="/api/route", tags=["route"])
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])


@app.get("/")
async def root():
    return {"message": "Hello World"}
