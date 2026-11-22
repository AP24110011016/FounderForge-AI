from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    email: str
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageResponse(BaseModel):
    status: str = "ok"
    message: str


class IdeaIn(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    problem: str = Field(default="", min_length=0)
    solution: str = Field(default="", min_length=0)
    description: str = ""
    industry: str = Field(default="", description="Founder-selected primary industry / category")
    target_customer: str = ""
    revenue_model: str = ""
    city: str = "India"
    state: str = ""
    country: str = "India"
    region: str = "India"
    budget_range: str = "₹2–5 lakh"
    budget_amount: float | None = None
    currency: str = "INR"
    business_type: str = "hybrid"  # online, offline, hybrid
    founder_experience: str = ""
    available_resources: str = ""
    launch_timeline: str = ""
    # Legacy / financial scenario controls
    customers: int = Field(default=300, ge=0)
    orders_per_customer: float = Field(default=8, ge=0)
    revenue_per_order: float = Field(default=15, ge=0)
    monthly_costs: float = Field(default=0, ge=0)
    interviews_done: int = Field(default=0, ge=0)
    paying_customers: int = Field(default=0, ge=0)
    team_size: int = Field(default=1, ge=1)


class IdeaOut(BaseModel):
    id: int
    title: str
    payload: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class ReportOut(BaseModel):
    id: int
    idea_id: int
    overall_score: float
    data: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class ScenarioIn(BaseModel):
    customers: int = Field(default=300, ge=0)
    orders_per_customer: float = Field(default=8, ge=0)
    revenue_per_order: float = Field(default=15, ge=0)
    monthly_costs: float = Field(default=0, ge=0)
    monthly_growth: float = Field(default=0.08, ge=-1, le=5)
    monthly_churn: float = Field(default=0.05, ge=0, le=1)
    months: int = Field(default=12, ge=1, le=36)


class ClassifyIn(BaseModel):
    text: str
    title: str = ""
    problem: str = ""
    solution: str = ""


class CityQueryIn(BaseModel):
    city: str
    state: str = ""
    country: str = ""
    industry: str = "Tech"
    budget_amount: float = 200000.0
    currency: str = "INR"
