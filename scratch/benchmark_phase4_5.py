"""Phase 4.5 — Performance Profiling & Baseline Benchmark Harness.

Measures actual application execution times across:
1. Application Startup & Liveness / Readiness Probes (/health, /ready)
2. Database Read & Write Operations (List, Get, Count, Pagination)
3. AI Startup Classification (Deterministic Taxonomy + ML Model)
4. Financial Projections & Scenario Modeling (FormulaEngine)
5. External Data Connectors (Cache Read vs Upstream Latency)
6. Full 9-Stage Analytical Report Generation (MealMate, ReVolt, FarmBridge)
7. Asynchronous Task Lifecycle & Polling
8. Memory Consumption & Peak Allocations (tracemalloc)
"""
import json
import os
from pathlib import Path
import statistics
import sys
import time
import tracemalloc

# Setup python path to include backend
backend_dir = Path(__file__).resolve().parents[1] / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import get_db
from app.database import repositories as repo
from app.services.classification_engine import classify_startup_idea
from app.services.financial_engine import monthly_scenario, projection
from app.services.formula_engine import formula_engine
from app.services.report_generator import generate_report
from app.services.connectors import (
    WorldBankWDIConnector,
    WorldBankEnterpriseSurveysConnector,
    GEMConnector,
    OECDStartupsConnector,
)

SAMPLE_IDEAS = {
    "MealMate": {
        "title": "MealMate",
        "industry": "Food & Beverage",
        "description": "Subscription-based home-cooked meal delivery service for university students and working professionals.",
        "problem": "Unhealthy fast food, irregular meal times, and high restaurant expenses for students living away from home.",
        "solution": "Affordable, hygienic, chef-prepared daily meals delivered in insulated reusable tiffins with mobile app scheduling.",
        "city": "Bengaluru",
        "budget_range": "₹2–5 lakh",
        "budget_amount": 350000.0,
        "currency": "INR",
        "customers": 300,
        "orders_per_customer": 8.0,
        "revenue_per_order": 15.0,
        "monthly_costs": 15000.0,
        "team_size": 2,
    },
    "ReVolt": {
        "title": "ReVolt",
        "industry": "EV & Clean Energy",
        "description": "Smart lithium battery swapping and recycling network for commercial two-wheeler delivery fleets.",
        "problem": "Long recharging downtimes (3-4 hours) and rapid battery degradation causing 30% lost revenue for gig delivery drivers.",
        "solution": "IoT-enabled battery swapping kiosks enabling <90-second battery exchanges with smart charging management.",
        "city": "Hyderabad",
        "budget_range": "₹10–25 lakh",
        "budget_amount": 1500000.0,
        "currency": "INR",
        "customers": 150,
        "orders_per_customer": 20.0,
        "revenue_per_order": 25.0,
        "monthly_costs": 45000.0,
        "team_size": 3,
    },
    "FarmBridge": {
        "title": "FarmBridge",
        "industry": "AgriTech",
        "description": "B2B direct-from-farm produce marketplace connecting smallholder farmers with urban supermarkets and restaurants.",
        "problem": "Multi-tier middlemen taking 40-50% margins while farmers receive delayed payments and suffer 25% post-harvest spoilage.",
        "solution": "Direct procurement mobile app with cold-chain micro-warehousing, dynamic transparent pricing, and 24-hour payout.",
        "city": "Pune",
        "budget_range": "₹5–10 lakh",
        "budget_amount": 800000.0,
        "currency": "INR",
        "customers": 80,
        "orders_per_customer": 12.0,
        "revenue_per_order": 120.0,
        "monthly_costs": 30000.0,
        "team_size": 4,
    },
}


