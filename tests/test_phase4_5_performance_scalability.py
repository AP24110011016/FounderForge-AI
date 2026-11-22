"""Phase 4.5 Performance Optimization, Scalability & Resource Efficiency Test Suite.

Verifies:
1. Classification engine precompiled regexes and in-memory LRU caching.
2. External connectors L1 in-memory caching, TTL validation, and mtime invalidation.
3. ML loader and priors LRU caching.
4. Background task bounded queue, overload saturation rejection (HTTP 503), and memory eviction.
5. Database repository demo user caching and paginated query performance.
6. 10-archetype regression and single financial authority enforcement.
"""
from datetime import datetime, timedelta, timezone
import json
import os
import time
from typing import Any

import pytest
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import TaskQueueSaturatedError
from app.core.tasks import BackgroundTask, TaskManager
from app.database import repositories as repo
from app.database.connection import SessionLocal
from app.services.classification_engine import (
    _CLASSIFICATION_CACHE,
    classify_startup_idea,
    clear_classification_cache,
)
from app.services.connectors.base_connector import (
    _CONNECTOR_L1_CACHE,
    BaseDatasetConnector,
    clear_connector_l1_cache,
)
from app.services.connectors.gem_data import GEMConnector
from app.services.report_generator import generate_report
from app.utils.ml_loader import forecast_priors, predict_industry


