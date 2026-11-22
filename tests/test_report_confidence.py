"""Regression coverage for honest classification confidence in final reports."""

from app.services.report_generator import generate_report


def test_short_unfamiliar_idea_keeps_classifier_uncertainty_in_report():
    """The dashboard must not replace a low-confidence classifier result with 90%."""
    report = generate_report({
        "title": "Nova",
        "description": "A thing for people.",
        "city": "Vijayawada",
        "country": "India",
    })

    classification = report["classification"]
    canonical_identity = report["canonical_profile"]["identity"]

    assert classification["confidence"] == 0.62
    assert classification["confidence_label"] == "Low / Uncertain"
    assert canonical_identity["classification_confidence"] == 0.62
    assert canonical_identity["classification_confidence_label"] == "Low / Uncertain"
