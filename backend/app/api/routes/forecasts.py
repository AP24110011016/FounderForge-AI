from fastapi import APIRouter

from app.schemas.schemas import ScenarioIn
from app.services.financial_engine import monthly_scenario, projection

router = APIRouter(prefix="/api/forecasts", tags=["forecasts"])


@router.post("/scenario")
def scenario(body: ScenarioIn):
    """Stateless calculator used by the forecast page sliders."""
    base = monthly_scenario(body.customers, body.orders_per_customer, body.revenue_per_order, body.monthly_costs)
    base["projection"] = projection(
        body.customers, body.orders_per_customer, body.revenue_per_order,
        body.monthly_costs, body.monthly_growth, body.monthly_churn, body.months,
    )
    return base
