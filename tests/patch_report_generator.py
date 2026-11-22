# patch_report_generator.py
import re

rep_path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\backend\app\services\report_generator.py"
with open(rep_path, "r", encoding="utf-8") as f:
    code = f.read()

# 1. In original_founder_input: add industry
target_orig = """    original_founder_input = {
        "title": idea.get("title") or "Untitled Startup Idea",
        "description": idea.get("description") or "",
        "problem": idea.get("problem") or "",
        "solution": idea.get("solution") or "",
        "city": idea.get("city") or idea.get("region") or "India",
"""

replacement_orig = """    original_founder_input = {
        "title": idea.get("title") or "Untitled Startup Idea",
        "industry": idea.get("industry") or "",
        "description": idea.get("description") or "",
        "problem": idea.get("problem") or "",
        "solution": idea.get("solution") or "",
        "city": idea.get("city") or idea.get("region") or "India",
"""

if target_orig in code:
    code = code.replace(target_orig, replacement_orig, 1)

# 2. In idea_normalized: add user_industry and pass user_industry to classify_startup_idea
target_classify = """    # 1 & 2. Automatic AI Classification with concise Problem & Solution extraction
    text = f"{idea_normalized['title']} {idea_normalized['problem']} {idea_normalized['solution']} {idea_normalized['description']}"
    classification = classify_startup_idea(text, idea_normalized["title"], idea_normalized["problem"], idea_normalized["solution"])

    idea_normalized["industry"] = classification["primary_industry"]
    idea_normalized["sub_industry"] = classification["sub_industry"]
    idea_normalized["business_model"] = classification["business_model"]
    idea_normalized["product_type"] = classification["product_type"]
    idea_normalized["target_customer"] = classification["target_customer"]
    idea_normalized["buyer"] = classification["buyer"]
    idea_normalized["user"] = classification["user"]
    idea_normalized["pricing_metric"] = classification["pricing_metric"]
    idea_normalized["problem"] = classification["customer_problem"]
    idea_normalized["solution"] = classification["proposed_solution"]
"""

replacement_classify = """    # 1 & 2. Automatic AI Classification with concise Problem & Solution extraction
    user_industry = str(idea.get("industry") or original_founder_input.get("industry") or "").strip()
    idea_normalized["user_industry"] = user_industry
    text = f"{idea_normalized['title']} {idea_normalized['problem']} {idea_normalized['solution']} {idea_normalized['description']}"
    classification = classify_startup_idea(text, idea_normalized["title"], idea_normalized["problem"], idea_normalized["solution"], user_industry=user_industry)

    idea_normalized["industry"] = classification["primary_industry"]
    idea_normalized["sub_industry"] = classification["sub_industry"]
    idea_normalized["business_model"] = classification["business_model"]
    idea_normalized["product_type"] = classification["product_type"]
    idea_normalized["target_customer"] = classification["target_customer"]
    idea_normalized["buyer"] = classification["buyer"]
    idea_normalized["user"] = classification["user"]
    idea_normalized["pricing_metric"] = classification["pricing_metric"]
    idea_normalized["problem"] = classification["customer_problem"]
    idea_normalized["solution"] = classification["proposed_solution"]
    idea_normalized["founder_selected_industry"] = classification.get("founder_selected_industry", user_industry)
    idea_normalized["ai_validated_industry"] = classification.get("ai_validated_industry", classification["primary_industry"])
    idea_normalized["is_category_mismatched"] = classification.get("is_category_mismatched", False)
    idea_normalized["category_mismatch_reason"] = classification.get("category_mismatch_reason", "")
    idea_normalized["classification_confidence"] = classification.get("classification_confidence", 0.9)
    idea_normalized["classification_confidence_label"] = classification.get("classification_confidence_label", "High")
    idea_normalized["classification_ambiguity_notes"] = classification.get("classification_ambiguity_notes", "")
"""

if target_classify in code:
    code = code.replace(target_classify, replacement_classify, 1)

# 3. In StartupIdentity & FinancialProfile inside CanonicalStartupProfile:
target_identity = """        identity=StartupIdentity(
            title=idea_normalized["title"],
            industry=classification["primary_industry"],
            sub_industry=classification["sub_industry"],
            business_type=idea_normalized["business_type"],
            business_model=classification["business_model"],
            revenue_models=[classification["revenue_model"]],
            product_category=classification["product_type"],
        ),
"""

replacement_identity = """        identity=StartupIdentity(
            title=idea_normalized["title"],
            industry=classification["primary_industry"],
            sub_industry=classification["sub_industry"],
            business_type=idea_normalized["business_type"],
            business_model=classification["business_model"],
            revenue_models=[classification["revenue_model"]],
            product_category=classification["product_type"],
            founder_selected_industry=classification.get("founder_selected_industry", idea_normalized.get("user_industry", "")),
            ai_validated_industry=classification.get("ai_validated_industry", classification["primary_industry"]),
            is_category_mismatched=classification.get("is_category_mismatched", False),
            category_mismatch_reason=classification.get("category_mismatch_reason", ""),
            classification_confidence=classification.get("classification_confidence", 0.9),
            classification_confidence_label=classification.get("classification_confidence_label", "High"),
            classification_ambiguity_notes=classification.get("classification_ambiguity_notes", ""),
        ),
"""

if target_identity in code:
    code = code.replace(target_identity, replacement_identity, 1)

