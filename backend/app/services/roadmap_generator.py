"""Universal Startup Execution Roadmap Engine for FounderForge AI.

Produces personalized 30/60/90/180-day execution plans dynamically tailored to:
- Detected industry and business category across 25+ sectors
- Business model (B2B SaaS, Marketplace, E-commerce D2C, Hardware Manufacturing, CleanTech, Biotech)
- Operational complexity, technical complexity, regulatory requirements, and starting budget.
- Each task contains all 11 structured attributes: title/name, objective, priority, timeline, estimated cost,
  dependencies, responsible role, deliverable, success metric / measurable outcome, common pitfalls, and guidance notes.
"""
from typing import Any


def _get_cost_str(inr_amount: int, currency: str, curr_sym: str) -> str:
    """Formats cost string respecting currency."""
    if currency == "INR":
        return f"{curr_sym}{inr_amount:,}"
    factor = 0.012 if currency == "USD" else 0.010
    conv = int(round(inr_amount * factor))
    return f"{curr_sym}{conv:,}"


def _make_task(
    name: str,
    objective: str,
    priority: str,
    timeline: str,
    cost_str: str,
    dependency: str,
    role: str,
    deliverable: str,
    success_metric: str,
    pitfalls: str,
    guidance: str,
) -> dict[str, Any]:
    """Constructs a fully populated 11-attribute task dictionary."""
    return {
        "task_name": name,
        "title": name,
        "objective": objective,
        "priority": priority,
        "timeline": timeline,
        "estimated_cost": cost_str,
        "dependency": dependency,
        "dependencies": dependency,
        "responsible_role": role,
        "deliverable": deliverable,
        "measurable_outcome": success_metric,
        "success_metric": success_metric,
        "common_pitfalls": pitfalls,
        "guidance_notes": guidance,
        "completion_status": "Pending",
    }


