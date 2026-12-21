import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.config import Settings
from app.schemas.student import ExtractionOutput
from app.services.pipeline import analyze
from app.services.skill_normalizer import SkillNormalizer

CATALOG = "app/data/skills_catalog.json"


@pytest.fixture(scope="module")
def normalizer():
    return SkillNormalizer(CATALOG)


FIXTURE_INPUT = {
    "extraction_status": "success",
    "skills": [
        {"name": "JS", "evidence": "Built a JS dashboard"},
        {"name": "JavaScript", "evidence": "Used JavaScript in APIs"},
        {"name": "ZorvexTool99", "evidence": "Used ZorvexTool99"},
    ],
}

FIXTURE_EXPECTED = {
    "extraction_status": "success",
    "skills": [
        {
            "skill_id": "TEST-SKILL-001",
            "name": "JavaScript",
            "evidence": ["Built a JS dashboard", "Used JavaScript in APIs"],
            "verified": False,
        }
    ],
    "unmatched": ["ZorvexTool99"],
    "error": None,
}


def test_acceptance_fixture(normalizer):
    result = analyze(ExtractionOutput(**FIXTURE_INPUT), normalizer)
    assert result.model_dump(mode="json") == FIXTURE_EXPECTED


def test_empty_success_is_not_failure(normalizer):
    result = analyze(ExtractionOutput(extraction_status="success", skills=[]), normalizer)
    assert result.extraction_status.value == "success"
    assert result.skills == [] and result.unmatched == []


def test_failed_extraction_keeps_reason(normalizer):
    result = analyze(
        ExtractionOutput(extraction_status="failed", error="unreadable PDF"), normalizer
    )
    assert result.extraction_status.value == "failed"
    assert result.error == "unreadable PDF"


def test_failed_without_reason_rejected():
    with pytest.raises(ValueError):
        ExtractionOutput(extraction_status="failed")


def test_ambiguous_alias_not_forced(normalizer):
    result = analyze(
        ExtractionOutput(extraction_status="success", skills=[{"name": "R", "evidence": "x"}]),
        normalizer,
    )
    assert result.skills == [] and result.unmatched == ["R"]


def test_case_and_spacing_are_cleaned(normalizer):
    result = analyze(
        ExtractionOutput(
            extraction_status="success", skills=[{"name": "  machine   LEARNING ", "evidence": "e"}]
        ),
        normalizer,
    )
    assert result.skills[0].skill_id == "TEST-SKILL-003"


def test_api_health_and_normalize():
    client = TestClient(create_app(Settings(app_env="test", service_api_key="x" * 32, semantic_enabled=False, catalog_path=CATALOG)), headers={"X-Service-Key": "x" * 32})
    assert client.get("/health").json()["status"] == "ok"
    r = client.post("/normalize", json=FIXTURE_INPUT)
    assert r.status_code == 200
    assert r.json() == FIXTURE_EXPECTED
    # retry-safe: identical second call gives identical output
    assert client.post("/normalize", json=FIXTURE_INPUT).json() == FIXTURE_EXPECTED
