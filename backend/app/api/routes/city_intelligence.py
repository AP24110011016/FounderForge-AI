"""API routes for City Intelligence and Location Suitability."""
from fastapi import APIRouter
from app.schemas.schemas import CityQueryIn
from app.services.city_intelligence import get_city_profile, analyze_city_suitability

router = APIRouter(prefix="/api/city-intelligence", tags=["city-intelligence"])


@router.get("/profile")
def city_profile(city: str, state: str = "", country: str = ""):
    return get_city_profile(city, state, country)


@router.post("/suitability")
def city_suitability(body: CityQueryIn):
    profile = get_city_profile(body.city, body.state, body.country)
    return analyze_city_suitability(
        profile,
        body.industry,
        budget_amount=body.budget_amount,
        currency=body.currency,
    )
