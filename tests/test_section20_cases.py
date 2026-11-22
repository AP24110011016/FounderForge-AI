"""Tests for the 5 Master Prompt Section 20 Benchmark Ideas.

Verifies end-to-end report generation, classification, city intelligence,
financial modeling, competitor discovery, and execution roadmap across diverse
industries, city tiers, foreign locations, and unfamiliar scenarios.
"""
from fastapi.testclient import TestClient
from app.main import app
from app.services.report_generator import generate_report


def test_section20_case1_foodtech_vijayawada():
    """Test 1: AI food delivery platform for college students in Vijayawada (Tier 2/3, ₹2–5 lakh)."""
    payload = {
        "title": "SmartBite AI - Affordable Student Meal Delivery",
        "description": "An AI-powered food delivery platform that provides affordable and healthy meals for college students.",
        "problem": "College students struggle to find affordable, hygienic daily meals near campus hostels.",
        "solution": "Curated daily meal subscription with pooled batch deliveries reducing delivery fee to ₹10.",
        "city": "Vijayawada",
        "state": "Andhra Pradesh",
        "country": "India",
        "budget_range": "₹2–5 lakh",
        "budget_amount": 350000,
        "currency": "INR",
        "business_type": "hybrid",
    }

    # 1. Test via Service Layer
    report = generate_report(payload)
    assert report["classification"]["primary_industry"].lower() in ["food & beverage", "foodtech", "e-commerce", "logistics"]
    assert report["city_intelligence"]["city"] == "Vijayawada"
    assert report["city_intelligence"]["tier"] in ["Tier 2", "Tier 3"]
    assert report["city_intelligence"]["suitability_score"] > 50
    assert report["top_summary"]["initial_investment"] > 0
    assert report["top_summary"]["monthly_revenue"] > 0
    assert len(report["roadmap"]) >= 4

    # 2. Test via REST API
    with TestClient(app) as client:
        res_idea = client.post("/api/ideas", json=payload)
        assert res_idea.status_code in [200, 201]
        idea_id = res_idea.json()["id"]

        res_val = client.post(f"/api/validation/{idea_id}")
        assert res_val.status_code == 200
        val_data = res_val.json()["data"]
        assert "top_summary" in val_data
        assert val_data["validation"]["overall_score"] > 0


def test_section20_case2_healthtech_bengaluru():
    """Test 2: Clinic appointment SaaS in Bengaluru (Metro Tier 1, ₹10–25 lakh)."""
    payload = {
        "title": "ClinicSync AI - Medical Scheduling & Follow-up SaaS",
        "description": "An AI-powered SaaS platform for clinic appointment scheduling and patient follow-ups.",
        "problem": "Standalone doctors and small clinics suffer 25% patient no-shows and chaotic reception management.",
        "solution": "WhatsApp-integrated AI receptionist that schedules appointments and automates prescription follow-ups.",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "budget_range": "₹10–25 lakh",
        "budget_amount": 1500000,
        "currency": "INR",
        "business_type": "online",
    }

    report = generate_report(payload)
    assert report["classification"]["primary_industry"].lower() in ["healthtech", "saas"]
    assert report["city_intelligence"]["city"] == "Bengaluru"
    assert report["city_intelligence"]["tier"] == "Metro"
    assert report["city_intelligence"]["rent_index"] >= 1.2
    assert "Tech & Innovation Hub" in report["city_intelligence"]["summary"] or "Metro" in report["city_intelligence"]["tier"]
    assert report["top_summary"]["initial_investment"] > 0


def test_section20_case3_agritech_guntur():
    """Test 3: Agricultural equipment rental marketplace in Guntur (Tier 2/3, ₹1–2 lakh)."""
    payload = {
        "title": "KisanRent - Tractor & Equipment Sharing",
        "description": "An agricultural equipment rental marketplace connecting local farmers with tractor and machinery owners.",
        "problem": "Smallholder farmers cannot afford expensive harvesters and tractors, while owners leave machinery idle.",
        "solution": "Hyperlocal mobile booking marketplace for farm equipment rental on hourly/acre basis.",
        "city": "Guntur",
        "state": "Andhra Pradesh",
        "country": "India",
        "budget_range": "₹1–2 lakh",
        "budget_amount": 150000,
        "currency": "INR",
        "business_type": "hybrid",
    }

    report = generate_report(payload)
    assert report["classification"]["primary_industry"].lower() in ["agritech", "logistics", "e-commerce"]
    assert report["city_intelligence"]["city"] == "Guntur"
    assert report["city_intelligence"]["tier"] in ["Tier 2", "Tier 3"]
    # Operating overheads in Guntur should be lower than national baseline
    assert report["city_intelligence"]["rent_index"] < 1.0


def test_section20_case4_edtech_london():
    """Test 4: Online coding bootcamp in London, UK (£5,000 / GBP currency)."""
    payload = {
        "title": "CodeCraft Academy - AI-Mentored Developer Bootcamps",
        "description": "An online platform offering cohort-based coding bootcamps with 1-on-1 AI mentorship.",
        "problem": "Traditional university CS degrees lack modern full-stack workflows; self-paced MOOCs have <10% completion.",
        "solution": "12-week intensive cohort bootcamps with continuous automated AI pair programming feedback.",
        "city": "London",
        "state": "Greater London",
        "country": "United Kingdom",
        "budget_range": "£5,000",
        "budget_amount": 5000,
        "currency": "GBP",
        "business_type": "online",
    }

    report = generate_report(payload)
    assert report["classification"]["primary_industry"].lower() in ["edtech", "saas"]
    assert report["city_intelligence"]["city"] == "London"
    assert report["city_intelligence"]["tier"] in ["Metro", "Global Hub"]
    assert report["financial"]["currency_symbol"] in ["£", "GBP"]
    assert report["top_summary"]["initial_investment"] > 0


def test_section20_case5_unfamiliar_city_and_idea():
    """Test 5: Quantum nanobot maintenance service in unfamiliar fictional location."""
    payload = {
        "title": "OrbitalNano - Quantum Solar Nanobot Maintenance",
        "description": "A quantum-assisted nanobot maintenance service for orbital solar arrays.",
        "problem": "Micrometeorite erosion degrades space photovoltaic efficiency by 18% annually without maintenance.",
        "solution": "Autonomous swarm nanobots for on-orbit resurfacing and quantum coherence monitoring.",
        "city": "Atlantis Outpost",
        "state": "Sector 7",
        "country": "Outer Space",
        "budget_range": "Above ₹50 lakh",
        "budget_amount": 6000000,
        "currency": "INR",
        "business_type": "online",
    }

    report = generate_report(payload)
    # Must not crash, and must gracefully handle unclassified city without fabricating a tier
    assert report["city_intelligence"]["city"] == "Atlantis Outpost"
    assert "City classification unavailable" in report["city_intelligence"]["tier"]
    assert not report["city_intelligence"]["verified"]
    # Validates and produces full report structure
    assert "top_summary" in report
    assert report["validation"]["overall_score"] > 0
    assert len(report["roadmap"]) == 4
