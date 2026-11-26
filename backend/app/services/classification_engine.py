"""Universal Business Understanding Engine for FounderForge AI.

Provides rigorous, dynamic multi-facet startup classification across 25+ industries:
- Primary Industry, Sub-Industry, and Business Category
- Product / Service Type (B2B Cloud SaaS, Quick-Commerce Mobile App, Hardware IoT, Digital OTT, etc.)
- Target Customer, Customer Segment, Economic Buyer, and End User
- Problem Statement & Proposed Solution (concise, extracted, non-duplicated)
- Business Model (B2B SaaS, D2C, B2C Marketplace, Custom Hiring, SVOD, EPC, FaaS, etc.)
- Dynamic Revenue Model, Distribution Model, Pricing Mechanism & Units
- Market Maturity, Operational Complexity, Technology Requirements, Regulatory Considerations
- Geographic Dependency & Competitive Landscape Density
- Ambiguous / Hybrid Idea Handling: Multi-class candidate ranking, rationale, confidence, and missing info
"""
import copy
import re
from typing import Any

from app.utils.ml_loader import predict_business_models, predict_industry

# Comprehensive 25+ Industry Taxonomy with Deep Facet Metadata

# 20 Official Founder-Selectable Industry Categories (Phase 2 Mandate)
OFFICIAL_INDUSTRY_CATEGORIES = [
    "FinTech",
    "Food & Beverage",
    "Healthcare",
    "Education",
    "E-commerce",
    "SaaS",
    "AI",
    "Mobility",
    "EV & Clean Energy",
    "Logistics",
    "AgriTech",
    "Social",
    "Entertainment",
    "Travel",
    "PropTech",
    "Manufacturing",
    "Marketplace",
    "Cybersecurity",
    "Sustainability",
    "Other",
]

# Mapping between Founder-Selected Category and Compatible Taxonomy Keys
CATEGORY_COMPATIBILITY_MAP = {
    "FinTech": ["fintech_payments", "fintech_expense_saas"],
    "Food & Beverage": ["food_meal_subscription", "foodtech_campus", "foodtech_restaurant", "foodtech_grocery", "restaurant_marketplace", "agritech_hydroponic_farming"],
    "Healthcare": ["healthtech_care_coordination", "healthtech_clinic_saas", "healthtech_general", "biotech_diagnostics"],
    "Education": ["edtech_coding"],
    "E-commerce": ["ecommerce_d2c", "foodtech_grocery", "retailtech_inventory"],
    "SaaS": ["saas_startup_intelligence", "cybersecurity_compliance", "retailtech_inventory", "realestate_proptech", "drone_industrial_inspection", "legaltech_patent_ai", "fintech_expense_saas"],
    "AI": ["saas_startup_intelligence", "cybersecurity_compliance", "legaltech_patent_ai", "drone_industrial_inspection"],
    "Mobility": ["logistics_delivery"],
    "EV & Clean Energy": ["cleantech_ev_battery_marketplace", "cleantech_solar", "hardware_iot"],
    "Logistics": ["logistics_delivery", "foodtech_grocery"],
    "AgriTech": [
        "agritech_produce_marketplace",
        "agritech_equipment",
        "agritech_machinery_sales",
        "agritech_crop_forecasting_saas",
        "agritech_precision_farming",
        "agritech_farm_management_saas",
        "agritech_input_marketplace",
        "agritech_d2c_produce",
        "agritech_logistics_coldchain",
        "agritech_hydroponic_farming",
    ],
    "Social": ["ad_supported_apps"],
    "Entertainment": ["media_streaming", "ad_supported_apps"],
    "Travel": ["traveltech_tours", "restaurant_marketplace"],
    "PropTech": ["realestate_proptech"],
    "Manufacturing": ["manufacturing_industrial", "hardware_iot"],
    "Marketplace": [
        "cleantech_ev_battery_marketplace", "traveltech_tours", "restaurant_marketplace",
        "agritech_equipment", "ecommerce_d2c", "construction_equipment_rental",
        "agritech_produce_marketplace", "agritech_machinery_sales", "agritech_input_marketplace",
        "agritech_d2c_produce", "agritech_logistics_coldchain"
    ],
    "Cybersecurity": ["cybersecurity_compliance"],
    "Sustainability": ["cleantech_ev_battery_marketplace", "cleantech_solar", "ecommerce_d2c", "agritech_hydroponic_farming"],
    "Construction": ["construction_equipment_rental", "construction_workflow"],
    "Other": ["professional_services_home", "consulting_services"],
    # Aliases for backward compatibility
    "FinTech & Financial Services": ["fintech_payments", "fintech_expense_saas"],
    "Healthcare & HealthTech": ["healthtech_care_coordination", "healthtech_clinic_saas", "healthtech_general", "biotech_diagnostics"],
    "Education & EdTech": ["edtech_coding"],
    "E-commerce & Retail": ["ecommerce_d2c", "foodtech_grocery", "retailtech_inventory"],
    "SaaS & Software": ["saas_startup_intelligence", "cybersecurity_compliance", "retailtech_inventory", "realestate_proptech", "drone_industrial_inspection", "legaltech_patent_ai", "fintech_expense_saas", "agritech_crop_forecasting_saas", "agritech_farm_management_saas"],
    "AI & Machine Learning": ["saas_startup_intelligence", "cybersecurity_compliance", "legaltech_patent_ai", "drone_industrial_inspection", "agritech_crop_forecasting_saas"],
    "Mobility & Transportation": ["logistics_delivery"],
    "Logistics & Supply Chain": ["logistics_delivery", "foodtech_grocery", "agritech_logistics_coldchain"],
    "Agriculture & AgriTech": [
        "agritech_produce_marketplace",
        "agritech_equipment",
        "agritech_machinery_sales",
        "agritech_crop_forecasting_saas",
        "agritech_precision_farming",
        "agritech_farm_management_saas",
        "agritech_input_marketplace",
        "agritech_d2c_produce",
        "agritech_logistics_coldchain",
        "agritech_hydroponic_farming",
    ],
    "Social Networking & Community": ["ad_supported_apps"],
    "Entertainment & Media": ["media_streaming", "ad_supported_apps"],
    "Travel & Tourism": ["traveltech_tours", "restaurant_marketplace"],
    "Real Estate & PropTech": ["realestate_proptech"],
    "Manufacturing & Hardware": ["manufacturing_industrial", "hardware_iot", "agritech_precision_farming"],
    "Marketplace & Platform": [
        "cleantech_ev_battery_marketplace", "traveltech_tours", "restaurant_marketplace",
        "agritech_equipment", "ecommerce_d2c", "construction_equipment_rental",
        "agritech_produce_marketplace", "agritech_machinery_sales", "agritech_input_marketplace",
        "agritech_d2c_produce", "agritech_logistics_coldchain"
    ],
    "Sustainability & Recycling": ["cleantech_ev_battery_marketplace", "cleantech_solar", "ecommerce_d2c", "agritech_hydroponic_farming"],
    "Other / General Business": ["professional_services_home", "consulting_services"],
}

