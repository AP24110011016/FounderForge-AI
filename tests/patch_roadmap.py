# patch_roadmap.py
import re

road_path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\backend\app\services\roadmap_generator.py"
with open(road_path, "r", encoding="utf-8") as f:
    code = f.read()

new_generators = '''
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
'''

# Insert generators right before def build_roadmap
target_insert = 'def build_roadmap(idea: dict[str, Any], validation: dict[str, Any] = None) -> list[dict[str, Any]]:'
if target_insert in code and '_generate_meal_subscription_tasks' not in code:
    code = code.replace(target_insert, new_generators + '\n' + target_insert)

# In build_roadmap: add dispatch checks
target_dispatch = '    full_text = f"{idea.get(\'title\', \'\')} {sub_industry} {idea.get(\'problem\', \'\')} {idea.get(\'solution\', \'\')} {idea.get(\'description\', \'\')} {industry}".lower()\n\n    if any(w in full_text for w in ["recovery coordination", "post-discharge", "care coordination", "caregiver", "discharge monitoring", "remote patient monitoring"]):'

replacement_dispatch = '''    full_text = f"{idea.get('title', '')} {sub_industry} {idea.get('problem', '')} {idea.get('solution', '')} {idea.get('description', '')} {industry}".lower()

    if any(w in full_text for w in ["ev battery", "battery reuse", "battery resale", "revolt exchange", "second-life battery", "second-life energy storage", "bess", "battery repurposing"]) or (industry.lower() in ["ev & clean energy", "cleantech"] and "battery" in full_text):
        phases = _generate_ev_battery_reuse_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service", "subscription-based food", "office lunch subscription"]) or (industry.lower() in ["food & beverage", "foodtech"] and "subscription" in full_text):
        phases = _generate_meal_subscription_tasks(city, curr_sym, currency)
    elif any(w in full_text for w in ["recovery coordination", "post-discharge", "care coordination", "caregiver", "discharge monitoring", "remote patient monitoring"]):'''

if target_dispatch in code:
    code = code.replace(target_dispatch, replacement_dispatch, 1)

with open(road_path, "w", encoding="utf-8") as f:
    f.write(code)

print("roadmap_generator.py patched successfully.")
