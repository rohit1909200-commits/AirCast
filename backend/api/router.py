from fastapi import APIRouter

from backend.api.routes.auth import router as auth_router
from backend.api.routes.trips import router as trips_router
from backend.api.routes.destinations import router as destinations_router
from backend.api.routes.aqi import router as aqi_router
from backend.api.routes.places import router as places_router
from backend.api.routes.accommodations import router as accommodations_router
from backend.api.routes.itinerary import router as itinerary_router
from backend.api.routes.expenses import router as expenses_router
from backend.api.routes.ml_predictions import router as ml_predictions_router


api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(trips_router)
api_router.include_router(destinations_router)
api_router.include_router(aqi_router)
api_router.include_router(places_router)
api_router.include_router(accommodations_router)
api_router.include_router(itinerary_router)
api_router.include_router(expenses_router)
api_router.include_router(ml_predictions_router)