CATEGORY_TAXONOMY: dict[str, dict[str, Any]] = {
    "food_meal_subscription": {
        "keywords": [
            "meal subscription", "meal subscriptions", "tiffin", "tiffin service",
            "daily meal", "daily meals", "meal plan", "meal plans", "lunch box", "dinner delivery", "mealmate",
            "home cooked meals", "dabba service", "weekly meal plan", "monthly tiffin",
            "prepared meals", "home-style meals", "food subscription", "office lunch delivery",
            "student tiffin", "healthy meal plan", "daily tiffin", "mess subscription", "subscription meal"
        ],
        "industry": "Food & Beverage",
        "sub_industry": "Meal Subscriptions & Tiffin Service",
        "business_category": "Food & Beverage — Meal Subscriptions & Tiffin Service",
        "business_model": "Subscription-Based Food Service",
        "product_type": "Daily Meal Subscription Service & Delivery App",
        "target_customer": "Working Professionals, Engineering Students & Corporate Employees",
        "economic_buyer": "Individual Meal Subscribers & Corporate Office Commuters",
        "end_user": "Hostel Students, Office Employees & Busy Urban Households",
        "customer_segment": "Urban professionals and students lacking time to cook daily meals",
        "revenue_model": "Weekly & Monthly Recurring Meal Plans (₹2,500–₹4,000/month per subscriber)",
        "distribution_model": "Apartment Complex Sampling, Corporate Office Desk Drops, WhatsApp Community Orders & Referral Discounts",
        "pricing_mechanism": "per_meal_subscription",
        "default_monthly_price": 3000.0,
        "market_segment": "Daily Prepared Food Delivery & Meal Subscriptions",
        "market_maturity": "High Growth (Increasing urbanization, rising demand for clean hygienic home-style food)",
        "operational_complexity": "High (Daily kitchen batch prep, cold/hot packaging integrity, morning/evening delivery punctuality)",
        "technology_requirements": "Order Management Portal, WhatsApp Automated Reminders, Delivery Route Mapping",
        "regulatory_considerations": "FSSAI Food Safety & Hygiene License, Local Municipal Health Trade License, GST",
        "geographic_dependency": "Hyperlocal / Cluster-Based (5–10 km radius per central kitchen dispatch hub)",
        "competitive_landscape": "Moderate-High (FreshMenu, Curefoods/EatFit, Box8, Sprink, plus local neighborhood dabba/tiffin services)",
    },
    "cleantech_ev_battery_marketplace": {
        "keywords": [
            "ev battery", "battery reuse", "second-life battery", "second life battery",
            "battery resale", "battery marketplace", "revolt exchange", "battery recycling",
            "electric vehicle battery", "energy storage", "repurposed batteries", "battery second life",
            "ev batteries", "battery exchange", "second-life ev", "battery grading", "soh testing",
            "battery pack marketplace", "lithium-ion reuse", "stationary storage", "battery refurbish",
            "ev battery reuse marketplace", "battery reuse marketplace", "ev battery reuse",
            "battery swap", "battery swapping", "swapping station", "battery-as-a-service", "baas",
            "battery kiosks", "battery kiosk", "swap kiosk", "swap station", "ev battery swap"
        ],
        "industry": "EV & Clean Energy",
        "sub_industry": "EV Battery Reuse & Second-Life Energy Storage Marketplace",
        "business_category": "EV & Clean Energy — Second-Life Battery Reuse & Resale Marketplace",
        "business_model": "Two-Sided Marketplace (Commission / Transaction-Based)",
        "product_type": "B2B Battery Diagnostics, Listing & Escrow Exchange Portal",
        "target_customer": "EV Fleet Operators, Battery Recyclers, Renewable Energy Storage Developers & Battery Repurposers",
        "economic_buyer": "Fleet Maintenance Heads, Energy Storage Asset Developers, or Battery Recycling Procurement Directors",
        "end_user": "EV Fleet Engineers, Battery Technicians, Microgrid Operators & Energy Buyers",
        "customer_segment": "Commercial EV operators seeking residual asset value and energy developers seeking low-cost storage packs",
        "revenue_model": "Marketplace Commission (8–15% take-rate on completed battery transactions) + Inspection / SOH Diagnostic Certification Fee",
        "distribution_model": "Direct B2B Fleet Outreach, OEM Partnership Agreements, Renewable Energy Trade Expos & Battery Industry Guilds",
        "pricing_mechanism": "per_transaction_commission",
        "default_monthly_price": 7800.0,
        "market_segment": "EV Battery Second-Life Circular Economy & Energy Storage Repurposing",
        "market_maturity": "Emerging / High Growth (Exponential surge in decommissioned EV battery packs needing second-life deployment)",
        "operational_complexity": "High (Battery chemistry State-of-Health verification, hazardous goods transport logistics, fire safety testing)",
        "technology_requirements": "Battery SOH Diagnostic Algorithmic Grading, Two-Sided B2B Listing Engine, Secure Escrow Payment Infrastructure",
        "regulatory_considerations": "CPCB Battery Waste Management Rules 2022, Hazardous Goods Logistics Regulations, EPR (Extended Producer Responsibility) Compliance",
        "geographic_dependency": "Regional Commercial Hubs with National Logistics Interconnect",
        "competitive_landscape": "Emerging (Lohum Cleantech, B2U Storage Solutions, Spiers New Technologies / Cox Automotive, BatX Energies)",
    },

    "saas_startup_intelligence": {
        "keywords": [
            "startup validation", "stress testing", "stress-testing", "startup viability",
            "founderforge", "pitch deck", "financial modeling", "scenario simulation",
            "venture intelligence", "startup evaluation", "entrepreneurship platform",
            "decision support", "startup simulator", "feasibility platform", "cap table",
            "startup stress", "evaluating startups", "validate startup", "validate startup ideas",
            "business planning software", "pro forma forecasting", "founder tools", "startup analysis"
        ],
        "industry": "SaaS",
        "sub_industry": "Startup Intelligence & Business Simulation SaaS",
        "business_category": "B2B SaaS — Startup Validation & Risk Simulation Platform",
        "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "AI-Powered Startup Analytics & Simulation SaaS Dashboard",
        "target_customer": "Startup Founders, Entrepreneurs, Accelerators & Venture Studios",
        "economic_buyer": "Startup Founders, Managing Directors, or Investment Committee Leads",
        "end_user": "Founders, Venture Scouts, Startup Advisors, and Financial Analysts",
        "customer_segment": "Pre-Seed to Series A Founders seeking empirical validation & financial modeling",
        "revenue_model": "Tiered Monthly / Annual SaaS Subscription (₹1,500–₹5,000/mo or $19–$69/mo)",
        "distribution_model": "Product-Led Growth (PLG), Founder Communities (Product Hunt, Indie Hackers, YC), Incubator Partnerships",
        "pricing_mechanism": "per_seat_or_tier_subscription",
        "default_monthly_price": 2500.0,
        "market_segment": "Startup Intelligence & Venture Decision Support Software",
        "market_maturity": "High Growth (Transition from static pitch decks and spreadsheets to simulation)",
        "operational_complexity": "Medium (Algorithmic simulation engines, financial calculation integrity, dataset integrations)",
        "technology_requirements": "Deterministic Financial Modeling Engine, Machine Learning Inference, Cloud Database, REST APIs",
        "regulatory_considerations": "Data Privacy (GDPR / DPDP Act), Standard Software Terms of Service, Investment Advice Disclaimers",
        "geographic_dependency": "Global / Digital (Zero physical boundary; scales globally across startup ecosystems)",
        "competitive_landscape": "Moderate (LivePlan, Strategyzer, ProjectionHub, Pry/Causal, Venture building tools)",
    },
    "healthtech_care_coordination": {
        "keywords": [
            "recovery coordination", "post-discharge", "discharge monitoring", "care coordination",
            "caregiver", "caregivers", "remote patient monitoring", "rpm", "post-surgery", "post-op",
            "hospital discharge", "patient recovery", "home health monitoring", "hospital to home",
            "post discharge", "recovery monitoring", "transitional care", "discharge care"
        ],
        "industry": "HealthTech",
        "sub_industry": "Post-Discharge Care Coordination & Remote Recovery",
        "business_category": "HealthTech — Hospital Care Coordination & Patient Monitoring",
        "business_model": "B2B Enterprise SaaS & Value-Based Care Platform",
        "product_type": "Hospital Care Coordination Portal & Patient/Caregiver Mobile App",
        "target_customer": "Hospitals, Outpatient Care Networks & Post-Discharge Patients",
        "economic_buyer": "Chief Medical Officer (CMO), VP of Nursing, or Hospital Operations Director",
        "end_user": "Discharged Patients, Family Caregivers, and Hospital Care Coordinators",
        "customer_segment": "Hospitals & Specialty Surgical Centers seeking to prevent 30-day readmissions",
        "revenue_model": "Hospital Annual Enterprise Subscription + Per-Monitored-Patient Fee (₹250–₹500/patient)",
        "distribution_model": "Enterprise Healthcare Direct Sales, Hospital Network Demos & Medical Association Outreach",
        "pricing_mechanism": "per_hospital_or_patient_fee",
        "default_monthly_price": 45000.0,
        "market_segment": "Remote Patient Monitoring & Transitional Care Management",
        "market_maturity": "Growth (Increasing hospital focus on value-based care and readmission reduction)",
        "operational_complexity": "High (EHR/EMR integration, HIPAA/DISHA patient health data privacy, clinical alert protocols)",
        "technology_requirements": "FHIR/HL7 Interface Connectors, Encrypted Messaging, WebRTC Video, PWA / Mobile Apps",
        "regulatory_considerations": "Digital Personal Data Protection Act (DPDP), DISHA / NDHM Health Privacy Standards, HIPAA",
        "geographic_dependency": "Regional Healthcare Clusters with National SaaS scalability",
        "competitive_landscape": "Moderate (Enterprise EHR portals offer basic portals; specialized navigators like Wellbe/Force Therapeutics)",
    },
    "foodtech_grocery": {
        "keywords": [
            "grocery", "groceries", "supermarket", "supermarkets", "vegetable", "vegetables", "fruit", "fruits",
            "mandi", "fmcg", "dark store", "dark stores", "10-minute delivery", "15-minute delivery", "quick commerce",
            "quick-commerce", "household supplies", "pantry", "fresh produce", "freshcart", "staples", "dairy",
            "milk delivery", "grocery delivery", "organic produce", "kirana delivery", "instant grocery"
        ],
        "industry": "FoodTech",
        "sub_industry": "Grocery E-Commerce & Quick Commerce",
        "business_category": "FoodTech — On-Demand Grocery & Supermarket Quick-Commerce",
        "business_model": "B2C Hyperlocal Marketplace & Quick-Commerce Delivery",
        "product_type": "Mobile Grocery Shopping App & Dark Store Inventory Dispatcher",
        "target_customer": "Urban Households, Working Families & Residential Apartment Dwellers",
        "economic_buyer": "Household Grocery Shoppers & Urban Families",
        "end_user": "Urban Consumers, Neighborhood Grocery Merchants, and Delivery Fleets",
        "customer_segment": "Urban Apartment Households seeking fast delivery of daily fresh groceries and essentials",
        "revenue_model": "Retail Margin (15–25%) + Delivery Fee per Order (₹20–₹40) + Partner Listing Fees",
        "distribution_model": "Digital Performance Ads (Meta/Google), Apartment Community Resident WhatsApp Groups, Society Leafleting & Referral Discounts",
        "pricing_mechanism": "per_order_basket_and_delivery",
        "default_monthly_price": 850.0,
        "market_segment": "Online Grocery & Daily Essentials Quick Commerce",
        "market_maturity": "High Growth (Rapid consumer transition from physical markets to 15-30 min delivery)",
        "operational_complexity": "Very High (Cold-chain perishables handling, vegetable spoilage management, stockout replenishment, 15-min delivery SLA)",
        "technology_requirements": "Real-Time Inventory Sync, Driver Dispatch App, Geofenced Dark Store WMS, Payment Gateway",
        "regulatory_considerations": "FSSAI Food Safety Licensing, Legal Metrology Packaging Disclosures, Labor Regulations for Gig Delivery Couriers",
        "geographic_dependency": "Hyperlocal Micro-Hubs (Each dark store / supermarket partner serves a 2–3 km radius)",
        "competitive_landscape": "High (Blinkit, Zepto, Swiggy Instamart, BigBasket, JioMart)",
    },
    "foodtech_campus": {
        "keywords": [
            "campus", "campus eats", "hostel", "hostels", "hostel food", "canteen", "canteens", "late-night meal",
            "student food", "midnight canteen", "dormitory", "late night delivery", "hostel delivery", "campus dining"
        ],
        "industry": "FoodTech",
        "sub_industry": "Campus & Hyperlocal Meal Delivery",
        "business_category": "FoodTech — Campus & Hyperlocal Food Delivery",
        "business_model": "B2C Hyperlocal Marketplace / On-Demand Delivery",
        "product_type": "On-Demand Hyperlocal Delivery Mobile App & Web Ordering",
        "target_customer": "University Students, Hostel Residents & Night-Shift Workers",
        "economic_buyer": "Students, Young Professionals & Consumers",
        "end_user": "Students, Hostellers, Canteen Operators & Delivery Runners",
        "customer_segment": "Campus Hostellers & Budget-Constrained Urban Youth",
        "revenue_model": "Canteen Commission (12–18%) + Student Delivery Surcharge (₹15–25)",
        "distribution_model": "On-Campus Guerrilla Marketing, Student Campus Ambassadors & WhatsApp Groups",
        "pricing_mechanism": "per_order_commission",
        "default_monthly_price": 25.0,
        "market_segment": "Student & Night-Shift Hyperlocal Dining",
        "market_maturity": "Mature Nationally, Fragmented/Underserved in Semi-Urban & Campus Micro-Markets",
        "operational_complexity": "High (Fleet dispatch, food temperature control, 30-min SLA enforcement, canteen order queuing)",
        "technology_requirements": "Real-time Order Dispatch Engine, Geofenced Canteen Menu App, UPI Payments",
        "regulatory_considerations": "FSSAI Food Safety Licensing, Kitchen Hygiene Inspections, University Permissions",
        "geographic_dependency": "Hyperlocal (Requires high order density within 2–4 km campus clusters)",
        "competitive_landscape": "High Nationally (Swiggy, Zomato), Low-to-Moderate in gated campuses and late-night niches",
    },
    "foodtech_restaurant": {
        "keywords": [
            "restaurant delivery", "food delivery", "cloud kitchen", "kitchens", "takeaway", "food ordering",
            "cloud kitchens", "food aggregator", "meals on demand", "ready to eat meals", "eats delivery", "dining delivery"
        ],
        "industry": "FoodTech",
        "sub_industry": "Restaurant Delivery & Cloud Kitchen Aggregation",
        "business_category": "FoodTech — Restaurant Food Aggregator & Cloud Kitchens",
        "business_model": "Two-Sided Food Delivery Marketplace",
        "product_type": "Consumer Food Ordering App & Restaurant Partner Merchant Portal",
        "target_customer": "Urban Diners, Working Professionals & Partner Restaurants",
        "economic_buyer": "Urban Food Consumers & Restaurant Owners",
        "end_user": "Diners, Restaurant Chefs, and Delivery Riders",
        "customer_segment": "Urban Professionals & Families ordering prepared restaurant meals",
        "revenue_model": "Restaurant Commission (18–25%) + Consumer Delivery Fee + In-App Ad Placements",
        "distribution_model": "Digital Search Ads, Social Media Influencer Campaigns, Restaurant Table Collateral",
        "pricing_mechanism": "per_order_take_rate",
        "default_monthly_price": 45.0,
        "market_segment": "Online Prepared Food Ordering & Delivery",
        "market_maturity": "Mature (Swiggy and Zomato duopoly in major metros)",
        "operational_complexity": "High (Peak-hour order dispatching, food packaging insulation, courier retention)",
        "technology_requirements": "Dynamic Routing Algorithm, High-Concurrency Order Queue, Kitchen Order Display (KOT)",
        "regulatory_considerations": "FSSAI Licensing, GST on Restaurant Services, Municipal Health Licenses",
        "geographic_dependency": "Urban / City Wide (High restaurant density clusters required)",
        "competitive_landscape": "Very High (Dominated nationally by Swiggy and Zomato)",
    },
    "healthtech_clinic_saas": {
        "keywords": [
            "clinic", "clinics", "doctor", "doctors", "medical practice", "patient appointment", "patient appointments",
            "appointment", "appointments", "scheduling", "clinic management", "patient follow-up", "ehr", "emr",
            "prescription", "prescriptions", "dental clinic", "polyclinic", "hospital reception", "outpatient", "healthcare practice"
        ],
        "industry": "HealthTech",
        "sub_industry": "Clinic Management Software",
        "business_category": "HealthTech — Clinic Practice Management & Scheduling",
        "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "B2B Cloud SaaS Application / Practice Management System",
        "target_customer": "Standalone Outpatient Clinics, Polyclinics & Healthcare Centers",
        "economic_buyer": "Clinic Owner, Lead Doctor, or Healthcare Practice Manager",
        "end_user": "Clinic Receptionists, Staff Doctors, and Administrative Staff (with Patient Booking Interface)",
        "customer_segment": "Private Outpatient Healthcare Practices (1–10 doctors)",
        "revenue_model": "Tiered Monthly / Annual SaaS Subscription per Clinic or Doctor",
        "distribution_model": "Inside Direct B2B Sales, Local Medical Association Demos & Telephonic Onboarding",
        "pricing_mechanism": "per_clinic_subscription",
        "default_monthly_price": 3000.0,
        "market_segment": "Digital Health & Clinic Workflow Automation",
        "market_maturity": "Growth (High transition from paper/WhatsApp to specialized SaaS)",
        "operational_complexity": "Medium (Requires doctor training, data privacy compliance, and WhatsApp API integration)",
        "technology_requirements": "Cloud SaaS, HIPAA/DISHA-compliant database, WhatsApp Business API, Web/Mobile PWA",
        "regulatory_considerations": "Digital Health Data Privacy (DISHA / NDHM / HIPAA standards), Medical record confidentiality",
        "geographic_dependency": "Hyperlocal / Regional Density (Clinics cluster by city/tier; sales motion is localized)",
        "competitive_landscape": "Moderate-High (Incumbents exist like Practo/Clinicea, but fragmented at independent clinic tier)",
    },
    "healthtech_general": {
        "keywords": [
            "telemedicine", "telehealth", "diagnostic", "diagnostics", "blood test", "blood tests", "pharmacy",
            "medicine delivery", "health app", "mental health", "wellness", "physiotherapy", "pathology", "patient care", "medical device"
        ],
        "industry": "HealthTech",
        "sub_industry": "Digital Health & Teleconsultation",
        "business_category": "HealthTech — Telemedicine & Diagnostic Services",
        "business_model": "B2C / B2B2C Hybrid Platform",
        "product_type": "Telehealth Platform & Diagnostic Booking App",
        "target_customer": "Patients, Working Professionals & Diagnostic Labs",
        "economic_buyer": "Individual Patients or Corporate Wellness Buyers",
        "end_user": "Patients seeking consultations and medical lab technicians",
        "customer_segment": "Urban Health-Conscious Consumers & Chronic Disease Patients",
        "revenue_model": "Consultation Platform Take-Rate (15–25%) + Lab Referral Fees",
        "distribution_model": "Digital Performance Marketing, Corporate Wellness Partnerships & Doctor Referrals",
        "pricing_mechanism": "per_consultation_fee",
        "default_monthly_price": 450.0,
        "market_segment": "Consumer Telehealth & Outpatient Diagnostics",
        "market_maturity": "Growth (Accelerated post-pandemic adoption)",
        "operational_complexity": "High (Doctor credential verification, lab partner logistics, cold-chain sample delivery)",
        "technology_requirements": "WebRTC Video Streaming, Electronic Prescriptions, Payment Gateway, Mobile App",
        "regulatory_considerations": "Telemedicine Practice Guidelines, Pharmacy Council & CDSCO Compliance",
        "geographic_dependency": "Regional / National (Telehealth scales nationally; diagnostic tests require city lab hubs)",
        "competitive_landscape": "High (Dominated by large aggregators like 1mg, Apollo 24/7, Practo)",
    },
    "agritech_equipment": {
        "keywords": [
            "machinery rental", "equipment rental", "farm mechanization", "rotavator rental",
            "custom hiring", "custom hiring center", "agrirent", "kisanrent", "tillage equipment rental", "combine harvester rental",
            "machinery sharing", "implement rental", "agricultural equipment rental", "tractor rental",
            "tractor hiring", "farm machinery rental", "harvester rental", "pay-per-use tractor", "hire tractor", "rent tractor",
            "renting tractors", "renting farm machinery", "renting equipment", "rent tractors", "rent farm equipment",
            "farming equipment", "farming equipment rental", "farm equipment rental", "tractor and farming equipment"
        ],
        "industry": "AgriTech",
        "sub_industry": "Farm Equipment Rental & Mechanization",
        "business_category": "AgriTech — Farm Machinery Sharing & Custom Hiring Center",
        "business_model": "B2B / P2P Agricultural Marketplace (Custom Hiring Platform)",
        "product_type": "Rural Mobile Marketplace & Agent-Assisted Booking PWA",
        "target_customer": "Smallholder Farmers & Agricultural Equipment Owners",
        "economic_buyer": "Small & Marginal Farmers needing on-demand machinery",
        "end_user": "Farmers, Tractor Operators & Village Agri-Entrepreneurs (VLEs)",
        "customer_segment": "Marginal Farmers cultivating 1–5 acres without heavy machinery ownership",
        "revenue_model": "Marketplace Commission (8–15% per fulfilled rental hour / acre)",
        "distribution_model": "Village Level Entrepreneurs (VLEs), Local Mandi Stalls & Farmer Producer Organizations (FPOs)",
        "pricing_mechanism": "per_acre_or_hour_rental",
        "default_monthly_price": 350.0,
        "market_segment": "Agricultural Mechanization & Custom Hiring Services",
        "market_maturity": "Emerging (Government subsidies driving Custom Hiring Centers; high unorganized rental)",
        "operational_complexity": "High (Machinery maintenance verification, seasonal agricultural surges, weather dependency)",
        "technology_requirements": "Vernacular Voice/SMS Booking, GPS Machinery Telematics, Offline-First Mobile App",
        "regulatory_considerations": "Motor Vehicles Act (commercial use of agricultural tractors), State Agri-Subsidies, FPO guidelines",
        "geographic_dependency": "Rural / District-Specific (Deep agrarian district density; demand peaks during Kharif/Rabi sowing)",
        "competitive_landscape": "Low-to-Moderate (Dominated by informal village middlemen; tech players like EM3/KisanKraft limited regionally)",
    },
    "agritech_machinery_sales": {
        "keywords": [
            "agricultural machinery sales", "tractor dealership", "farm machinery sales", "buy tractor", "buy harvester",
            "farm equipment dealership", "agricultural implement sales", "farm equipment distributor", "tractor sales marketplace",
            "used farm machinery sales", "buy new and used tractors", "tractor sales", "machinery sales", "equipment sales", "used tractors",
            "selling tractors", "selling agricultural machinery", "selling farm machinery",
            "dealership showroom", "tractor showroom", "machinery showroom", "certified tractors", "disc harrows", "heavy farm machinery",
            "dealership", "selling new and certified", "selling new tractors", "authorized multi-brand", "multi-brand showroom", "selling brand new"
        ],
        "industry": "AgriTech",
        "sub_industry": "Agricultural Machinery Sales & Dealership",
        "business_category": "AgriTech — Farm Machinery Sales & Dealership Marketplace",
        "business_model": "Dealership & Direct Sales Marketplace",
        "product_type": "Equipment Sales Platform & Commercial Dealer Network",
        "target_customer": "Commercial Farmers, Agri-Contractors & Farm Machinery Dealers",
        "economic_buyer": "Medium-to-Large Landholders & Agricultural Contractors",
        "end_user": "Farm Operators & Machinery Dealership Managers",
        "customer_segment": "Commercial farming enterprises purchasing tractors, implements, and heavy machinery",
        "revenue_model": "Dealership Sales Margin (6–12% per equipment unit sale)",
        "distribution_model": "Authorized Equipment Dealer Showrooms, Agronomy Expos & Regional Farm Equipment Hubs",
        "pricing_mechanism": "per_unit_sale",
        "default_monthly_price": 25000.0,
        "market_segment": "Agricultural Machinery Commercial Dealership & Distribution",
        "market_maturity": "Mature (Major OEMs like Mahindra, TAFE, John Deere; expanding digital listing marketplaces)",
        "operational_complexity": "Medium-High (PDI inspection, inventory carrying cost, commercial asset financing partnerships)",
        "technology_requirements": "Dealer Inventory Management Portal, Financing Lead Workflow & Escrow Vehicle Inspection",
        "regulatory_considerations": "Commercial Motor Vehicle Registration, Tractor Subsidies (DBT portal), GST on Agricultural Implements",
        "geographic_dependency": "Regional Commercial Hubs & Agricultural District Showrooms",
        "competitive_landscape": "Moderate-High (Authorized OEM tractor dealerships, regional pre-owned machinery brokers)",
    },
    "media_streaming": {
        "keywords": [
            "streaming", "stream", "video on demand", "vod", "netflix", "ott", "entertainment", "music streaming",
            "podcast", "podcasts", "audio streaming", "content subscription", "digital media", "episodes", "movies",
            "shows", "series", "video streaming", "audio app", "creator content", "watch videos"
        ],
        "industry": "Media and Entertainment",
        "sub_industry": "Subscription Streaming & Digital OTT Media",
        "business_category": "Media & Entertainment — Subscription Video/Audio On-Demand (SVOD)",
        "business_model": "B2C Subscription Media (SVOD / Audio Streaming)",
        "product_type": "Multi-Device Streaming App (Web, Mobile, Smart TV)",
        "target_customer": "Digital Entertainment Consumers, Cinephiles & Commuting Listeners",
        "economic_buyer": "Household Entertainment Subscriber / Individual Viewer",
        "end_user": "Streaming Viewers, Content Creators, and Audio Listeners",
        "customer_segment": "Broadband Urban Households & Mobile Video Consumers",
        "revenue_model": "Monthly Recurring Subscription (₹199–₹799/month per account)",
        "distribution_model": "App Store Feature Placements, Telecom Carrier Bundling, YouTube/Meta Trailers, Influencer Word-of-Mouth",
        "pricing_mechanism": "per_subscriber_monthly_fee",
        "default_monthly_price": 299.0,
        "market_segment": "Over-The-Top (OTT) Streaming Media & Digital Content",
        "market_maturity": "Mature with High Competition (Netflix, Prime, Disney+ Hotstar, Spotify)",
        "operational_complexity": "High (Content licensing rights, video transcoding, multi-CDN bandwidth, DRM copyright protection)",
        "technology_requirements": "Adaptive Bitrate Video Player (HLS/DASH), CDN Edge Caching, DRM Key Servers (Widevine/FairPlay)",
        "regulatory_considerations": "Information Technology (Intermediary Guidelines and Digital Media Ethics Code) Rules, Censorship & Content Classification",
        "geographic_dependency": "National / Global (Zero physical footprint; high cloud CDN traffic)",
        "competitive_landscape": "Very High (Dominated by global tech giants: Netflix, Amazon Prime, Spotify, YouTube)",
    },
    "edtech_coding": {
        "keywords": [
            "coding", "programming", "bootcamp", "bootcamps", "coding tutor", "programming tutor",
            "coding courses", "programming course", "dsa course", "learn to code", "ai tutor",
            "edtech", "technical upskilling", "interview prep", "python course", "software training",
            "developer education", "online learning platform", "computer science student"
        ],
        "industry": "EdTech",
        "sub_industry": "Developer Education & AI Tutoring Bootcamp",
        "business_category": "EdTech — AI-Powered Technical Education & Upskilling",
        "business_model": "B2C / B2B SaaS & Subscription Education",
        "product_type": "Interactive In-Browser IDE & AI Mentorship Platform",
        "target_customer": "Aspiring Developers, Computer Science Students & Career Switchers",
        "economic_buyer": "Job Seekers, College Students, Parents, or Enterprise L&D Departments",
        "end_user": "Learners, Job Candidates & Engineering Mentors",
        "customer_segment": "Engineering Students & Junior Developers seeking Tier-1 Tech Employment",
        "revenue_model": "Monthly SaaS Subscription (₹999–₹2,499) or Cohort Course Fee (₹15,000–₹45,000)",
        "distribution_model": "Developer Communities (Discord, Reddit, GitHub), Tech Influencer YouTube, Campus Hackathons",
        "pricing_mechanism": "per_student_subscription",
        "default_monthly_price": 1499.0,
        "market_segment": "Technical Skills Training & Job-Ready Upskilling",
        "market_maturity": "Mature in generic tutorials; Emerging in personalized AI-guided 1-on-1 code mentorship",
        "operational_complexity": "Medium (Curriculum updates, AI server runtime orchestration, mock interview scheduling)",
        "technology_requirements": "Sandboxed Cloud Containers (Docker), LLM Code Analysis Engine, Web IDE, Video Review",
        "regulatory_considerations": "UGC / AICTE higher ed compliance (if issuing certified diplomas), Consumer protection guidelines",
        "geographic_dependency": "Global / National (Zero physical boundary; marketing targets collegiate tech hubs)",
        "competitive_landscape": "High (LeetCode, Coursera, Scaler, CodeChef, free YouTube resources)",
    },
    "fintech_payments": {
        "keywords": [
            "payment", "payments", "upi", "invoicing", "invoice", "khata", "merchant payment", "merchant payments",
            "working capital", "pos", "lending", "neobank", "gateway", "reconciliation", "credit", "fintech", "billing", "ledger"
        ],
        "industry": "FinTech",
        "sub_industry": "Merchant Payments & Financial Workflow",
        "business_category": "FinTech — Small Business Payment Management & Ledger",
        "business_model": "B2B SaaS / Transaction Take-Rate Hybrid",
        "product_type": "Mobile Merchant Ledger, UPI Soundbox & Web Invoicing Suite",
        "target_customer": "Retail Shop Owners, Micro-Merchants & Small Enterprises",
        "economic_buyer": "Shopkeeper, Retailer, or Small Business Owner",
        "end_user": "Store Owners, Cashiers, Billing Clerks & Retail Customers",
        "customer_segment": "Small Retail Merchants conducting ₹50k–₹5L monthly transaction turnover",
        "revenue_model": "Payment Processing Take-Rate (0.3–1.8%) + Premium Analytics / Invoice SaaS (₹499/mo)",
        "distribution_model": "Ground Field Force Merchant Acquisition, QR Kit Distribution & Wholesale Market Outreach",
        "pricing_mechanism": "per_transaction_and_saas",
        "default_monthly_price": 500.0,
        "market_segment": "Digital Merchant Payments & MSME Credit Enablement",
        "market_maturity": "Growth (High UPI adoption, expanding into credit underwriting and bookkeeping)",
        "operational_complexity": "High (Bank sponsor integration, fraud monitoring, KYC compliance, settlement reconciliation)",
        "technology_requirements": "NPCI UPI 2.0 Integration, PCI-DSS Certified Infrastructure, Real-Time Webhook Engine",
        "regulatory_considerations": "RBI Payment Aggregator / Payment Gateway Guidelines, AML/KYC Norms, Data Localization",
        "geographic_dependency": "National with Hyperlocal Merchant Distribution Ground Teams",
        "competitive_landscape": "High (PhonePe Business, Paytm, BharatPe, Khatabook, Razorpay)",
    },
    "retailtech_inventory": {
        "keywords": [
            "inventory", "inventory forecasting", "stock prediction", "stockout", "stockouts", "retail erp",
            "purchase order", "purchase orders", "kirana", "kirana store", "kirana chain", "supermarket erp",
            "retailtech", "supermarket software", "retail billing", "demand planning", "supply chain forecasting"
        ],
        "industry": "RetailTech",
        "sub_industry": "Retail Inventory Forecasting & Demand Planning",
        "business_category": "RetailTech — Predictive Retail Inventory & Demand Planning",
        "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "Cloud Analytics Dashboard & Automated Purchasing Platform",
        "target_customer": "Independent Supermarkets, Retail Chains & Kirana Retailers",
        "economic_buyer": "Retail Store Owner, VP of Merchandising, or Inventory Manager",
        "end_user": "Store Managers, Procurement Officers & Warehouse Staff",
        "customer_segment": "Mid-Sized Retail Supermarkets managing 2,000–15,000 SKUs",
        "revenue_model": "Monthly SaaS Subscription per Store (₹2,500–₹8,000/mo depending on SKU volume)",
        "distribution_model": "B2B Direct Sales, Retail POS Integrations (Petpooja, Vyapar), Retail Association Expos",
        "pricing_mechanism": "per_store_subscription",
        "default_monthly_price": 3500.0,
        "market_segment": "Retail Operations Software & Supply Chain Forecasting",
        "market_maturity": "Growth (Independent retail shifting from reactive registers to proactive demand algorithms)",
        "operational_complexity": "Medium (POS database connector setup, catalog normalization, barcode sync)",
        "technology_requirements": "Time-Series Forecasting Models, Cloud Database, REST API Connectors to Legacy POS",
        "regulatory_considerations": "Commercial Data Privacy, GST Compliant Invoice Data Standards",
        "geographic_dependency": "Regional Commercial Hubs (Scales nationally via remote POS plugins)",
        "competitive_landscape": "Moderate (Legacy ERPs like Tally/Marg are passive; active AI predictors are emerging)",
    },
    "ecommerce_d2c": {
        "keywords": [
            "d2c", "ecommerce", "e-commerce", "sustainable products", "consumer brand", "bamboo",
            "zero waste", "online store", "shopify", "direct to consumer", "eco-friendly", "eco-friendly goods",
            "organic products", "home goods", "kitchenware", "consumer goods", "retail products", "lifestyle brand"
        ],
        "industry": "E-commerce",
        "sub_industry": "D2C Sustainable Consumer Products",
        "business_category": "E-commerce — Direct-to-Consumer Sustainable Goods",
        "business_model": "D2C (Direct-to-Consumer) E-commerce",
        "product_type": "Direct-to-Consumer E-commerce Webstore & Mobile Shopping Experience",
        "target_customer": "Eco-Conscious Urban Consumers, Millennials & Young Households",
        "economic_buyer": "Individual Shoppers & Household Decision Makers",
        "end_user": "Household Consumers seeking eco-friendly alternatives",
        "customer_segment": "Urban Middle & Upper-Middle Class Consumers interested in sustainability",
        "revenue_model": "Product Sales Margin (Gross margin 45–65% over landed manufacturing cost)",
        "distribution_model": "D2C Brand Website, Instagram/Meta Ads, Amazon Brand Central, Quick-Commerce Listings",
        "pricing_mechanism": "per_unit_product_sale",
        "default_monthly_price": 850.0,
        "market_segment": "Sustainable Home Goods & Clean Living Products",
        "market_maturity": "Growth (Increasing consumer willingness to pay a premium for verified sustainable products)",
        "operational_complexity": "High (Contract manufacturing, inventory storage, packaging design, 3PL returns management)",
        "technology_requirements": "Headless E-commerce (Shopify/Next.js), 3PL Logistics API, Meta Conversion API, Payment Gateway",
        "regulatory_considerations": "Legal Metrology Act (packaging disclosures), Consumer Protection (E-Commerce) Rules, Green Claims Guidelines",
        "geographic_dependency": "National Shipping (Pan-India delivery via 3PL aggregators like Shiprocket/Delhivery)",
        "competitive_landscape": "High (Fragmented D2C brands, generic Amazon marketplace sellers, lifestyle brands)",
    },
    "manufacturing_industrial": {
        "keywords": [
            "manufacturing", "cnc", "industrial iot", "machining", "automotive parts", "automotive",
            "factory", "precision engineering", "industrial component", "industrial components",
            "hardware production", "smart factory", "heavy manufacturing", "industrial plants"
        ],
        "industry": "Manufacturing",
        "sub_industry": "Smart Industrial Precision Components",
        "business_category": "Manufacturing — Industrial Components & Smart Factory Hardware",
        "business_model": "B2B Manufacturing",
        "product_type": "Physical Precision Engineered Hardware & Connected IoT Gateway",
        "target_customer": "Tier-1 Automotive Suppliers, Heavy Equipment Manufacturers & Industrial Plants",
        "economic_buyer": "Chief Procurement Officer, Plant Head, or VP of Supply Chain",
        "end_user": "Plant Engineers, Assembly Line Technicians & Quality Assurance Inspectors",
        "customer_segment": "Mid-to-Large Manufacturing Plants requiring precision machined tolerances",
        "revenue_model": "Wholesale Batch Component Purchase Orders + Annual IoT Maintenance SLA",
        "distribution_model": "Direct Industrial B2B Sales, Industrial Cluster Representatives & Tender Bidding",
        "pricing_mechanism": "per_production_batch",
        "default_monthly_price": 75000.0,
        "market_segment": "Advanced Manufacturing & Industrial Component Fabrication",
        "market_maturity": "Mature for conventional machining; High Growth for Industry 4.0 IoT connected parts",
        "operational_complexity": "Very High (Precision machine tooling, raw material alloy procurement, ISO 9001 quality audits)",
        "technology_requirements": "CNC Machining Centers, CAD/CAM Tooling, Industrial Edge Gateways, Factory ERP",
        "regulatory_considerations": "Factories Act, Industrial Safety Standards (OSHA), Pollution Control Board Clearance, ISO 9001/IATF 16949",
        "geographic_dependency": "Industrial Corridor Clustered (Located in manufacturing belts: Pune, Chennai, Manesar, Coimbatore)",
        "competitive_landscape": "High (Established legacy machine shops, global component suppliers)",
    },
    "cleantech_solar": {
        "keywords": [
            "solar", "rooftop solar", "cleantech", "renewable energy", "net metering",
            "photovoltaic", "solar panel", "solar panels", "clean energy", "green energy", "solar maintenance", "solar installation", "carbon reduction"
        ],
        "industry": "CleanTech",
        "sub_industry": "Rooftop Solar & Distributed Clean Energy",
        "business_category": "CleanTech — Commercial & Residential Rooftop Solar Solutions",
        "business_model": "Project EPC (Engineering, Procurement, Construction) + O&M Services",
        "product_type": "Turnkey Solar PV Installation & IoT Generation Monitoring App",
        "target_customer": "Commercial Building Owners, SME Factory Owners & Gated Residential Communities",
        "economic_buyer": "Building Owner, Facilities Director, or Industrial Managing Director",
        "end_user": "Facility Operations Engineers, Energy Managers & Commercial Tenants",
        "customer_segment": "Commercial Enterprises with high daytime electricity consumption (>₹50k monthly DISCOM bill)",
        "revenue_model": "Turnkey EPC Installation Fee (₹45k–₹65k per kW installed) + Annual O&M Contract (₹1,200/kW/yr)",
        "distribution_model": "Commercial Real Estate Energy Audits, Rooftop Satellite Surveys, Industrial Area Channel Partners",
        "pricing_mechanism": "per_kw_installed_and_maintenance",
        "default_monthly_price": 25000.0,
        "market_segment": "Distributed Solar PV & Energy Management",
        "market_maturity": "High Growth (Government subsidies, high commercial tariffs, corporate ESG commitments)",
        "operational_complexity": "High (DISCOM grid interconnect permissions, structural rooftop engineering, high-voltage safety)",
        "technology_requirements": "Solar Inverter IoT Monitoring, String Sizing Tools, Net-Metering Bidirectional Inverters",
        "regulatory_considerations": "State Electricity Regulatory Commission (SERC) Net-Metering Policies, CEA Grid Standards, MNRE Certification",
        "geographic_dependency": "Regional / State-Specific (Solar irradiance, DISCOM grid approval speed, state solar subsidies)",
        "competitive_landscape": "High (Tata Power Solar, Havells, local EPC contractors, solar aggregator startups)",
    },
    "logistics_delivery": {
        "keywords": [
            "logistics", "last mile", "courier", "couriers", "route optimization", "fleet management",
            "dispatch", "warehouse", "freight", "cargo", "electric delivery", "ev fleet", "fleet", "deliveries"
        ],
        "industry": "Logistics",
        "sub_industry": "Last-Mile Delivery & Route Optimization",
        "business_category": "Logistics — Electric Last-Mile Fleet & Route Optimization",
        "business_model": "B2B SaaS / Dedicated Fleet as a Service (FaaS)",
        "product_type": "Driver Route Navigation App & Dispatcher Web Management Console",
        "target_customer": "E-commerce Platforms, Quick-Commerce Dark Stores & Local Courier Hubs",
        "economic_buyer": "Head of Logistics, VP of Supply Chain, or Operations Manager",
        "end_user": "Fleet Drivers, Dispatchers & Warehouse Operations Managers",
        "customer_segment": "Retail and Logistics Fleets operating 20–250 two-wheelers in urban centers",
        "revenue_model": "Monthly SaaS Subscription per Active Vehicle (₹499–₹1,200) or Per-Delivery Surcharge (₹8–₹15)",
        "distribution_model": "Direct B2B Sales to E-commerce Hubs, 3PL Partner Integrations & EV Fleet Leasing Bundles",
        "pricing_mechanism": "per_driver_or_delivery_fee",
        "default_monthly_price": 2500.0,
        "market_segment": "Last-Mile Delivery Logistics & Telematics",
        "market_maturity": "High Growth (Driven by quick-commerce expansion and EV mandate transitions)",
        "operational_complexity": "High (Driver churn, battery charging infrastructure, live SLA tracking)",
        "technology_requirements": "Real-Time GPS Tracking, Vehicle Routing Problem (VRP) Algorithms, Driver Mobile App",
        "regulatory_considerations": "Motor Vehicle Aggregator Guidelines, Commercial EV Safety Norms, Gig Worker Social Security Regulations",
        "geographic_dependency": "Metro & Tier-1/2 Hubs (High delivery parcel volume required for network density)",
        "competitive_landscape": "High (Delhivery, Shadowfax, Porter, localized last-mile contractors)",
    },
    "realestate_proptech": {
        "keywords": [
            "real estate", "proptech", "property management", "tenant", "tenants", "rental agreement",
            "rent collection", "apartment", "apartments", "gated community", "society management", "landlord", "landlords",
            "property portal", "real estate marketplace", "housing", "brokerage"
        ],
        "industry": "Real Estate",
        "sub_industry": "Digital Property Management & Rental Workflow",
        "business_category": "Real Estate — Digital Property Management & Tenancy Platform",
        "business_model": "B2B / B2C SaaS & Payment Processing",
        "product_type": "Tenant & Landlord Mobile App with Web Administration Console",
        "target_customer": "Residential Landlords, Gated Community Resident Welfare Associations (RWAs) & Property Managers",
        "economic_buyer": "Landlord, RWA President/Treasurer, or Commercial Property Asset Manager",
        "end_user": "Tenants, Security Guards, Facility Maintenance Staff & Landlords",
        "customer_segment": "Gated Societies (100–1,500 units) and Independent Multi-Unit Landlords",
        "revenue_model": "Monthly Subscription per Unit (₹30–₹75/unit/mo) + Rent Payment Gateway Fee (1–1.5%)",
        "distribution_model": "RWA Society Committee Presentations, Builder Channel Partnerships & Hyperlocal Society Seminars",
        "pricing_mechanism": "per_managed_unit_subscription",
        "default_monthly_price": 4500.0,
        "market_segment": "Residential PropTech & Community Living Operations",
        "market_maturity": "Growth (Rapid adoption of society apps in Tier 1/2 cities; high fragmentation in standalone buildings)",
        "operational_complexity": "Medium (Society committee decision cycles, guard training, payment gateway reconciliation)",
        "technology_requirements": "Visitor Gatekeeper App, Recurring Invoicing Engine, Automated Maintenance Ticketing",
        "regulatory_considerations": "Apartment Ownership Acts, State RERA Guidelines, Personal Data Protection (resident entry logs)",
        "geographic_dependency": "Metro & High-Density Tier-1/2 Cities (Requires apartment cluster density)",
        "competitive_landscape": "High in Metros (MyGate, NoBrokerHood, Adda), Moderate in Tier 2 cities",
    },
    "traveltech_tours": {
        "keywords": [
            "travel", "tour", "tours", "tourist", "tourists", "tourism", "walking tour", "heritage tour",
            "travel marketplace", "guide", "guides", "hospitality", "local experiences", "trip booking", "excursion"
        ],
        "industry": "Travel and Hospitality",
        "sub_industry": "Experiential Travel & Local Tour Marketplace",
        "business_category": "Travel and Hospitality — Curated Local Experiences & Heritage Tours",
        "business_model": "Two-Sided Commission Marketplace",
        "product_type": "Mobile Tour Discovery App & Tour Operator Scheduling Portal",
        "target_customer": "International & Domestic Leisure Travelers seeking authentic cultural immersion",
        "economic_buyer": "Independent Leisure Traveler or Small Traveling Group",
        "end_user": "Tourists, Local Storytellers, Certified Guides & Experience Hosts",
        "customer_segment": "Free Independent Travelers (FITs) and Cultural Heritage Enthusiasts",
        "revenue_model": "Marketplace Commission (15–25% per confirmed tour reservation)",
        "distribution_model": "Travel Blog SEO, Instagram Cultural Content, Boutique Hotel Concierge Desks, OTA Syndication",
        "pricing_mechanism": "per_booking_commission",
        "default_monthly_price": 500.0,
        "market_segment": "Tours, Activities & In-Destination Experiences",
        "market_maturity": "Emerging in Regional India (High unorganized guide market; shift toward digital booking)",
        "operational_complexity": "Medium (Guide background verification, weather cancellations, customer support)",
        "technology_requirements": "Booking Calendar with Instant Confirmation, Multi-Currency Payment Gateway, Review Verification",
        "regulatory_considerations": "Ministry of Tourism Certified Guide Guidelines, Local Heritage Site Permissions, Tourist Safety Norms",
        "geographic_dependency": "Destination Specific (High heritage tourism volume: Jaipur, Agra, Kochi, Varanasi, Goa)",
        "competitive_landscape": "Moderate-High (Global OTAs like Viator/GetYourGuide focus on generic tours; local niche curators emerging)",
    },
    "cybersecurity_compliance": {
        "keywords": [
            "cybersecurity", "security", "soc2", "iso27001", "compliance", "vulnerability", "cloud security",
            "penetration testing", "pen test", "cspm", "infosec", "audit", "hipaa compliance", "gdpr", "data security"
        ],
        "industry": "Cybersecurity",
        "sub_industry": "Cloud Security Posture & Compliance Automation",
        "business_category": "Cybersecurity — Automated Compliance & Cloud Security Posture",
        "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "Continuous Cloud Security Monitoring Dashboard & Audit Evidence Collector",
        "target_customer": "B2B SaaS Startups, FinTechs & High-Growth Digital Enterprises",
        "economic_buyer": "Chief Information Security Officer (CISO), VP of Engineering, or Chief Technology Officer (CTO)",
        "end_user": "DevSecOps Engineers, Security Compliance Officers & Cloud Architects",
        "customer_segment": "B2B Startups preparing for enterprise vendor risk assessments",
        "revenue_model": "Annual SaaS Subscription based on Company Employee Headcount ($3,500–$15,000 / year)",
        "distribution_model": "Venture Capital Portfolio Partnerships, Auditor Referral Networks, Product-Led Free Cloud Scans",
        "pricing_mechanism": "annual_saas_license",
        "default_monthly_price": 35000.0,
        "market_segment": "Governance, Risk and Compliance (GRC) Automation & Cloud Security",
        "market_maturity": "High Growth (Global mandate for vendor security audits; enterprise procurement requirement)",
        "operational_complexity": "Medium (Continuous auditor workflow integration, cloud API connector maintenance)",
        "technology_requirements": "Cloud Read-Only API Connectors (AWS/GCP/Azure), Evidence Snapshot Engine, Continuous Vulnerability Scanner",
        "regulatory_considerations": "SOC 2 Type II, ISO/IEC 27001, GDPR, Indian Digital Personal Data Protection (DPDP) Act",
        "geographic_dependency": "Global (B2B SaaS exports to US/EU markets drive compliance demand)",
        "competitive_landscape": "High (Vanta, Drata, Sprinto, Scrut Automation)",
    },
    "professional_services_home": {
        "keywords": [
            "home services", "plumbing", "electrician", "appliance repair", "cleaning", "handyman",
            "carpentry", "maintenance services", "technician", "ac repair", "repair service", "home maintenance"
        ],
        "industry": "Professional Services",
        "sub_industry": "On-Demand Home Services & Appliance Repair",
        "business_category": "Professional Services — On-Demand Home Appliance Repair & Maintenance",
        "business_model": "Managed Marketplace / Platform Take-Rate",
        "product_type": "Consumer Service Booking App & Technician Partner Work Dispatch App",
        "target_customer": "Urban Middle-Class Households & Residential Property Tenants",
        "economic_buyer": "Household Decision Maker or Apartment Resident",
        "end_user": "Homeowners, Apartment Tenants, and Verified Service Technicians",
        "customer_segment": "Dual-Income Urban Households seeking reliable, background-checked service technicians",
        "revenue_model": "Platform Take-Rate (18–25% per completed service job) + Standard Inspection Fees",
        "distribution_model": "Google Local Services Search Ads, Apartment Society Lift Banners, Word-of-Mouth Word Loops",
        "pricing_mechanism": "per_job_commission",
        "default_monthly_price": 250.0,
        "market_segment": "Urban Local Services & Home Maintenance",
        "market_maturity": "Growth (High transition from informal unorganized contractors to organized apps in Tier 2 cities)",
        "operational_complexity": "High (Technician background verification, standardized toolkits, job warranty fulfillment)",
        "technology_requirements": "Dynamic Technician Dispatch Algorithm, In-App Part Price Estimator, Customer Rating System",
        "regulatory_considerations": "Municipal Trade Licenses, Consumer Protection (E-Commerce) Rules, Electrician Licensing Verification",
        "geographic_dependency": "City / Ward Specific (Requires technician density within 5 km to fulfill 60-minute dispatch)",
        "competitive_landscape": "High in Metros (Urban Company), Fragmented with Low Tech Competition in Tier 2/3 Cities",
    },
    "consulting_services": {
        "keywords": [
            "consulting", "consultancy", "advisory", "management consulting", "strategy consultant",
            "technical consulting", "business advisory", "legal advisory", "accounting advisory", "financial consulting", "expert network"
        ],
        "industry": "Professional Services",
        "sub_industry": "Specialized Consulting & Business Advisory",
        "business_category": "Professional Services — Management, Technical & Strategic Consulting",
        "business_model": "B2B Professional Services / Retainer & Project Billing",
        "product_type": "B2B Expert Advisory, Strategic Audits & Client Delivery Retainers",
        "target_customer": "Mid-Sized Enterprises, Fast-Growing Startups & Corporate Business Units",
        "economic_buyer": "Chief Executive Officer (CEO), Managing Director, or VP of Strategy",
        "end_user": "Corporate Executive Teams & Department Operations Leads",
        "customer_segment": "Corporate Enterprises requiring specialized domain expertise without full-time executive hires",
        "revenue_model": "Project Milestone Fees (₹1.5L–₹10L/project) or Monthly Advisory Retainers (₹50k–₹2.5L/mo)",
        "distribution_model": "Founder Network Referrals, Thought Leadership (LinkedIn/Conferences), Direct Executive Outreach",
        "pricing_mechanism": "per_project_or_monthly_retainer",
        "default_monthly_price": 75000.0,
        "market_segment": "Corporate Consulting & Strategic Advisory Services",
        "market_maturity": "Mature with High Fragmentation",
        "operational_complexity": "Medium-High (Senior consultant bandwidth allocation, proposal scoping, deliverable quality control)",
        "technology_requirements": "Client Collaboration Portals, Knowledge Base Systems, Secure Document Sharing, Invoicing Tools",
        "regulatory_considerations": "Professional Indemnity Insurance, Non-Disclosure Agreements (NDAs), Conflict of Interest Disclosures",
        "geographic_dependency": "Regional Commercial Hubs with Remote Capability",
        "competitive_landscape": "High (Tier-1 management consultancies at top end; thousands of independent boutique practices)",
    },
    "hardware_iot": {
        "keywords": [
            "hardware", "iot", "internet of things", "sensor", "sensors", "embedded system", "smart device",
            "telematics device", "microcontroller", "circuit board", "pcb", "firmware", "connected device", "smart meter", "asset tracker"
        ],
        "industry": "Hardware and IoT",
        "sub_industry": "Connected Smart Devices & Industrial Telematics",
        "business_category": "Hardware & IoT — Smart Telemetry & Connected Edge Devices",
        "business_model": "Hardware Sale + Recurring Cloud Telematics SaaS Hybrid",
        "product_type": "Physical IoT Edge Hardware Device & Companion Cloud Monitoring Portal",
        "target_customer": "Industrial Fleet Operators, Asset Managers & Smart Facility Supervisors",
        "economic_buyer": "Chief Technology Officer (CTO), Head of IoT/Operations, or Maintenance Director",
        "end_user": "Field Engineers, Maintenance Technicians, and Fleet Supervisors",
        "customer_segment": "Commercial & Industrial Operators needing real-time condition monitoring of remote physical assets",
        "revenue_model": "Upfront Device Hardware Sale (₹3,500–₹12,000/unit) + Monthly Cloud Telemetry Subscription (₹250–₹750/device/mo)",
        "distribution_model": "B2B Direct Enterprise Sales, Hardware System Integrators, Industrial Channel Distributors",
        "pricing_mechanism": "hardware_unit_plus_monthly_saas",
        "default_monthly_price": 5000.0,
        "market_segment": "Industrial IoT & Smart Device Telemetry",
        "market_maturity": "Growth (Accelerated industrial adoption of predictive telemetry and tracking)",
        "operational_complexity": "Very High (Component supply chain lead times, PCB fabrication, embedded firmware bugs, RMA repairs)",
        "technology_requirements": "Cellular/LoRaWAN/BLE Hardware Modules, Embedded C/C++ Firmware, MQTT Broker, Cloud Time-Series DB",
        "regulatory_considerations": "WPC / ETA Certification, BIS Hardware Approvals, CE / FCC Standards, RoHS Environmental Directives",
        "geographic_dependency": "Global / National Distribution with Regional Field Support",
        "competitive_landscape": "Moderate-High (Incumbent industrial sensor makers, nimble IoT startups)",
    },
    "ad_supported_apps": {
        "keywords": [
            "free app", "ad-supported", "advertising-supported", "monetize ads", "admob", "adsense", "in-app ads",
            "banner ads", "native ads", "rewarded video", "free utility", "viral app", "social app", "hypercasual",
            "advertising", "advertisement", "ad network", "in-app advertising", "video advertising", "banner networks",
            "monetized through ads", "scanner", "utility app", "utility application", "mobile utility"
        ],
        "industry": "Consumer Applications",
        "sub_industry": "Ad-Supported Consumer Digital Platform",
        "business_category": "Consumer Apps — Advertising-Monetized Mobile & Web Platform",
        "business_model": "Ad-Supported Freemium / Monetized Traffic",
        "product_type": "Free Consumer Mobile Application / Web Platform",
        "target_customer": "Mass Consumer Users & Digital Brand Advertisers",
        "economic_buyer": "Programmatic Ad Networks, Brand Advertisers & Sponsors",
        "end_user": "Daily Active App Users & Community Members",
        "customer_segment": "Smart Phone Consumers seeking free utility, content, or entertainment",
        "revenue_model": "Programmatic Ad Impressions (eCPM: ₹80–₹350 per 1,000 impressions) + Sponsored Brand Placements",
        "distribution_model": "Organic App Store Optimization (ASO), TikTok/Instagram Virality, Referral Loops",
        "pricing_mechanism": "per_thousand_ad_impressions_ecpm",
        "default_monthly_price": 150.0,
        "market_segment": "Mobile Advertising & Free Digital Platforms",
        "market_maturity": "Mature (High smartphone penetration, intense competition for user screen time)",
        "operational_complexity": "Medium (Ad mediation optimization, fraud traffic prevention, user retention maximization)",
        "technology_requirements": "Ad Mediation SDKs (AppLovin, AdMob, Unity Ads), Analytics Event Bus, Low-Latency CDN",
        "regulatory_considerations": "Children's Online Privacy Protection (COPPA), Data Protection and Privacy Guidelines, Platform Advertising Policies",
        "geographic_dependency": "Global / Digital (High volume required for meaningful advertising revenue)",
        "competitive_landscape": "Very High (Millions of apps competing for user attention)",
    },
    "restaurant_marketplace": {
        "keywords": [
            "restaurant booking", "table booking", "table reservation", "dining discovery", "restaurant pos",
            "dining discount", "dine in", "restaurant software", "table management", "guest management",
            "restaurant guide", "dining table", "reservation platform", "culinary", "microbreweries", "fine dining",
            "restaurant discount", "dining", "culinary bill discount", "table reserve"
        ],
        "industry": "Travel and Hospitality",
        "sub_industry": "Restaurant Discovery & Table Reservation Platform",
        "business_category": "Hospitality — Restaurant Discovery & Dining Table Reservation",
        "business_model": "B2B2C Hospitality Marketplace & Restaurant SaaS",
        "product_type": "Consumer Table Booking App & Restaurant Table Management Console",
        "target_customer": "Urban Diners, Foodies, Restaurant Owners & General Managers",
        "economic_buyer": "Restaurant Owner or Food & Beverage Director",
        "end_user": "Restaurant Hostesses, Waitstaff, and Dining Guests",
        "customer_segment": "Premium & Casual Dining Restaurants seeking to fill off-peak tables and manage guest queues",
        "revenue_model": "Cover Fee per Seated Diner (₹25–₹75/seated guest) + Monthly Restaurant Table Management SaaS (₹2,500/mo)",
        "distribution_model": "Direct Field Sales to Restaurant Owners, Culinary Food Influencers, In-Restaurant QR Collateral",
        "pricing_mechanism": "per_seated_diner_and_saas",
        "default_monthly_price": 3500.0,
        "market_segment": "Dine-In Hospitality & Restaurant Tech",
        "market_maturity": "Growth in Tier 1/2 Cities (High dining out frequency among urban professionals)",
        "operational_complexity": "Medium-High (Real-time table synchronization, no-show guest penalties, restaurant staff turnover)",
        "technology_requirements": "Real-Time Table Inventory Engine, SMS/WhatsApp Booking Confirmations, Waitlist Queue App",
        "regulatory_considerations": "FSSAI Hygiene Guidelines, Municipal Dining Licensing, Service Charge and Consumer Protection Norms",
        "geographic_dependency": "Hyperlocal Dining Clusters (Requires 40+ premier restaurants in an urban dining zone)",
        "competitive_landscape": "Moderate-High (Dineout/Swiggy SteppinOut, Zomato Gold Dining, EazyDiner, OpenTable globally)",
    },
    "biotech_diagnostics": {
        "keywords": [
            "biotech", "molecular diagnostic", "pathogen", "rna", "dna", "assay", "assays", "reagents",
            "clinical lab", "lab test", "genomics", "bioinformatics", "in vitro", "diagnostics assay",
            "biotech diagnostic-kit licensing", "diagnostic-kit licensing", "biotech diagnostic",
            "diagnostic-kit", "diagnostic kit licensing", "diagnostic kit", "biotech licensing"
        ],
        "industry": "Biotechnology",
        "sub_industry": "Molecular Diagnostics & Rapid Assays",
        "business_category": "Biotechnology — Molecular Pathogen Testing & Diagnostics",
        "business_model": "Proprietary IP Licensing & Diagnostic Reagent Kit Supply",
        "product_type": "Molecular Diagnostic Kit & Automated Rapid Reader Hardware",
        "target_customer": "Diagnostic Laboratory Chains, Hospitals & Infectious Disease Research Centers",
        "economic_buyer": "Laboratory Director, Chief Pathologist, or Hospital Procurement Committee",
        "end_user": "Clinical Pathologists, Molecular Lab Technicians & Microbiologists",
        "customer_segment": "Clinical Pathology Reference Labs running 1,000+ monthly diagnostic tests",
        "revenue_model": "Diagnostic Assay Kit Reagent Consumables (₹350–₹1,200 per test kit) + Instrument Placement Fee",
        "distribution_model": "Medical Distributor Networks, Clinical Conference Presentations, Key Opinion Leader (KOL) Trials",
        "pricing_mechanism": "per_diagnostic_kit_sale",
        "default_monthly_price": 45000.0,
        "market_segment": "In Vitro Diagnostics (IVD) & Molecular Testing",
        "market_maturity": "High Growth (Post-pandemic clinical prioritization of rapid decentralized molecular testing)",
        "operational_complexity": "Extremely High (ISO 13485 cleanroom manufacturing, cold-chain enzyme logistics, clinical sensitivity trials)",
        "technology_requirements": "Microfluidic Cartridges, Lyophilized Reagent Chemistry, Optical Fluorescence Reader, LIMS Integration",
        "regulatory_considerations": "Central Drugs Standard Control Organization (CDSCO) Class B/C Medical Device Registration, ICMR Validation Trials",
        "geographic_dependency": "National / Global (Centralized specialized manufacturing with distributed lab deployment)",
        "competitive_landscape": "High (Multinational diagnostics giants like Abbott, Roche, bioMérieux, Molbio Diagnostics)",
    },
}