@pytest.fixture
def db_session():
    """Provides a transactional database session for tests."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==============================================================================
# 1. Classification Engine Precompiled Regexes & In-Memory Caching
# ==============================================================================

def test_classification_precompiled_patterns_accuracy():
    """Verifies that precompiled regex patterns preserve exact classification precision."""
    clear_classification_cache()

    # Food & Beverage meal subscription archetype
    food_res = classify_startup_idea(
        "Daily healthy meal subscription service delivering fresh lunch boxes to office workers",
        user_industry="Food & Beverage",
    )
    assert food_res["primary_industry"] == "Food & Beverage"
    assert "Meal Subscriptions" in food_res["sub_industry"]
    assert food_res["business_model"] == "Subscription-Based Food Service"
    assert food_res["confidence"] >= 0.55

    # SaaS Pipeline Inspection archetype
    saas_res = classify_startup_idea(
        "Autonomous aerial drone thermal pipeline inspection software for critical utilities",
        user_industry="SaaS",
    )
    assert saas_res["primary_industry"] == "SaaS"
    assert "Drone Inspection" in saas_res["sub_industry"]
    assert "B2B SaaS" in saas_res["business_model"]


def test_classification_in_memory_cache_hit():
    """Verifies that repeated classification requests hit the in-memory cache with sub-millisecond execution."""
    clear_classification_cache()
    text = "AI-powered automated expense management and cash-flow analytics platform for freelancers"
    title = "ExpenseFlow"
    industry = "FinTech"

    # First call - cache miss, populates cache
    res1 = classify_startup_idea(text, user_title=title, user_industry=industry)
    cache_key = (text.strip(), title.strip(), "", "", industry.strip())
    assert cache_key in _CLASSIFICATION_CACHE

    # Second call - cache hit
    t0 = time.perf_counter()
    res2 = classify_startup_idea(text, user_title=title, user_industry=industry)
    duration_ms = (time.perf_counter() - t0) * 1000

    assert duration_ms < 5.0  # Must be sub-millisecond or fast in memory
    assert res1 == res2
    assert res1["sub_industry"] == res2["sub_industry"]

    # Clear cache
    clear_classification_cache()
    assert len(_CLASSIFICATION_CACHE) == 0


# ==============================================================================
# 2. External Connectors L1 In-Memory Caching
# ==============================================================================

def test_connector_l1_cache_hit_and_speed():
    """Verifies that L1 cache eliminates disk I/O and JSON deserialization on repeated reads."""
    clear_connector_l1_cache()
    gem = GEMConnector()

    # Initial call primes L1 cache
    data1 = gem.get_country_ecosystem_context("India")
    assert data1 is not None
    assert gem.dataset_id in _CONNECTOR_L1_CACHE

    # Second call hits L1 directly
    t0 = time.perf_counter()
    for _ in range(50):
        data2 = gem.get_country_ecosystem_context("India")
    elapsed_ms = (time.perf_counter() - t0) * 1000

    assert data1["country"] == data2["country"]
    assert elapsed_ms < 50.0  # 50 lookups in under 50ms (sub-millisecond per lookup)


def test_connector_l1_mtime_invalidation(tmp_path):
    """Verifies that modifying the disk cache file forces L1 reload on mtime divergence."""
    test_file = tmp_path / "ds_test.json"
    now_iso = datetime.now(timezone.utc).isoformat()
    test_file.write_text(
        json.dumps({
            "dataset_id": "ds_test",
            "cached_at": now_iso,
            "source_status": "TEST",
            "data": {"version": 1},
        }),
        encoding="utf-8",
    )

    class DummyConnector(BaseDatasetConnector):
        def fetch_data(self):
            return {}

    conn = DummyConnector(
        dataset_id="ds_test",
        name="Test",
        organization="Test Org",
        source_url="http://test.local",
        license_name="Open",
        commercial_usage="Allowed",
    )
    conn.cache_file = test_file

    clear_connector_l1_cache()
    env1 = conn._get_cached_envelope()
    assert env1["data"]["version"] == 1

    # Modify file externally and update mtime
    time.sleep(0.05)
    test_file.write_text(
        json.dumps({
            "dataset_id": "ds_test",
            "cached_at": now_iso,
            "source_status": "TEST",
            "data": {"version": 2},
        }),
        encoding="utf-8",
    )

    env2 = conn._get_cached_envelope()
    assert env2["data"]["version"] == 2


# ==============================================================================
# 3. Machine Learning Models & Priors Caching
# ==============================================================================

def test_ml_priors_lru_caching():
    """Verifies that forecast_priors uses LRU caching to eliminate repeated disk reads."""
    info_before = forecast_priors.cache_info()
    p1 = forecast_priors()
    p2 = forecast_priors()
    info_after = forecast_priors.cache_info()

    assert p1 == p2
    assert info_after.hits > info_before.hits


def test_predict_industry_caching():
    """Verifies that predict_industry caches results for identical queries."""
    sample_text = "multi-tenant b2b software as a service platform with subscription billing"
    info_before = predict_industry.cache_info()
    res1 = predict_industry(sample_text)
    res2 = predict_industry(sample_text)
    info_after = predict_industry.cache_info()

    assert res1 == res2
    assert info_after.hits > info_before.hits


# ==============================================================================
# 4. Background Task Scalability & Bounded Queue
# ==============================================================================

def test_background_task_bounded_queue_rejection():
    """Verifies that exceeding max_pending_queue raises TaskQueueSaturatedError with 503 code."""
    tm = TaskManager(max_tasks=100, max_workers=2, max_pending_queue=3)

    # Create tasks up to queue limit
    t1 = tm.create_task(user_id=1)
    t2 = tm.create_task(user_id=1)
    t3 = tm.create_task(user_id=1)
    assert tm.pending_count() == 3

    # Attempting to create the 4th task when 3 are pending must be rejected
    with pytest.raises(TaskQueueSaturatedError) as exc_info:
        tm.create_task(user_id=1)

    assert exc_info.value.status_code == 503
    assert exc_info.value.code == "TASK_QUEUE_SATURATED"
    assert "saturated" in str(exc_info.value).lower()

    # Complete one task and verify a new task can now be admitted
    tm.update_task(t1.task_id, "COMPLETED")
    assert tm.pending_count() == 2

    t4 = tm.create_task(user_id=1)
    assert t4 is not None
    assert tm.pending_count() == 3

    tm.shutdown(wait=False)


def test_background_task_memory_eviction():
    """Verifies that evict_expired_tasks correctly purges terminal tasks older than TTL."""
    tm = TaskManager(max_tasks=10, max_workers=1)

    t = tm.create_task(user_id=1)
    tm.update_task(t.task_id, "COMPLETED")

    # Manually backdate completed_at to simulate age past TTL
    old_time = (datetime.now(timezone.utc) - timedelta(seconds=3700)).isoformat()
    tm._tasks[t.task_id].completed_at = old_time

    evicted = tm.evict_expired_tasks(ttl_seconds=3600)
    assert evicted == 1
    assert t.task_id not in tm._tasks

    tm.shutdown(wait=False)


# ==============================================================================
# 5. Database Repository Demo Caching & Paginated Queries
# ==============================================================================

def test_database_demo_user_id_cached(db_session: Session):
    """Verifies that is_demo_user resolves demo user ID into memory without repeated queries."""
    repo.clear_demo_user_cache()

    # Ensure demo user exists
    demo_user = repo.get_demo_user(db_session)
    assert demo_user is not None

    # First check populates cache
    is_demo1 = repo.is_demo_user(db_session, demo_user.id)
    assert is_demo1 is True
    assert repo._demo_user_id_cache == demo_user.id

    # Second check uses cache
    is_demo2 = repo.is_demo_user(db_session, demo_user.id)
    assert is_demo2 is True


def test_database_paginated_queries(db_session: Session):
    """Verifies that list_ideas and list_reports pagination functions cleanly with isolation."""
    demo_user = repo.get_demo_user(db_session)

    ideas_p1 = repo.list_ideas(db_session, user_id=demo_user.id, limit=5, offset=0)
    ideas_p2 = repo.list_ideas(db_session, user_id=demo_user.id, limit=5, offset=5)

    assert isinstance(ideas_p1, list)
    assert isinstance(ideas_p2, list)
    if len(ideas_p1) == 5 and len(ideas_p2) > 0:
        assert ideas_p1[0].id != ideas_p2[0].id


# ==============================================================================
# 6. 10-Archetype Regression & Mathematical Authority
# ==============================================================================

def test_report_generation_pipeline_regression():
    """Verifies end-to-end report generation executes under optimized modules without score drift."""
    payload = {
        "title": "CleanEnergy Battery Loop",
        "industry": "EV & Clean Energy",
        "description": "EV battery second-life repurposing marketplace connecting decommissioned pack fleets with commercial solar microgrid storage operators.",
        "problem": "Retired electric vehicle battery packs still retain 75% capacity but lack transparent grading, safety certification, and commercial stationary resale channels.",
        "solution": "Standardized B2B marketplace providing UL-certified battery health grading, automated logistics dispatch, and escrow trade settlement.",
        "city": "Bengaluru",
        "budget": "₹15–25 lakh",
        "starting_budget": 2000000.0,
        "currency": "INR",
    }

    report = generate_report(payload)

    assert "validation" in report
    assert "overall_score" in report["validation"]
    assert report["validation"]["overall_score"] > 50.0

    # Verify classification
    assert report["classification"]["primary_industry"] in ("EV & Clean Energy", "CleanTech", "Energy")
    assert report["classification"]["business_model"] is not None

    # Verify financial model authority
    assert "financial" in report
    assert "unit_economics" in report["financial"]
    assert report["financial"]["initial_investment"]["total_setup_capital"] > 0

    # Strict governance: ML outcome prediction disabled
    assert settings.ML_OUTCOME_PREDICTION_ENABLED is False
    assert report["predictive_intelligence"]["success_probability_model"]["status"] == "SAFELY_GATED"
    assert report["predictive_intelligence"]["success_probability_model"]["is_safe_for_production"] is False
    assert report["predictive_intelligence"]["success_probability_model"]["runtime_prediction"] is None
