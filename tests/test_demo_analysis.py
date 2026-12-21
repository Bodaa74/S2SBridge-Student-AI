from fastapi.testclient import TestClient

from app.demo_api import app


def test_demo_mixed_returns_verification_per_skill():
    payload = {
        "student_profile_id": "a21de756-18e4-4cad-a409-1c85c03d0377",
        "cv_version_id": "demo-mixed",
        "cv_url": "https://files.example.test/demo",
    }

    with TestClient(app) as client:
        response = client.post("/analyze-student", json=payload)

    assert response.status_code == 200
    result = response.json()
    assert result["extraction_status"] == "success"
    assert result["unmatched"] == []

    skills = result["skills"]
    assert len(skills) == 2
    by_id = {skill["catalog_skill_id"]: skill for skill in skills}

    javascript = by_id["TEST-SKILL-001"]
    assert javascript["name"] == "JavaScript"
    assert javascript["verification_status"] == "insufficient_evidence"
    assert javascript["verified_score"] is None

    machine_learning = by_id["TEST-SKILL-003"]
    assert machine_learning["name"] == "Machine Learning"
    assert machine_learning["verification_status"] == "not_checked"
    assert machine_learning["verified_score"] is None
    
    assert javascript["esco_uri"] == "http://data.europa.eu/esco/skill/3cd569a2-4f88-4c1e-9995-8dce8c5e51a7"
    assert machine_learning["esco_uri"] is None