# Broad categories are intentionally kept generic.  They prevent unrelated
# fallbacks (for example, a game being labelled as an online shop) while still
# asking for review where product detail is insufficient.
CATEGORY_TAXONOMY.update({
    "fintech_expense_saas": {
        "keywords": [
            "expense management", "expense tracking", "cash-flow analytics", "cash flow analytics",
            "expense software", "freelancer expenses", "spend management", "receipt tracking",
            "freelancer", "freelancers", "expense saas", "expense tracking saas", "cash-flow saas",
            "receipt tracking software", "business expenses", "expense tool",
            "ai-powered expense", "ai-powered expense management saas", "ai expense",
            "expense management saas", "ai-powered expense management"
        ],
        "industry": "FinTech", "sub_industry": "Expense Management & Cash-Flow Analytics Software",
        "business_category": "FinTech — Small Business Financial Operations Software", "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "Expense Management and Cash-Flow Analytics Platform", "target_customer": "Freelancers and Small Businesses",
        "economic_buyer": "Business Owner or Finance Manager", "end_user": "Freelancers, Bookkeepers and Finance Teams",
        "customer_segment": "Small businesses needing clearer expense and cash-flow visibility", "revenue_model": "Monthly or Annual Software Subscription",
        "distribution_model": "Direct digital acquisition, accountant referrals and small-business partnerships", "pricing_mechanism": "per_company_subscription",
        "default_monthly_price": 1200.0, "market_segment": "Small Business Financial Management Software", "market_maturity": "Growing",
        "operational_complexity": "Medium", "technology_requirements": "Secure cloud application, accounting integrations and data privacy controls",
        "regulatory_considerations": "Data protection, accounting disclosure and tax record requirements", "geographic_dependency": "Digital distribution", "competitive_landscape": "Moderate",
    },
    "agritech_produce_marketplace": {
        "keywords": [
            "agricultural produce marketplace", "produce marketplace", "produce procurement", "farm produce marketplace",
            "wholesale produce", "crop marketplace", "farmer to buyer", "farmer-to-buyer", "farmer marketplace", "farmers marketplace",
            "farmers directly with restaurants", "selling vegetables to restaurants", "vegetables to restaurants", "fresh produce to restaurants",
            "produce price comparisons", "produce price comparison", "produce availability",
            "farm-to-business produce", "agricultural produce", "mandi procurement", "crop trade", "farm-to-retail", "fpo marketplace",
            "agricultural marketplace", "bulk produce buyers", "produce sourcing", "mandi marketplace", "direct farmer connection",
            "produce buyers", "farmers with supermarkets", "food-processing companies", "reliable buyers for produce",
            "b2b produce", "wholesale mandi trading", "crop trading platform", "connect farmers with buyers", "connecting farmers to buyers",
            "connecting farmers directly", "connecting farmers", "farmers directly", "marketplace connecting farmers",
            "produce quality", "quality grading", "demand aggregation", "transparent pricing", "commercial buyers",
            "post-harvest losses", "post-harvest", "mandi intermediaries", "mandi middlemen", "produce trading"
        ],
        "industry": "AgriTech",
        "sub_industry": "Agricultural Produce Marketplace & Procurement",
        "business_category": "AgriTech — B2B Agricultural Produce Marketplace & Procurement Platform",
        "business_model": "B2B Agricultural Marketplace (Transaction Commission)",
        "product_type": "B2B Agricultural Produce Trading & Procurement Platform",
        "target_customer": "Farmers, Restaurants, Retailers and Commercial Produce Buyers",
        "economic_buyer": "Commercial Procurement Head / Restaurant Purchasing Manager / Supermarket Sourcing Director",
        "end_user": "Farmers, Produce Procurement Teams & Mandi Aggregators",
        "customer_segment": "Commercial buyers seeking reliable direct farm produce sourcing and farmers seeking fair produce prices",
        "revenue_model": "Marketplace Commission (3–8% take-rate on produce GMV)",
        "distribution_model": "Farmer Producer Organizations (FPOs), Regional APMC Mandi Outreach, B2B Commercial Food Partnerships",
        "pricing_mechanism": "per_transaction_commission",
        "default_monthly_price": 1000.0,
        "market_segment": "Farm Produce Procurement & Wholesale Agricultural Marketplaces",
        "market_maturity": "High Growth (Consolidation of agricultural supply chains, digital mandi linkages)",
        "operational_complexity": "High (Two-sided marketplace liquidity, cold chain coordination, quality grading verification)",
        "technology_requirements": "B2B Ordering PWA, Live Produce Price Comparisons, Digital Invoicing & Escrow Settlements",
        "regulatory_considerations": "APMC Act compliance, FSSAI Food Safety Standards, GST e-Invoicing for agri-commodities",
        "geographic_dependency": "Regional supply and demand clusters (connecting agrarian hinterlands with urban commercial buyers)",
        "competitive_landscape": "Moderate-High (National players like Ninjacart, WayCool, DeHaat, Bijak, plus traditional mandi arhtiyas)",
    },
    "agritech_crop_forecasting_saas": {
        "keywords": [
            "crop demand forecasting saas", "crop forecasting saas", "crop yield prediction software", "agronomy saas",
            "agricultural demand forecasting software", "crop analytics platform", "crop planning software", "agritech analytics saas",
            "harvest forecasting software", "yield prediction saas", "predictive agronomy software",
            "predicting crop demand", "crop demand prediction", "crop demand forecasting", "crop yield prediction", "predicting crop yields",
            "crop forecasting", "crop forecast", "predictive yield", "yield forecasting", "yield forecast",
            "satellite earth observation", "satellite observation", "weather ai", "harvest forecasting", "crop analytics"
        ],
        "industry": "AgriTech",
        "sub_industry": "Crop Demand Forecasting & Agronomy SaaS",
        "business_category": "AgriTech — Crop Intelligence & Yield Forecasting SaaS",
        "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "Cloud-Based Crop Analytics & Predictive Demand Dashboard",
        "target_customer": "Agribusinesses, Food Processors, Commodity Traders & Large Farm Estates",
        "economic_buyer": "VP Procurement, Agronomy Director, or Chief Risk Officer",
        "end_user": "Agribusiness Procurement Teams, Field Agronomists & Supply Chain Managers",
        "customer_segment": "Food processors and agribusinesses requiring predictive crop yield and harvest timing insights",
        "revenue_model": "Tiered Monthly / Annual SaaS Subscription (₹5,000–₹25,000/mo per enterprise seat)",
        "distribution_model": "Direct Enterprise B2B Sales, Agronomy Industry Conferences & Agribusiness Pilot Demos",
        "pricing_mechanism": "per_seat_or_tier_subscription",
        "default_monthly_price": 8000.0,
        "market_segment": "Agricultural Remote Sensing & Predictive Agronomy SaaS",
        "market_maturity": "Emerging-High Growth (Adoption of satellite NDVI and machine learning in food supply chains)",
        "operational_complexity": "Medium (Model calibration against micro-climate variations, satellite imagery pipelines)",
        "technology_requirements": "Geospatial Cloud Pipeline, Historical Mandi Arrival API, Weather & Soil Telemetry Models",
        "regulatory_considerations": "Data Privacy, Remote Sensing Satellite Imagery Regulations, Indian Geospatial Guidelines",
        "geographic_dependency": "Scalable State/National Coverage with localized weather calibrations",
        "competitive_landscape": "Moderate (Players like Cropin, Fasal, SatSure, plus enterprise agribusiness internal teams)",
    },
    "agritech_precision_farming": {
        "keywords": [
            "precision agriculture", "precision farming", "farm iot", "soil sensors", "soil moisture data", "smart irrigation iot",
            "agricultural drone sensing", "smart farming iot", "satellite crop monitoring", "precision ag tech", "variable rate application", "soil telemetry",
            "soil moisture sensors", "precision agriculture telemetry", "automated drip irrigation", "drip irrigation control", "soil moisture", "smart farming"
        ],
        "industry": "AgriTech",
        "sub_industry": "Precision Agriculture & Farm IoT",
        "business_category": "AgriTech — Precision IoT & Smart Farming Infrastructure",
        "business_model": "Hardware-Enabled SaaS (Connected IoT)",
        "product_type": "IoT Sensor Nodes & Real-Time Agronomic Telemetry App",
        "target_customer": "Progressive Farmers, Orchard Owners & Commercial Farm Managers",
        "economic_buyer": "Farm Owner / Commercial Agricultural Estate Director",
        "end_user": "Farm Supervisors & Irrigation Technicians",
        "customer_segment": "Commercial farms investing in IoT sensors to optimize water, fertilizer, and crop health",
        "revenue_model": "Sensor Hardware Package + Annual Telemetry SaaS Subscription",
        "distribution_model": "Agronomy Dealerships, Precision Farming Field Demos & Farmer Producer Cooperatives",
        "pricing_mechanism": "hardware_plus_subscription",
        "default_monthly_price": 3500.0,
        "market_segment": "Precision Agricultural Hardware & Field Telemetry IoT",
        "market_maturity": "Emerging (Growing adoption in horticulture, sugarcane, and high-value cash crops)",
        "operational_complexity": "High (Field hardware durability, solar battery maintenance, wireless mesh connectivity)",
        "technology_requirements": "LoRaWAN / NB-IoT Field Gateways, Soil NPK Sensor Probes, Automated Valve Controllers",
        "regulatory_considerations": "WPC Equipment Type Approval for RF modules, BIS Standards for Electronic Field Devices",
        "geographic_dependency": "Agrarian District Clusters with high-value horticultural or commercial cash crops",
        "competitive_landscape": "Emerging (Fasal, Senseit, Cultyvate, along with global precision ag equipment brands)",
    },
    "agritech_farm_management_saas": {
        "keywords": [
            "farm management software", "farm erp", "crop management software", "farm record keeping",
            "agricultural ledger", "farm accounting software", "farm management saas", "orchard management software", "farm labor tracking", "farm operational planning"
        ],
        "industry": "AgriTech",
        "sub_industry": "Farm Management Software & ERP",
        "business_category": "AgriTech — Farm Operations Management & Accounting ERP",
        "business_model": "B2B SaaS",
        "product_type": "Multi-Crop Farm Operations Management Software",
        "target_customer": "Farm Managers, Agricultural Cooperatives & Commercial Growers",
        "economic_buyer": "Farm Owner, Cooperative President or Operations General Manager",
        "end_user": "Farm Accountants, Field Supervisors & Operations Staff",
        "customer_segment": "Commercial farming operations requiring centralized cost, labor, inventory, and compliance tracking",
        "revenue_model": "Monthly / Per-Acre Farm SaaS Subscription",
        "distribution_model": "Self-Service Web Onboarding, Agronomy Extension Services & Rural Banking Partnerships",
        "pricing_mechanism": "per_acre_or_tier_subscription",
        "default_monthly_price": 2000.0,
        "market_segment": "Agricultural Operations Management Software & Farm ERP",
        "market_maturity": "Growing (Shift from manual ledger notebooks to cloud operational records)",
        "operational_complexity": "Medium (Multi-lingual offline mobile UI, local currency & unit conversions)",
        "technology_requirements": "Cloud ERP Architecture, Offline Field Sync, Vernacular Voice/Text Intake",
        "regulatory_considerations": "Agricultural compliance reporting, FPO audit requirements, local tax documentation",
        "geographic_dependency": "National / Regional with local crop calendar customizations",
        "competitive_landscape": "Moderate (Regional farm software providers, Agrivi, Granular, plus custom spreadsheet workarounds)",
    },
    "agritech_input_marketplace": {
        "keywords": [
            "agri input marketplace", "seeds and fertilizers", "pesticides marketplace", "farm inputs ecommerce",
            "agricultural input marketplace", "wholesale seed sourcing", "fertilizer delivery", "agro-chemical marketplace",
            "farm inputs platform", "seed and fertilizer manufacturers", "certified seeds",
            "bio-fertilizers", "crop nutrition", "farm inputs", "agri-input", "agri input", "hybrid seeds", "kisan inputs", "delivering certified seeds"
        ],
        "industry": "AgriTech",
        "sub_industry": "Agricultural Input Sourcing & E-Commerce",
        "business_category": "AgriTech — Seeds, Fertilizers & Crop Protection Marketplace",
        "business_model": "B2B / B2C E-Commerce Marketplace",
        "product_type": "Agri-Input Sourcing Marketplace & Last-Mile Delivery Network",
        "target_customer": "Farmers, Agronomy Retailers & Village Agri-Enterprises",
        "economic_buyer": "Farmer Purchasing Seasonal Inputs or Local Kirana Agri-Dealer",
        "end_user": "Farmers & Village Retail Aggregators",
        "customer_segment": "Smallholder and commercial farmers seeking authentic, unadulterated seeds and fertilizers",
        "revenue_model": "Agri-Input Retail Markup & Manufacturer Commission (5–12%)",
        "distribution_model": "Village Agri-Dealer Kiosks, Direct Farm Delivery Vans & WhatsApp Order Catalogs",
        "pricing_mechanism": "per_order_retail_margin",
        "default_monthly_price": 1500.0,
        "market_segment": "Agricultural Inputs Retail & Direct-to-Farm Distribution",
        "market_maturity": "High Growth (E-commerce penetration into rural agri-inputs)",
        "operational_complexity": "High (Strict seasonal demand surges, bulk hazardous chemical transport compliance, inventory holding)",
        "technology_requirements": "Catalog & Barcode Quality Verification, Rural Last-Mile Logistics Routing, Inventory ERP",
        "regulatory_considerations": "Fertilizer Control Order (FCO), Insecticides Act 1968, Seed Licensing & State Retail Permits",
        "geographic_dependency": "Deep Agrarian District Logistics Networks with local warehouse stocking hubs",
        "competitive_landscape": "High (AgroStar, BharatAgri, DeHaat retail arm, Gramophone, plus thousands of physical rural input dealers)",
    },
    "agritech_d2c_produce": {
        "keywords": [
            "farm to consumer", "farm-to-consumer", "d2c farm produce", "organic farm box", "organic produce box",
            "farm fresh vegetables to home", "direct from farm to household", "farm produce subscription for families",
            "farm-to-fork consumer", "farm fresh to doorstep", "farm fresh vegetables to doorsteps", "organic vegetables fresh from farms",
            "doorstep farm produce", "farm produce box delivery", "consumers directly to farmers", "connecting consumers to farmers",
            "vegetable boxes", "produce boxes", "fresh produce to consumers", "vegetables to households",
            "fresh vegetable boxes", "weekly fresh vegetable", "vegetable subscription boxes", "family farm", "direct-to-consumer"
        ],
        "industry": "AgriTech",
        "sub_industry": "Farm-to-Consumer (D2C) Fresh Produce",
        "business_category": "AgriTech — Direct-from-Farm Consumer Produce Delivery",
        "business_model": "D2C E-Commerce / Consumer Subscription",
        "product_type": "Consumer Farm Produce Subscription App & Direct Delivery",
        "target_customer": "Urban Households, Health-Conscious Families & Organic Consumers",
        "economic_buyer": "Household Primary Grocery Purchaser",
        "end_user": "Families & Home Cooks",
        "customer_segment": "Health-conscious urban consumers wanting pesticide-free produce directly from verified farms",
        "revenue_model": "Weekly Organic Farm Box Subscriptions & On-Demand Consumer Orders",
        "distribution_model": "Gated Apartment Community Sampling, Direct-to-Consumer Social Ads & Referral Subscriptions",
        "pricing_mechanism": "per_box_subscription",
        "default_monthly_price": 2800.0,
        "market_segment": "Direct-to-Consumer Fresh Organic Produce & Subscription Baskets",
        "market_maturity": "High Growth (Consumer shift toward organic, traceable, chemical-free food)",
        "operational_complexity": "High (Harvest-to-doorstep same-day fulfillment, perishability control, consumer churn management)",
        "technology_requirements": "Consumer Ordering Mobile App, Recurring Subscription Billing, Route Optimization for Apartment Drops",
        "regulatory_considerations": "FSSAI Food Safety Registration, Organic Certification (Jaivik Bharat / NPOP), Weights & Measures",
        "geographic_dependency": "Urban / Metro & Tier-1 Cities within 60 km of partner organic farms",
        "competitive_landscape": "High (Otipy, Country Delight, Gourmet Garden, local organic community CSAs)",
    },
    "agritech_logistics_coldchain": {
        "keywords": [
            "agri cold chain", "refrigerated produce transport", "farm cold storage", "agricultural freight marketplace",
            "reefer truck aggregation", "farm gate cold storage", "perishable logistics aggregation", "mandi cold storage network",
            "refrigerated trucks", "cold chain logistics", "agricultural logistics platform", "farm-to-mandi transit",
            "reefer truck fleet", "cold storage facilities", "solar cold storage", "perishable produce spoilage", "cold chain", "cold storage"
        ],
        "industry": "AgriTech",
        "sub_industry": "Agricultural Logistics & Cold Chain Infrastructure",
        "business_category": "AgriTech — Temperature-Controlled Agri-Logistics & Storage",
        "business_model": "B2B Logistics & Infrastructure Marketplace",
        "product_type": "Refrigerated Transport Booking & Cold Storage Allocation Platform",
        "target_customer": "Perishable Produce Exporters, FPOs, Mandi Aggregators & Food Processors",
        "economic_buyer": "Supply Chain Director / Cold Chain Logistics Manager",
        "end_user": "Truck Dispatchers, Cold Storage Facility Operators & Field Coordinators",
        "customer_segment": "Producers of high-value perishables (fruits, dairy, vegetables) needing cold transit",
        "revenue_model": "Per-Ton / Per-Trip Freight Brokerage Commission (8–15%) & Cold Storage Fees",
        "distribution_model": "Reefer Fleet Operator Onboarding, Cold Storage Facility Partnerships & APMC Mandi Hubs",
        "pricing_mechanism": "per_trip_or_ton_freight",
        "default_monthly_price": 12000.0,
        "market_segment": "Agricultural Cold Chain Logistics & Temperature-Controlled Freight",
        "market_maturity": "High Growth (Massive national push to reduce post-harvest horticultural wastage)",
        "operational_complexity": "High (Continuous temperature monitoring telemetry, asset utilization, breakdown protocols)",
        "technology_requirements": "IoT Reefer Telematics, Real-Time Cold Storage Slot Booking, Dynamic Freight Dispatch",
        "regulatory_considerations": "Motor Vehicles Act for Commercial Reefer Trucks, NCCD Cold Chain Guidelines, FSSAI Transport Norms",
        "geographic_dependency": "Inter-District and Interstate Agricultural Freight Corridors",
        "competitive_landscape": "Moderate (Snowman Logistics, Coldman, Celcius Logistics, plus unorganized local reefer operators)",
    },
    "drone_industrial_inspection": {
        "keywords": [
            "drone", "drones", "thermal pipeline", "pipeline inspection", "thermal inspection",
            "aerial inspection", "uav", "infrastructure inspection", "thermal imaging",
            "asset integrity", "leak detection", "pipeline monitoring", "drone inspection",
            "industrial drone", "pipeline software", "drone-based thermal pipeline inspection",
            "drone-based", "drone-based thermal pipeline inspection software"
        ],
        "industry": "SaaS",
        "sub_industry": "Drone Inspection & Infrastructure Analytics Software",
        "business_category": "B2B SaaS — Drone Thermal Inspection & Asset Integrity",
        "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "Cloud-Based Aerial Inspection & Thermal Computer Vision Analytics Platform",
        "target_customer": "Oil & Gas Pipeline Operators, Utility Grids & Critical Infrastructure Asset Managers",
        "economic_buyer": "VP of Asset Integrity, Chief Safety Officer, or Head of Pipeline Operations",
        "end_user": "Integrity Engineers, UAV Flight Operations Teams & Field Maintenance Crews",
        "customer_segment": "Energy & Infrastructure Operators managing long-distance linear assets and utility grids",
        "revenue_model": "Annual SaaS License per Monitored Pipeline Km or Asset Tier (₹45,000–₹1,50,000/mo) + Cloud Analytics Add-on",
        "distribution_model": "Enterprise Direct B2B Sales, UAV Service Partner Integrations & Energy Industry Consortiums",
        "pricing_mechanism": "per_monitored_asset_km_subscription",
        "default_monthly_price": 45000.0,
        "market_segment": "Industrial Asset Integrity & Aerial Computer Vision Analytics",
        "market_maturity": "High Growth (Accelerating regulatory shift toward automated aerial asset integrity audits)",
        "operational_complexity": "High (Multi-spectral imagery processing, thermal photogrammetry, cloud CV model retraining)",
        "technology_requirements": "Computer Vision Thermal Anomaly Detection, GIS Geospatial Mapping, Scalable Cloud Processing",
        "regulatory_considerations": "DGCA Drone Regulations, Digital Sky Compliance, National Critical Infrastructure Data Security",
        "geographic_dependency": "Regional Infrastructure Corridors with Centralized Cloud SaaS Delivery",
        "competitive_landscape": "Moderate (Specialized global and domestic players like Perceptual Robotics, Skylark Drones, Cyberhawk)",
    },
    "legaltech_patent_ai": {
        "keywords": [
            "patent", "patents", "prior art", "prior-art", "patent search", "ip law",
            "patent attorney", "patent attorneys", "legal compliance", "legaltech",
            "trademark search", "ip portfolio", "patent claims", "patent prior-art",
            "patent intelligence", "ai patent", "patent legal compliance", "patent analytics",
            "legal compliance software", "ai patent prior-art search and legal compliance software"
        ],
        "industry": "AI",
        "sub_industry": "LegalTech & Patent Prior-Art Intelligence Software",
        "business_category": "AI & LegalTech — Automated Patent Prior-Art Search & Compliance",
        "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "AI-Powered Patent Intelligence, Prior-Art Search & Compliance Workflow Suite",
        "target_customer": "Patent Law Firms, In-House Corporate IP Counsel & R&D Innovation Centers",
        "economic_buyer": "Managing Partner, Head of Intellectual Property, or Chief Legal Officer (CLO)",
        "end_user": "Patent Attorneys, IP Paralegals, Patent Agents & R&D Scientists",
        "customer_segment": "Corporate R&D departments and specialized IP boutique law firms drafting/litigating patents",
        "revenue_model": "Tiered Monthly/Annual SaaS Subscription per Attorney Seat (₹15,000–₹45,000/seat/month)",
        "distribution_model": "Direct B2B Enterprise Legal Sales, Bar Association Tech Expos & Free Prior-Art Pilot Queries",
        "pricing_mechanism": "per_attorney_seat_subscription",
        "default_monthly_price": 25000.0,
        "market_segment": "LegalTech AI & Intellectual Property Analytics Software",
        "market_maturity": "High Growth (Widespread generative AI adoption in semantic document retrieval and prior-art search)",
        "operational_complexity": "Medium-High (Multi-jurisdictional patent database sync, semantic vector indexing, strict client confidentiality)",
        "technology_requirements": "Dense Vector Semantic Search, Global Patent Office API Connectors (USPTO, EPO, WIPO, IPO), LLM Legal Reasoning",
        "regulatory_considerations": "Attorney-Client Privilege, Bar Council Software Guidelines, Enterprise Data Non-Disclosure & ISO 27001",
        "geographic_dependency": "Global / Digital (Zero physical constraints; serves international IP firms remotely)",
        "competitive_landscape": "Moderate-High (Incumbents like Clarivate/Derwent, LexisNexis PatentSight, PatSnap, alongside new AI entrants)",
    },
    "construction_equipment_rental": {
        "keywords": [
            "construction machinery", "heavy machinery", "excavator", "excavators", "crane", "cranes",
            "earthmoving", "heavy equipment", "equipment rental marketplace", "contractor equipment",
            "backhoe", "bulldozer", "construction rental", "machinery rental marketplace",
            "heavy construction", "construction machinery rental", "equipment rental",
            "heavy construction machinery rental marketplace"
        ],
        "industry": "Construction",
        "sub_industry": "Heavy Construction Equipment Rental & Machinery Marketplace",
        "business_category": "Construction & Heavy Machinery — Equipment Rental Marketplace",
        "business_model": "Two-Sided Marketplace (Commission / Rental Take-Rate)",
        "product_type": "B2B Heavy Machinery Rental Discovery, Booking & Telematics Escrow Portal",
        "target_customer": "Infrastructure Contractors, Civil Engineering Firms & Heavy Machinery Fleet Owners",
        "economic_buyer": "Chief Project Procurement Officer, Equipment Fleet Director, or General Contractor",
        "end_user": "Site Project Engineers, Machinery Operators & Fleet Dispatch Managers",
        "customer_segment": "Mid-to-large civil construction contractors needing flexible machinery without capital lockup",
        "revenue_model": "Marketplace Commission (8–15% take-rate on equipment rental value) + Inspection & Telematics Tracking Fee",
        "distribution_model": "Contractor Association Outreach (BAI, NAREDCO), Construction Site Signage & Equipment Yard Direct Onboarding",
        "pricing_mechanism": "per_rental_transaction_commission",
        "default_monthly_price": 75000.0,
        "market_segment": "Construction Machinery Rental & Infrastructure Logistics",
        "market_maturity": "Emerging in Organized Tech (Highly unorganized offline brokerage transitioning to escrow platforms)",
        "operational_complexity": "High (Machine transit logistics, breakdown replacement guarantees, operator credential verification)",
        "technology_requirements": "GPS Fleet Telematics Integration, Dynamic Escrow Payment Engine, Booking & Utilization Scheduler",
        "regulatory_considerations": "Commercial Motor Vehicles Act, Industrial Equipment Safety Standards (OSHA), Equipment Transit Insurance",
        "geographic_dependency": "Regional Infrastructure Corridor Clustered (50–150 km dispatch radius per machinery hub)",
        "competitive_landscape": "Emerging / Low Organized Competition (Dominated by informal local equipment brokers; tech entrants emerging like InfraMarket)",
    },
    "agritech_hydroponic_farming": {
        "keywords": [
            "hydroponic", "hydroponics", "urban farming", "rooftop farm", "rooftop farming",
            "vertical farm", "vertical farming", "microgreens", "aeroponics",
            "controlled environment agriculture", "soilless farming", "urban agriculture",
            "urban rooftop", "hydroponic produce", "greenhouse farming",
            "urban rooftop hydroponic farming",
            "vertical hydroponic", "controlled environment vertical", "controlled environment", "rooftop towers", "gourmet herbs"
        ],
        "industry": "AgriTech",
        "sub_industry": "Urban Hydroponic & Vertical Indoor Farming",
        "business_category": "AgriTech & Urban Agriculture — Rooftop Hydroponic Fresh Produce",
        "business_model": "D2C / B2B Fresh Produce Supply (Subscription & Wholesale)",
        "product_type": "Controlled Environment Rooftop Hydroponic Farm & Direct Farm-to-Fork Distribution",
        "target_customer": "Gourmet Restaurants, Premium Urban Households & High-End Specialty Retailers",
        "economic_buyer": "Executive Chefs, Restaurant F&B Directors & Health-Conscious Urban Household Decision Makers",
        "end_user": "Restaurant Diners, Urban Consumers & Culinary Enthusiasts",
        "customer_segment": "Urban consumers and specialty kitchens willing to pay a premium for pesticide-free, residue-free leafy greens",
        "revenue_model": "B2B Recurring Restaurant Supply Contracts (₹15,000–₹50,000/mo) + Consumer Weekly Hydroponic Veggie Box Subscriptions (₹2,500/mo)",
        "distribution_model": "Direct Chef Sourcing Partnerships, High-End Apartment Sampling Pop-ups & Quick-Commerce Premium Listings",
        "pricing_mechanism": "per_kg_produce_and_subscription",
        "default_monthly_price": 4500.0,
        "market_segment": "Urban Controlled Environment Agriculture & Exotic Fresh Produce",
        "market_maturity": "High Growth (Rapidly rising urban demand for residue-free, fresh hyper-local leafy greens)",
        "operational_complexity": "Very High (Water EC/pH automated balancing, nutrient dosing, climate control, immediate post-harvest dispatch)",
        "technology_requirements": "IoT Nutrient Dosing & Climate Sensors, Closed-Loop Recirculation Plumbing, Batch Harvesting WMS",
        "regulatory_considerations": "FSSAI Food Safety Licensing, Local Municipal Rooftop Structural Load Permitting, Water Quality Standards",
        "geographic_dependency": "Urban / Hyperlocal (Same-day harvest and delivery within 15 km of urban farm)",
        "competitive_landscape": "Moderate (Boutique urban vertical farms like UrbanKisaan, Simply Fresh, plus high-end organic brands)",
    },
    "construction_workflow": {
        "keywords": [
            "construction", "contractor", "contractors", "site labour", "site labor", "bill of quantities", "boq",
            "construction workflow", "project progress", "building permit", "materials procurement", "construction software",
            "site engineers", "construction management"
        ],
        "industry": "Construction", "sub_industry": "Construction Operations & Project Workflow Software",
        "business_category": "Construction Technology — Contractor Operations", "business_model": "B2B SaaS (Software-as-a-Service)",
        "product_type": "Construction Project Workflow Platform", "target_customer": "General Contractors, Site Managers & Subcontractors",
        "economic_buyer": "Construction Business Owner or Project Director", "end_user": "Project Managers, Site Engineers & Supervisors",
        "customer_segment": "Small and mid-sized construction firms managing multiple active sites",
        "revenue_model": "Monthly Software Subscription per Company or Active Project", "distribution_model": "Direct contractor outreach and construction trade partnerships",
        "pricing_mechanism": "per_company_or_project_subscription", "default_monthly_price": 5000.0,
        "market_segment": "Construction Operations Software", "market_maturity": "Growing digital adoption",
        "operational_complexity": "Medium", "technology_requirements": "Cloud workflow, mobile field app and document management",
        "regulatory_considerations": "Project contract, labour and local building compliance requirements",
        "geographic_dependency": "Regional buyer relationships with digital delivery", "competitive_landscape": "Moderate",
    },
    "gaming_studio": {
        "keywords": [
            "multiplayer game", "gaming studio", "video game", "mobile game", "battle pass", "battle passes",
            "cosmetic items", "in-game purchase", "in-app purchase", "in-app purchases", "gameplay", "players",
            "multiplayer mobile game", "mobile gaming", "in-game cosmetics"
        ],
        "industry": "Gaming", "sub_industry": "Multiplayer Mobile Games & Live Operations",
        "business_category": "Gaming — Free-to-Play Digital Entertainment", "business_model": "Free-to-Play Digital Product with In-App Purchases",
        "product_type": "Multiplayer Mobile Game", "target_customer": "Mobile Game Players", "economic_buyer": "Players making optional in-app purchases",
        "end_user": "Multiplayer mobile gamers", "customer_segment": "Competitive and social mobile game players",
        "revenue_model": "In-App Purchases, Battle Passes and Optional Advertising", "distribution_model": "Mobile app stores, creator marketing and community channels",
        "pricing_mechanism": "per_in_app_purchase", "default_monthly_price": 250.0, "market_segment": "Mobile Gaming",
        "market_maturity": "Mature and highly competitive", "operational_complexity": "High",
        "technology_requirements": "Game client, multiplayer backend, live operations and moderation", "regulatory_considerations": "Platform rules, age ratings and consumer protection",
        "geographic_dependency": "Digital global distribution", "competitive_landscape": "High",
    },
})


