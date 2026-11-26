from app.services.report_generator import generate_report

test_cases = [
    {
        'title': 'FarmConnect AI',
        'industry': 'AgriTech',
        'problem': 'Farmers struggle to find reliable buyers and fair prices for their harvest, while local restaurants and retailers face price volatility and erratic supply.',
        'solution': 'A direct digital B2B marketplace connecting regional fruit and vegetable growers directly with local restaurants and grocers for bulk produce procurement.',
        'city': 'Vijayawada',
        'state': 'Andhra Pradesh',
        'country': 'India',
        'budget_amount': 750000,
        'currency': 'INR',
        'target_customer': 'Smallholder vegetable farmers and local restaurant buyers'
    },
    {
        'title': 'ClinicFlow AI',
        'industry': 'Healthcare',
        'problem': 'Independent doctors and single-doctor clinics spend over 2 hours every day managing appointments, paper charts, and billing manually.',
        'solution': 'An AI-powered patient scheduling, digital EMR, and WhatsApp automated reminder assistant tailored for private clinics and dental practices.',
        'city': 'Bengaluru',
        'state': 'Karnataka',
        'country': 'India',
        'budget_amount': 350000,
        'currency': 'INR',
        'target_customer': 'Independent doctors, dentists, and private clinic owners'
    },
    {
        'title': 'BlinkBazaar',
        'industry': 'Food & Beverage',
        'problem': 'Urban apartment residents face long waits for urgent grocery items and cooking ingredients from traditional e-commerce.',
        'solution': 'A 15-minute quick-commerce grocery delivery service using localized neighborhood dark stores and dedicated rider fleets.',
        'city': 'Hyderabad',
        'state': 'Telangana',
        'country': 'India',
        'budget_amount': 3500000,
        'currency': 'INR',
        'target_customer': 'Urban apartment households and working professionals'
    },
    {
        'title': 'ReVolt Energy',
        'industry': 'EV & Clean Energy',
        'problem': 'Commercial 2-wheeler and 3-wheeler delivery riders lose 3 to 4 hours of earning potential every day waiting at slow EV charging points.',
        'solution': 'Automated battery-swapping kiosks and battery-as-a-service subscriptions enabling delivery drivers to swap batteries in under 90 seconds.',
        'city': 'Pune',
        'state': 'Maharashtra',
        'country': 'India',
        'budget_amount': 1500000,
        'currency': 'INR',
        'target_customer': 'Commercial last-mile delivery riders and 3W auto drivers'
    },
    {
        'title': 'CrediFlow',
        'industry': 'FinTech',
        'problem': 'Small manufacturers and distributors wait 60 to 90 days for corporate clients to settle invoices, creating severe working capital shortages.',
        'solution': 'A digital invoice factoring platform integrating with Tally and GSTN to provide working capital advances against verified invoices within 24 hours.',
        'city': 'Coimbatore',
        'state': 'Tamil Nadu',
        'country': 'India',
        'budget_amount': 1500000,
        'currency': 'INR',
        'target_customer': 'MSME manufacturers, auto-component suppliers, and distributors'
    }
]

for tc in test_cases:
    res = generate_report(tc)
    cls = res['classification']
    mkt = res['market']
    fin = res['financial']['unit_economics']
    comp = res['competitors']
    road = res['roadmap']
    audit = res.get('semantic_consistency_audit', {})
    
    print('='*70)
    print("IDEA:", tc['title'])
    print(f"Industry / Sub: {cls.get('primary_industry')} -> {cls.get('sub_industry')}")
    print(f"Business Model: {cls.get('business_model')}")
    print(f"Market Unit Type: {mkt.get('unit_type')}")
    print(f"TAM: {mkt.get('tam')} | SAM: {mkt.get('sam')} | SOM: {mkt.get('som')}")
    print(f"Revenue Formula: {fin.get('revenue_formula_explanation')}")
    print(f"Monthly Gross Revenue: {fin.get('currency_symbol', '₹')}{fin.get('monthly_gross_revenue'):,.2f}")
    print(f"Direct Comps: {[c.get('name') for c in comp.get('direct_competitors', [])]}")
    print(f"Indirect Comps: {[c.get('name') for c in comp.get('indirect_competitors', [])]}")
    print(f"Substitutes: {[c.get('name') for c in comp.get('substitutes', [])]}")
    phase1_tasks = [t['task_name'] for t in road[0].get('detailed_tasks', [])] if road and road[0].get('detailed_tasks') else (road[0].get('tasks', []) if road else [])
    print(f"Roadmap Phase 1 Tasks: {phase1_tasks[:3]}")
    print(f"Consistency Audit: {audit.get('status')} (Contradictions: {audit.get('contradictions_detected')})")