def _generate_healthtech_clinic_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(2000, currency, curr_sym)
    c_mid = _get_cost_str(15000, currency, curr_sym)
    c_mvp = _get_cost_str(45000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Problem & Clinic Workflow Discovery",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Observe reception workflows in {city} clinics, validate patient no-show friction with 15 doctors, and lock product scope.",
            "detailed_tasks": [
                _make_task(
                    "In-Person Clinic & Receptionist Workflow Shadowing",
                    f"Visit 15 standalone outpatient clinics in {city} to observe how receptionists manage phone appointments, walk-in tokens, and paper records.",
                    "High", "Day 1 – 10", c_low,
                    "Initial clinic contact list in target city", "Founder / Product Lead",
                    "Detailed receptionist workflow friction map and estimated daily no-show rates",
                    "Completed shadowing logs for 15 clinics with observed bottlenecks",
                    "Interviewing doctors between patient consultations rather than observing reception staff directly",
                    "Sit at the front desk for 2 hours during peak morning OPD hours to observe phone interruption frequency."
                ),
                _make_task(
                    "Doctor Value Proposition & Willingness-to-Pay Interviews",
                    "Interview 10 clinic owners/lead doctors regarding lost revenue from no-shows and willingness to pay ₹2,500–₹4,000/mo for automated WhatsApp scheduling.",
                    "Critical", "Day 11 – 18", c0,
                    "Receptionist workflow observations", "Founder / Lead Sales",
                    "Signed interview notes with explicit pricing feedback and feature rankings",
                    "At least 4 clinic owners agreeing to participate in a 30-day closed pilot",
                    "Pitching features instead of asking doctors how much unrecovered revenue no-shows cause them each week",
                    "Show doctors a simple WhatsApp confirmation wireframe before writing backend code."
                ),
                _make_task(
                    "Clickable Prototype & Core Prescription/Scheduling UX Testing",
                    "Create interactive Figma wireframe covering appointment slot booking, automated WhatsApp reminders, and basic digital prescriptions.",
                    "High", "Day 19 – 25", c0,
                    "Willingness-to-pay doctor feedback", "UX Designer / Technical Founder",
                    "Interactive Figma prototype with mobile patient booking and desktop receptionist view",
                    "Receptionist completes an appointment booking flow in <45 seconds without assistance",
                    "Designing a complex hospital ERP with 20 input fields instead of a fast 3-click receptionist flow",
                    "Test prototype usability on a slow front-desk Android tablet or basic Windows laptop."
                ),
                _make_task(
                    "DISHA / Health Data Privacy Compliance Architecture Audit",
                    "Review database schema to ensure compliance with Indian Digital Health Guidelines (DISHA/NDHM) and patient record encryption standards.",
                    "High", "Day 26 – 30", c_low,
                    "Technical architecture blueprint", "Technical Lead / Security Architect",
                    "Security compliance documentation with AES-256 data-at-rest encryption specification",
                    "Zero unencrypted patient personal identifiers stored in plain text",
                    "Assuming standard SaaS security is sufficient for sensitive medical diagnoses and prescriptions",
                    "Ensure prescription data is strictly tenant-isolated and backed up with automated audit logging."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Lean MVP & Closed Doctor Pilot Launch",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Deploy core scheduling & WhatsApp reminder engine across 5 pilot clinics in {city} to prove appointment adherence.",
            "detailed_tasks": [
                _make_task(
                    "Deploy Core Scheduling Engine with WhatsApp Business API",
                    "Build production MVP with real-time slot calendar, automated WhatsApp confirmation triggers, and 24-hr reminder templates.",
                    "Critical", "Day 31 – 45", c_mvp,
                    "Wireframe approval and WhatsApp Business API approval", "Full-Stack Engineer",
                    "Live production web application integrated with verified WhatsApp API gateway",
                    "Automated WhatsApp confirmation delivered to test patient numbers in <10 seconds",
                    "Using unverified personal WhatsApp numbers that get banned for spamming patients",
                    "Set up official Meta WhatsApp Business API through an authorized BSP like Gupshup or Twilio."
                ),
                _make_task(
                    "Onboard 5 Closed Pilot Clinics in Target City",
                    f"Install system at 5 pilot clinics in {city}, train front-desk receptionists, and configure local doctor consulting hours.",
                    "Critical", "Day 46 – 52", c_low,
                    "Live production MVP deployment", "Founder / Customer Success Lead",
                    "5 active clinics successfully booking live daily outpatient appointments",
                    "100+ real patient appointments booked through system in week 1 of pilot",
                    "Handing software to receptionists without hands-on morning training on handling walk-in rushes",
                    "Spend the first two pilot days sitting beside the receptionist during morning consulting hours."
                ),
                _make_task(
                    "Patient Attendance & No-Show Reduction Telemetry Audit",
                    "Track appointment attendance rate across 200 pilot appointments; measure decrease in no-shows compared to historical baseline.",
                    "High", "Day 53 – 60", c0,
                    "Pilot clinic operational data", "Product Lead / Analyst",
                    "Weekly clinic cohort report showing no-show rates before vs after automated WhatsApp reminders",
                    "Measurable reduction of at least 35% in patient no-show rates across pilot clinics",
                    "Relying on doctor memory rather than comparing automated check-in timestamps with booking logs",
                    "Share weekly no-show savings summaries with clinic owners to visually demonstrate recovered revenue."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Paid Conversion & Local Medical Association GTM",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Convert pilot clinics to paid subscriptions and onboard 15 paying outpatient clinics in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Convert 5 Pilot Clinics to Paid Monthly Subscriptions",
                    "Present pilot performance reports showing recovered patient appointment revenue and transition clinics to paid SaaS tiers.",
                    "Critical", "Day 61 – 70", c0,
                    "Demonstrated 35%+ no-show reduction report", "Founder / Business Head",
                    "At least 3 out of 5 pilot clinics signed to paid recurring monthly SaaS contracts (₹2,500–₹3,500/mo)",
                    "60%+ paid conversion rate of pilot clinics",
                    "Extending free pilots indefinitely without an explicit paid contract deadline",
                    "Give pilot clinics a grandfathered 20% discount on 12-month billing in exchange for case-study video."
                ),
                _make_task(
                    "Targeted Outreach to Local Indian Medical Association (IMA) Chapter",
                    f"Present case study at local IMA branch or polyclinic forum in {city} highlighting local doctor testimonials.",
                    "High", "Day 71 – 80", c_low,
                    "Pilot doctor video testimonials", "Founder / Medical Liaison",
                    "Live presentation delivered to 25+ practicing doctors in target city",
                    "15 demo requests booked from independent clinic owners",
                    "Selling software features instead of showing doctor quotes about recovered OPD consulting hours",
                    "Have a well-respected local pilot doctor introduce your presentation or provide a written endorsement."
                ),
                _make_task(
                    "Launch Automated Multi-Doctor Queue & E-Prescription Module",
                    "Release quick-click prescription pad module allowing doctors to generate digital prescriptions via WhatsApp in 30 seconds.",
                    "Medium", "Day 81 – 90", c_mid,
                    "Clinic feedback and paid user requests", "Engineering Lead",
                    "Live e-prescription generator with common drug dosage auto-complete and clinic letterhead PDF export",
                    "70% of pilot doctors adopting digital prescription export for at least half their patients",
                    "Overcomplicating the drug search dropdown with 50,000 unorganized brand names",
                    "Allow doctors to star their top 25 frequently prescribed medicines for instant 1-click addition."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Regional Cluster Scaling & Financial Break-Even",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Scale platform to 45 paying clinics across {city} and achieve positive net monthly operating cash flow.",
            "detailed_tasks": [
                _make_task(
                    "Hire & Deploy Inside B2B Medical Sales Lead",
                    f"Recruit specialized B2B healthcare sales executive experienced in visiting diagnostic centers and polyclinics in {city}.",
                    "High", "Day 91 – 120", c_mid,
                    "Sustained MRR from early paying clinics", "Founder / Sales Manager",
                    "Trained healthcare sales rep conducting 4 in-person clinic demos per day",
                    "Consistent closing rate of 6–8 new paying clinics per month",
                    "Hiring enterprise medical device reps used to 6-month sales cycles instead of fast SaaS closers",
                    "Compensate the sales rep with a generous per-clinic paid onboarding commission tied to 3-month retention."
                ),
                _make_task(
                    "Integrate Diagnostic Lab & Pharmacy Referral Module",
                    "Enable clinics to seamlessly route patient test orders to accredited local diagnostic labs with automated notification.",
                    "Medium", "Day 121 – 150", c_low,
                    "40+ active clinics on platform", "Full-Stack Engineer / Partnership Lead",
                    "Integrated diagnostic lab referral tracking system with test status updates",
                    "200+ monthly diagnostic referrals processed through platform",
                    "Charging referral fees that violate medical council ethics guidelines",
                    "Focus purely on transparent lab tracking software fees without unethical doctor split incentives."
                ),
                _make_task(
                    "Achieve Monthly Operational Break-Even Across Local Clinic Base",
                    "Reach 40–50 paying clinic accounts at ₹3,000/mo to cover all fixed salaries, cloud hosting, and sales overhead.",
                    "Critical", "Day 151 – 180", c0,
                    "Systematic clinic onboarding motion", "Founder / CFO",
                    "Monthly recurring revenue (MRR) of ₹1.2–₹1.5 Lakh surpassing total monthly operating expenses",
                    "Sustained net operational profitability with <3% monthly clinic churn",
                    "Ignoring clinic churn caused by front-desk receptionist staff turnover",
                    "Institute automated quarterly refresher video training for newly hired clinic front-desk staff."
                ),
            ],
        },
    ]


def _generate_foodtech_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(2000, currency, curr_sym)
    c_mid = _get_cost_str(15000, currency, curr_sym)
    c_mvp = _get_cost_str(35000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Campus Supply & Student Demand Mapping",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Map university hostel dining friction in {city}, sign 10 night kitchens, and launch WhatsApp ordering pilot.",
            "detailed_tasks": [
                _make_task(
                    "Hostel Resident Dining Survey & Late-Night Hunger Audit",
                    f"Survey 200 university hostel students across 3 college campuses in {city} regarding midnight food availability and average delivery wait times.",
                    "Critical", "Day 1 – 10", c_low,
                    "Target campus student directory", "Founder / Campus Ambassador",
                    "Documented student dining preference survey analyzing price tolerance (₹60–₹140) and peak ordering hours",
                    "200 completed survey responses with 65%+ expressing frustration with existing midnight delivery options",
                    "Surveying daytime day-scholars who eat at home rather than captive night hostellers",
                    "Run the survey physically inside hostel mess halls between 9 PM and 11 PM for genuine late-night responses."
                ),
                _make_task(
                    "Onboard 8 Night Kitchen & Canteen Vendors",
                    f"Sign pilot partnership with 8 campus canteens and nearby midnight cloud kitchens in {city} for standardized fast-prep menus.",
                    "Critical", "Day 11 – 20", c0,
                    "Student food preference survey findings", "Merchant Lead / Founder",
                    "8 signed kitchen MOUs with fixed 15% platform take-rate and guaranteed <15 min kitchen preparation time",
                    "8 active kitchen partners with verified food hygiene licenses (FSSAI)",
                    "Selecting restaurants with 45-minute preparation times that ruin late-night delivery SLAs",
                    "Strictly curate a tight 5-item menu of high-velocity meals (biryani, rolls, maggi, parathas) that cook in <8 minutes."
                ),
                _make_task(
                    "Launch WhatsApp-Based Concierge Ordering Pilot",
                    "Run manual 10-day WhatsApp ordering group in 2 test hostels to validate ordering frequency and batch delivery logistics.",
                    "High", "Day 21 – 30", c_low,
                    "Partner kitchen menus", "Operations Lead",
                    "Manual WhatsApp ordering channel delivering 40+ orders per night using student runners",
                    "250+ total orders fulfilled with average door-to-door delivery time <28 minutes",
                    "Building a complex custom mobile app before testing if students will actually order via simple chat",
                    "Test batching multiple orders from the same canteen heading to the same hostel wing to slash runner costs."
                ),
            ],
        },
        {
            "phase": "Day 31–60: PWA Launch & Campus Ambassador Network",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Deploy automated web ordering PWA, recruit student hostel runners in {city}, and reach 120 daily orders.",
            "detailed_tasks": [
                _make_task(
                    "Deploy Lightweight Geofenced Web Ordering PWA",
                    "Launch mobile-first web app with real-time kitchen status, UPI instant payment, and live delivery runner tracking.",
                    "Critical", "Day 31 – 45", c_mvp,
                    "Validated WhatsApp ordering flow", "Full-Stack Engineer",
                    "Production PWA accessible on mobile browsers with instant checkout in <60 seconds",
                    "95%+ payment success rate on UPI transactions with zero server crashes during 11 PM rush",
                    "Forcing students to download a 50MB native Android app before they can see tonight's food menu",
                    "Use a browser-based PWA with instant WhatsApp login so students can order in 3 taps without app installation."
                ),
                _make_task(
                    "Recruit & Train Student Campus Delivery Runners",
                    "Hire 10 trustworthy hostel students as part-time midnight delivery runners earning attractive per-drop incentives.",
                    "High", "Day 46 – 52", c_low,
                    "Hostel management permissions", "Operations Lead",
                    "Trained 10-person runner pool equipped with thermal delivery bags and ID cards",
                    "100% of orders delivered within target hostel gate security rules without student complaints",
                    "Relying on external commercial delivery bike riders who are blocked by campus security guards at the main gate",
                    "Employ student residents who already have biometric entry clearance to enter hostel blocks directly."
                ),
                _make_task(
                    "Achieve 100+ Nightly Fulfilled Campus Orders",
                    "Run targeted hostel door-tag guerrilla marketing and referral promotions to scale order density.",
                    "Critical", "Day 53 – 60", c_low,
                    "PWA and runner operations", "Campus Growth Lead",
                    "Daily order dashboard showing 100+ fulfilled nightly transactions across 2 launch campuses",
                    "Sustained 100+ daily orders with customer rating above 4.4/5.0",
                    "Burning budget on paid Instagram ads instead of physical hostel noticeboard posters and word-of-mouth",
                    "Offer a free late-night beverage to hostel wing proctors who refer their floor mates."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Kitchen Automation & Unit Economics Optimization",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Optimize delivery batching to achieve positive gross margins on every campus order in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Deploy Kitchen Order Ticket (KOT) Merchant Dashboard",
                    "Provide partner canteens with soundbox alerts and automated thermal printer integration for instantaneous order queuing.",
                    "High", "Day 61 – 72", c_mid,
                    "Sustained daily order volume", "Technical Lead",
                    "Real-time kitchen order dashboard reducing meal prep time from 16 mins to 9 mins",
                    "Kitchen preparation time decreased by 40% across all 8 vendors",
                    "Relying on kitchen cooks checking their personal WhatsApp during a busy dinner rush",
                    "Provide a dedicated loud audio buzzer tablet to the kitchen counter that chimes until accepted."
                ),
                _make_task(
                    "Optimize Batch Delivery Routing to Maximize Runner Drops",
                    "Group orders into 15-minute dispatch waves so each student runner delivers 3–5 hostel rooms per single trip.",
                    "Critical", "Day 73 – 82", c0,
                    "Kitchen order ticket data", "Operations Analyst",
                    "Automated order dispatch batching algorithm",
                    "Delivery cost per drop reduced from ₹25 to ₹12 through multi-order batching",
                    "Dispatching individual runners for single low-ticket orders that cause operational delivery losses",
                    "Set fixed 20-minute batching windows (e.g. 11:00 PM, 11:20 PM, 11:40 PM) clearly displayed on the user menu."
                ),
                _make_task(
                    "Expand Vendor Base to Premium Night Bakers & Snack Brands",
                    "Add high-margin late-night desserts, cold coffees, and branded snacks to increase average order value (AOV).",
                    "Medium", "Day 83 – 90", c_low,
                    "Customer order history analysis", "Merchant Lead",
                    "4 new dessert and premium beverage vendors added to active menu",
                    "Average order value increased from ₹110 to ₹165",
                    "Adding items that take 25 minutes to bake at midnight",
                    "Focus strictly on ready-to-dispatch chilled beverages and pre-baked brownies that pack in 60 seconds."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Multi-Campus Expansion & Financial Self-Sufficiency",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Expand delivery operations to 5 educational campus clusters in {city} and reach sustained monthly operational profit.",
            "detailed_tasks": [
                _make_task(
                    "Replicate Playbook in 3 Adjacent University Campuses",
                    f"Launch standardized kitchen partner onboarding and campus runner recruitment in neighboring universities in {city}.",
                    "Critical", "Day 91 – 130", c_mid,
                    "Documented campus operations playbook", "Growth Head / Founder",
                    "3 new college clusters live and processing 400+ combined nightly orders",
                    "Total network order volume reaching 500+ daily orders across all campus zones",
                    "Expanding to campuses that allow private cars directly to hostel doors without a captive walking advantage",
                    "Target large residential gated universities with strict gate rules where commercial vehicles cannot enter."
                ),
                _make_task(
                    "Launch Campus Subscription Pass for Zero Delivery Surcharges",
                    "Introduce monthly VIP dining pass (₹149/mo) granting students unlimited free delivery and priority midnight delivery queue.",
                    "High", "Day 131 – 155", c0,
                    "Sustained repeat customer base", "Product Manager",
                    "500 active paying monthly pass subscribers generating upfront recurring cash flow",
                    "Subscriber cohort order frequency increases from 4 to 9 orders per month",
                    "Pricing the pass too low so that high-volume diners erode runner margins",
                    "Enforce a minimum order threshold of ₹99 for free VIP delivery."
                ),
                _make_task(
                    "Achieve Positive Net Operational Profitability",
                    "Cover all regional hosting, runner wages, customer support, and founder stipends from monthly commission take.",
                    "Critical", "Day 156 – 180", c0,
                    "Multi-campus order scale", "Founder / Financial Lead",
                    "Monthly gross commission take surpassing total fixed operating expenses",
                    "Sustained positive net operating profit across all active campuses",
                    "Neglecting seasonal campus semester breaks when hostels empty out",
                    "Build contingency plans to pivot fleet capacity to corporate IT parks and hospital zones during summer break."
                ),
            ],
        },
    ]


def _generate_agritech_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(3000, currency, curr_sym)
    c_mid = _get_cost_str(18000, currency, curr_sym)
    c_mvp = _get_cost_str(40000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Farmer Village Discovery & Machinery Mapping",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Survey 30 smallholder farmers in {city} district, map 20 tractor owners, and validate custom hiring demand.",
            "detailed_tasks": [
                _make_task(
                    "Mandi & Gram Panchayat Field Discovery Interviews",
                    f"Visit local agricultural mandis and village panchayats in {city} district to interview 30 smallholder farmers (1–5 acres).",
                    "Critical", "Day 1 – 12", c_low,
                    "District agrarian village map", "Founder / Agri Field Lead",
                    "Documented farmer machinery rental pain points, peak seasonal waiting delays, and current middleman fees",
                    "30 structured farmer interviews completed across 5 neighboring villages",
                    "Interviewing wealthy large landholders who already own all their machinery instead of small tenant farmers",
                    "Interview farmers who cultivate under 5 acres and rely entirely on hired machinery for land preparation."
                ),
                _make_task(
                    "Map 20 Commercial Tractor & Harvester Owners",
                    "Audit local tractor and implement owners (rotavators, seed drills, harvesters) regarding idle machine capacity.",
                    "High", "Day 13 – 22", c_low,
                    "Village survey contacts", "Agronomy Partnership Lead",
                    "Directory of 20 verified equipment owners with machine types, age, hourly tariff, and operating radius",
                    "15 machinery owners agreeing in principle to list idle equipment on shared dispatch platform",
                    "Assuming machine owners will use a complex English smartphone app without personal phone trust",
                    "Build relationship with village tractor drivers who know which machines sit idle in neighboring barns."
                ),
                _make_task(
                    "Validate Assisted Voice/WhatsApp Booking Workflow",
                    "Test assisted booking service where farmers call a local vernacular hotline or message WhatsApp to request machinery.",
                    "Critical", "Day 23 – 30", c_low,
                    "Machinery owner directory", "Operations Lead",
                    "Operational vernacular hotline processing 15 test farm machinery rentals",
                    "15 successful tractor dispatches fulfilled with zero farmer payment disputes",
                    "Expecting rural farmers to type on complex mobile interfaces during active field sowing season",
                    "Use local vernacular voice calling and WhatsApp audio notes as the primary input mechanism for farmers."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Village Entrepreneur (VLE) Network & MVP Launch",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Appoint 10 Village Level Entrepreneurs (VLEs) across {city} district and deploy assisted booking engine.",
            "detailed_tasks": [
                _make_task(
                    "Deploy Vernacular Custom Hiring Booking Engine",
                    "Launch mobile-friendly dispatch PWA supporting local regional language, machinery telematics tracking, and SMS booking alerts.",
                    "Critical", "Day 31 – 45", c_mvp,
                    "Field booking workflow specs", "Full-Stack Engineer",
                    "Live vernacular platform with operator dispatch console and SMS notifications",
                    "Zero downtime during morning peak booking hours (6 AM – 9 AM)",
                    "Building an app that requires 4G internet in fields with spotty 2G mobile connectivity",
                    "Design the app with offline caching and SMS fallback so bookings sync when connectivity resumes."
                ),
                _make_task(
                    "Recruit & Incentivize 10 Village Level Entrepreneurs (VLEs)",
                    "Partner with local village kirana shopkeepers and fertilizer dealers as VLE booking agents earning ₹50/acre booking commission.",
                    "Critical", "Day 46 – 54", c_low,
                    "Rural commercial network", "Field Operations Lead",
                    "10 active VLE agents equipped with promotional banners and booking portal access",
                    "Each VLE generating at least 5 machinery booking requests per week",
                    "Relying on direct digital marketing in rural villages where physical local shopkeeper trust is paramount",
                    "Pay VLEs their commission in cash or instant UPI within 24 hours of successful job completion to build fierce loyalty."
                ),
                _make_task(
                    "Execute 80 Fulfilled Farm Mechanization Bookings",
                    "Coordinate machinery dispatches during seasonal sowing/harvesting window across 10 participating villages.",
                    "High", "Day 55 – 60", c0,
                    "VLE booking agent network", "Dispatch Coordinator",
                    "Field operations log showing 80+ fulfilled machinery rental hours/acres",
                    "100% of booked equipment arriving at farmer plots within 2 hours of promised time",
                    "Equipment breakdowns in the field without backup machinery replacement protocols",
                    "Maintain a reserve list of 3 on-call tractor operators in each cluster for emergency dispatch replacements."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Quality Assurance & FPO Institutional Partnerships",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Formalize partnerships with 2 Farmer Producer Organizations (FPOs) and improve machine utilization in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Sign MoUs with 2 Registered Farmer Producer Organizations (FPOs)",
                    f"Present mechanization platform to directors of 2 local FPOs representing 1,000+ farmers in {city} district.",
                    "Critical", "Day 61 – 72", c_low,
                    "Demonstrated 80+ successful farmer booking track record", "Founder / Agronomy Head",
                    "2 signed FPO agreements making the platform their official custom hiring recommendation partner",
                    "Access to combined network of 1,200+ verified farming households",
                    "Pitching to FPO boards without demonstrating verifiable diesel savings and lower hourly rental rates",
                    "Show FPO leadership how aggregate machinery scheduling cuts empty tractor transit mileage by 30%."
                ),
                _make_task(
                    "Implement GPS Machinery Telematics & Acreage Verification",
                    "Equip 15 partner tractors with low-cost GPS trackers to automatically measure cultivated acreage and engine run hours.",
                    "High", "Day 73 – 82", c_mid,
                    "FPO equipment commitments", "Hardware & IoT Lead",
                    "Live telematics dashboard tracking tractor location, cultivated area, and fuel consumption",
                    "Acreage measurement accuracy within 5% of physical field boundaries",
                    "Relying on tractor driver manual hour meter readings that lead to disputes with farmers",
                    "Automate acreage calculation via GPS boundary mapping so farmers pay strictly for actual land plowed."
                ),
                _make_task(
                    "Launch Seasonal Advance Booking Campaign for Kharif/Rabi Crops",
                    "Enable farmers to pre-book combine harvesters and rotavators 3 weeks prior to harvesting season with price-lock guarantee.",
                    "High", "Day 83 – 90", c_low,
                    "FPO member list and VLE channels", "Growth Lead",
                    "Advance booking ledger with 150+ pre-booked machinery rental slots",
                    "Zero slot cancellations during critical harvest window",
                    "Promising machine delivery during harvest peak without verified machine availability",
                    "Require machine owners to lock calendar dates with advance fuel deposit guarantee."
                ),
            ],
        },
        {
            "phase": "Day 91–180: District Scale & Custom Hiring Center Network",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Expand custom hiring operations across 40 villages in {city} district and achieve sustained operating profitability.",
            "detailed_tasks": [
                _make_task(
                    "Expand VLE Network to 30 Agrarian Villages",
                    f"Scale VLE booking agent network across adjacent talukas and mandals in {city} district.",
                    "Critical", "Day 91 – 130", c_mid,
                    "Proven VLE operating playbook", "Field Operations Head",
                    "30 active VLE agents generating 300+ monthly machinery booking requests",
                    "Network covering 25,000+ cultivable agricultural acres",
                    "Expanding into villages with different soil types and machinery requirements without proper equipment auditing",
                    "Audit soil characteristics and local crop patterns (paddy vs sugarcane vs cotton) before deploying specific implements."
                ),
                _make_task(
                    "Integrate Agri-Input Supplier Marketplace Linkage",
                    "Allow equipment-booking farmers to purchase certified seeds and bio-fertilizers delivered directly to their tractor dispatch point.",
                    "Medium", "Day 131 – 155", c_low,
                    "High farmer retention data", "Commercial Partnerships Lead",
                    "Pilot input delivery service integrated with 5 local licensed agri-dealers",
                    "₹2 Lakh in complementary agri-input sales with 8% gross commission",
                    "Selling uncertified input brands that damage crop yields and ruin farmer trust",
                    "Partner strictly with government-certified seeds and reputable national bio-fertilizer brands."
                ),
                _make_task(
                    "Achieve District-Level Cash Flow Profitability",
                    "Reach 400+ monthly fulfilled machinery rental hours to cover all VLE payouts, server costs, and field operations staff.",
                    "Critical", "Day 156 – 180", c0,
                    "30-village scale", "Founder / Financial Lead",
                    "Monthly commission revenue exceeding ₹1.5 Lakh with net operational profitability",
                    "Sustained operating profit with 80%+ repeat booking rate among smallholder farmers",
                    "Underestimating machine downtime during monsoon rainy weeks",
                    "Diversify machinery offerings to include post-harvest threshers and haulage trolleys during off-peak rainy months."
                ),
            ],
        },
    ]


def _generate_agritech_produce_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(4000, currency, curr_sym)
    c_mid = _get_cost_str(20000, currency, curr_sym)
    c_mvp = _get_cost_str(45000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Farmer FPO & Commercial Buyer Discovery",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Survey 30 fresh produce farmers in {city} agrarian periphery, interview 15 commercial restaurant/retail buyers, and map seasonal crop harvest cycles.",
            "detailed_tasks": [
                _make_task(
                    "Farm-Gate & Mandi Farmer Discovery Interviews",
                    f"Visit village agricultural clusters and mandis around {city} to interview 30 vegetable/fruit farmers regarding produce price realization and APMC transit losses.",
                    "Critical", "Day 1 – 10", c_low,
                    "District agrarian village directory", "Founder / Agronomy Field Lead",
                    "Documented farmer interview records analyzing price spreads, middleman commissions, and harvest volumes",
                    "30 completed farmer interviews with at least 15 expressing willingness to list daily produce",
                    "Interviewing commercial cash-crop farmers (cotton, tobacco) instead of high-velocity fresh vegetable growers",
                    "Focus interviews on tomato, onion, chili, and leafy greens farmers who experience rapid perishability."
                ),
                _make_task(
                    "Commercial Buyer Procurement & Willingness-to-Pay Interviews",
                    f"Interview 15 restaurant owners, supermarket procurement managers, and food-processing buyers in {city} regarding daily vegetable sourcing and delivery SLAs.",
                    "Critical", "Day 11 – 20", c0,
                    "Farmer harvest observations", "Founder / Commercial Sales Lead",
                    "Detailed buyer procurement criteria matrix covering daily order sizes, delivery timing (4–7 AM), and quality rejection norms",
                    "10 commercial buyers confirming willingness to test a 30-day pilot for direct produce sourcing",
                    "Pitching features instead of understanding buyer rejection thresholds for damaged produce",
                    "Ask chefs and supermarket managers what percentage of mandi deliveries get discarded for poor grading."
                ),
                _make_task(
                    "FPO Partnership & Quality Grading Protocol Setup",
                    f"Establish informal partnerships with 2 Farmer Producer Organizations (FPOs) in {city} district to define Grade A/B produce sorting standards.",
                    "High", "Day 21 – 25", c0,
                    "Buyer quality criteria matrix", "Agronomy Partnership Lead",
                    "Written FPO partnership terms and standardized visual grading guide for top 5 regional vegetable crops",
                    "2 active FPOs agreeing to aggregate produce for morning dispatch",
                    "Trying to enforce complex lab testing instead of simple visual crate sorting for early orders",
                    "Use standardized plastic crates and photo grading on WhatsApp to agree on quality before dispatch."
                ),
                _make_task(
                    "APMC Compliance & Food Safety Regulatory Audit",
                    f"Review state APMC direct-marketing regulations, FSSAI registration requirements, and digital payment compliance in {city}.",
                    "High", "Day 26 – 30", c_low,
                    "Corporate legal guidelines", "Legal / Compliance Advisor",
                    "Verified compliance documentation covering direct farm procurement permits and GST invoicing for agricultural commodities",
                    "FSSAI food trading license application submitted and clear APMC direct-purchase clearance",
                    "Assuming all agricultural produce is completely exempt from invoicing and transport documentation",
                    "Ensure digital delivery receipts include transit e-way bills if consignment thresholds require them."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Assisted Sourcing Pilot & Logistics Dispatch",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Execute 50 assisted wholesale produce procurement orders between 10 farmers and 5 commercial buyers in {city} with <3% spoilage.",
            "detailed_tasks": [
                _make_task(
                    "Concierge WhatsApp Ordering & Price Matching Pilot",
                    f"Run manual assisted daily procurement channel where commercial buyers in {city} post evening orders and farmers receive morning harvest pickups.",
                    "Critical", "Day 31 – 42", c_low,
                    "FPO and buyer pilot commitments", "Operations Coordinator",
                    "50 completed wholesale produce deliveries with logged transaction value, farmer payouts, and buyer confirmations",
                    "At least ₹5 Lakh in cumulative pilot GMV processed with positive buyer satisfaction feedback",
                    "Building custom billing software before testing whether restaurants will order via chat messages",
                    "Use a daily 6 PM WhatsApp broadcast showing tomorrow morning's fresh farm-gate availability and prices."
                ),
                _make_task(
                    "Farm-to-Kitchen Morning Transport Routing",
                    f"Partner with 3 local commercial tempo operators in {city} for geofenced farm-to-kitchen morning delivery between 4 AM and 7 AM.",
                    "High", "Day 43 – 52", c_mid,
                    "Concierge ordering volume", "Logistics Coordinator",
                    "Dedicated morning delivery network with verified vehicle capacity, transit crates, and on-time arrival tracking",
                    "95%+ on-time deliveries completed before restaurant kitchen prep shifts begin",
                    "Using daytime delivery when traffic congestion delays produce and wilts green vegetables",
                    "Deliver produce directly to the kitchen loading dock before 7 AM so chefs inspect before service."
                ),
                _make_task(
                    "Digital Escrow & Rapid Farmer Settlement Testing",
                    "Test 24-hour digital payment settlement to farmers upon electronic delivery confirmation by the commercial buyer.",
                    "Critical", "Day 53 – 60", c_low,
                    "Assisted delivery workflow", "Finance Lead / Founder",
                    "Automated payment disbursement workflow ensuring zero cash leakage and <24h farmer payout cycle",
                    "100% of pilot farmers paid within 24 hours of delivery acceptance, establishing strong local trust",
                    "Offering loose 30-day credit to restaurants that traps marketplace working capital",
                    "Enforce strict 7-day payment cycles for buyers and require security deposits for credit orders."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Marketplace PWA Launch & Buyer Liquidity Building",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Deploy B2B digital ordering PWA, onboard 125 active transacting farmers and 25 commercial buyers in {city}, reaching ₹25 Lakh monthly GMV.",
            "detailed_tasks": [
                _make_task(
                    "Deploy Farmer & Commercial Buyer Marketplace PWA",
                    "Launch mobile-responsive web portal with live daily produce price benchmarks, crop availability listings, and automated digital purchase orders.",
                    "Critical", "Day 61 – 72", c_mvp,
                    "Assisted pilot feedback and workflow logs", "Lead Full-Stack Developer",
                    "Production PWA deployed with role-based buyer and farmer interfaces, SMS alerts, and UPI/NEFT payment gateway",
                    "150 registered users with 70%+ of weekly orders placed digitally through the web portal",
                    "Designing complex desktop software that farmers cannot easily navigate on vernacular mobile screens",
                    "Provide 1-click voice and WhatsApp login options with high-contrast crop photos."
                ),
                _make_task(
                    "Commercial Buyer Weekly Procurement Subscriptions",
                    f"Sign 25 restaurants, caterers, and supermarkets in {city} for recurring weekly standing orders of staple vegetables (potatoes, onions, tomatoes).",
                    "High", "Day 73 – 82", c0,
                    "PWA ordering platform live", "B2B Sales Lead",
                    "25 signed recurring procurement contracts generating predictable baseline GMV and route density",
                    "₹20 Lakh+ monthly recurring GMV locked in standing procurement orders",
                    "Focusing solely on rare specialty herbs with erratic demand instead of high-volume kitchen staples",
                    "Anchor commercial accounts with staple high-volume vegetables to secure consistent daily truck utilization."
                ),
                _make_task(
                    "Calibrate Crop Demand Forecasting & Price Comparison Engine",
                    f"Integrate historical mandi arrival data from regional APMCs in {city} to forecast weekly buyer demand and advise farmers on optimal harvest timing.",
                    "High", "Day 83 – 90", c_low,
                    "Aggregated ordering logs and mandi APMC records", "Data / AI Engineer",
                    "Automated daily price comparison tool and crop availability forecast visible on buyer and farmer dashboards",
                    "Price comparison transparency increases buyer platform order retention by 25%+",
                    "Treating crop forecasts as absolute guarantees rather than statistical ranges",
                    "Clearly display forecast confidence intervals and note that extreme weather may alter harvest dates."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Regional Aggregation, Commercial Contracts & Scaling",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Scale to 500 registered farmers, 50 commercial buyers, achieve unit-level contribution profitability, and expand procurement to neighboring agricultural districts.",
            "detailed_tasks": [
                _make_task(
                    "Institutional Supermarket & Food Processor Annual Contracts",
                    f"Secure formal produce procurement agreements with 5 regional supermarket chains and food processing units in and around {city}.",
                    "Critical", "Day 91 – 130", c_mid,
                    "Proven fulfillment track record and quality ratings", "Founder / Enterprise Growth Head",
                    "5 signed annual enterprise supply agreements with defined monthly volume commitments and 5% marketplace commission",
                    "Total monthly marketplace GMV exceeding ₹50 Lakh with sustained buyer retention",
                    "Accepting 60-day credit terms without factoring or digital buyer mandates that strain working capital",
                    "Partner with trade finance and digital invoice discounting platforms to fund enterprise credit cycles."
                ),
                _make_task(
                    "Farm-Gate Sorting & Aggregation Collection Center",
                    f"Establish lightweight rural collection hub in agrarian belt near {city} for centralized produce inspection, digital weighing, and crate packing.",
                    "High", "Day 131 – 155", c_mid,
                    "Enterprise order volume requirements", "Operations & Supply Chain Lead",
                    "Operational rural collection center reducing individual farm pickup stops from 25 to 3 consolidated truck loads",
                    "Per-kg logistics fulfillment cost reduced by 30% through consolidated truck dispatch",
                    "Building expensive concrete warehouse structures before volume justifies capital expenditure",
                    "Lease an existing rural shed or FPO godown on a flexible monthly arrangement with weighing scales."
                ),
                _make_task(
                    "Achieve Positive Unit Contribution & Sustained Operating Profit",
                    "Optimize 5% marketplace commission and logistics coordination fees to fully cover all platform hosting, field staff, and operating expenses.",
                    "Critical", "Day 156 – 180", c0,
                    "Consolidated aggregation logistics", "Founder / Financial Lead",
                    "Monthly platform revenue comfortably exceeding monthly operating expenses with 6+ months cash runway",
                    "Sustained operating profitability with <2% produce transit loss and 85%+ repeat commercial buyer cohort",
                    "Subsidizing transport freight out of commission to win volume, leading to negative unit contribution",
                    "Pass freight costs transparently to buyers or bundle logistics fees into total landed price per kg."
                ),
            ],
        },
    ]


def _generate_grocery_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(5000, currency, curr_sym)
    c_mid = _get_cost_str(25000, currency, curr_sym)
    c_high = _get_cost_str(75000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Dark Store Siting & Mandi Supply Chain Setup",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Lease initial 600–1,000 sq ft micro-fulfillment dark store in {city}, establish APMC mandi wholesale procurement, and secure FSSAI licensing.",
            "detailed_tasks": [
                _make_task(
                    "High-Density Residential Cluster & Dark Store Location Selection",
                    f"Analyze residential apartment density and road connectivity in {city} to select a low-rent ground-floor micro-warehouse site with 10–15 min delivery reach.",
                    "Critical", "Day 1 – 10", c_mid,
                    "City demographic and apartment society mapping", "Founder / Operations Lead",
                    "Signed commercial lease agreement for 600–1,000 sq ft dark store with 3-phase power and loading access",
                    "Site lease finalized within ₹20,000–₹35,000/mo rental budget in target cluster",
                    "Leasing prime street-facing retail storefronts at 4x cost instead of back-alley micro-fulfillment centers",
                    "Dark stores do not need foot-traffic visibility; prioritize cheap rent, fast scooter road access, and reliable 3-phase power."
                ),
                _make_task(
                    "Direct Mandi & FMCG Wholesale Distributor Supply Linkage",
                    f"Establish daily early-morning fresh vegetable procurement at local APMC wholesale mandi in {city} and open direct distributor accounts for top 200 FMCG SKUs.",
                    "Critical", "Day 11 – 20", c_low,
                    "Dark store lease finalization", "Procurement Manager / Co-founder",
                    "Signed supply agreements with 3 mandi produce aggregators and 2 FMCG wholesale distributors",
                    "Wholesale pricing secured at 22–32% gross margin below retail MRP",
                    "Buying inventory from local cash-and-carry retailers at slim 8% margins rather than wholesale distributors",
                    "Negotiate 7-day payment credit terms once initial volume crosses ₹50,000/week with distributors."
                ),
                _make_task(
                    "FSSAI Food Safety Licensing & Municipal Trade Clearances",
                    f"File and secure FSSAI Central/State Food Business Operator license, GST registration, and local municipal health trade license in {city}.",
                    "High", "Day 21 – 25", c_low,
                    "Dark store lease and property tax receipt", "Compliance Specialist / Legal Advisor",
                    "Active FSSAI License certificate and GSTIN documentation displayed in facility",
                    "Zero regulatory or food safety compliance violations during inspections",
                    "Commencing grocery delivery without FSSAI registration, risking immediate municipal sealing and penalties",
                    "Use a reputable local FSSAI consultant to expedite inspection and documentation approval."
                ),
                _make_task(
                    "Initial Fast-Moving SKU Catalog Setup & Barcode Master",
                    "Curate initial 800 high-velocity SKUs (fresh vegetables, milk, bread, eggs, cooking oil, pulses, daily essentials) with barcode scanning taxonomy.",
                    "High", "Day 26 – 30", c0,
                    "Distributor price sheets and mandi agreements", "Catalog Lead / Full-Stack Engineer",
                    "Digital product catalog with high-res product photos, net weights, MRP, and EAN barcode mappings",
                    "800 active SKUs uploaded with zero inventory barcode scanning errors in test scans",
                    "Cataloging 5,000 slow-moving specialty items that tie up working capital and create dead stock",
                    "Focus strictly on high-frequency daily household essentials that turn over every 2–4 days."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Dark Store Fit-Out, Runner Fleet & PWA Ordering Launch",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Complete warehouse racking, install commercial chillers, hire 8 delivery runners in {city}, and launch customer ordering app.",
            "detailed_tasks": [
                _make_task(
                    "Dark Store Racking, Cold Storage & Pick-Pack Layout Setup",
                    "Install heavy-duty slotted angle racks, temperature-controlled vegetable crates, and double-door commercial display chillers (2°C–8°C for dairy/produce).",
                    "Critical", "Day 31 – 42", c_high,
                    "Dark store site possession and power setup", "Warehouse Supervisor / Operations Lead",
                    "Fully equipped dark store with ergonomic pick-path layout enabling pickers to assemble baskets in <120 seconds",
                    "Refrigeration maintaining steady 4°C temperature with backup power inverter installed",
                    "Placing fast-moving milk and bread at the far end of the warehouse, doubling picker transit time",
                    "Place top 50 daily items closest to the dispatch packing counter to minimize picker walking distance."
                ),
                _make_task(
                    "Deploy Customer Ordering PWA & Picker Warehouse App",
                    "Launch lightweight mobile-first web app (PWA) with instant UPI checkout, and companion picker Android app with live barcode inventory decrement.",
                    "Critical", "Day 43 – 52", c_mid,
                    "Product catalog and payment gateway credentials", "Full-Stack Engineer",
                    "Live production ordering app with real-time stock availability and automated picker dispatch queue",
                    "End-to-end order placement to picker ticket generation under 5 seconds",
                    "Building a bulky native app that requires 80MB downloads before a customer can buy a carton of milk",
                    "Use a progressive web app with WhatsApp login and instant Razorpay/UPI intent checkout for 30-second reorders."
                ),
                _make_task(
                    "Recruit & Train 8 Local Delivery Runners with Delivery Gear",
                    f"Recruit 8 verified delivery partners equipped with two-wheelers/EV scooters, insulated grocery crates, and branded uniform shirts in {city}.",
                    "High", "Day 53 – 60", c_mid,
                    "Dark store location and dispatch bay setup", "Fleet Operations Lead",
                    "8 trained delivery runners with verified driving licenses, Aadhaar checks, and road safety gear",
                    "Delivery runners complete test simulated run to boundary apartment society in <12 minutes",
                    "Underpaying delivery riders leading to sudden ghosting during peak morning milk delivery rush (6 AM – 9 AM)",
                    "Implement a guaranteed base attendance pay plus a ₹25–₹35 per-drop completion bonus for on-time delivery."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Apartment Society Penetration & Spoilage Control",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Acquire 500 active households across 8 gated societies in {city}, maintain <3% produce wastage, and reach 180 daily orders.",
            "detailed_tasks": [
                _make_task(
                    "Gated Society Permission & Direct Resident Association (RWA) Outreach",
                    f"Partner with management committees of 8 high-density apartment communities in {city} for exclusive morning delivery access and resident society app banners (MyGate / NoBrokerHood).",
                    "Critical", "Day 61 – 72", c_low,
                    "Live delivery operations and safety clearance", "Founder / Growth Lead",
                    "Official entry permission and gate pass clearance for delivery fleet across all 8 partner complexes",
                    "Direct reach into 2,500+ resident households with resident app endorsement",
                    "Distributing loose paper flyers that get swept away by security guards instead of digital community notices",
                    "Sponsor an eco-friendly vegetable sampling stall during Sunday morning society walking hours."
                ),
                _make_task(
                    "Fresh Produce Cold-Chain Spoilage & Markdown Management Protocol",
                    "Implement dynamic daily price markdown algorithm for leafy vegetables after 6 PM and anaerobic crate storage to cap fresh produce wastage under 3%.",
                    "Critical", "Day 73 – 82", c0,
                    "Daily inventory logs and waste tracking", "Procurement Lead / Store Manager",
                    "Daily wastage audit dashboard tracking shrinkage percentage by SKU category",
                    "Fresh produce spoilage rate kept strictly below 3.0% of procurement value (vs 8–12% industry baseline)",
                    "Throwing unsold vegetables away at full loss rather than discounting evening clearance bundles at 40% off",
                    "Bundle morning leftovers into subsidized 'curry packs' or sell to nearby dining canteens at break-even by 8 PM."
                ),
                _make_task(
                    "Automate Morning Essentials Recurring Subscription",
                    "Introduce daily milk, curd, and fresh bread recurring schedule allowing customers to set auto-reorder with zero delivery charge.",
                    "High", "Day 83 – 90", c_low,
                    "PWA ordering engine", "Product Engineer",
                    "Active recurring delivery engine fulfilling daily morning essentials before 7:30 AM automatically",
                    "250+ households signed up for daily morning milk/bread recurring replenishment",
                    "Failing to fulfill morning essentials by 7:30 AM before school/work departures, causing angry customer churn",
                    "Dispatch early-morning subscription runs in dedicated batch routes between 5:30 AM and 7:00 AM before on-demand rush."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Unit Contribution Optimization & Dark Store Expansion",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Achieve positive contribution margin per grocery basket in {city} and prepare second dark store micro-warehouse site.",
            "detailed_tasks": [
                _make_task(
                    "Private-Label Staples & Direct Farm Sourcing Integration",
                    f"Partner directly with farmer collectives in {city} hinterland for potatoes, onions, and grains, and launch private-label packaged staples at 38%+ gross margin.",
                    "High", "Day 91 – 125", c_mid,
                    "Predictable daily order volume", "Procurement Head / Co-founder",
                    "5 private-label staple SKUs (flour, pulses, rice) launched with quality packaging and Agmark certification",
                    "Blended gross margin across all orders improved from 18% to 25.5%",
                    "Packaging private label in unbranded flimsy polythene bags that look cheap to middle-class consumers",
                    "Invest in food-grade vacuum-sealed printed pouches with transparent windows so buyers inspect grain quality."
                ),
                _make_task(
                    "Delivery Batching & Runner Utilization Algorithm Optimization",
                    "Deploy intelligent order pooling to bundle orders heading to the same apartment tower within a 15-minute delivery window.",
                    "Critical", "Day 126 – 150", c0,
                    "Geographic delivery tracking data", "Operations Data Analyst",
                    "Automated routing module increasing drops per rider hour from 2.1 to 3.8",
                    "Average delivery cost per order reduced from ₹42 to ₹24, achieving positive net unit contribution",
                    "Chasing unrealistic 7-minute delivery promises that cause runner accidents and prohibit order batching",
                    "A reliable 15–20 minute delivery window allows 3 drops per trip, transforming unit economics into profitability."
                ),
                _make_task(
                    "Achieve Dark Store Operating Break-Even & Site Second Hub",
                    f"Surpass 350 daily delivered orders at initial dark store to cover all rent, electricity, runner payouts, and salaries from gross retail margin.",
                    "Critical", "Day 151 – 180", c_mid,
                    "Sustained 500+ household retention", "Founder / CFO",
                    "Dark store financial statement showing net monthly operational profitability of ₹75,000+",
                    "Positive net operating profit for 2 consecutive months and letter of intent signed for 2nd hub location in {city}",
                    "Opening a second dark store before the first hub proves positive operational unit contribution",
                    "Replicate the exact operational blueprint and SKU assortment only after Hub 1 cash flow is fully positive."
                ),
            ],
        },
    ]


def _generate_streaming_media_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(5000, currency, curr_sym)
    c_mid = _get_cost_str(30000, currency, curr_sym)
    c_high = _get_cost_str(80000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Content Licensing Rights & Streaming Tech Architecture",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Secure digital rights for initial content catalog, clear copyright clearances, and establish adaptive bitrate CDN streaming pipeline.",
            "detailed_tasks": [
                _make_task(
                    "Content Licensing Agreements & Master Rights Acquisition",
                    "Negotiate non-exclusive digital distribution agreements with independent film studios, regional creators, or audio publishers for initial 50-title catalog.",
                    "Critical", "Day 1 – 12", c_high,
                    "Content acquisition pipeline", "Head of Content / Founder",
                    "Signed distribution agreements with verified copyright ownership documentation and royalty terms",
                    "50 high-quality media titles legally cleared for SVOD streaming with zero copyright disputes",
                    "Streaming content with vague verbal permissions or ambiguous territory rights, exposing platform to copyright litigation",
                    "Ensure contract explicitly covers digital OTT subscription streaming rights and indemnification clauses."
                ),
                _make_task(
                    "Cloud Video Transcoding & Adaptive Bitrate CDN Pipeline Setup",
                    "Configure cloud video encoding (HLS / DASH) with multi-resolution renditions (360p to 1080p/4K) and global CDN distribution edge caching.",
                    "Critical", "Day 13 – 22", c_mid,
                    "Master media source files", "Streaming Architect / Lead DevOps",
                    "Automated ingestion and transcoding pipeline converting raw files into encrypted multi-bitrate streams",
                    "Video playback latency under 1.5 seconds with zero buffering on 4G cellular connections",
                    "Storing raw MP4 files on a basic web server without adaptive bitrate streaming, causing stutter on slow mobile networks",
                    "Use AWS Elemental MediaConvert / Bitmovin or open-source FFmpeg pipelines with Cloudflare Stream for cost-effective HLS delivery."
                ),
                _make_task(
                    "DRM Protection & Content Security Compliance",
                    "Integrate Widevine / FairPlay Digital Rights Management (DRM) to prevent screen recording, stream ripping, and unauthorized redistribution.",
                    "High", "Day 23 – 30", c_low,
                    "Transcoding pipeline architecture", "Security Engineer",
                    "Active DRM license server integrated with player SDK across web and mobile platforms",
                    "100% of premium catalog assets encrypted with zero unauthorized stream decryptions",
                    "Neglecting DRM and having premium licensed content ripped and posted to Telegram channels within 24 hours",
                    "Implement watermarking with user account IDs on video playback frames to deter illegal recording."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Cross-Platform Player Apps & Subscription Gateway",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": "Deploy responsive web streaming portal, Android/iOS mobile player apps, and automated recurring subscription billing.",
            "detailed_tasks": [
                _make_task(
                    "Build Custom Video Player with Resume Playback & Subtitle Support",
                    "Develop cross-platform media player featuring gesture controls, playback speed toggles, multi-language audio tracks, and VTT subtitle support.",
                    "Critical", "Day 31 – 44", c_mid,
                    "DRM-encrypted stream feeds", "Lead Mobile / Frontend Engineer",
                    "Production video player SDK integrated into web portal and Android app",
                    "Cross-device playback resume accuracy within 2 seconds of last watched timestamp",
                    "Building custom video rendering engine from scratch instead of using battle-tested ExoPlayer (Android) and Video.js / Shaka Player (Web)",
                    "Adopt established open-source player libraries and customize only the branding and gesture controls."
                ),
                _make_task(
                    "Integrate Recurring Subscription Billing (UPI AutoPay & Card Mandates)",
                    "Implement multi-tier recurring subscription billing engine (Monthly, Quarterly, Annual) with RBI e-mandate and UPI AutoPay compliance.",
                    "Critical", "Day 45 – 53", c_low,
                    "Merchant payment gateway accounts", "Backend Software Engineer",
                    "Automated subscription engine handling trial conversions, automatic renewals, and failed payment dunning",
                    "Payment authorization success rate exceeding 90% across UPI AutoPay and major credit/debit cards",
                    "Relying solely on one-time payments requiring manual monthly renewal, leading to 60%+ subscriber cliff drop-offs",
                    "Use UPI AutoPay recurring mandates (supported by PhonePe/Paytm/GPay) to maximize monthly renewal retention in India."
                ),
                _make_task(
                    "Launch 14-Day Free Trial Cohort with 500 Early Viewers",
                    "Onboard 500 targeted early entertainment enthusiasts on a 14-day free trial with card/UPI pre-authorization to validate streaming QoS.",
                    "High", "Day 54 – 60", c_low,
                    "Production platform launch", "Growth Marketing Lead",
                    "500 active trial accounts streaming content with telemetry tracking watch time and dropout points",
                    "Average watch time exceeding 45 minutes per active daily user with <2% player crash rate",
                    "Offering free access without pre-authorizing payment, resulting in 95% dropout when trial expires",
                    "Collect zero-charge UPI auto-debit pre-mandates upfront with transparent cancellation notifications before billing."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Viewer Retention Tuning & Creator Community Expansion",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": "Achieve 30%+ paid trial conversion, optimize bandwidth CDN delivery costs, and release 20 new catalog titles.",
            "detailed_tasks": [
                _make_task(
                    "Trial-to-Paid Subscription Conversion Optimization",
                    "Execute automated behavioral push notifications and email triggers recommending personalized watch lists 3 days before trial ends.",
                    "Critical", "Day 61 – 72", c0,
                    "Trial cohort telemetry data", "Growth Product Manager",
                    "Automated dunning and renewal reminder workflows with 1-click continuation",
                    "Paid subscription conversion rate surpassing 28% of qualified trial signups",
                    "Spamming trial users with generic notifications instead of reminding them about uncompleted shows in their watchlist",
                    "Trigger notifications highlighting the next unviewed episode of series they started."
                ),
                _make_task(
                    "Bandwidth & CDN Egress Cost Optimization",
                    "Tune HLS encoding ladder and implement peer-assisted CDN or edge caching to cut streaming data egress costs per hour watched by 40%.",
                    "Critical", "Day 73 – 82", c_low,
                    "Streaming bandwidth consumption analytics", "Streaming DevOps Engineer",
                    "Optimized HEVC / AV1 encoding profiles reducing bitrates by 30% without visible degradation in SSIM perceptual video quality",
                    "CDN delivery cost kept strictly below ₹1.20 per streamed viewer-hour",
                    "Allowing uncompressed 4K streaming to low-end mobile phones that only have 720p screens",
                    "Detect device screen resolution and cellular connection type before serving top-tier bitrate renditions."
                ),
                _make_task(
                    "Onboard Exclusive Regional Creator / Studio Content Pipeline",
                    "Sign revenue-share agreements with 5 independent content creators or regional production houses for premiere releases.",
                    "High", "Day 83 – 90", c_mid,
                    "Paid subscriber traction metrics", "Content Partnerships Director",
                    "5 exclusive premiere titles added to platform with promotional co-marketing agreements",
                    "15,000+ incremental views generated across premiere releases in week 1",
                    "Paying massive upfront non-recoupable minimum guarantees before validating audience appetite",
                    "Structure creator deals with modest upfront advances coupled with tiered per-minute-streamed royalty pools."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Smart TV App Ecosystem & Operating Cash Flow Break-Even",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Launch Android TV / Fire TV apps, reach 3,500 active paid subscribers, and achieve sustainable monthly cash flow.",
            "detailed_tasks": [
                _make_task(
                    "Deploy Android TV, Google TV & Fire TV Big-Screen Apps",
                    "Build dedicated 10-foot living room interface with D-pad remote navigation for smart television app stores.",
                    "Critical", "Day 91 – 125", c_mid,
                    "Mobile SDK and player core", "Lead TV Application Engineer",
                    "Live certified applications on Google Play Store for Android TV and Amazon Appstore for Fire TV",
                    "Average household viewing duration increases from 35 mins (mobile) to 110 mins (TV screen)",
                    "Porting mobile touch interfaces directly to TV without optimizing for directional pad remote navigation",
                    "Design bold, high-contrast posters and simple 4-direction remote focus states for living room viewing."
                ),
                _make_task(
                    "Launch Multi-Screen Family Tiers & Telecom Bundling Linkage",
                    "Introduce 4-screen 4K Family plan (₹499/mo) and initiate API integration talks with local broadband ISPs for billing bundles.",
                    "High", "Day 126 – 150", c_low,
                    "Smart TV app deployment", "Head of Business Development",
                    "Commercial family subscription plan and ISP partner distribution framework",
                    "1,000+ family tier subscribers generating 2.5x higher ARPU with 40% lower monthly churn",
                    "Allowing unlimited simultaneous streams per account leading to uncontrolled password sharing abuse",
                    "Enforce strict concurrent stream device limits (e.g. 1 device for Mobile, 2 for Standard, 4 for Premium)."
                ),
                _make_task(
                    "Achieve Monthly Subscription Cash Flow Break-Even",
                    "Scale active paying subscriber base so total monthly subscription revenue covers all CDN hosting, licensing royalties, and operational payroll.",
                    "Critical", "Day 151 – 180", c0,
                    "Subscriber growth trajectory", "Founder / CFO",
                    "Monthly recurring revenue (MRR) surpassing total monthly fixed burn and variable bandwidth charges",
                    "Sustained positive monthly operational cash flow with monthly subscriber churn below 6.5%",
                    "Prematurely funding multi-crore original movie productions before subscription revenue covers base operations",
                    "Reinvest in exclusive content only out of positive operational free cash flow."
                ),
            ],
        },
    ]


def _generate_consulting_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(3000, currency, curr_sym)
    c_mid = _get_cost_str(15000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Service Packaging & Ideal Client Profile (ICP)",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Package professional consulting offerings into standardized diagnostic audits and identify 30 target corporate buyers in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Productize Consulting Advisory into Fixed-Scope Diagnostic Audit",
                    "Transform open-ended hourly billing into a fixed-scope, high-value 5-day diagnostic audit (e.g. ₹50,000 / $1,000) with clear deliverables.",
                    "Critical", "Day 1 – 10", c0,
                    "Core domain expertise and methodology", "Principal Consultant / Founder",
                    "Standardized diagnostic proposal deck, audit interview questionnaire, and benchmark report template",
                    "Completed offering packaging with fixed scope, timeline, and measurable executive ROI",
                    "Selling generic 'strategy consulting' without defining the specific painful business problem solved",
                    "Target a single high-urgency friction point (e.g. cloud cost reduction, cybersecurity compliance, sales pipeline bottleneck)."
                ),
                _make_task(
                    f"Map 30 High-Probability Enterprise Decision-Makers in {city}",
                    f"Identify CEOs, CTOs, and Managing Directors of mid-market enterprises (₹20Cr–₹200Cr turnover) headquartered or operating in {city}.",
                    "Critical", "Day 11 – 20", c_low,
                    "Diagnostic offering packaging", "Business Development Lead / Founder",
                    "Target account matrix with 30 verified senior decision-maker profiles, company revenues, and direct contacts",
                    "30 personalized executive dossier sheets documenting recent company challenges and growth initiatives",
                    "Reaching out to junior managers who have no discretionary consulting procurement budget",
                    "Target C-suite founders and business unit heads who own P&L responsibility."
                ),
                _make_task(
                    "Conduct 3 Pro-Bono Executive Audits for Testimonials",
                    "Deliver free rapid diagnostic audits to 3 friendly enterprise clients in exchange for recorded video testimonials and case study rights.",
                    "High", "Day 21 – 30", c0,
                    "Executive contact outreach", "Principal Consultant",
                    "3 completed diagnostic executive reports identifying actionable savings or revenue opportunities",
                    "3 signed executive case studies and written recommendations for use in commercial sales",
                    "Delivering high-level generic advice without specific, mathematically quantified recommendations",
                    "Include an executive summary slide detailing at least 3x the consulting fee in identified operational savings."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Executive Sales Outreach & First Retainer Contracts",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Execute personalized founder-led executive outreach in {city} and secure first 2 paying monthly retainer advisory clients.",
            "detailed_tasks": [
                _make_task(
                    f"Direct Executive Outreach & Diagnostic Pitch Campaign in {city}",
                    f"Execute personalized outreach via LinkedIn and warm executive introductions to 25 target enterprise decision-makers in {city}.",
                    "Critical", "Day 31 – 45", c_low,
                    "Case studies and diagnostic offering deck", "Managing Partner / Founder",
                    "10 scheduled 30-minute discovery consultations with qualified corporate executives",
                    "At least 4 prospective clients requesting formal commercial audit proposals",
                    "Sending mass automated generic spam templates that destroy executive credibility",
                    "Send personalized loom videos or 1-page custom briefs referencing specific challenges visible in the client's public filings."
                ),
                _make_task(
                    "Convert Diagnostic Audit to Monthly Advisory Retainer",
                    "Present audit findings to board/executive committee and pitch 6-month implementation retainer (₹1.5L–₹3.0L/mo).",
                    "Critical", "Day 46 – 53", c0,
                    "Completed diagnostic audit presentation", "Lead Consultant / Founder",
                    "Signed 6-month commercial advisory agreement with clear milestone deliverables",
                    "2 commercial enterprise retainers secured generating predictable monthly recurring cash flow",
                    "Ending the relationship after the audit without an ongoing retainer implementation proposal",
                    "Frame the retainer as hands-on execution oversight: 'We don't just point out problems; we ensure your team fixes them.'"
                ),
                _make_task(
                    "Standardize Advisory Deliverables & Playbook Documentation",
                    "Codify frameworks, workshop templates, and tracking spreadsheets into proprietary client portal and knowledge base.",
                    "High", "Day 54 – 60", c_low,
                    "Client feedback and active engagements", "Knowledge Manager / Consultant",
                    "Proprietary framework playbook and reusable executive presentation asset library",
                    "Client engagement delivery time reduced by 30% through standardized templates",
                    "Reinventing slides and spreadsheets from scratch for every single client engagement",
                    "Maintain a centralized Notion/Drive repository of proven analytical templates and benchmark databases."
                ),
            ],
        },
        {
            "phase": "Day 61–90: High-Value Referral Motion & Client Expansion",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Deliver measurable client ROI, generate executive referrals, and expand client roster across {city}.",
            "detailed_tasks": [
                _make_task(
                    "Deliver Quarterly Business Review (QBR) & Documented ROI",
                    "Present 90-day progress report quantifying financial impact (cost savings achieved or revenue unlocked) for active retainer clients.",
                    "Critical", "Day 61 – 72", c0,
                    "Active client project logs", "Principal Consultant",
                    "Executive QBR deck validating tangible business outcomes against agreed initial milestones",
                    "Client confirms at least 4x ROI on advisory fees paid to date",
                    "Assuming the client notices your impact without explicitly showing them the before-and-after financial ledger",
                    "Highlight hard numbers: 'Project X reduced monthly cloud burn by ₹4.2 Lakh, recovering 100% of advisory fees in 60 days.'"
                ),
                _make_task(
                    "Systematic Executive Referral & Industry Association Keynotes",
                    f"Speak at local industry chapter (CII / FICCI / TiE / NASSCOM) in {city} and request warm referrals from satisfied retainer clients.",
                    "High", "Day 73 – 82", c_low,
                    "Documented QBR case studies", "Managing Partner",
                    "Keynote or panel session delivered to 50+ regional business leaders; 2 warm introductions per active client",
                    "6 new inbound enterprise discovery calls generated from speaking and referral motion",
                    "Asking for generic referrals; ask specifically: 'Which two peers in your industry group struggle with X?'",
                    "Provide satisfied clients with a 1-paragraph blurb they can forward directly to their executive peers via WhatsApp."
                ),
                _make_task(
                    "Recruit First Specialist Associate / Subject-Matter Contractor",
                    "Hire vetted associate consultant to handle data analysis, model building, and research, freeing senior partner time for client acquisition.",
                    "Medium", "Day 83 – 90", c_mid,
                    "Predictable retainer billing pipeline", "Operations Lead / Founder",
                    "Vetted associate onboarded with signed NDA and trained on proprietary consulting frameworks",
                    "Senior partner weekly capacity increased by 15 hours for high-touch business development",
                    "Hiring permanent expensive full-time staff before securing 6 months of guaranteed client contract backlog",
                    "Engage specialized fractional contractors or project-based associates until pipeline is consistently full."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Institutional Backlog & Scaled Retainer Practice",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Build 6-month contract backlog in {city}, reach ₹6L–₹10L monthly advisory billing, and achieve strong operational profit.",
            "detailed_tasks": [
                _make_task(
                    "Establish Annual Master Service Agreement (MSA) Retainers",
                    "Transition short-term 3-month project clients to annual institutional retainers with quarterly strategy offsites included.",
                    "Critical", "Day 91 – 130", c0,
                    "Client retention track record", "Managing Partner",
                    "Signed 12-month MSAs with minimum 3 enterprise accounts",
                    "₹36L+ in contracted annual revenue backlog with predictable monthly cash flow",
                    "Allowing retainers to lapse without presenting the roadmap for Year 2 strategic transformation",
                    "Present the Year 2 growth blueprint 45 days before the initial annual contract expiration."
                ),
                _make_task(
                    "Publish Industry Benchmark Research Report",
                    f"Author and publish proprietary industry benchmark report based on anonymized data from corporate audits in {city} region.",
                    "High", "Day 131 – 155", c_low,
                    "Aggregated anonymized client data", "Research Lead / Founder",
                    "30-page downloadable executive whitepaper establishing firm as definitive regional authority",
                    "200+ executive downloads and coverage in leading regional business publications",
                    "Writing academic theoretical essays rather than publishing actionable real-world cost and operational benchmarks",
                    "Include practical benchmark tables comparing top-quartile vs bottom-quartile enterprise performance metrics."
                ),
                _make_task(
                    "Achieve Sustained Practice Profitability with 65%+ Operating Margins",
                    "Scale to 4–6 concurrent enterprise retainer clients with lean associate team, maintaining high gross margin and zero external debt.",
                    "Critical", "Day 156 – 180", c0,
                    "Multi-client contract backlog", "Founder / CFO",
                    "Monthly practice billing exceeding ₹7.5 Lakh with net profit margin exceeding 60%",
                    "Positive net cash flow and 9+ months of operational reserves in firm treasury",
                    "Expanding expensive corporate office space instead of investing in talent and client delivery excellence",
                    "Maintain a lean boutique structure; enterprise clients buy your senior partner expertise, not luxury office furniture."
                ),
            ],
        },
    ]


def _generate_hardware_iot_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(5000, currency, curr_sym)
    c_mid = _get_cost_str(35000, currency, curr_sym)
    c_high = _get_cost_str(90000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Component BOM, PCB Schematic & Proof-of-Concept",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": "Finalize hardware bill-of-materials (BOM), design custom PCB schematic, and build working breadboard prototype with sensor telemetry.",
            "detailed_tasks": [
                _make_task(
                    "Hardware Bill of Materials (BOM) & Microcontroller Selection",
                    "Select production-viable microcontroller (ESP32 / STM32 / Nordic nRF) with cellular (4G LTE-M / NB-IoT) or Wi-Fi connectivity and compile unit BOM under ₹1,800 ($22).",
                    "Critical", "Day 1 – 10", c_low,
                    "Device functional specifications", "Embedded Hardware Engineer",
                    "Comprehensive BOM spreadsheet with component availability, lead times, and dual-source vendor options",
                    "Target hardware manufacturing cost verified under 35% of planned commercial retail price",
                    "Selecting obsolete or single-source components that have 40-week factory lead times",
                    "Verify component stock on DigiKey, Mouser, and LCSC before finalizing any schematic component."
                ),
                _make_task(
                    "Design Custom PCB Schematic & 2-Layer Board Layout",
                    "Design circuit schematic, power management regulator, antenna matching circuit, and ESD protection layout in KiCad/Altium.",
                    "Critical", "Day 11 – 20", c_mid,
                    "Hardware BOM component selection", "PCB Design Specialist",
                    "Gerber manufacturing files, drill charts, and centroid placement data ready for fab house",
                    "Zero electrical rule check (ERC) and design rule check (DRC) violations",
                    "Neglecting thermal dissipation and antenna ground plane clearance, leading to weak wireless range",
                    "Follow manufacturer reference designs strictly for RF antenna traces and decoupling capacitors."
                ),
                _make_task(
                    "Breadboard Prototype & Core Embedded Firmware Bring-Up",
                    "Assemble breadboard proof-of-concept, flash core C/C++ firmware (FreeRTOS / Zephyr), and verify sensor data transmission to MQTT cloud broker.",
                    "High", "Day 21 – 30", c_low,
                    "Development kits and breakout sensors", "Embedded Firmware Lead",
                    "Working functional prototype transmitting telemetry packets every 60 seconds with sleep current under 20μA",
                    "Sensor read accuracy verified within ±2% against calibrated reference meters",
                    "Writing blocking monolithic code that drains battery life in hours instead of deep-sleep event-driven routines",
                    "Implement aggressive deep sleep and wake-on-interrupt routines to maximize battery autonomy."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Custom PCB Fabrication, Enclosure & Field Pilot",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Fabricate 10 custom PCBAs, 3D-print industrial enclosures, and deploy 5 pilot units in commercial field conditions in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Fabricate Custom PCBA Prototype Batch (10 Units)",
                    "Order 10 prototype bare boards and SMT component assembly from quick-turn fab house (JLCPCB / local EMS).",
                    "Critical", "Day 31 – 42", c_mid,
                    "Validated Gerber files and component BOM", "Hardware Operations Lead",
                    "10 populated, soldered, and visually inspected PCBA boards delivered and tested on test bench",
                    "10 out of 10 boards passing power-rail bring-up and firmware flash verification",
                    "Ordering components without verifying exact surface-mount footprint (SOIC vs TSSOP), causing assembly rework",
                    "Cross-check 1:1 component footprint pinouts with physical vendor datasheets before ordering stencil."
                ),
                _make_task(
                    "Industrial CAD Enclosure Modeling & 3D Prototyping",
                    "Model rugged IP65/IP67 weather-resistant enclosure in CAD (Fusion 360 / SolidWorks) with mounting brackets, LED light pipes, and rubber gaskets.",
                    "High", "Day 43 – 50", c_low,
                    "Physical PCBA dimensional measurements", "Mechanical / Industrial Designer",
                    "Production-ready STL/STEP 3D models and SLA resin 3D-printed enclosure prototypes",
                    "PCBA snaps securely into enclosure with perfect connector port alignment and weather-tight gasket seal",
                    "Designing injection molding snap-fits that cannot be manufactured without expensive 4-piece side-action molds",
                    "Consult with a local tooling mold-maker early to ensure draft angles and wall thicknesses are tooling-compliant."
                ),
                _make_task(
                    f"Deploy 5 Hardware Pilot Units in Commercial Field Conditions in {city}",
                    f"Install 5 functional IoT devices at customer test sites in {city} to collect real-world telematics under continuous operation.",
                    "Critical", "Day 51 – 60", c_low,
                    "Assembled hardware devices and cloud broker", "Founder / Field Applications Engineer",
                    "5 field units operational and transmitting telemetry to cloud backend over 4G/Wi-Fi",
                    "99.5%+ packet reception rate over 14 consecutive days of continuous field operation",
                    "Testing hardware only on bench power supplies; field electrical surges and vibration kill unhardened electronics",
                    "Include TVS diodes and PTC resettable fuses on all external power and input lines to survive power grid spikes."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Environmental Stress Testing & Regulatory Pre-Compliance",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": "Conduct thermal, vibration, and drop stress tests, initiate regulatory certification (WPC / BIS / CE), and deploy IoT cloud dashboard.",
            "detailed_tasks": [
                _make_task(
                    "Environmental Stress, Thermal & Battery Endurance Testing",
                    "Subject devices to thermal chamber testing (-10°C to +60°C), continuous vibration, and simulated power-cut brownouts.",
                    "Critical", "Day 61 – 72", c_low,
                    "Field pilot telemetry data", "Quality Assurance Engineer",
                    "Comprehensive environmental stress test report documenting failure points and firmware recovery behavior",
                    "Device automatically recovers from sudden power dips and watchdog lockups in <5 seconds without field intervention",
                    "Relying on software reboots without an independent hardware watchdog timer (WDT)",
                    "Always configure an external hardware watchdog IC that physically power-cycles the MCU if it ever freezes."
                ),
                _make_task(
                    "Regulatory Pre-Compliance Audit (WPC ETA / BIS / CE EMI/EMC)",
                    "Submit hardware sample to accredited testing lab for pre-compliance testing of radiated emissions and RF equipment approval.",
                    "High", "Day 73 – 82", c_mid,
                    "Pre-production PCBA and technical dossier", "Regulatory Specialist / Hardware Engineer",
                    "Lab pre-compliance test certificate showing radiated emissions comply with class B enterprise limits",
                    "Clear pathway to full commercial certification with zero RF interference redesign required",
                    "Attempting commercial hardware sales without statutory wireless approval (WPC ETA in India or FCC in US), risking seizure",
                    "Use pre-certified RF modules (e.g. ESP32-WROOM with existing FCC/CE certs) to slash testing costs by 70%."
                ),
                _make_task(
                    "Deploy Multi-Tenant Enterprise IoT Cloud Dashboard",
                    "Build responsive web portal for device fleet management, live telemetry charts, automated threshold alerts, and over-the-air (OTA) firmware updates.",
                    "Critical", "Day 83 – 90", c_mid,
                    "Field unit MQTT pipeline", "Full-Stack Software Engineer",
                    "Production cloud dashboard supporting device provisioning, map view, and encrypted OTA firmware updates",
                    "Successful remote OTA firmware update pushed to all 5 field devices without a single bricked unit",
                    "Deploying IoT devices without remote OTA capability; sending engineers to physical sites for bug fixes is financially ruinous",
                    "Implement dual-partition flash memory (A/B partitioning) so the MCU rolls back automatically if an update fails."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Batch Production Run & Hardware-as-a-Service (HaaS)",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Execute 100-unit commercial manufacturing run, onboard 10 enterprise clients in {city}, and achieve positive operating cash flow.",
            "detailed_tasks": [
                _make_task(
                    "Commercial 100-Unit PCBA Batch Manufacturing & Assembly",
                    f"Partner with local electronics manufacturing service (EMS) partner in {city} / regional industrial corridor for 100-unit production run.",
                    "Critical", "Day 91 – 130", c_high,
                    "Pre-compliance clearance and verified BOM", "Head of Hardware Operations",
                    "100 packaged, flashed, calibrated, and serial-numbered devices ready for commercial deployment",
                    "98%+ manufacturing yield with automated test fixture verifying each board in <90 seconds",
                    "Manual testing with multimeter probes on production line; build a dedicated bed-of-nails test jig",
                    "Fabricate a 3D-printed pogo-pin test fixture that flashes firmware and tests all pins in a single clamp-down."
                ),
                _make_task(
                    "Launch Hardware-as-a-Service (HaaS) Recurring Subscription",
                    "Package hardware with recurring cloud analytics and SLA maintenance into monthly subscription (₹1,500–₹3,500/device/mo) to eliminate upfront capital hurdles.",
                    "High", "Day 131 – 155", c_low,
                    "Manufactured hardware inventory", "Enterprise Sales Lead",
                    "Commercial HaaS contract terms with automated recurring billing and equipment replacement warranty",
                    "40 devices deployed across 6 enterprise clients on multi-year recurring telemetry contracts",
                    "Demanding massive upfront hardware purchase fees that trigger lengthy corporate capital expenditure (Capex) approval cycles",
                    "Sell hardware as operational expenditure (Opex) subscription to expedite client sign-off within 14 days."
                ),
                _make_task(
                    "Achieve Monthly Hardware & SaaS Operational Break-Even",
                    "Scale active device deployments so recurring monthly telemetry SaaS subscriptions cover fixed salaries and ongoing cloud infrastructure.",
                    "Critical", "Day 156 – 180", c0,
                    "Recurring HaaS fleet", "Founder / Financial Director",
                    "Monthly recurring subscription revenue surpassing fixed operational expenditure with positive device unit contribution",
                    "Sustained positive operational cash flow and gross hardware manufacturing margin exceeding 55%",
                    "Failing to account for cellular SIM card data charges and cloud MQTT ingestion costs in device unit economics",
                    "Negotiate pooled M2M cellular data plans (e.g. ₹20/SIM/mo for 50MB) to lock in rock-solid recurring connectivity margins."
                ),
            ],
        },
    ]


def _generate_restaurant_mkt_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(3000, currency, curr_sym)
    c_mid = _get_cost_str(20000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Dining Market Audit & Restaurant Partner Discovery",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Survey dining habits in top food districts of {city}, interview 20 restaurant general managers, and validate reservation commission model.",
            "detailed_tasks": [
                _make_task(
                    f"Culinary District Dining & Peak Table Occupancy Audit in {city}",
                    f"Audit footfall, wait times, and weekday vs weekend table occupancy across 30 popular dining establishments in {city}.",
                    "Critical", "Day 1 – 10", c_low,
                    "City restaurant directory", "Founder / City Operations Lead",
                    "Comprehensive dining occupancy matrix documenting table turnaround times, walk-in no-show rates, and empty weekday tables",
                    "Documented evidence of 40%+ unbooked table capacity on Monday–Thursday evenings across target venues",
                    "Focusing only on packed Friday/Saturday nights when restaurants already have zero empty tables",
                    "Pitch restaurants on monetizing their empty weekday tables (Monday–Thursday) where any incremental diner is pure profit."
                ),
                _make_task(
                    "Restaurant General Manager Value Proposition Interviews",
                    "Interview 15 restaurant owners/GMs regarding current reservation bottlenecks, phone handling friction, and commissions paid to national aggregators.",
                    "Critical", "Day 11 – 20", c0,
                    "Culinary district audit data", "Merchant Partnerships Lead / Founder",
                    "15 interview logs detailing willingness to accept instant app bookings for a flat ₹25–₹50 cover fee per diner",
                    "At least 6 restaurant owners agreeing to join a free 30-day closed table reservation pilot",
                    "Pitching complicated tablet hardware that requires restaurant floor staff to learn a completely new POS system",
                    "Integrate bookings directly into the host desk's existing WhatsApp or SMS alerts for zero operational friction."
                ),
                _make_task(
                    "Prototype Table Booking UX & Instant WhatsApp Confirmation",
                    "Design interactive consumer booking prototype with party size selection, seating time slots, dietary preferences, and instant WhatsApp booking confirmation.",
                    "High", "Day 21 – 30", c0,
                    "Restaurant manager feedback", "Product Designer / Full-Stack Engineer",
                    "Figma interactive prototype and live WhatsApp webhook test sending instant table confirmation tokens",
                    "Diners complete reservation booking flow in <45 seconds without login friction",
                    "Requiring diners to create full accounts with passwords before they can reserve a table",
                    "Allow 1-click booking with mobile phone number and automatic OTP / WhatsApp confirmation."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Merchant Table Portal & Diner Discovery Launch",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Deploy live reservation web platform, onboard 12 curated dining venues in {city}, and fulfill 300 diner covers.",
            "detailed_tasks": [
                _make_task(
                    "Deploy Table Management Portal & Real-Time Hostess View",
                    "Launch web portal allowing restaurant hosts to view upcoming arrivals, mark table seated, and block fully booked time slots dynamically.",
                    "Critical", "Day 31 – 44", c_mid,
                    "Prototype approval", "Full-Stack Engineer",
                    "Production hostess dashboard responsive on mobile phones and front-desk tablets with audible chime alerts",
                    "Host desk receives and acknowledges booking reservation in <30 seconds",
                    "Relying on kitchen staff checking emails for new table reservations during a busy dining service",
                    "Trigger an automated loud audio notification and WhatsApp ping to the manager's phone for every new booking."
                ),
                _make_task(
                    f"Onboard 12 Flagship Dining Partners in {city}",
                    f"Sign pilot partnership with 12 reputable restaurants, cafes, and microbreweries in {city} with guaranteed reserved table allocations.",
                    "Critical", "Day 45 – 53", c_low,
                    "Hostess portal deployment", "Merchant Acquisition Lead",
                    "12 signed partner MOUs with high-quality food photography and verified menu listings published",
                    "Active daily reservation slots available across all 12 venues with zero partner onboarding disputes",
                    "Onboarding low-quality eateries that diners do not care to reserve in advance",
                    "Curate only high-demand dining spots where getting a walk-in table on weekends involves a painful 30-minute wait."
                ),
                _make_task(
                    "Launch Consumer Dining Discovery PWA with Exclusive Perks",
                    f"Launch consumer discovery web app featuring exclusive dining perks (15% off food bill or complimentary dessert) for app bookers in {city}.",
                    "High", "Day 54 – 60", c_low,
                    "Partner restaurant menus", "Growth Marketing Lead",
                    "Live consumer web app with geolocated venue discovery and instant reservation booking",
                    "300+ diner covers seated through platform in first 2 weeks with 95%+ fulfillment rate",
                    "Promising large discounts without clear terms, leading to bill disputes between diners and waiters",
                    "Ensure discount terms are explicitly printed on the digital booking voucher presented to the waiter before billing."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Diner Loyalty Loop & Monetization Rollout",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Transition restaurant partners to paid cover commissions, launch diner loyalty points, and reach 1,200 monthly seated covers in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Convert Pilot Restaurants to Paid Per-Cover Commission",
                    "Present verified dining attendance reports and transition venues to commercial pricing (₹35–₹60 per seated diner or ₹3,000/mo flat SaaS).",
                    "Critical", "Day 61 – 72", c0,
                    "Pilot reservation attendance logs", "Merchant Lead / Founder",
                    "Signed commercial contracts with at least 9 out of 12 pilot venues",
                    "75%+ paid partner retention rate with zero merchant churn",
                    "Failing to track diners who booked but failed to show up, charging restaurants for phantom covers",
                    "Implement a 1-tap 'No-Show' button for the hostess desk; never charge restaurants for unseated reservations."
                ),
                _make_task(
                    "Launch Local Food Influencer & Corporate Happy Hour Campaigns",
                    f"Partner with 8 prominent food creators in {city} and local corporate HR teams for after-work dining recommendations.",
                    "High", "Day 73 – 82", c_mid,
                    "Curated restaurant roster", "Influencer & Social Media Lead",
                    "8 sponsored dining experience videos showcasing table booking ease and exclusive perks",
                    "2,000+ new registered diner profiles and 40% surge in weekday corporate group reservations",
                    "Paying influencers flat cash fees without trackable promo codes; require unique reservation booking links",
                    "Offer influencers a dedicated booking code that gives their followers a complimentary chef appetizer."
                ),
                _make_task(
                    "Deploy Automated Diner Review & Tip-Pooling Module",
                    "Send automated WhatsApp survey 2 hours after dining time to capture verified guest reviews and private restaurant feedback.",
                    "Medium", "Day 83 – 90", c0,
                    "Seated diner status data", "Product Engineer",
                    "Automated post-dining review engine collecting food, ambience, and service ratings",
                    "40%+ response rate on post-meal WhatsApp surveys with 4.5+ average rating",
                    "Publicly posting destructive reviews that anger partner chefs; route negative feedback privately to the GM first",
                    "Notify the general manager instantly when a guest gives a 1-star or 2-star rating so they can resolve it before the diner leaves."
                ),
            ],
        },
        {
            "phase": "Day 91–180: City Dining Club Membership & POS Integration",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Launch paid VIP dining membership club, integrate with popular restaurant POS systems, and achieve operational cash flow break-even in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Launch Paid VIP Dining Club Membership (₹999/year)",
                    "Introduce consumer annual membership unlocking guaranteed weekend prime-time tables, 1+1 drinks, and priority concierge bookings.",
                    "Critical", "Day 91 – 125", c_low,
                    "Loyal repeat diner base", "Product Growth Head",
                    "Live annual VIP subscription offering with automated payment renewal",
                    "600 paying VIP subscribers generating upfront recurring annual cash flow",
                    "Overpromising tables during peak Valentine's Day or New Year's Eve when venues cannot honor guarantees",
                    "Explicitly define blackout dates for standard perks while offering VIP members priority ticket access for ticketed events."
                ),
                _make_task(
                    "Direct POS & Table Billing API Integration (Petpooja / POSist)",
                    "Integrate platform API directly into leading Indian restaurant POS systems for automatic table status syncing and 1-tap bill discounts.",
                    "High", "Day 126 – 150", c_mid,
                    "30+ active partner venues", "Lead Integrations Engineer",
                    "Certified POS integration live across 20 partner locations eliminating manual hostess entry",
                    "Table status synchronization latency under 3 seconds with zero manual double-booking errors",
                    "Waiting for every restaurant to change their POS; keep the lightweight web hostess dashboard as a universal backup",
                    "Provide POS integration as a premium convenience while supporting manual web confirmation for independent cafes."
                ),
                _make_task(
                    "Achieve City-Level Operational Cash Flow Profitability",
                    f"Surpass 3,000 monthly seated covers and 45 active venues in {city} to fully cover regional sales, marketing, and hosting expenses.",
                    "Critical", "Day 151 – 180", c0,
                    "Network venue density", "Founder / Financial Lead",
                    "Monthly commission and VIP membership revenue exceeding total monthly operational expenses",
                    "Sustained positive net operating profit across the target city dining network",
                    "Aggressively expanding to a second city before achieving dominant mindshare and profit in the first market",
                    "Dominate the top 3 dining clusters in your launch city until diners think of your app first whenever they plan a dinner."
                ),
            ],
        },
    ]


def _generate_ad_supported_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(3000, currency, curr_sym)
    c_mid = _get_cost_str(15000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Core Utility Retention Loop & ASO Keyword Mapping",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": "Validate high-frequency utility loop, design intuitive mobile UI, and optimize App Store Optimization (ASO) keyword metadata.",
            "detailed_tasks": [
                _make_task(
                    "High-Frequency Core Utility Flow & Daily Habit Architecture",
                    "Identify single indispensable daily utility (e.g. calculator, PDF scanner, habit tracker, local utility) that users open at least 3x per week.",
                    "Critical", "Day 1 – 10", c0,
                    "Competitive app audit and user reviews", "Product Lead / Founder",
                    "Wireframe specifications for frictionless core user journey with <5 second time-to-value",
                    "Users complete primary utility action in <3 taps from app launch",
                    "Overloading the app with 15 secondary features that clutter the primary utility experience",
                    "The most successful ad-supported apps do one single daily task extraordinarily well and fast."
                ),
                _make_task(
                    "App Store Optimization (ASO) & High-Volume Keyword Architecture",
                    "Research low-competition, high-search-volume keywords in Google Play and Apple App Store using SensorTower/AppTweak.",
                    "Critical", "Day 11 – 20", c_low,
                    "Target audience search intent analysis", "ASO Specialist / Marketer",
                    "Comprehensive ASO metadata dossier (Title, Subtitle, 100-character keyword field, localized description)",
                    "App metadata targeting search keywords with combined search volume exceeding 50,000 monthly queries",
                    "Stuffing irrelevant popular keywords that trigger app store metadata rejection penalties",
                    "Incorporate primary keywords naturally into the app title and first 3 lines of the app store description."
                ),
                _make_task(
                    "Design Non-Intrusive Native & Rewarded Ad Placement Blueprint",
                    "Design ad placement mockups that preserve high user experience (native banner below content, rewarded video on premium action, zero spam interstitials).",
                    "High", "Day 21 – 30", c0,
                    "Core utility wireframes", "UI/UX Designer",
                    "Ad placement UX blueprint specifying exact ad unit triggers and viewability criteria",
                    "Ad placements comply 100% with Google Better Ads Standards and Apple Human Interface Guidelines",
                    "Popping full-screen interstitial ads the instant a user opens the app, causing immediate 1-star reviews and uninstalls",
                    "Never show an interstitial ad on app cold launch; place ads only after natural user task completion moments."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Lean App Launch, Mediation SDK & First 5,000 Users",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": "Deploy native mobile app on Google Play, integrate AdMob/InMobi mediation SDK, and reach 5,000 organic active installs.",
            "detailed_tasks": [
                _make_task(
                    "Integrate Google Mobile Ads (AdMob) & InMobi Mediation SDK",
                    "Configure programmatic ad mediation waterfall with real-time bidding, Google UMP consent management (GDPR/DPDP compliant), and app-ads.txt.",
                    "Critical", "Day 31 – 44", c_low,
                    "Ad placement UX blueprint", "Lead Mobile Engineer",
                    "Production app build with certified mediation SDK and active app-ads.txt verification",
                    "100% test ad render success across banners, native ads, and rewarded video placements",
                    "Neglecting the User Messaging Platform (UMP) consent dialog in Europe and India, leading to ad serving demonetization",
                    "Implement Google UMP SDK to collect explicit user tracking consent before initializing ad requests."
                ),
                _make_task(
                    "Publish App to Google Play Store & iOS App Store",
                    "Submit production build with localized screenshots, preview video, and verified developer account credentials.",
                    "Critical", "Day 45 – 53", c_low,
                    "ASO metadata and signed app bundle", "Release Manager",
                    "Live approved application available for public download on major app stores",
                    "Zero app store review rejections with seamless approval in first submission",
                    "Using copyrighted icons or misleading screenshot graphics that trigger app review rejections",
                    "Create clean, annotated screenshot mockups showcasing the actual user interface and core benefit in the first 2 slides."
                ),
                _make_task(
                    "Drive Initial 5,000 Organic Downloads via ASO & Viral Social Loops",
                    "Execute organic TikTok/Reels short-form demo videos and niche forum distribution (Reddit/ProductHunt/Telegram) to ignite initial organic download momentum.",
                    "High", "Day 54 – 60", c_mid,
                    "Live app store listings", "Growth Hacker / Content Creator",
                    "5,000 verified app installs with organic search keyword ranking appearing in top 10 search results",
                    "Sustained 200+ daily organic downloads with average store rating above 4.4/5.0",
                    "Buying cheap bot installs that artificially inflate numbers but have zero Day-7 retention and trigger store ban",
                    "Focus purely on real organic search traffic and genuine short-form viral product utility demonstrations."
                ),
            ],
        },
        {
            "phase": "Day 61–90: eCPM Monetization Tuning & User Retention Cohorts",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": "Optimize effective cost per thousand impressions (eCPM), maximize Day-1/Day-7 retention, and scale to 25,000 MAU.",
            "detailed_tasks": [
                _make_task(
                    "Day-1 and Day-7 User Retention Cohort Optimization",
                    "Analyze Mixpanel/Firebase drop-off funnels, streamline onboarding to 0 clicks, and implement smart local push notifications.",
                    "Critical", "Day 61 – 72", c0,
                    "Product analytics telemetry", "Product Manager",
                    "Onboarding optimization release improving Day-1 retention from 25% to 42% and Day-7 retention above 18%",
                    "Day-7 user retention consistently above industry benchmark for utility apps (18%+)",
                    "Spamming users with daily generic push notifications that prompt instant uninstalls",
                    "Send timely, context-sensitive local notifications tied to the user's personal habit routine."
                ),
                _make_task(
                    "Programmatic Real-Time Bidding & eCPM Floor Optimization",
                    "Configure price floors and add high-performing bidding networks (Meta Audience Network, AppLovin MAX, Unity) to maximize revenue per thousand impressions.",
                    "Critical", "Day 73 – 82", c_low,
                    "AdMob performance analytics", "Ad Operations Lead",
                    "Optimized multi-network mediation stack with dynamic geo-based eCPM price floors",
                    "Blended eCPM increased by 35% with overall ad fill rate maintained above 92%",
                    "Setting price floors too high, causing unfilled ad requests and total loss of impression revenue",
                    "Use automated network bidding that lets advertisers compete dynamically for your ad impressions in real time."
                ),
                _make_task(
                    "Launch Optional 'Remove Ads' In-App Purchase (IAP)",
                    "Introduce one-time lifetime fee (₹199 / $2.99) or cheap monthly subscription allowing power users to permanently disable all advertising.",
                    "High", "Day 83 – 90", c0,
                    "Active daily user feedback", "Mobile Engineer",
                    "Integrated Google Play Billing and Apple In-App Purchase module for ad-free VIP upgrade",
                    "2–3% of active user base purchasing ad-free upgrade, providing upfront high-margin software revenue",
                    "Pricing ad removal too high; users of ad-supported apps are price-sensitive",
                    "Keep the ad-free upgrade impulse-friendly (under $3 or ₹199) to maximize purchase conversion."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Scale to 100K+ MAU & Direct Brand Sponsorships",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": "Scale active user base past 100,000 monthly active users (MAU), secure direct brand sponsorships, and achieve strong operational profit.",
            "detailed_tasks": [
                _make_task(
                    "International App Localization for Tier-1 Ad Markets (US/UK/EU)",
                    "Translate app UI and store metadata into Spanish, German, French, and Japanese to capture high-eCPM Tier-1 traffic ($12–$25 eCPM vs $1.5 in emerging markets).",
                    "Critical", "Day 91 – 125", c_low,
                    "App usage metrics", "Localization Lead / Mobile Engineer",
                    "Fully localized app bundles and store listings in 6 international languages",
                    "Tier-1 international users grow to 25% of total user base, tripling overall blended ad revenue",
                    "Relying on raw Google Translate that produces clunky, confusing UI labels",
                    "Hire native freelance translators on Upwork/Fiverr to audit and polish the top 50 interface strings."
                ),
                _make_task(
                    "Secure Direct Category Brand Sponsorships",
                    "Pitch complementary consumer brands directly to sponsor persistent native banner slots or custom themed skins inside the app.",
                    "High", "Day 126 – 150", c0,
                    "Audited 100K+ MAU traffic statistics", "Founder / Business Development Lead",
                    "Direct sponsorship agreement with at least 1 verified brand advertiser paying a fixed monthly placement fee",
                    "Guaranteed monthly sponsorship revenue generating 2x higher yield than standard programmatic ads",
                    "Over-cluttering the app with intrusive sponsor takeovers that alienate organic users",
                    "Maintain native aesthetic integrity so sponsored brand partnerships appear organic and helpful to users."
                ),
                _make_task(
                    "Achieve High-Margin Operational Profitability",
                    "Scale combined programmatic ad revenue, direct sponsorships, and IAP upgrades to surpass all hosting and maintenance expenses.",
                    "Critical", "Day 151 – 180", c0,
                    "100K+ MAU scale", "Founder / CFO",
                    "Monthly ad and IAP revenue exceeding total server, SDK, and contractor costs by at least 4x",
                    "Sustained 75%+ net profit margin with zero operational burn and positive passive cash flow",
                    "Neglecting seasonal ad budget drops in January when advertiser eCPMs temporarily plummet 40%",
                    "Build a 3-month cash buffer during high-eCPM Q4 holiday months (October–December) to cruise through January dips smoothly."
                ),
            ],
        },
    ]


def _generate_care_coordination_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(3000, currency, curr_sym)
    c_mid = _get_cost_str(15000, currency, curr_sym)
    c_mvp = _get_cost_str(40000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Clinical Discharge Workflow Discovery",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Shadow post-surgery discharge nurses in {city} hospitals, validate 30-day readmission friction with 10 physicians, and lock care protocol scope.",
            "detailed_tasks": [
                _make_task(
                    "Hospital Discharge Coordinator & Ward Shadowing",
                    f"Visit 3 private and tertiary hospitals in {city} to observe how ward nurses deliver discharge instructions, medication schedules, and follow-up alerts.",
                    "Critical", "Day 1 – 12", c_low,
                    "Target hospital contact list", "Clinical Co-Founder / Product Lead",
                    "Detailed discharge workflow map with identified patient communication breakdowns",
                    "Documented observation logs across surgical and cardiology post-discharge wards",
                    "Interviewing doctors between surgeries rather than observing discharge nurses directly",
                    "Track the physical packet given to patients and how frequently caregivers ask clarifying questions."
                ),
                _make_task(
                    "Patient & Family Caregiver Home Recovery Interviews",
                    "Interview 12 recently discharged patients and family caregivers regarding medication confusion, missed follow-ups, and recovery anxiety.",
                    "High", "Day 13 – 20", c0,
                    "Hospital discharge observations", "UX Researcher",
                    "Patient journey recovery map highlighting peak post-op anxiety days (Days 3–7)",
                    "Documented caregiver feedback confirming mobile SMS/WhatsApp preference over complex apps",
                    "Assuming elderly patients will navigate complex mobile dashboards without caregiver help",
                    "Design the communication flow primarily around the primary family caregiver's mobile device."
                ),
                _make_task(
                    "HIPAA & DISHA Health Data Architecture Review",
                    "Audit data flow architecture to ensure full compliance with Indian Digital Health Guidelines (DISHA/NDHM) and patient record encryption standards.",
                    "Critical", "Day 21 – 30", c0,
                    "Draft system architecture", "Lead Technical Architect",
                    "Documented data security specification with end-to-end encryption",
                    "Formal compliance sign-off on patient consent and clinical audit logs",
                    "Storing patient identifiable health information without encryption at rest",
                    "Implement role-based access control separating clinical coordinators from administrative staff."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Care Pathway MVP & Hospital Coordinator Portal",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": "Build mobile-friendly caregiver check-in PWA and centralized hospital clinical alert dashboard.",
            "detailed_tasks": [
                _make_task(
                    "Automated Patient Recovery Milestone Engine",
                    "Build automated daily check-in engine delivering recovery surveys, wound care checklists, and medication reminders.",
                    "Critical", "Day 31 – 45", c_low,
                    "Clinical care pathway protocols", "Full-Stack Engineer",
                    "Automated messaging and survey engine supporting WhatsApp and web PWA",
                    "Automated scoring of patient recovery responses triggering clinical triage alerts",
                    "Bombarding recovering patients with 20-question surveys",
                    "Limit daily check-ins to 3 simple high-yield clinical questions."
                ),
                _make_task(
                    "Hospital Nursing & Coordinator Triage Dashboard",
                    "Build web portal allowing hospital nursing coordinators to monitor discharged cohort recovery status and triage red-flag alerts.",
                    "High", "Day 40 – 55", c_mvp,
                    "Clinical workflow specifications", "Frontend Engineer",
                    "Responsive clinical triage portal with color-coded patient recovery statuses",
                    "Coordinator can review 50 discharged patients in <15 minutes daily",
                    "Overcomplicating the dashboard with unnecessary non-clinical graphs",
                    "Prioritize red-flag symptom escalations at the very top of the coordinator queue."
                ),
                _make_task(
                    "Hospital Pilot Security & Sandbox Integration",
                    "Deploy sandboxed pilot environment with audit logging, automated daily backups, and FHIR-ready data schemas.",
                    "High", "Day 50 – 60", c_mid,
                    "MVP portal and patient messaging engine", "DevOps / Security Lead",
                    "Live HIPAA/DISHA compliant cloud infrastructure ready for hospital pilot onboarding",
                    "100% test pass rate on automated penetration and data leak tests",
                    "Relying on basic shared hosting for healthcare data",
                    "Use certified healthcare-compliant cloud services with signed BAA agreements."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Surgical Department Closed Pilot",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Deploy 30-day closed pilot with 2 surgical departments in {city}, monitoring 50 discharged recovery patients.",
            "detailed_tasks": [
                _make_task(
                    "Clinical Pilot Deployment & Staff Onboarding",
                    f"Onboard 2 surgical recovery wards in a partner hospital in {city}, training 6 discharge nurses on the coordinator dashboard.",
                    "Critical", "Day 61 – 70", c_low,
                    "Live clinical dashboard", "Clinical Operations Lead",
                    "2 active hospital departments enrolling all departing post-op patients",
                    "50 discharged patients successfully enrolled within first 14 days",
                    "Conducting training during busy shift handover hours",
                    "Schedule short 15-minute 1-on-1 walk-throughs with each head nurse."
                ),
                _make_task(
                    "30-Day Readmission & Patient Adherence Tracking",
                    "Monitor patient check-in adherence and document prevented emergency room visits and early infection detections.",
                    "Critical", "Day 71 – 85", c0,
                    "Active patient pilot cohort", "Medical Advisor / Data Analyst",
                    "Clinical pilot outcome report comparing readmissions against historical baseline",
                    ">80% daily patient response rate and zero unaddressed red-flag clinical alerts",
                    "Failing to document specific clinical intervention success stories",
                    "Record exact instances where early coordinator intervention prevented readmissions."
                ),
                _make_task(
                    "Hospital Commercial Review & Enterprise Contract Proposal",
                    "Present clinical pilot outcome data to Hospital Director and Chief Medical Officer to secure annual enterprise SaaS contract.",
                    "Critical", "Day 86 – 90", c0,
                    "Clinical outcome report", "Commercial Lead",
                    "Formal proposal for annual hospital-wide enterprise contract",
                    "Secured Letter of Intent (LOI) to expand to cardiology and oncology departments",
                    "Focusing on software features instead of hospital cost savings from readmission penalties",
                    "Demonstrate measurable nursing hours saved and improved patient satisfaction scores."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Multi-Hospital Expansion & Value-Based Care Scale",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": "Contract 6 hospital networks, integrate standard EHR interfaces, and achieve operational break-even.",
            "detailed_tasks": [
                _make_task(
                    "EHR / EMR HL7 FHIR Interoperability Connectors",
                    "Implement bi-directional HL7/FHIR connectors to automatically sync patient discharge summaries from hospital EHR systems.",
                    "Critical", "Day 91 – 120", c_mid,
                    "Hospital IT integration requirements", "Senior Backend Engineer",
                    "Automated patient intake sync reducing manual nurse entry to zero",
                    "Discharge summary automatically initiates digital care pathway in <30 seconds",
                    "Building custom one-off integrations for every hospital",
                    "Standardize on FHIR R4 interfaces supported by modern healthcare systems."
                ),
                _make_task(
                    "Regional Hospital Network Sales Outreach",
                    f"Expand direct enterprise B2B sales outreach to 20 private hospital chains across {city} and adjacent healthcare hubs.",
                    "High", "Day 121 – 155", c_low,
                    "Documented pilot case study and clinical ROI data", "B2B Healthcare Sales Lead",
                    "6 signed annual hospital SaaS contracts with per-patient monitoring fees",
                    "Monthly recurring revenue exceeding ₹2,50,000",
                    "Targeting individual doctors rather than hospital executive leadership",
                    "Engage the Chief Medical Officer and Quality Accreditation Director together."
                ),
                _make_task(
                    "Operational Quality Accreditation & Cash Flow Break-Even",
                    "Achieve steady-state operational profitability with dedicated clinical coordinator support and NABH quality alignment.",
                    "Critical", "Day 156 – 180", c_mid,
                    "Active contracted hospital client base", "Operations Director / Founder",
                    "Operational cash flow positive with >90% annual contract renewal rate",
                    "Net operating margin >= 25% with scalable multi-hospital deployment",
                    "Expanding into new clinical verticals before perfecting surgical recovery",
                    "Focus deeply on surgical and cardiology specialties where readmission prevention has highest hospital ROI."
                ),
            ],
        },
    ]


def _generate_b2b_saas_tasks(city: str, curr_sym: str, currency: str, target_customer: str = "founders & enterprise clients") -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(3000, currency, curr_sym)
    c_mid = _get_cost_str(15000, currency, curr_sym)
    c_mvp = _get_cost_str(35000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Problem Validation & Target Buyer Discovery",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Conduct 15 in-depth discovery interviews with {target_customer}, audit manual status-quo workflows, and lock core product scope.",
            "detailed_tasks": [
                _make_task(
                    "Target Buyer & Stakeholder Problem Interviews",
                    f"Conduct 15 structured problem discovery interviews with {target_customer} to map current manual spreadsheet and workflow pain points.",
                    "Critical", "Day 1 – 12", c0,
                    "List of target founders, incubators, or enterprise leads", "Founder / Product Lead",
                    "Documented interview summaries with prioritized feature matrix",
                    "15 completed interviews with at least 5 prospects requesting early pilot access",
                    "Pitching features prematurely instead of deeply listening to operational friction",
                    "Ask open questions: 'Walk me through how you currently validate financial viability and simulate risk?'"
                ),
                _make_task(
                    "Competitive Moat & Workflow Differentiation Audit",
                    "Analyze existing market solutions (spreadsheets, consultants, legacy software) to identify the primary friction and switching barrier.",
                    "High", "Day 13 – 20", c0,
                    "Discovery interview notes", "Strategy Lead",
                    "Competitor teardown matrix with concrete differentiation opportunities",
                    "Clear value proposition showing 5x faster turnaround and verified calculation reliability",
                    "Trying to clone every incumbent feature instead of delivering one flawless core workflow",
                    "Focus strictly on the single most time-consuming calculation or reporting task."
                ),
                _make_task(
                    "Interactive Prototype & UI Usability Walkthroughs",
                    "Develop interactive Figma wireframe covering dashboard simulation inputs, scenario comparison, and PDF export.",
                    "High", "Day 21 – 30", c_low,
                    "Feature priority matrix", "Full-Stack / UX Lead",
                    "Clickable Figma prototype with mobile & desktop responsive views",
                    "8 test users complete a full validation simulation in <3 minutes without guidance",
                    "Designing complex nested settings menus instead of a clean, progressive disclosure flow",
                    "Test prototype with real numbers from a prospect's actual business."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Product Architecture & Core Simulation MVP",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": "Build robust, deterministic core calculation engine, secure authentication, and cloud infrastructure.",
            "detailed_tasks": [
                _make_task(
                    "Deterministic Financial & Calculation Engine Architecture",
                    "Implement central mathematical engine with transparent formula derivations, decimal-safe arithmetic, and zero eval().",
                    "Critical", "Day 31 – 45", c_low,
                    "Validated calculation specifications", "Lead Backend Architect",
                    "Tested Python/FastAPI calculation modules with 100% test pass rate",
                    "Sub-100ms response time on multi-scenario stress-test projections",
                    "Using non-deterministic LLM output for quantitative formulas",
                    "Enforce strict unit tests asserting GAAP profit hierarchy and break-even math."
                ),
                _make_task(
                    "Frontend Analytics Dashboard & Scenario Comparison Build",
                    "Implement responsive React dashboard with real-time charts, scenario comparisons, and auditable calculation breakdowns.",
                    "High", "Day 40 – 55", c_mvp,
                    "Figma prototype & backend APIs", "Frontend Engineer",
                    "Production-ready web application with auth and report export",
                    "Clean Lighthouse audit score (>90) on desktop and mobile",
                    "Over-engineering custom charting libraries instead of standard accessible components",
                    "Preserve consistent design tokens and responsive typography."
                ),
                _make_task(
                    "Closed Alpha Infrastructure & Security Hardening",
                    "Deploy containerized microservices with HTTPS/TLS, CORS security, database automated backups, and rate limiting.",
                    "High", "Day 50 – 60", c_mid,
                    "Complete frontend and backend codebases", "DevOps / Security Engineer",
                    "Live production deployment on AWS/GCP with automated monitoring",
                    "Zero high-severity vulnerabilities on automated security scans",
                    "Hardcoding API keys or default demo secrets in production configs",
                    "Store all credentials in managed secret managers or environment variables."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Closed Alpha Pilot & User Onboarding",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Onboard 10 active pilot accounts in {city}, run real-world stress tests, and collect empirical retention data.",
            "detailed_tasks": [
                _make_task(
                    "Closed Alpha Cohort Onboarding & White-Glove Setup",
                    f"Directly onboard 10 pilot accounts in {city} (founders, accelerators, or business teams) to run their live data.",
                    "Critical", "Day 61 – 72", c_low,
                    "Live production platform", "Founder / Customer Success",
                    "10 active accounts running real simulation scenarios",
                    "At least 7 pilot users generating and downloading full reports weekly",
                    "Sending automated welcome emails without scheduling a personal 15-minute onboarding call",
                    "Personally watch the user run their first simulation to note points of confusion."
                ),
                _make_task(
                    "Empirical Stress-Test Calibration & Formula Refinement",
                    "Incorporate pilot user feedback into calculation priors, sensitivity ranges, and reporting visual clarity.",
                    "High", "Day 73 – 82", c0,
                    "Pilot usage logs and user feedback", "Product / Quant Lead",
                    "Updated calculation models with calibrated industry benchmarks",
                    "User satisfaction rating >= 4.5/5 on calculation transparency",
                    "Dismissing user doubts about specific formula outputs",
                    "Add transparent audit explanations for every metric in the report."
                ),
                _make_task(
                    "Pilot-to-Paid Conversion Offer & Terms of Service",
                    "Present pilot users with early-adopter commercial subscription terms with grandfathered lifetime discounts.",
                    "Critical", "Day 83 – 90", c0,
                    "Pilot feedback and retention data", "Commercial Lead",
                    "Signed subscription agreements or payment gateway checkout links",
                    "Convert at least 4 pilot accounts into committed monthly or annual subscribers",
                    "Delaying the paid conversation until after pilots lose urgency",
                    "Offer an exclusive annual plan discount for feedback provided during the pilot."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Paid Scaling & Product-Led Growth",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": "Scale self-serve customer acquisition, establish institutional distribution partnerships, and achieve cash flow break-even.",
            "detailed_tasks": [
                _make_task(
                    "Self-Serve Onboarding & Automated Stripe/Razorpay Billing",
                    "Launch self-serve registration, automated credit card / UPI recurring billing, and tiered license provisioning.",
                    "Critical", "Day 91 – 110", c_mid,
                    "Validated pricing and commercial terms", "Full-Stack Engineer",
                    "Seamless self-serve onboarding flow requiring zero human touch",
                    ">15% self-serve signup-to-active report generation conversion rate",
                    "Mandating lengthy sales calls for standard tier subscriptions",
                    "Provide a free instant preview before requiring payment gateway authorization."
                ),
                _make_task(
                    "Incubator, Accelerator & Investor Channel Partnerships",
                    f"Partner with 5 startup incubators, university entrepreneurship cells, and angel networks across {city}.",
                    "High", "Day 111 – 145", c_low,
                    "Proven pilot case studies", "Founder / Head of Partnerships",
                    "Formal partnership agreements providing cohort bulk validation licenses",
                    "Onboard 50+ new founder accounts through institutional partner channels",
                    "Relying solely on paid ads for early customer acquisition",
                    "Offer incubators co-branded portfolio health dashboards for their cohorts."
                ),
                _make_task(
                    "Operating Cash Flow Break-Even & Systematic GTM Engine",
                    "Scale inbound organic content, programmatic comparison pages, and customer referral incentives to reach steady profitability.",
                    "Critical", "Day 146 – 180", c_mid,
                    "Active subscriber base", "Growth Lead / Founder",
                    "Monthly recurring revenue fully covering monthly fixed operating burn",
                    "Net operating margin >= 20% with <4% monthly subscriber churn",
                    "Prematurely increasing marketing spend before locking retention",
                    "Focus ruthlessly on monthly active customer retention over vanity top-of-funnel signups."
                ),
            ],
        },
    ]


def _generate_generic_roadmap(industry: str, target: str, city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(2500, currency, curr_sym)
    c_mid = _get_cost_str(15000, currency, curr_sym)
    c_mvp = _get_cost_str(40000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Problem Validation & Target Buyer Discovery",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Validate core problem urgency and willingness-to-pay with {target} in {city}.",
            "detailed_tasks": [
                _make_task(
                    f"Conduct 15 In-Depth Discovery Interviews with {target}",
                    f"Interview potential buyers in {city} regarding current manual workarounds and alternative costs.",
                    "Critical", "Day 1 – 10", c_low,
                    "Target user directory", "Founder / Product Lead",
                    "15 interview logs documenting exact customer problem statements and pricing tolerance",
                    "Completed interviews with at least 5 prospective buyers willing to participate in a pilot",
                    "Pitching a premature solution rather than listening to the customer's current operational friction",
                    "Focus 80% of the interview on understanding how they currently solve the problem and what it costs them in time/money."
                ),
                _make_task(
                    "Competitor Workflow & Alternative Solutions Audit",
                    "Analyze current alternatives used by interviewees, their price points, and key weaknesses.",
                    "High", "Day 11 – 18", c0,
                    "Completed discovery interviews", "Market Analyst / Founder",
                    "Competitive matrix mapping feature overlap, pricing tiers, and underserved customer complaints",
                    "Clear differentiation hypothesis identifying why buyers would switch within 5 minutes of demoing",
                    "Assuming established incumbents have no flaws; focus on their slowest, most bureaucratic customer touchpoints",
                    "Call incumbent customer support lines to evaluate their response delay and pricing opacity."
                ),
                _make_task(
                    "Figma Clickable Prototype & User Experience Wireframe",
                    f"Design interactive wireframes of core value proposition tailored specifically for {target}.",
                    "High", "Day 19 – 25", c0,
                    "Target customer feedback", "UX Designer / Technical Founder",
                    "Clickable prototype demonstrating core customer workflow and checkout/booking interface",
                    "Target users complete core action in <60 seconds without guidance",
                    "Adding 20 non-essential secondary screens before validating the single primary value workflow",
                    "Keep the prototype strictly focused on solving the #1 painful friction identified in discovery interviews."
                ),
                _make_task(
                    "Legal Structure, Regulatory & Compliance Pre-Flight Audit",
                    f"Determine statutory registrations (GST, MSME, local municipal trade license) required in {city}.",
                    "High", "Day 26 – 30", c_low,
                    "Business model definition", "Legal Advisor / Founder",
                    "Regulatory checklist documenting compliance roadmap and necessary entity filings",
                    "Entity incorporation and statutory filings initiated with zero regulatory blockers",
                    "Operating without proper municipal trade or data privacy licenses and risking sudden shutdown",
                    "Consult a local chartered accountant for swift GST registration and startup entity incorporation."
                ),
            ],
        },
        {
            "phase": "Day 31–60: Lean MVP Build & Closed Alpha Pilot",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": f"Deploy core functional MVP and onboard 5 initial pilot accounts in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Build & Deploy Functional Lean MVP Platform",
                    "Develop working software/service MVP with core user flow, automated notifications, and secure payment processing.",
                    "Critical", "Day 31 – 45", c_mvp,
                    "Wireframe approval and tech architecture", "Lead Engineer / Full-Stack Developer",
                    "Live production deployment with SSL, automated database backups, and payment gateway",
                    "Production system operational with end-to-end transaction completion tested successfully",
                    "Building custom billing or notification servers instead of using robust off-the-shelf APIs (Stripe/Razorpay/Twilio)",
                    "Use battle-tested managed cloud services and third-party APIs to ship in 14 days rather than 3 months."
                ),
                _make_task(
                    f"Onboard 5 Closed Pilot Accounts in {city}",
                    f"Deploy MVP with 5 friendly test accounts from discovery phase; provide hands-on onboarding.",
                    "Critical", "Day 46 – 52", c_low,
                    "Live MVP platform", "Founder / Customer Success Lead",
                    "5 active organizations/users executing daily transactions or workflows through platform",
                    "100% of pilot users active weekly with zero critical blocker bugs reported",
                    "Sending a login link via email without sitting with the user during their first interactive session",
                    "Conduct a 30-minute live screen share or physical walkthrough during initial setup to remove all friction."
                ),
                _make_task(
                    "Establish Customer Telemetry & Weekly Feedback Loop",
                    "Track product usage analytics, drop-off funnels, and collect structured weekly user feedback.",
                    "High", "Day 53 – 60", c0,
                    "Pilot customer usage", "Product Lead",
                    "Weekly customer health dashboard showing active usage frequency and feature adoption",
                    "At least 3 pilot accounts confirming they would be disappointed if product disappeared",
                    "Measuring vanity signups rather than daily active task completion and retention",
                    "Implement simple event tracking (PostHog / Mixpanel) on core workflow completion buttons."
                ),
            ],
        },
        {
            "phase": "Day 61–90: Paid Conversion & Local Go-To-Market Traction",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": f"Convert pilot users into paying customers and onboard 15 paying accounts in {city}.",
            "detailed_tasks": [
                _make_task(
                    "Convert Closed Pilot Users to Paid Recurring Contracts",
                    "Transition pilot accounts to commercial pricing with transparent billing terms and grandfathered founding customer perks.",
                    "Critical", "Day 61 – 70", c0,
                    "Demonstrated pilot value and usage", "Founder / Head of Sales",
                    "Signed commercial contracts with at least 3 paying pilot accounts",
                    "60%+ paid conversion rate from alpha pilot cohort",
                    "Being afraid to ask for payment or continuing free service indefinitely",
                    "Frame payment as an investment in continued dedicated support and prioritized feature requests."
                ),
                _make_task(
                    f"Launch Local Direct Outreach & Referral Loop in {city}",
                    f"Execute targeted customer outreach campaign across commercial clusters in {city}.",
                    "High", "Day 71 – 80", c_mid,
                    "Customer testimonials and case study data", "Growth Lead / Sales Rep",
                    "15 new qualified sales demos conducted with target decision-makers",
                    "8 new paying customer accounts onboarded from outreach campaign",
                    "Relying solely on cold generic digital ads without personalized founder-led demos",
                    "Leverage existing pilot customer video testimonials in personalized outreach emails and WhatsApp messages."
                ),
                _make_task(
                    "Ship High-Demand Customer Feature Requests",
                    "Iterate platform to deliver top 3 feature requests identified by paying customers during early onboarding.",
                    "Medium", "Day 81 – 90", c_low,
                    "Customer feedback logs", "Technical Lead",
                    "Product release v1.2 addressing core customer workflow requests",
                    "Customer Net Promoter Score (NPS) above 45",
                    "Building custom one-off features for a single client that bloat the core product roadmap",
                    "Only build features requested independently by at least 3 different paying customer accounts."
                ),
            ],
        },
        {
            "phase": "Day 91–180: Operational Scaling & Cash Flow Break-Even",
            "weeks": "Weeks 13–24",
            "timeframe": "Day 91 – 180",
            "goal": f"Expand customer base in {city} and achieve sustained positive monthly operational profit.",
            "detailed_tasks": [
                _make_task(
                    "Scale Systematic Customer Acquisition Channel",
                    f"Establish repeatable marketing and sales engine (inbound content, local channel partners, direct inside sales) in {city}.",
                    "Critical", "Day 91 – 125", c_mid,
                    "Proven sales demo script and unit economics", "Head of Growth",
                    "Predictable monthly pipeline generating 20+ inbound qualified leads per month",
                    "Customer Acquisition Cost (CAC) under 25% of expected customer annual contract value",
                    "Scaling ad spend before verifying customer lifetime value (LTV) and churn rate",
                    "Calculate 60-day customer retention rate before doubling monthly customer acquisition budget."
                ),
                _make_task(
                    "Automate Customer Onboarding & Self-Serve Experience",
                    "Streamline sign-up, payment setup, and account provisioning to reduce human onboarding touch time by 60%.",
                    "High", "Day 126 – 150", c_low,
                    "Standardized customer onboarding checklist", "Product Engineer",
                    "Automated onboarding wizard with interactive product walkthrough and self-serve documentation",
                    "New customers reach 'aha' moment and complete first workflow in <15 minutes",
                    "Assuming users will read a 30-page PDF user manual",
                    "Use interactive in-app tooltips and 60-second video walkthroughs directly on the first login screen."
                ),
                _make_task(
                    "Achieve Positive Net Monthly Operating Cash Flow",
                    "Scale active paying accounts so monthly gross revenue covers all fixed salaries, hosting, marketing, and operational expenses.",
                    "Critical", "Day 151 – 180", c0,
                    "Repeatable customer acquisition motion", "Founder / Financial Lead",
                    "Monthly recurring revenue (MRR) exceeding total monthly operating expenditure (Opex)",
                    "Sustained operational profitability with minimum 6 months of cash runway preserved",
                    "Premature scaling of office overhead and non-essential headcount before reaching unit-level break-even",
                    "Keep fixed operational expenses lean until gross profit consistently surpasses overhead for 3 consecutive months."
                ),
            ],
        },
    ]



def _generate_meal_subscription_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(3000, currency, curr_sym)
    c_mid = _get_cost_str(18000, currency, curr_sym)
    c_setup = _get_cost_str(50000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Menu Validation, Hygiene Licensing & Closed Pilot",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Validate daily meal preferences with 30 target diners in {city}, secure FSSAI hygiene licensing, and execute recipe trial batches.",
            "detailed_tasks": [
                _make_task(
                    "Office Worker & Student Daily Meal Preference Interviews",
                    f"Interview 25 working professionals and student hostelers in {city} regarding daily lunch spending, dietary preferences, and pain points with local tiffins.",
                    "High", "Day 1 – 8", c_low,
                    "Target office tech parks and college residential clusters", "Founder / Customer Lead",
                    "Documented customer feedback on pricing, portion sizes, oil levels, and delivery timing expectations",
                    "At least 15 respondents expressing commitment to order a 1-week pilot meal subscription",
                    "Designing fancy gourmet menus without validating demand for everyday homestyle comfort food",
                    "Focus on repeatable everyday homestyle staple thalis (dal, fresh roti, sabzi, curd) that customers won't tire of."
                ),
                _make_task(
                    "FSSAI Food Business Registration & Kitchen Health Inspection",
                    "Submit FSSAI food business registration, local municipal trade license, and ensure water testing and kitchen hygiene protocols.",
                    "Critical", "Day 9 – 16", c_mid,
                    "Commercial cloud kitchen lease agreement", "Compliance Lead / Operations Founder",
                    "Official FSSAI 14-digit registration number and kitchen hygiene certificate",
                    "Full regulatory compliance to prepare and sell packaged food commercially",
                    "Operating without FSSAI registration risking severe statutory fines and immediate shutdown",
                    "Apply through the online FoSCoS portal early to avoid operational licensing delays."
                ),
                _make_task(
                    "Recipe Standardization & 24-Day Cyclic Menu Calendar",
                    "Standardize ingredient proportions, cooking times, and nutritional balancing for a 24-day non-repeating monthly lunch calendar.",
                    "High", "Day 17 – 23", c_low,
                    "Customer dietary preference findings", "Head Cook / Food Specialist",
                    "Standardized kitchen recipe cards with gram-level portion controls and exact ingredient costs per meal",
                    "Per-meal direct ingredient cost locked below 35% of subscription price",
                    "Inconsistent daily taste or portion variance causing subscriber churn",
                    "Cook test batches for 5 consecutive days and measure leftover waste and calorie counts."
                ),
                _make_task(
                    "Closed 14-Day Pilot with 20 Seed Subscribers",
                    "Launch closed paid pilot with 20 corporate office subscribers using biodegradable leak-proof heat-sealed meal trays and thermal bags.",
                    "Critical", "Day 24 – 30", c_setup,
                    "Standardized recipe cards and FSSAI registration", "Founding Team & Kitchen Staff",
                    "20 completed 14-day subscriptions with logged delivery timestamps and meal ratings",
                    ">85% on-time delivery rate (before 12:45 PM) and >4.2/5 customer taste rating",
                    "Using low-quality disposable plastic boxes that spill curry during motorbike transport",
                    "Invest in proper heat-seal film packaging or high-grade compartment containers to guarantee leak-free delivery."
                ),
            ],
        },
        {
            "phase": "Days 31–60: Commercial Cloud Kitchen Fit-Out & Delivery Route Batching",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": "Optimize morning prep workflows, automate subscription pauses via WhatsApp/Web, and scale to 50 active daily subscribers.",
            "detailed_tasks": [
                _make_task(
                    "Commercial Induction & Food Prep Equipment Setup",
                    "Equip kitchen with commercial-grade burners, prep tables, industrial rice cookers, and commercial refrigeration.",
                    "High", "Day 31 – 42", c_setup,
                    "Pilot learnings on kitchen bottlenecks", "Operations Lead",
                    "Fully functional production kitchen capable of turning out 150 packaged meals in 90 minutes",
                    "Prep and packaging throughput of 1.5 packaged meals per staff member per minute",
                    "Buying oversized equipment before reaching 50 daily subscribers",
                    "Prioritize high-capacity steamers and fast sealing machines to streamline morning dispatch."
                ),
                _make_task(
                    "Cluster-Based Delivery Route Batching Architecture",
                    "Group customer delivery drop points into 3 geographically compact corporate clusters to minimize courier transit time.",
                    "High", "Day 43 – 50", c0,
                    "Subscriber office and residential pin codes", "Logistics Coordinator",
                    "Optimized morning delivery cluster map with assigned delivery riders and target arrival windows",
                    "Average delivery cost per meal drop reduced below ₹25",
                    "Accepting scattered individual orders across opposite ends of the city",
                    "Strictly restrict initial delivery zones to a 4 km radius or 2 corporate hubs."
                ),
                _make_task(
                    "Automate Meal Pausing & Calendar Preferences",
                    "Deploy automated WhatsApp bot or web portal enabling subscribers to pause meals before 9:00 AM without human intervention.",
                    "Critical", "Day 51 – 60", c_low,
                    "Customer pilot feedback on daily absence management", "Technical / Product Lead",
                    "Automated meal calendar management system with zero manual spreadsheet reconciliation",
                    "95% of customer pause requests processed seamlessly with automatic billing credit rollovers",
                    "Requiring customers to call or text the founder to pause a single meal",
                    "Give users 1-click WhatsApp buttons: 'Pause Today's Lunch' to eliminate support overhead."
                ),
            ],
        },
        {
            "phase": "Days 61–90: Corporate Society Acquisition & 100-Subscriber Milestone",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": "Scale to 100 paying monthly subscribers through corporate desk trials and residential society tie-ups.",
            "detailed_tasks": [
                _make_task(
                    "Corporate Office Lunch Sampling & Desk Drop Campaigns",
                    "Run sponsored tasting sessions and free sample mini-bowls at 5 tech companies and co-working hubs in the cluster.",
                    "High", "Day 61 – 72", c_mid,
                    "Standardized packaging and automated web ordering", "Founder / Sales Lead",
                    "150 distributed samples with corporate promotional subscription discount codes",
                    "At least 30 new monthly subscriptions converted from corporate sample trials",
                    "Giving away free food without capturing contact details or offering immediate 1-click subscription signup",
                    "Include a QR code on each sampling box: 'Subscribe for ₹2,999/mo - Get 2 Free Days'."
                ),
                _make_task(
                    "Bulk Mandi & FMCG Wholesale Procurement Contracts",
                    "Directly negotiate procurement terms with regional vegetable mandis, grain wholesalers, and packaging suppliers.",
                    "Critical", "Day 73 – 82", c_mid,
                    "Predictable daily ingredient demand volume", "Operations / Procurement Lead",
                    "Formal wholesale purchase agreements with bi-weekly credit and scheduled morning deliveries",
                    "Reduction in raw ingredient COGS from 38% down to 32% of top-line revenue",
                    "Purchasing vegetables daily from expensive neighborhood retail kirana stores",
                    "Lock in contracts for staples (rice, atta, dal, oil, spices) in 50 kg sacks to maximize gross food margin."
                ),
                _make_task(
                    "Surpass 100 Monthly Subscribers & Unit Break-Even",
                    "Grow active monthly subscribers past 100 accounts, achieving operational break-even on fixed kitchen rent and salaries.",
                    "Critical", "Day 83 – 90", c0,
                    "Corporate acquisition campaigns and wholesale procurement", "Founding Team",
                    "100+ active paying monthly subscribers generating >₹3,00,000 monthly gross revenue",
                    "Positive unit contribution margin fully offsetting monthly fixed kitchen overhead",
                    "Allowing food quality to dip as batch sizes expand from 30 to 100 portions",
                    "Maintain strict temperature and spice calibration checks on every 25-portion batch."
                ),
            ],
        },
        {
            "phase": "Days 91–180: Operational Expansion & Sustained Cash-Flow Profitability",
            "weeks": "Weeks 13–26",
            "timeframe": "Day 91 – 180",
            "goal": "Scale to 180+ monthly subscribers, introduce dinner meal plans, and preserve 6+ months of working capital runway.",
            "detailed_tasks": [
                _make_task(
                    "Launch Dinner & Healthy Keto/Diet Meal Sub-Plans",
                    "Introduce evening homestyle dinner plans and premium diet-specific subscription tiers (low carb, high protein).",
                    "High", "Day 91 – 115", c_low,
                    "Kitchen staff capacity and idle evening kitchen hours", "Food Lead & Head Cook",
                    "Expanded dual-shift meal production schedule capturing higher customer wallet share",
                    "35+ existing lunch subscribers upgrading to combination lunch+dinner subscription",
                    "Overcomplicating the kitchen by offering 20 different diet permutations",
                    "Keep menu additions limited to 2 standardized variations: Standard Homestyle vs. High-Protein/Keto."
                ),
                _make_task(
                    "Establish Dedicated In-House Fleet & Route Optimization",
                    "Hire 3 dedicated delivery riders on fixed monthly stipends with performance per-drop bonuses.",
                    "High", "Day 116 – 145", c_mid,
                    "Concentrated delivery clusters and route density", "Logistics Coordinator",
                    "In-house delivery team achieving 98% on-time delivery across all morning batches",
                    "Total last-mile delivery cost stabilized at <₹18 per delivered meal box",
                    "Relying on ad-hoc on-demand delivery apps that surge charge during rainy lunch hours",
                    "Dedicated riders with route knowledge ensure hot meals reach office reception desks reliably."
                ),
                _make_task(
                    "Reach 180 Active Subscribers & Sustainable Profitability",
                    "Achieve steady-state 180 monthly subscribers, generating ₹5,40,000 monthly gross revenue with >₹90,000 net monthly profit.",
                    "Critical", "Day 146 – 180", c0,
                    "Route density, lunch+dinner bundles, and referral viral loops", "Founders & Operations Team",
                    "Audited monthly P&L demonstrating consistent positive net operational profit and 8-month cash runway",
                    "Monthly churn rate maintained below 8% through consistent quality and flexible pausing",
                    "Prematurely opening a second physical cloud kitchen before maximizing capacity in kitchen #1",
                    "Maximize capacity of your primary facility up to 350 daily meals before committing capital to a second lease."
                ),
            ],
        },
    ]


def _generate_ev_battery_reuse_tasks(city: str, curr_sym: str, currency: str) -> list[dict[str, Any]]:
    c0 = f"{curr_sym}0"
    c_low = _get_cost_str(5000, currency, curr_sym)
    c_mid = _get_cost_str(25000, currency, curr_sym)
    c_setup = _get_cost_str(70000, currency, curr_sym)

    return [
        {
            "phase": "First 30 Days: Fleet Supply Discovery, CPCB Compliance & SOH Protocol",
            "weeks": "Weeks 1–4",
            "timeframe": "Day 1 – 30",
            "goal": f"Connect with 12 EV fleet operators in {city}, establish CPCB regulatory registration, and define battery testing standards.",
            "detailed_tasks": [
                _make_task(
                    "Commercial EV Fleet & OEM Retired Battery Supply Discovery",
                    f"Meet 12 commercial 2-wheeler, 3-wheeler, and electric cab fleet operators in {city} to understand battery replacement cycles and scrap disposal.",
                    "Critical", "Day 1 – 8", c_low,
                    "Target commercial fleet hubs and EV service centers", "Founder / Business Development Lead",
                    "Structured data on fleet pack volumes, chemistry (LFP vs NMC), replacement age, and current scrap realization",
                    "At least 4 fleet operators agreeing to supply retired packs for diagnostic evaluation",
                    "Approving batteries from unknown sources without cycle history or BMS log records",
                    "Focus initially on standardized delivery 2W/3W swappable packs with uniform cell architectures."
                ),
                _make_task(
                    "CPCB Battery Waste Management Rules 2022 Registration",
                    "Register platform as a certified waste battery refurbisher / trader on the Central Pollution Control Board (CPCB) EPR portal.",
                    "Critical", "Day 9 – 16", c_mid,
                    "Company incorporation and operational workshop lease", "Legal & Compliance Lead",
                    "CPCB EPR refurbisher certification and state pollution control board (SPCB) consent to establish",
                    "100% legal authorization to store, test, transport, and trade lithium-ion battery packs",
                    "Trading batteries informally without CPCB registration leading to massive environmental penalties",
                    "Partner with accredited hazardous logistics couriers for all battery transit operations."
                ),
                _make_task(
                    "State-of-Health (SOH) Diagnostic Testing & Grading Protocol",
                    "Standardize a 5-step battery evaluation protocol covering open-circuit voltage, internal AC impedance, capacity retention, and thermal stability.",
                    "High", "Day 17 – 23", c_setup,
                    "Access to testing hardware and battery engineering expertise", "Lead Battery Systems Engineer",
                    "Documented SOH testing standard (Grade A: 75–85% capacity for BESS; Grade B: 65–75% for low-speed; Grade C: recycling only)",
                    "Battery grading accuracy validated within ±2% against lab cycler benchmarks",
                    "Relying solely on surface voltage without testing cell internal resistance and capacity under discharge load",
                    "Grade packs scientifically to provide credible safety guarantees to downstream energy storage buyers."
                ),
                _make_task(
                    "Two-Sided Marketplace MVP Portal & Escrow Architecture",
                    "Deploy secure B2B listing portal where verified fleet sellers upload battery inventory and energy storage buyers place escrow-backed bids.",
                    "High", "Day 24 – 30", c_low,
                    "SOH grading framework and compliance registration", "Full-Stack Tech Lead",
                    "Functional web marketplace featuring verified battery listings, digital SOH certificates, and escrow payment integration",
                    "Pilot listing of 15 tested battery packs with transparent grading metrics and reserve pricing",
                    "Building a complex open consumer e-commerce site instead of a focused B2B marketplace",
                    "Include strict KYC and compliance document verification before allowing buyers or sellers to trade."
                ),
            ],
        },
        {
            "phase": "Days 31–60: Testing Bay Fit-Out & First 10 Live Escrow Transactions",
            "weeks": "Weeks 5–8",
            "timeframe": "Day 31 – 60",
            "goal": "Fit out certified battery testing bay, recruit first 5 stationary storage buyers, and complete 10 verified transactions.",
            "detailed_tasks": [
                _make_task(
                    "Battery Testing & Staging Bay Commissioning",
                    "Commission multi-channel programmable battery cycler, internal resistance meter, fire-suppression storage bins, and safety gear.",
                    "Critical", "Day 31 – 44", c_setup,
                    "Workshop lease and electrical safety certifications", "Operations / Hardware Engineer",
                    "Certified battery testing bay capable of evaluating 10 battery packs per day safely",
                    "Zero thermal runaway incidents with strict fire-suppression and temperature-controlled storage",
                    "Underinvesting in thermal isolation and fire-retardant sand bins",
                    "Safety is paramount; maintain automated fire alarms and Class D fire extinguishers in the diagnostic bay."
                ),
                _make_task(
                    "Second-Life Buyer Demand Sourcing (Solar & Microgrid Integrators)",
                    "Sign up 8 commercial buyers: solar EPC contractors, farm irrigation pump installers, and rural microgrid developers.",
                    "High", "Day 45 – 52", c_low,
                    "Digital SOH certification framework", "Founder / Sales Lead",
                    "Formal demand commitments for 50+ kWh of second-life stationary battery storage packs",
                    "At least 5 signed purchase orders backed by 20% advance escrow deposits",
                    "Selling directly to end-consumers who lack technical knowledge to configure BMS controllers",
                    "Target B2B system integrators who already possess the electrical engineering capability to build battery banks."
                ),
                _make_task(
                    "Execute First 10 Live Battery Resale Transactions",
                    "Facilitate 10 certified battery pack resale transactions with full escrow payment release and SOH verification.",
                    "Critical", "Day 53 – 60", c_mid,
                    "Tested battery inventory and committed B2B buyers", "Operations Team",
                    "10 completed battery resale transactions generating >₹6,50,000 GMV and ₹78,000 in platform commissions",
                    "100% customer satisfaction with zero return requests on delivered battery packs",
                    "Releasing seller funds before buyer receives and validates SOH certificate",
                    "Use a 7-day inspection escrow window to give buyers complete confidence in pack performance."
                ),
            ],
        },
        {
            "phase": "Days 61–90: Standardized Warranty, API Telemetry & 25 Packs/Month",
            "weeks": "Weeks 9–12",
            "timeframe": "Day 61 – 90",
            "goal": "Introduce 6-month performance replacement warranty, automate BMS telemetry intake, and scale to 25 transactions/month.",
            "detailed_tasks": [
                _make_task(
                    "Structured 6-Month Second-Life Performance Warranty",
                    "Roll out standardized platform-backed 6-month warranty on Grade-A packs, funded by a 3% escrow protection pool.",
                    "Critical", "Day 61 – 72", c_mid,
                    "Historical diagnostic accuracy from initial 10 transactions", "Operations & Risk Lead",
                    "Standardized warranty terms protecting buyers against sudden cell failure or rapid degradation",
                    "Buyer conversion rate increases by >40% upon introduction of certified warranty",
                    "Offering unlimited warranties without capping maximum discharge rates and depth of discharge (DoD)",
                    "Include strict warranty operating guidelines (max 0.5C charge/discharge rate and 80% DoD limits)."
                ),
                _make_task(
                    "Automated Fleet Battery Management System (BMS) Telemetry Ingest",
                    "Build API connector for fleet operators to push live BMS cycle counts, temperature spikes, and degradation metrics automatically.",
                    "High", "Day 73 – 82", c_mid,
                    "Marketplace tech infrastructure", "Software Engineering Lead",
                    "Cloud telemetry ingestion engine providing instant pre-grading valuations for fleet operators",
                    "Fleet managers receiving automated buyback quotes 30 days before battery retirement",
                    "Relying on manual PDF test sheets for every fleet batch",
                    "Automated data ingestion turns retired batteries into instantly tradable digital commodities."
                ),
                _make_task(
                    "Surpass 25 Transactions/Month & Unit Break-Even",
                    "Scale marketplace activity to 25 transactions per month, achieving >₹16,25,000 GMV and reaching operating break-even.",
                    "Critical", "Day 83 – 90", c0,
                    "Fleet telemetry integrations and warranty-backed buyer demand", "Founding Team",
                    "25 verified battery packs transacted monthly with ₹1,95,000 monthly gross commission revenue",
                    "Marketplace commission fully covers testing technician payroll, cloud hosting, and facility rent",
                    "Bottlenecks in physical testing capacity holding back transaction clearing",
                    "Train junior testing apprentices to scale multi-channel battery testing throughput."
                ),
            ],
        },
        {
            "phase": "Days 91–180: Nationwide Supply Network & Sustained Marketplace Profitability",
            "weeks": "Weeks 13–26",
            "timeframe": "Day 91 – 180",
            "goal": "Expand supply network across top 3 automotive clusters, achieve 35+ monthly transactions, and sustain cash-flow profitability.",
            "detailed_tasks": [
                _make_task(
                    "Establish Certified Diagnostic Hubs in 2 Additional Metros",
                    "Partner with accredited local testing labs in secondary EV clusters to perform decentralized grading and warehousing.",
                    "High", "Day 91 – 125", c_mid,
                    "Standardized SOH testing SOP and training manuals", "Operations Expansion Lead",
                    "Network of 2 partner diagnostic testing bays operating under ReVolt Exchange certification",
                    "Logistics transit costs reduced by 35% through localized cluster fulfillment",
                    "Leasing expensive physical facilities in every city prematurely",
                    "Partner with existing automotive testing facilities on a revenue-share model rather than opening owned warehouses."
                ),
                _make_task(
                    "Enterprise BESS Battery Pack Aggregation Contracts",
                    "Sign multi-megawatt supply contracts with industrial solar developers to supply aggregated 100 kWh second-life storage banks.",
                    "High", "Day 126 – 155", c_low,
                    "Predictable monthly pack supply and certified warranty records", "Founder / Enterprise BD Lead",
                    "Commercial supply contract for 5 enterprise microgrid installations",
                    "Secured forward order pipeline representing >6 months of marketplace supply volume",
                    "Failing to match cell internal impedances when aggregating packs into larger parallel banks",
                    "Maintain strict cell-matching algorithms in your platform software to prevent inter-module current imbalances."
                ),
                _make_task(
                    "Reach 35+ Monthly Transactions & Operational Profitability",
                    "Scale to 35+ transactions per month (₹22,75,000 GMV, ₹2,73,000 net monthly commission revenue) with positive net profit.",
                    "Critical", "Day 156 – 180", c0,
                    "Nationwide fleet supply, enterprise BESS buyers, and decentralized testing", "Founding Team",
                    "Audited profitable P&L with >12 months of sustainable cash runway and zero dilution debt",
                    "Established as the recognized benchmark exchange for certified second-life EV batteries in India",
                    "Expanding into unrelated consumer vehicle sales rather than dominating circular battery infrastructure",
                    "Double down on the core moats: proprietary diagnostic telemetry data, CPCB compliance, and escrow liquidity."
                ),
            ],
        },
    ]

def build_roadmap(idea: dict[str, Any], validation: dict[str, Any] = None) -> list[dict[str, Any]]:
    """Universal Roadmap Generation Engine.

    Dynamically selects and customizes 30/60/90/180-day execution plans based on
    detected industry, business model, target customer, and location.
    """
    city = str(idea.get("city") or idea.get("region") or "your target location")
    industry = str(idea.get("industry") or "Startup")
    sub_industry = str(idea.get("sub_industry") or "")
    target_customer = str(idea.get("target_customer") or "target customers")
    currency = str(idea.get("currency") or "INR")
    curr_sym = "£" if currency == "GBP" else ("$" if currency == "USD" else "₹")

    full_text = f"{idea.get('title', '')} {sub_industry} {idea.get('problem', '')} {idea.get('solution', '')} {idea.get('description', '')} {industry}".lower()
    sub_l = sub_industry.lower()
    ind_l = industry.lower()

    # Priority 1: Precise Sub-Industry & Vertical Domain Matching
    if "produce marketplace" in sub_l or "produce procurement" in sub_l or ("agri" in ind_l and any(w in sub_l for w in ["produce", "procurement", "fpo", "wholesale"])):
        phases = _generate_agritech_produce_tasks(city, curr_sym, currency)
    elif "equipment rental" in sub_l or "mechanization" in sub_l or ("agri" in ind_l and any(w in full_text for w in ["tractor rental", "harvester rental", "custom hiring", "machinery rental"])):
        phases = _generate_agritech_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in [
        "ev battery", "battery reuse", "battery resale", "revolt exchange", "second-life battery",
        "second-life energy storage", "bess", "battery repurposing", "battery swap", "battery swapping",
        "swapping station", "battery-as-a-service", "baas", "swap kiosk"
    ]) or (ind_l in ["ev & clean energy", "cleantech"] and any(w in full_text for w in ["battery", "swap", "charging"])):
        phases = _generate_ev_battery_reuse_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service", "subscription-based food", "office lunch subscription"]) or (ind_l in ["food & beverage", "foodtech"] and "subscription" in full_text):
        phases = _generate_meal_subscription_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["recovery coordination", "post-discharge", "care coordination", "caregiver", "discharge monitoring", "remote patient monitoring"]):
        phases = _generate_care_coordination_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["clinic", "doctor", "ehr", "emr", "appointment scheduling", "patient follow-up"]):
        phases = _generate_healthtech_clinic_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["startup validation", "stress-testing", "stress testing", "startup viability", "venture intelligence", "founderforge", "simulation saas", "business planning software"]) or (ind_l == "saas" and "startup" in full_text):
        phases = _generate_b2b_saas_tasks(city, curr_sym, currency, target_customer)
    elif ind_l == "saas" or "b2b saas" in str(idea.get("business_model", "")).lower():
        phases = _generate_b2b_saas_tasks(city, curr_sym, currency, target_customer)
    elif (any(w in full_text for w in ["dark store", "quick commerce", "quick-commerce", "freshcart", "10-minute grocery", "grocery delivery"]) or (ind_l in ["food & beverage", "retail", "e-commerce"] and any(w in full_text for w in ["grocery", "supermarket"]))) and not ("agri" in ind_l or "farmer" in full_text or "produce" in sub_l):
        phases = _generate_grocery_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["stream", "svod", "ott", "entertainment", "video subscription", "podcast", "audio stream", "media platform"]):
        phases = _generate_streaming_media_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["consulting", "advisory", "management consultant", "fractional cfo", "professional consulting"]):
        phases = _generate_consulting_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["hardware", "iot", "internet of things", "telematics", "embedded", "firmware", "microcontroller", "pcb"]):
        phases = _generate_hardware_iot_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["restaurant reservation", "table booking", "dine-in", "dining guide", "restaurant marketplace", "table discovery"]):
        phases = _generate_restaurant_mkt_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["ad-supported", "ad supported", "admob", "advertising supported", "monetized through ads"]) or idea.get("revenue_model") == "ad_supported":
        phases = _generate_ad_supported_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["patient", "medical", "health", "hospital"]):
        phases = _generate_healthtech_clinic_tasks(city, curr_sym, currency)
    elif "agri" in ind_l or any(w in full_text for w in ["farmer", "fpo", "crop", "produce"]):
        phases = _generate_agritech_produce_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["tractor", "farm", "farmer", "machinery", "harvest"]):
        phases = _generate_agritech_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["hostel food", "mess delivery", "campus meal", "canteen meal", "midnight food"]):
        phases = _generate_foodtech_tasks(city, curr_sym, currency)
    else:
        phases = _generate_generic_roadmap(industry, target_customer, city, curr_sym, currency)

    # Maintain backward compatibility with legacy string tasks array
    for p in phases:
        p["tasks"] = [t["task_name"] for t in p["detailed_tasks"]]

    return phases