def _extract_concise_problem_and_solution(
    user_title: str, user_problem: str, user_solution: str, description: Any, matched_spec: dict[str, Any]
) -> tuple[str, str]:
    """Generates concise, non-duplicated problem and solution statements."""
    desc_str = str(description or "").strip()
    if user_problem and len(user_problem.strip()) >= 10:
        clean_p = user_problem.strip()
    else:
        desc_sentences = [s.strip() for s in re.split(r"[.!?\n]", desc_str) if len(s.strip()) > 15]
        clean_p = desc_sentences[0] if desc_sentences else f"Inefficiency, fragmentation, and status-quo friction in {matched_spec.get('sub_industry', 'the target industry')}."

    if user_solution and len(user_solution.strip()) >= 10:
        clean_s = user_solution.strip()
    else:
        desc_sentences = [s.strip() for s in re.split(r"[.!?\n]", desc_str) if len(s.strip()) > 15]
        clean_s = desc_sentences[1] if len(desc_sentences) > 1 else f"A dedicated, tech-enabled solution delivering {matched_spec.get('product_type', 'software and operational automation')}."

    # Avoid repetition
    if clean_p.lower() == clean_s.lower():
        clean_s = f"A tech-enabled platform providing {matched_spec.get('product_type', 'automated workflows')} tailored to {matched_spec.get('target_customer', 'users')}."

    return clean_p[:200], clean_s[:200]


