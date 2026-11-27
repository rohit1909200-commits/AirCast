
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.router import api_router
from backend.core.config import settings
from backend.ml.model_loader import aqi_model_loader


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load trained AQI models when the application starts."""

    print("Loading AirCast AQI models...")

    aqi_model_loader.load_models()

    print("AirCast AQI models loaded successfully.")

    yield

    print("AirCast API shutting down.")


app = FastAPI(
    title=settings.APP_NAME,
    description="AirCast - Air Quality Aware Travel Planning API",
    version="1.0.0",
    debug=settings.DEBUG,
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:[0-9]+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(api_router, prefix="/api")


@app.get("/", tags=["General"])
def root():
    return {
        "message": "Welcome to AirCast API",
        "status": "running",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "aqi_models": aqi_model_loader.get_status(),
    }
