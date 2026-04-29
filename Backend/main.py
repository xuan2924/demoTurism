from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from Backend.routers import router as route_router
from Backend.routers import spots
from Backend.utils.exception_handlers import register_exception_handlers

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
app.include_router(route_router.router, prefix="/api/route", tags=["route"])


@app.get("/")
async def root():
    return {"message": "Hello World"}
