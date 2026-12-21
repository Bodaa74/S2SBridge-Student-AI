# Student AI — Sprint 02 handoff

## Current baseline
FastAPI v0.2, modular settings, extraction adapter, exact/alias matching, optional MiniLM semantic matching, collision validation, evidence grouping and optional embedding cache. Skills remain unverified. Test catalog IDs are placeholders.

## Evidence of testing
- Local automated suite: 20 passed in 2.08 seconds (before new OpenAPI regression test).
- Swagger: successful normalization (6 mentions, 3 normalized skills, 2 unmatched); failed extraction (redacted error); empty successful extraction; invalid UUID (422); repeated identical requests (same response); authentication (missing/wrong key 401, correct key 200).
- Calibration: 26/26 synthetic cases. Independent exploratory holdout: 16/20, precision 100%, recall 50%, F1 66.67%. Four missed positive cases. Not production accuracy.
- New documentation regression test must be run locally.

## Omar — extraction
Provide real structured extraction output matching the provisional contract. Include skill name and evidence; distinguish failed extraction from empty success. Agree source identifiers for CV, projects, certificates and portfolio before extending the schema. Test real extraction with anonymized samples.

## Rawan — catalog
Deliver versioned catalog with stable skill IDs, names, aliases, descriptions, and ambiguous aliases where applicable. Agree real ESCO URI and backend ID mapping. Validate duplicates/collisions, then rebuild embeddings and evaluate on new labeled cases.

## Sohila / Salma — backend
Review API_CONTRACT.md and agree UUIDs, CV version, response schema and mapping. Send X-Service-Key over HTTPS; never commit or log keys or student payloads. Enforce profile ownership, transactional persistence and uniqueness by analysis_id. Retry transient errors with bounded backoff using the same ID and payload; do not retry 401/422 blindly. Check extraction_status even on HTTP 200. Test correct profile, stale CV version, repeated requests and failure cases.

## Abdelrahman — integration gate
Run pytest, validate OpenAPI, merge extraction and catalog, pin catalog/model/config, calibrate on development data and evaluate on fresh held-out samples. Run real end-to-end backend tests and document limitations. Keep verification scoring, career recommendations and roadmaps outside this sprint.

## Run locally
```powershell
python -m pytest -q
python -m uvicorn app.main:app --port 8000
```
Swagger: http://127.0.0.1:8000/docs. Rotate temporary keys if exposed. Production requires a configured secret; deployment hardening and real integration remain pending.
