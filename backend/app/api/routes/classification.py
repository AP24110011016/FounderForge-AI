"""API routes for automatic AI startup classification."""
from fastapi import APIRouter
from app.schemas.schemas import ClassifyIn
from app.services.classification_engine import classify_startup_idea

router = APIRouter(prefix="/api/classification", tags=["classification"])


@router.post("/analyze")
def analyze_classification(body: ClassifyIn):
    return classify_startup_idea(body.text, body.title, body.problem, body.solution)


@router.get("/categories")
def list_categories():
    return {
        "categories": [
            "FoodTech", "EdTech", "HealthTech", "FinTech", "AgriTech",
            "E-commerce", "SaaS", "AI and Automation", "Logistics",
            "TravelTech", "CleanTech", "RetailTech", "Social Platforms", "Other"
        ]
    }
