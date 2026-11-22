from datetime import datetime
from typing import Any, Optional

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
    problem: str = Field(default="", max_length=5000)
    solution: str = Field(default="", max_length=5000)
    description: str = Field(default="", max_length=10000)
    industry: str = Field(default="", max_length=100, description="Founder-selected primary industry / category")
    target_customer: str = Field(default="", max_length=200)
    revenue_model: str = Field(default="", max_length=100)
    city: str = Field(default="India", max_length=100)
    state: str = Field(default="", max_length=100)
    country: str = Field(default="India", max_length=100)
    region: str = Field(default="India", max_length=100)
    budget_range: str = Field(default="₹2–5 lakh", max_length=100)
    budget_amount: Optional[float] = Field(default=None, ge=0.0, le=100_000_000_000.0)
    currency: str = Field(default="INR", max_length=10)
    business_type: str = Field(default="hybrid", max_length=50)  # online, offline, hybrid
    founder_experience: str = Field(default="", max_length=500)
    available_resources: str = Field(default="", max_length=1000)
    launch_timeline: str = Field(default="", max_length=100)
    # Legacy / financial scenario controls
    customers: int = Field(default=300, ge=0, le=100_000_000)
    orders_per_customer: float = Field(default=8.0, ge=0.0, le=1_000_000.0)
    revenue_per_order: float = Field(default=15.0, ge=0.0, le=100_000_000.0)
    monthly_costs: float = Field(default=0.0, ge=0.0, le=100_000_000_000.0)
    interviews_done: int = Field(default=0, ge=0, le=100_000)
    paying_customers: int = Field(default=0, ge=0, le=100_000_000)
    team_size: int = Field(default=1, ge=1, le=10_000)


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
    customers: int = Field(default=300, ge=0, le=100_000_000)
    orders_per_customer: float = Field(default=8.0, ge=0.0, le=1_000_000.0)
    revenue_per_order: float = Field(default=15.0, ge=0.0, le=100_000_000.0)
    monthly_costs: float = Field(default=0.0, ge=0.0, le=100_000_000_000.0)
    monthly_growth: float = Field(default=0.08, ge=-1.0, le=10.0)
    monthly_churn: float = Field(default=0.05, ge=0.0, le=1.0)
    months: int = Field(default=12, ge=1, le=120)


class ClassifyIn(BaseModel):
    text: str = Field(min_length=1, max_length=10000)
    title: str = Field(default="", max_length=200)
    problem: str = Field(default="", max_length=5000)
    solution: str = Field(default="", max_length=5000)


class CityQueryIn(BaseModel):
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(default="", max_length=100)
    country: str = Field(default="", max_length=100)
    industry: str = Field(default="Tech", max_length=100)
    budget_amount: float = Field(default=200000.0, ge=0.0, le=100_000_000_000.0)
    currency: str = Field(default="INR", max_length=10)


class TaskStatusOut(BaseModel):
    task_id: str
    task_type: str
    status: str
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[Any] = None
    error: Optional[str] = None