target_fin_profile = """        financial=FinancialProfile(
            currency=currency,
            currency_symbol=financial["currency_symbol"],
            starting_budget=financial["starting_budget"],
            setup_capex=financial["initial_investment"]["total_setup_capital"],
            working_capital_reserve_3m=financial["initial_investment"]["working_capital_reserve_3m"],
            total_initial_investment=financial["initial_investment"]["total_initial_investment"],
            capital_surplus_or_deficit=financial["initial_investment"]["capital_difference"],
            capital_status=financial["initial_investment"]["capital_status"],
            customers_count=financial["unit_economics"]["paying_units"],
            monthly_gross_revenue=financial["unit_economics"]["monthly_gross_revenue"],
            direct_cogs=financial["unit_economics"]["direct_cogs"],
            gross_profit=financial["unit_economics"]["gross_profit"],
            gross_margin_pct=financial["unit_economics"]["gross_margin_pct"],
            monthly_fixed_opex=financial["monthly_expenses"]["total_monthly_expenses"],
            operating_profit=financial["unit_economics"]["operating_profit"],
            monthly_net_profit=financial["unit_economics"]["monthly_net_profit"],
            net_margin_pct=financial["unit_economics"]["net_margin_pct"],
            breakeven_units=financial["unit_economics"]["breakeven_units"],
            breakeven_monthly_revenue=financial["unit_economics"]["breakeven_monthly_revenue"],
        ),
"""

replacement_fin_profile = """        financial=FinancialProfile(
            currency=currency,
            currency_symbol=financial["currency_symbol"],
            starting_budget=financial["starting_budget"],
            setup_capex=financial["initial_investment"]["total_setup_capital"],
            working_capital_reserve_3m=financial["initial_investment"]["working_capital_reserve_3m"],
            total_initial_investment=financial["initial_investment"]["total_initial_investment"],
            capital_surplus_or_deficit=financial["initial_investment"]["capital_difference"],
            capital_status=financial["initial_investment"]["capital_status"],
            capital_surplus=financial["initial_investment"].get("capital_surplus", max(0.0, float(financial["initial_investment"]["capital_difference"]))),
            capital_deficit=financial["initial_investment"].get("capital_deficit", abs(min(0.0, float(financial["initial_investment"]["capital_difference"])))),
            reserve_months=financial["initial_investment"].get("reserve_months", 3),
            gmv=financial["unit_economics"].get("gmv", 0.0),
            take_rate_pct=financial["unit_economics"].get("take_rate_pct", 0.0),
            variable_cost_per_unit=financial["unit_economics"].get("variable_cost_per_unit", 0.0),
            contribution_per_unit=financial["unit_economics"].get("contribution_per_unit", 0.0),
            contribution_margin_ratio=financial["unit_economics"].get("contribution_margin_ratio", 0.0),
            simple_payback_months=financial["unit_economics"].get("simple_payback_months"),
            simple_payback_display=financial["unit_economics"].get("simple_payback_display", ""),
            customers_count=financial["unit_economics"]["paying_units"],
            monthly_gross_revenue=financial["unit_economics"]["monthly_gross_revenue"],
            direct_cogs=financial["unit_economics"]["direct_cogs"],
            gross_profit=financial["unit_economics"]["gross_profit"],
            gross_margin_pct=financial["unit_economics"]["gross_margin_pct"],
            monthly_fixed_opex=financial["monthly_expenses"]["total_monthly_expenses"],
            operating_profit=financial["unit_economics"]["operating_profit"],
            monthly_net_profit=financial["unit_economics"]["monthly_net_profit"],
            net_margin_pct=financial["unit_economics"]["net_margin_pct"],
            breakeven_units=financial["unit_economics"]["breakeven_units"],
            breakeven_monthly_revenue=financial["unit_economics"]["breakeven_monthly_revenue"],
        ),
"""

if target_fin_profile in code:
    code = code.replace(target_fin_profile, replacement_fin_profile, 1)

# 4. In top_summary: add classification fields
target_top_summary = """        "currency_symbol": financial["currency_symbol"],
        "starting_budget": financial["starting_budget"],
        "budget_status": financial["initial_investment"]["capital_status"],
    }
"""

replacement_top_summary = """        "currency_symbol": financial["currency_symbol"],
        "starting_budget": financial["starting_budget"],
        "budget_status": financial["initial_investment"]["capital_status"],
        "capital_surplus": financial["initial_investment"].get("capital_surplus", max(0.0, float(financial["initial_investment"]["capital_difference"]))),
        "capital_deficit": financial["initial_investment"].get("capital_deficit", abs(min(0.0, float(financial["initial_investment"]["capital_difference"])))),
        "reserve_months": financial["initial_investment"].get("reserve_months", 3),
        "founder_selected_industry": classification.get("founder_selected_industry", idea_normalized.get("user_industry", "")),
        "ai_validated_industry": classification.get("ai_validated_industry", classification["primary_industry"]),
        "is_category_mismatched": classification.get("is_category_mismatched", False),
        "category_mismatch_reason": classification.get("category_mismatch_reason", ""),
        "classification_confidence": classification.get("classification_confidence", 0.9),
    }
"""

if target_top_summary in code:
    code = code.replace(target_top_summary, replacement_top_summary, 1)

with open(rep_path, "w", encoding="utf-8") as f:
    f.write(code)

print("report_generator.py patched successfully.")