# ==============================================================================
# PHASE 4.5 PERFORMANCE OPTIMIZATIONS: PRECOMPILED REGEXES & IN-MEMORY CACHE
# ==============================================================================

_PRECOMPILED_CATEGORY_PATTERNS: dict[str, list[re.Pattern]] = {
    key: [re.compile(r"\b" + re.escape(kw) + r"\b") for kw in spec["keywords"]]
    for key, spec in CATEGORY_TAXONOMY.items()
}

_RE_SAAS = re.compile(r"\b(saas|software|dashboard|api|cloud|crm|workflow|portal|analytics|simulation|intelligence|validation|stress-testing|testing platform)\b")
_RE_MKT = re.compile(r"\b(marketplace|aggregator|peer-to-peer|two-sided|p2p|commission|transaction|connects.*with|brokers)\b")
_RE_ECOM = re.compile(r"\b(ecommerce|e-commerce|d2c|store|shop|selling|products|brand)\b")
_RE_HW = re.compile(r"\b(hardware|iot|device|sensor|machine|manufacturing|industrial|cnc)\b")
_RE_MOBILE_APP = re.compile(r"\b(mobile app|ios app|android app|playstore|app store)\b")

_CLASSIFICATION_CACHE: dict[tuple, dict[str, Any]] = {}
_MAX_CLASSIFICATION_CACHE = 1024


