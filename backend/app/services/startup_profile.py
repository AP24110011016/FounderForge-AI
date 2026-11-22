"""Builds the one canonical startup profile used by the analysis pipeline.

This service deliberately separates founder facts, classifier output, and planning
assumptions.  Downstream services receive its frozen projection and must not
reclassify an idea.
"""
from types import MappingProxyType
from typing import Any

from app.schemas.canonical_startup import (
    CanonicalStartupProfile, CustomerProfile, ExecutionProfile,
    ExternalEvidenceProfile, FinancialProfile, FounderAndTeam, MarketProfile,
    ProblemAndProduct, StartupIdentity, ValidationTraction,
)
from app.services.classification_engine import classify_startup_idea


def _clean(value: Any, default: str = "") -> str:
    return str(value or default).strip()


def build_startup_profile(founder_input: dict[str, Any]) -> tuple[MappingProxyType, dict[str, Any]]:
    """Validate intake once and return an immutable service projection plus API form.

    The mapping retains legacy keys to avoid breaking current services while making
    the classification object and original founder wording available everywhere.
    """
    title = _clean(founder_input.get("title"), "Untitled Startup Idea")
    description = _clean(founder_input.get("description"))
    problem = _clean(founder_input.get("problem"))
    solution = _clean(founder_input.get("solution"))
    founder_industry = _clean(founder_input.get("industry"))
    classification = classify_startup_idea(
        f"{title} {problem} {solution} {description}", title, problem, solution, founder_industry
    )

    warnings = list(classification.get("missing_information", []))
    if classification.get("is_category_mismatched"):
        warnings.append(classification.get("category_mismatch_reason", "Category needs founder review."))
    if classification.get("classification_status") == "needs_review":
        warnings.append("The description does not contain enough reliable evidence for a precise category.")
    elif classification.get("classification_status") == "tentative":
        warnings.append("Preliminary category inferred from partial signals. Detailed buyer and revenue model should be validated.")

    original_budget = founder_input.get("budget_amount")
    assumptions = []
    if original_budget is None:
        assumptions.append("Starting budget was not provided; any financial baseline is a planning assumption.")

    identity = StartupIdentity(
        title=title,
        industry=classification["primary_industry"],
        founder_selected_industry=classification.get("founder_selected_industry", founder_industry),
        ai_validated_industry=classification.get("ai_validated_industry", classification["primary_industry"]),
        is_category_mismatched=classification.get("is_category_mismatched", False),
        category_mismatch_reason=classification.get("category_mismatch_reason"),
        classification_confidence=classification["confidence"],
        classification_confidence_label=classification["confidence_label"],
        classification_ambiguity_notes=classification.get("ambiguity_notes"),
        sub_industry=classification["sub_industry"],
        business_type=_clean(founder_input.get("business_type"), "hybrid"),
        business_model=classification["business_model"],
        revenue_models=[classification["revenue_model"]],
        product_category=classification["product_type"],
        original_description=description,
        operating_model=classification.get("operating_model", classification["business_model"]),
        classification_status=classification.get("classification_status", "classified"),
        validation_warnings=warnings,
    )
    profile = CanonicalStartupProfile(
        identity=identity,
        problem_and_product=ProblemAndProduct(
            problem_statement=classification["customer_problem"],
            proposed_solution=classification["proposed_solution"],
            technology_dependency=classification["technology_requirements"],
            product_complexity=classification["operational_complexity"],
        ),
        customer=CustomerProfile(
            target_customer=classification["target_customer"], customer_segment=classification["customer_segment"],
            primary_user=classification["end_user"], economic_buyer=classification["economic_buyer"],
            city=_clean(founder_input.get("city") or founder_input.get("region"), "India"),
            state=_clean(founder_input.get("state")), country=_clean(founder_input.get("country"), "India"),
        ),
        market=MarketProfile(),
        team=FounderAndTeam(team_size=max(1, int(founder_input.get("team_size") or 1))),
        validation=ValidationTraction(
            interviews_done=max(0, int(founder_input.get("interviews_done") or 0)),
            paying_customers=max(0, int(founder_input.get("paying_customers") or 0)),
        ),
        financial=FinancialProfile(currency=_clean(founder_input.get("currency"), "INR"), starting_budget=float(original_budget or 0)),
        execution=ExecutionProfile(), evidence=ExternalEvidenceProfile(),
        assumptions=assumptions, uncertainty_notes=warnings,
    )
    serialized = profile.model_dump()
    projection = {
        **founder_input, "title": title, "description": description, "original_description": description,
        "problem": classification["customer_problem"], "solution": classification["proposed_solution"],
        "city": serialized["customer"]["city"], "state": serialized["customer"]["state"],
        "country": serialized["customer"]["country"], "industry": classification["primary_industry"],
        "sub_industry": classification["sub_industry"], "business_model": classification["business_model"],
        "product_type": classification["product_type"], "target_customer": classification["target_customer"],
        "buyer": classification["buyer"], "user": classification["user"],
        "pricing_metric": classification["pricing_metric"], "classification": classification,
        "canonical_profile": serialized, "profile_assumptions": assumptions,
    }
    return MappingProxyType(projection), serialized
