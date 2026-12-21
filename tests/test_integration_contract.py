from fastapi.testclient import TestClient
from app.main import create_app
from app.config import Settings
import pytest

KEY = "x" * 32
PAYLOAD = {"analysis_id":"11111111-1111-4111-8111-111111111111",
           "student_profile_id":"22222222-2222-4222-8222-222222222222",
           "cv_version_id":"v1", "extraction":{"extraction_status":"success",
           "skills":[{"name":"JS","evidence":"Built dashboard"},{"name":"JavaScript","evidence":"Built API"}]}}

@pytest.fixture
def client():
    return TestClient(create_app(Settings(app_env="test", service_api_key=KEY, semantic_enabled=False)))

def test_auth(client):
    assert client.get("/health").status_code == 200
    assert client.post("/v1/analyze-student", json=PAYLOAD).status_code == 401
    assert client.post("/v1/analyze-student", json=PAYLOAD, headers={"X-Service-Key":"wrong"}).status_code == 401

def test_retry_and_grouping(client):
    headers = {"X-Service-Key":KEY}
    first = client.post("/v1/analyze-student", json=PAYLOAD, headers=headers)
    second = client.post("/v1/analyze-student", json=PAYLOAD, headers=headers)
    assert first.status_code == 200
    assert first.json() == second.json()
    assert first.json()["student_profile_id"] == PAYLOAD["student_profile_id"]
    assert first.json()["analysis_id"] == PAYLOAD["analysis_id"]
    assert len(first.json()["skills"]) == 1
    assert len(first.json()["skills"][0]["evidence"]) == 2
    assert first.json()["skills"][0]["verified"] is False

def test_failure_redacted(client):
    payload = {**PAYLOAD, "extraction":{"extraction_status":"failed","error":"private document details"}}
    response = client.post("/v1/analyze-student", json=payload, headers={"X-Service-Key":KEY})
    assert response.status_code == 200
    assert response.json()["error"] == "extraction_failed"
    assert response.json()["skills"] == []

def test_invalid_request(client):
    response = client.post("/v1/analyze-student", json={"student_profile_id":"private"}, headers={"X-Service-Key":KEY})
    assert response.status_code == 422
    assert "private" not in response.text

def test_production_requires_key():
    with pytest.raises(ValueError):
        Settings(app_env="production", service_api_key=None)


def test_openapi_error_contract(client):
    spec = client.get("/openapi.json").json()
    for path in ("/normalize", "/v1/analyze-student"):
        responses = spec["paths"][path]["post"]["responses"]
        for code in ("401", "422", "500"):
            schema = responses[code]["content"]["application/json"]["schema"]
            assert schema["$ref"].endswith("/ErrorResponse")
    assert spec["components"]["schemas"]["ErrorResponse"]["properties"]["detail"]["type"] == "string"