def clear_classification_cache() -> None:
    """Clears the in-memory classification cache (used in testing and benchmarks)."""
    _CLASSIFICATION_CACHE.clear()


def classify_startup_idea(
    text: Any,
    user_title: str = "",
    user_problem: str = "",
    user_solution: str = "",
    user_industry: str = "",
) -> dict[str, Any]:
    """Universal Business Understanding Engine with Founder-Guided Primary Constraint.

    Dynamically analyzes ANY startup idea with founder-selected industry as primary constraint,
    performs secondary AI validation for sub-industry and business model, and detects category mismatches.
    """
    user_target_customer = ""
    user_business_model = ""
    if isinstance(text, dict):
        d = text
        text_str = str(d.get("description") or d.get("text") or "")
        user_title = user_title or str(d.get("title") or "")
        user_problem = user_problem or str(d.get("problem") or "")
        user_solution = user_solution or str(d.get("solution") or "")
        user_industry = user_industry or str(d.get("industry") or d.get("founder_selected_industry") or "")
        user_target_customer = str(d.get("target_customer") or "")
        user_business_model = str(d.get("business_model") or "")
    else:
        text_str = str(text or "")

    cache_key = (
        text_str.strip(),
        user_title.strip(),
        user_problem.strip(),
        user_solution.strip(),
        user_industry.strip(),
    )
    if cache_key in _CLASSIFICATION_CACHE:
        return copy.deepcopy(_CLASSIFICATION_CACHE[cache_key])

    full_text = f"{user_title} {user_problem} {user_solution} {text_str}".lower().strip()
    body_text = f"{user_problem} {user_solution} {text_str}".lower().strip()
    context_text = body_text if len(body_text) >= 15 else full_text

    # The trained models are a secondary signal, never an authority.  Their
    # training coverage is limited, so a low-confidence prediction must not
    # force an unfamiliar venture into a known category.
    try:
        ml_industry = predict_industry(full_text)
    except Exception:
        ml_industry = {"label": "other", "confidence": 0.0, "source": "unavailable"}
    try:
        ml_business_models = predict_business_models(full_text)
    except Exception:
        ml_business_models = []

    # Step 1: Multi-class scoring against full taxonomy using precompiled regex patterns
    scores: list[tuple[str, int, dict[str, Any]]] = []
    for key, spec in CATEGORY_TAXONOMY.items():
        hits = 0
        patterns = _PRECOMPILED_CATEGORY_PATTERNS.get(key, [])
        for pat in patterns:
            if pat.search(context_text):
                hits += 2
            elif pat.search(full_text):
                hits += 1

        if hits > 0:
            scores.append((key, hits, spec))

    scores.sort(key=lambda x: x[1], reverse=True)

    # Step 2: Founder-Guided Primary Constraint & Compatibility Filtering
    user_ind_clean = user_industry.strip()
    compatible_keys = []
    if user_ind_clean:
        if user_ind_clean in CATEGORY_COMPATIBILITY_MAP:
            compatible_keys = CATEGORY_COMPATIBILITY_MAP[user_ind_clean]
        else:
            # Flexible substring matching
            for k, spec in CATEGORY_TAXONOMY.items():
                if spec["industry"].lower() in user_ind_clean.lower() or user_ind_clean.lower() in spec["industry"].lower():
                    compatible_keys.append(k)

    is_category_mismatched = False
    category_mismatch_reason = None
    ai_validated_industry = user_ind_clean or (scores[0][2]["industry"] if scores else "SaaS")

    # Mismatch Detection: check if top global hit has strong score outside compatible set
    if user_ind_clean and scores:
        top_global_key, top_global_hits, top_global_spec = scores[0]
        comp_scores = [s for s in scores if s[0] in compatible_keys or s[2]["industry"].lower() in user_ind_clean.lower()]
        best_comp_hits = comp_scores[0][1] if comp_scores else 0

        # If top hit is outside selected industry with high confidence while selected has low/no hits
        if top_global_key not in compatible_keys and top_global_hits >= 4 and best_comp_hits <= 1:
            is_category_mismatched = True
            ai_validated_industry = top_global_spec["industry"]
            category_mismatch_reason = (
                f"You selected '{user_ind_clean}', but your startup description exhibits operational characteristics of "
                f"'{top_global_spec['industry']}' ({top_global_spec['sub_industry']}). "
                f"The analysis preserves your primary selection ({user_ind_clean}) while noting this operational nuance."
            )

    # Step 3: Candidate Selection
    matched_entry: dict[str, Any] = {}
    matched_key: str = ""
    confidence: float = 0.80

    if user_ind_clean and compatible_keys:
        comp_scores = [s for s in scores if s[0] in compatible_keys or s[2]["industry"].lower() in user_ind_clean.lower()]
        if comp_scores:
            matched_key, matched_hits, matched_entry = comp_scores[0]
            confidence = 0.90 if matched_hits >= 4 else 0.82
        else:
            matched_key = compatible_keys[0]
            matched_entry = CATEGORY_TAXONOMY.get(matched_key, CATEGORY_TAXONOMY["saas_startup_intelligence"])
            matched_hits = 0
            confidence = 0.72
    elif scores:
        matched_key, matched_hits, matched_entry = scores[0]
        confidence = 0.88 if matched_hits >= 4 else 0.80
    else:
        matched_hits = 0
        # Deterministic Regex Fallbacks
        saas_matches = list(_RE_SAAS.finditer(full_text))
        mkt_matches = list(_RE_MKT.finditer(full_text))
        ecom_matches = list(_RE_ECOM.finditer(full_text))
        hw_matches = list(_RE_HW.finditer(full_text))

        is_saas = bool(saas_matches)
        is_mktplace = bool(mkt_matches)
        is_ecommerce = bool(ecom_matches)
        is_hardware = bool(hw_matches)

        if is_saas:
            matched_key = "saas_generic"
            matched_hits = max(2, len(saas_matches))
            matched_entry = {
                "industry": "SaaS",
                "sub_industry": "Cloud Software & Productivity SaaS",
                "business_category": "B2B SaaS — Workflow Automation & Cloud Application",
                "business_model": "B2B SaaS (Software-as-a-Service)",
                "product_type": "Multi-Tenant Cloud Software Dashboard",
                "target_customer": "Business Teams, Enterprises & SMB Managers",
                "economic_buyer": "IT Director, Department Head, or Managing Director",
                "end_user": "Operations Teams, Developers & Analysts",
                "customer_segment": "Commercial Enterprises seeking operational efficiency",
                "revenue_model": "Monthly or Annual Recurring Subscription (SaaS)",
                "distribution_model": "Direct Inbound / Content Marketing & Inside Sales Outreach",
                "pricing_mechanism": "per_seat_or_tier_subscription",
                "default_monthly_price": 2500.0,
                "market_segment": "Enterprise Software & Cloud Productivity Tools",
                "market_maturity": "Mature Nationally; High Growth in Domain-Specific Automation",
                "operational_complexity": "Low-to-Medium (Pure digital software architecture)",
                "technology_requirements": "Cloud SaaS, Multi-Tenant Database, REST APIs, Security Auth",
                "regulatory_considerations": "Data Protection & Privacy (GDPR, DPDP Act), SOC2 Guidelines",
                "geographic_dependency": "Global (Scalable digitally without physical hub dependency)",
                "competitive_landscape": "Moderate-High (Competes against legacy spreadsheets and global software suites)",
            }
            confidence = 0.82
        elif is_mktplace:
            matched_key = "marketplace_generic"
            matched_hits = max(2, len(mkt_matches))
            matched_entry = {
                "industry": "Technology and Software",
                "sub_industry": "Digital Marketplace & Discovery",
                "business_category": "Digital Marketplace — Peer-to-Peer & Commercial Aggregator",
                "business_model": "Two-Sided Marketplace (B2B or B2C)",
                "product_type": "Two-Sided Digital Discovery & Booking Platform",
                "target_customer": "Service Providers / Sellers and Active Purchasing Consumers",
                "economic_buyer": "End Consumer or Commercial Service Purchaser",
                "end_user": "Buyers and Registered Independent Sellers",
                "customer_segment": "Active Buyers seeking verified providers with transparent pricing",
                "revenue_model": "Transaction Take-Rate Commission (8–18% per completed order)",
                "distribution_model": "Organic SEO, Performance Marketing & Supply-Side Referral Incentives",
                "pricing_mechanism": "per_transaction_commission",
                "default_monthly_price": 300.0,
                "market_segment": "Digital Aggregation & Service Marketplaces",
                "market_maturity": "Growth (Digitization of unorganized local trade)",
                "operational_complexity": "High (Two-sided supply-demand liquidity, trust & safety dispute handling)",
                "technology_requirements": "Real-time Search & Matching, Escrow Payments, Rating & Review Engine",
                "regulatory_considerations": "Consumer Protection (E-Commerce) Rules, Information Technology Intermediary Guidelines",
                "geographic_dependency": "Hyperlocal / Regional (Requires supply-side density before expanding to new cities)",
                "competitive_landscape": "Moderate (Depends on local offline network effects)",
            }
            confidence = 0.81
        elif is_ecommerce:
            matched_key = "ecommerce_generic"
            matched_hits = max(2, len(ecom_matches))
            matched_entry = {
                "industry": "E-commerce",
                "sub_industry": "Direct-to-Consumer & Retail E-commerce",
                "business_category": "E-commerce — Direct-to-Consumer Brand",
                "business_model": "D2C / E-commerce Retail",
                "product_type": "Direct-to-Consumer Online Store & Brand Showcase",
                "target_customer": "Target Consumer Households & Online Shoppers",
                "economic_buyer": "Individual Shoppers & Consumers",
                "end_user": "End Consumers and Household Members",
                "customer_segment": "Digital-First Consumers seeking niche product selection",
                "revenue_model": "Product Sales Gross Margin (Revenue minus direct product COGS)",
                "distribution_model": "Direct Brand Webstore, Social Media Channels & E-commerce Marketplaces",
                "pricing_mechanism": "per_unit_product_sale",
                "default_monthly_price": 950.0,
                "market_segment": "Consumer E-commerce & Retail Products",
                "market_maturity": "Mature Nationally; Growth in D2C Niche Verticals",
                "operational_complexity": "High (Warehousing, inventory carrying costs, 3PL courier logistics, returns)",
                "technology_requirements": "E-commerce Storefront, Inventory Sync API, Payment Gateway",
                "regulatory_considerations": "Consumer Protection Rules, Legal Metrology Disclosures, GST Invoicing",
                "geographic_dependency": "National Delivery via standard 3PL carriers",
                "competitive_landscape": "High (Competes against large marketplaces and incumbent brand lines)",
            }
            confidence = 0.81
        elif is_hardware:
            matched_key = "hardware_generic"
            matched_hits = max(2, len(hw_matches))
            matched_entry = {
                "industry": "Manufacturing",
                "sub_industry": "Industrial Hardware & IoT Devices",
                "business_category": "Manufacturing & Hardware — IoT Connected Equipment",
                "business_model": "B2B Hardware + Maintenance Contract",
                "product_type": "Physical Hardware Device & Associated Cloud Telematics",
                "target_customer": "Industrial Buyers, Commercial Facilities & Specialized Operators",
                "economic_buyer": "Procurement Head, Operations Director, or Managing Partner",
                "end_user": "Field Technicians, Engineers & Facility Supervisors",
                "customer_segment": "Commercial Enterprises seeking hardware automation",
                "revenue_model": "Upfront Hardware Unit Sale + Annual Service / Firmware License",
                "distribution_model": "Direct B2B Enterprise Sales, Industrial Exhibitions & Channel Distributors",
                "pricing_mechanism": "per_hardware_unit_and_maintenance",
                "default_monthly_price": 15000.0,
                "market_segment": "Commercial IoT & Specialized Hardware",
                "market_maturity": "Emerging-to-Growth (Expanding enterprise adoption of telemetry)",
                "operational_complexity": "Very High (Prototyping, PCB fabrication, supply chain lead times, hardware warranty)",
                "technology_requirements": "Embedded Firmware, Cloud Telemetry Pipeline, Hardware Testing Rigs",
                "regulatory_considerations": "BIS Certification, CE/FCC Compliance, Environmental E-Waste Rules",
                "geographic_dependency": "Regional Support Hubs with National / Global Product Distribution",
                "competitive_landscape": "Moderate (High technical barrier to entry)",
            }
            confidence = 0.80
        else:
            matched_key = "service_generic"
            matched_hits = 0
            matched_entry = {
                "industry": "Professional Services",
                "sub_industry": "Tech-Enabled Professional Service",
                "business_category": "Professional Services — Tech-Enabled Solutions",
                "business_model": "Direct Service & Retainer",
                "product_type": "Client Portal & Tech-Enabled Service Delivery System",
                "target_customer": "Target Commercial Buyers and Regional Consumers",
                "economic_buyer": "Primary Business Decision Maker or Household Head",
                "end_user": "End Clients and Service Operations Staff",
                "customer_segment": "Clients seeking specialized domain execution",
                "revenue_model": "Fee per service rendered / Project retainer",
                "distribution_model": "Direct Outreach, Local Reputation, Referral Networks & Web Search",
                "pricing_mechanism": "per_service_fee",
                "default_monthly_price": 2000.0,
                "market_segment": "Specialized Tech-Enabled Services",
                "market_maturity": "Growth (Digital discovery of regional specialized services)",
                "operational_complexity": "Medium (Direct client delivery, quality assurance, team scheduling)",
                "technology_requirements": "Client Booking Portal, Invoicing & Automated Scheduling",
                "regulatory_considerations": "Local Business Registration, Commercial Service Contracts",
                "geographic_dependency": "Local / Regional (Service execution delivered within geographic footprint)",
                "competitive_landscape": "Fragmented (Numerous small unorganized local service providers)",
            }
            confidence = 0.78

    # Primary Industry: Founder selection takes precedence if given
    primary_ind = user_ind_clean if user_ind_clean else matched_entry["industry"]

    problem_stmt, solution_stmt = _extract_concise_problem_and_solution(
        user_title, user_problem, user_solution, text_str, matched_entry
    )

    product_type = matched_entry["product_type"]
    is_explicit_mobile_app = bool(_RE_MOBILE_APP.search(full_text))
    if is_explicit_mobile_app and "B2B" not in matched_entry["business_model"]:
        product_type = "Consumer Mobile Application (iOS & Android)"

    missing_info = []
    if not user_problem:
        missing_info.append("Detailed user problem statement (inferred from idea description)")
    if not user_solution:
        missing_info.append("Explicit proposed solution statement (inferred from idea description)")
    if len(text_str.strip().split()) < 15:
        missing_info.append("Brief idea text provided; expand customer workflow and operational details for deeper precision")

    # Confidence is evidence coverage, not a claimed probability of correctness.
    # It combines description detail, taxonomy support and an independent ML
    # signal where that model has an in-domain prediction.
    desc_words = len(text_str.strip().split()) if text_str.strip() else 0
    full_words = len(full_text.split()) if full_text else 0
    word_count = max(desc_words, full_words)

    taxonomy_strength = min(1.0, matched_hits / 4.0)
    detail_strength = min(1.0, word_count / 15.0)
    model_strength = float(ml_industry.get("confidence", 0.0))
    # The model label vocabulary is narrower than the taxonomy.  Agreement is
    # informative only when either label names the other category.
    model_label = str(ml_industry.get("label", "")).replace("_", " ").lower()
    category_text = f"{matched_entry.get('industry', '')} {matched_entry.get('sub_industry', '')}".lower()
    model_agrees = bool(model_label and model_label != "other" and model_label in category_text)

    founder_agrees = bool(
        user_ind_clean and (
            user_ind_clean.lower() in matched_entry.get("industry", "").lower()
            or matched_entry.get("industry", "").lower() in user_ind_clean.lower()
        )
    )

    # Identify conflicting evidence across inputs, taxonomy, and ML models
    conflicting_evidence: list[str] = []
    if is_category_mismatched:
        conflicting_evidence.append(
            f"Founder-selected industry '{user_ind_clean}' conflicts with operational signals indicating '{ai_validated_industry}'."
        )
    if len(scores) > 1 and scores[1][1] >= 4 and scores[1][0] != matched_key:
        conflicting_evidence.append(
            f"Strong secondary domain match in '{scores[1][2]['industry']}' ({scores[1][2]['sub_industry']}) with {scores[1][1]} keyword hits."
        )
    if model_label and model_label != "other" and not model_agrees and float(ml_industry.get("confidence", 0.0)) >= 0.40:
        conflicting_evidence.append(
            f"Secondary ML model predicted '{model_label}' ({float(ml_industry.get('confidence', 0.0)):.0%}) which conflicts with primary taxonomy."
        )

    # 3-Tier Classification Uncertainty Status:
    # 1. "classified": Sufficient supporting evidence (>= 0.78 confidence, >= 3 hits, >= 10 words, no mismatch)
    # 2. "tentative": Plausible category with incomplete evidence (0.60 <= confidence < 0.78, >= 2 hits or concise text)
    # 3. "needs_review": Insufficient info (< 6 words with <= 1 hit, 0 hits, is_category_mismatched == True, or novel model without founder guidance)
    specialized_keys = {
        "agritech_hydroponic_farming",
        "drone_industrial_inspection",
        "legaltech_patent_ai",
        "construction_equipment_rental",
    }

    if is_category_mismatched:
        confidence = 0.60
        confidence_label = "Moderate / Divergent (Needs Review)"
        ambiguity_notes = f"Category mismatch detected between founder selection ({user_ind_clean}) and description text ({ai_validated_industry})."
        classification_status = "needs_review"
    elif not user_ind_clean and matched_key in specialized_keys:
        # Novel / specialized operating model identified without founder industry guidance
        confidence = 0.58
        confidence_label = "Low / Uncertain"
        ambiguity_notes = (
            f"Specialized operating model ({matched_entry['sub_industry']}) identified without explicit "
            f"founder industry guidance. Review required to confirm primary sector and operating boundary."
        )
        classification_status = "needs_review"
    elif word_count < 10 and matched_hits <= 1:
        confidence = 0.62
        confidence_label = "Low / Uncertain"
        ambiguity_notes = "Brief idea text with minimal domain keywords; classification carries higher ambiguity."
        classification_status = "needs_review"
    elif matched_hits >= 3 and word_count >= 10:
        base = 0.58
        calculated_conf = base + taxonomy_strength * 0.18 + detail_strength * 0.12 + (0.06 if model_agrees else 0.0) + (0.06 if founder_agrees else 0.0)
        confidence = round(min(0.95, max(0.78, calculated_conf)), 2)
        confidence_label = "High"
        ambiguity_notes = "Multiple product, buyer, and operating signals align. Confidence reflects evidence coverage, not a guarantee."
        classification_status = "classified"
    else:
        base = 0.38
        calculated_conf = base + (matched_hits / 4.0) * 0.20 + (word_count / 20.0) * 0.14 + (0.04 if model_agrees else 0.0) + (0.04 if founder_agrees else 0.0)
        confidence = round(max(0.45, min(0.75, calculated_conf)), 2)
        if confidence >= 0.60:
            confidence_label = "Tentative / Incomplete Evidence"
            ambiguity_notes = "Preliminary category inferred from partial signals. Validate target buyer, workflow, and revenue model before treating as verified."
            classification_status = "tentative"
        else:
            confidence_label = "Low / Uncertain"
            ambiguity_notes = "The description has partial category support. Add buyer, delivery, and revenue details before treating this as final."
            classification_status = "needs_review"

    # Non-invention guardrail: do not fabricate specific customer personas or business models
    # when information is truly insufficient (zero domain matches AND brief text with <= 1 match)
    target_customer = user_target_customer or matched_entry["target_customer"]
    customer_segment = matched_entry["customer_segment"]
    economic_buyer = matched_entry["economic_buyer"]
    end_user = matched_entry["end_user"]
    business_model = user_business_model or matched_entry["business_model"]
    operating_model = matched_entry.get("operating_model", business_model)
    revenue_model = matched_entry["revenue_model"]

    if (matched_hits == 0 and not user_target_customer and not user_business_model) or (word_count < 6 and matched_hits <= 1 and not user_target_customer and not user_business_model):
        if not user_target_customer:
            target_customer = "Unspecified (Requires Customer Discovery)"
        customer_segment = "Unspecified Market Segment"
        economic_buyer = "Unspecified (Buyer Discovery Needed)"
        end_user = "Unspecified (End User Discovery Needed)"
        if not user_business_model:
            business_model = "Unspecified / Needs Validation"
            operating_model = "Unspecified / Needs Validation"
        revenue_model = "Unspecified / Monetization Strategy Needed"
        if not user_problem:
            problem_stmt = "Unspecified (Founder problem discovery required)"
        if not user_solution:
            solution_stmt = "Unspecified (Product solution definition required)"
        missing_info.append(
            f"Description is too brief ({word_count} words, {matched_hits} keyword matches) to determine target buyer, customer archetype, or operating model."
        )

    # Only show close alternatives.  A weak incidental keyword must not leak an
    # unrelated industry into reports for a clearly classified startup.
    alternative_floor = max(2, int(matched_hits * 0.7))
    plausible_categories = [
        {"industry": s[2]["industry"], "sub_industry": s[2]["sub_industry"], "hits": s[1]}
        for s in scores if s[1] >= alternative_floor
    ]
    plausible_categories = plausible_categories[:3]

    if classification_status == "needs_review" and (matched_hits == 0 or word_count < 6):
        classification_rationale = (
            f"Description provides insufficient detail ({word_count} words, {matched_hits} keyword matches) "
            f"to verify {primary_ind}. Categorized preliminarily with review required; customer discovery needed."
        )
    elif classification_status == "tentative":
        classification_rationale = (
            f"Tentatively categorized as {primary_ind} ({matched_entry['sub_industry']}) based on partial keyword signals. "
            f"Operating model ({business_model}) should be verified with prospective buyers."
        )
    else:
        classification_rationale = (
            f"Classified primarily as {primary_ind} ({matched_entry['sub_industry']}) "
            f"with a {business_model} model based on founder industry guidance and operational keywords."
        )

    result = {
        "primary_industry": primary_ind,
        "founder_selected_industry": user_ind_clean or primary_ind,
        "ai_validated_industry": ai_validated_industry,
        "is_category_mismatched": is_category_mismatched,
        "category_mismatch_reason": category_mismatch_reason,
        "sub_industry": matched_entry["sub_industry"],
        "business_category": matched_entry["business_category"],
        "business_model": business_model,
        "product_type": product_type,
        "target_customer": target_customer,
        "economic_buyer": economic_buyer,
        "end_user": end_user,
        "customer_segment": customer_segment,
        "buyer": economic_buyer,
        "user": end_user,
        "customer_problem": problem_stmt,
        "proposed_solution": solution_stmt,
        "revenue_model": revenue_model,
        "distribution_model": matched_entry["distribution_model"],
        "pricing_mechanism": matched_entry["pricing_mechanism"],
        "pricing_metric": matched_entry["pricing_mechanism"],
        "default_monthly_price": matched_entry["default_monthly_price"],
        "market_segment": matched_entry["market_segment"],
        "market_maturity": matched_entry["market_maturity"],
        "operational_complexity": matched_entry["operational_complexity"],
        "technology_requirements": matched_entry["technology_requirements"],
        "regulatory_considerations": matched_entry["regulatory_considerations"],
        "geographic_dependency": matched_entry["geographic_dependency"],
        "competitive_landscape": matched_entry["competitive_landscape"],
        "plausible_categories": plausible_categories,
        "alternative_classifications": plausible_categories,
        "classification_rationale": classification_rationale,
        "confidence": round(float(confidence), 2),
        "confidence_label": confidence_label,
        "ambiguity_notes": ambiguity_notes,
        "classification_status": classification_status,
        "classification_evidence": {
            "taxonomy_keyword_hits": matched_hits,
            "taxonomy_match_strength": round(taxonomy_strength, 2),
            "actual_classification_confidence": round(float(confidence), 2),
            "description_word_count": word_count,
            "conflicting_evidence": conflicting_evidence,
            "selection_reason": classification_rationale,
            "ml_industry_signal": ml_industry,
            "ml_business_model_signals": ml_business_models,
            "ml_agrees_with_taxonomy": model_agrees,
            "method": "Founder constraint + taxonomy evidence + limited-coverage ML cross-check",
        },
        "operating_model": operating_model,
        "missing_information": missing_info,
        "source": "Founder-Guided Primary Constraint + Universal NLP Taxonomy",
        "available_industries": OFFICIAL_INDUSTRY_CATEGORIES,
    }

    if len(_CLASSIFICATION_CACHE) >= _MAX_CLASSIFICATION_CACHE:
        oldest_k = next(iter(_CLASSIFICATION_CACHE))
        del _CLASSIFICATION_CACHE[oldest_k]
    _CLASSIFICATION_CACHE[cache_key] = copy.deepcopy(result)

    return result


INDUSTRY_METADATA = CATEGORY_TAXONOMY
