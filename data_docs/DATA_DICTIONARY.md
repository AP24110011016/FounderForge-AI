# Data dictionary

| Feature | Meaning | Real Crunchbase Equivalent / Proxy |
|---|---|---|
| `interviews` | Customer interviews completed | Early validation milestones and discovery conversations |
| `paying_customers` | Customers who have paid at least once | Paid customer traction, commercialization milestones, Round A readiness |
| `team_size` | People working on the idea | Core founding team, key contacts, and `relationships` count |
| `revenue_per_order` | Platform revenue per order, in ₹ | Average order value / contract unit economics |
| `customers` | Active customers assumed in the scenario | Active client base and market penetration scale |
| `orders_per_customer` | Orders per customer per month | Repeat transaction frequency and retention |
| `monthly_costs` | Monthly operating costs in ₹ | Operating burn rate and infrastructure expenses |
| `problem_len` / `solution_len` | Character counts of the written problem and solution | Pitch clarity and description specificity |
| `has_revenue_model` | 1 if a revenue model was described | Business model feasibility indicator |
| `margin_ratio` | (scenario revenue − costs) / scenario revenue, clipped to [-1, 1] | Unit margin, cash burn coverage, and operating profitability |
| `industry` | Primary industry classification | Mapped Crunchbase industry sectors (`saas`, `fintech`, `edtech`, etc.) |