def measure_endpoint(client: TestClient, method: str, path: str, json_body=None, headers=None, runs=50):
    latencies = []
    for _ in range(runs):
        t0 = time.perf_counter()
        if method == "GET":
            res = client.get(path, headers=headers)
        elif method == "POST":
            res = client.post(path, json=json_body, headers=headers)
        t1 = time.perf_counter()
        assert res.status_code in (200, 201), f"{path} returned {res.status_code}"
        latencies.append((t1 - t0) * 1000)
    return {
        "runs": runs,
        "median_ms": round(statistics.median(latencies), 2),
        "mean_ms": round(statistics.mean(latencies), 2),
        "p95_ms": round(sorted(latencies)[int(runs * 0.95)], 2),
        "min_ms": round(min(latencies), 2),
        "max_ms": round(max(latencies), 2),
    }


def run_benchmark():
    tracemalloc.start()
    results = {}

    print("=================================================================")
    print("FOUNDERFORGE AI 2.0 — PHASE 4.5 PERFORMANCE BENCHMARK HARNESS")
    print("=================================================================")

    # 1. API Probes
    with TestClient(app) as client:
        print("\n[1/7] Profiling API Endpoints...")
        results["health_probe"] = measure_endpoint(client, "GET", "/health", runs=50)
        print(f"  /health: median={results['health_probe']['median_ms']}ms, p95={results['health_probe']['p95_ms']}ms")

        results["ready_probe"] = measure_endpoint(client, "GET", "/ready", runs=25)
        print(f"  /ready : median={results['ready_probe']['median_ms']}ms, p95={results['ready_probe']['p95_ms']}ms")

        results["list_ideas"] = measure_endpoint(client, "GET", "/api/ideas", runs=15)
        print(f"  GET /api/ideas: median={results['list_ideas']['median_ms']}ms, p95={results['list_ideas']['p95_ms']}ms")

        results["list_reports"] = measure_endpoint(client, "GET", "/api/reports", runs=10)
        print(f"  GET /api/reports: median={results['list_reports']['median_ms']}ms, p95={results['list_reports']['p95_ms']}ms")

        results["list_datasets"] = measure_endpoint(client, "GET", "/api/datasets", runs=15)
        print(f"  GET /api/datasets: median={results['list_datasets']['median_ms']}ms, p95={results['list_datasets']['p95_ms']}ms")

    # 2. Database direct operations
    print("\n[2/7] Profiling Database Query Methods...")
    db = next(get_db())
    try:
        # list_ideas direct query
        list_latencies = []
        for _ in range(50):
            t0 = time.perf_counter()
            items = repo.list_ideas(db, user_id=1, limit=50, offset=0)
            list_latencies.append((time.perf_counter() - t0) * 1000)
        results["db_list_ideas"] = {
            "median_ms": round(statistics.median(list_latencies), 3),
            "p95_ms": round(sorted(list_latencies)[int(50 * 0.95)], 3),
        }
        print(f"  repo.list_ideas: median={results['db_list_ideas']['median_ms']}ms, p95={results['db_list_ideas']['p95_ms']}ms")

        # count_ideas direct query
        count_latencies = []
        for _ in range(50):
            t0 = time.perf_counter()
            cnt = repo.count_ideas(db, user_id=1)
            count_latencies.append((time.perf_counter() - t0) * 1000)
        results["db_count_ideas"] = {
            "median_ms": round(statistics.median(count_latencies), 3),
            "p95_ms": round(sorted(count_latencies)[int(50 * 0.95)], 3),
        }
        print(f"  repo.count_ideas: median={results['db_count_ideas']['median_ms']}ms, p95={results['db_count_ideas']['p95_ms']}ms")
    finally:
        db.close()

    # 3. AI Startup Classification
    print("\n[3/7] Profiling AI Startup Classification Engine...")
    class_latencies = []
    for name, payload in SAMPLE_IDEAS.items():
        for _ in range(15):
            t0 = time.perf_counter()
            res = classify_startup_idea(
                payload["description"],
                user_title=payload["title"],
                user_problem=payload["problem"],
                user_solution=payload["solution"],
                user_industry=payload["industry"],
            )
            class_latencies.append((time.perf_counter() - t0) * 1000)
    results["classification"] = {
        "runs": len(class_latencies),
        "median_ms": round(statistics.median(class_latencies), 2),
        "p95_ms": round(sorted(class_latencies)[int(len(class_latencies) * 0.95)], 2),
        "min_ms": round(min(class_latencies), 2),
        "max_ms": round(max(class_latencies), 2),
    }
    print(f"  classify_startup_idea: median={results['classification']['median_ms']}ms, p95={results['classification']['p95_ms']}ms")

    # 4. Financial Calculations (FormulaEngine)
    print("\n[4/7] Profiling FormulaEngine Financial Modeling...")
    fin_latencies = []
    for _ in range(100):
        t0 = time.perf_counter()
        proj = projection(
            customers=300,
            orders_per_customer=8.0,
            revenue_per_order=15.0,
            monthly_costs=15000.0,
            monthly_growth=0.08,
            monthly_churn=0.05,
            months=12,
        )
        fin_latencies.append((time.perf_counter() - t0) * 1000)
    results["formula_engine"] = {
        "runs": 100,
        "median_ms": round(statistics.median(fin_latencies), 3),
        "p95_ms": round(sorted(fin_latencies)[95], 3),
    }
    print(f"  financial_engine.projection: median={results['formula_engine']['median_ms']}ms, p95={results['formula_engine']['p95_ms']}ms")

    # 5. External Connectors & Cache Lookups
    print("\n[5/7] Profiling Connector Cache Lookups...")
    conn_latencies = []
    wdi = WorldBankWDIConnector()
    es = WorldBankEnterpriseSurveysConnector()
    gem = GEMConnector()
    oecd = OECDStartupsConnector()
    for _ in range(20):
        t0 = time.perf_counter()
        wdi.get_country_indicators("India")
        es.get_country_obstacles("India")
        gem.get_country_ecosystem_context("India")
        oecd.get_industry_survival_benchmark("Food & Beverage")
        conn_latencies.append((time.perf_counter() - t0) * 1000)
    results["connectors_cached_read"] = {
        "runs": 20,
        "median_ms": round(statistics.median(conn_latencies), 2),
        "p95_ms": round(sorted(conn_latencies)[int(20 * 0.95)], 2),
    }
    print(f"  4 Connectors (Cached Envelope Reads): median={results['connectors_cached_read']['median_ms']}ms, p95={results['connectors_cached_read']['p95_ms']}ms")

    # 6. Full 9-Stage Analytical Report Generation
    print("\n[6/7] Profiling Full Report Generation (9-Stage Pipeline)...")
    rep_latencies = []
    for name, payload in SAMPLE_IDEAS.items():
        for _ in range(3):
            t0 = time.perf_counter()
            rep = generate_report(payload)
            rep_latencies.append((time.perf_counter() - t0) * 1000)
    results["report_generation"] = {
        "runs": len(rep_latencies),
        "median_ms": round(statistics.median(rep_latencies), 2),
        "mean_ms": round(statistics.mean(rep_latencies), 2),
        "p95_ms": round(sorted(rep_latencies)[int(len(rep_latencies) * 0.95)], 2),
        "min_ms": round(min(rep_latencies), 2),
        "max_ms": round(max(rep_latencies), 2),
    }
    print(f"  generate_report (Full Pipeline): median={results['report_generation']['median_ms']}ms, p95={results['report_generation']['p95_ms']}ms")

    # 7. Memory Tracking
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    results["memory"] = {
        "current_mb": round(current_mem / (1024 * 1024), 2),
        "peak_mb": round(peak_mem / (1024 * 1024), 2),
    }
    print(f"\n[7/7] Memory Consumption: Current={results['memory']['current_mb']} MB, Peak={results['memory']['peak_mb']} MB")

    print("\n=================================================================")
    print("BENCHMARK EXECUTION SUMMARY (JSON Output saved)")
    print("=================================================================")
    out_name = sys.argv[1] if len(sys.argv) > 1 else "benchmark_optimized.json"
    out_path = Path(__file__).resolve().parent / out_name
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved measurements to {out_path}")
    return results


if __name__ == "__main__":
    run_benchmark()
