# Student AI integration contract — draft v1

Pending approval by Omar, Rawan, Sohila and Salma.

POST /v1/analyze-student
Content-Type: application/json
X-Service-Key: configured shared secret

Request:
```json
{"analysis_id":"11111111-1111-4111-8111-111111111111","student_profile_id":"22222222-2222-4222-8222-222222222222","cv_version_id":"v1","extraction":{"extraction_status":"success","skills":[{"name":"JS","evidence":"Built a JS dashboard"}]}}
```

Response:
```json
{"analysis_id":"11111111-1111-4111-8111-111111111111","student_profile_id":"22222222-2222-4222-8222-222222222222","cv_version_id":"v1","extraction_status":"success","skills":[{"skill_id":"TEST-SKILL-001","name":"JavaScript","evidence":["Built a JS dashboard"],"verified":false}],"unmatched":[],"error":null}
```

200 may represent success (including empty skills) or failed extraction (error: extraction_failed). 401 unauthorized; 422 invalid input; 500 generic internal error. GET /health is public and reports liveness only. Do not retry 401/422; retry transient failures with bounded exponential backoff using the same analysis_id and unchanged payload. The service is stateless and does not persist or deduplicate jobs. Backend must enforce uniqueness, ownership, version checks and transactional persistence. Pin catalog/model/config for consistent retries.

Omar: supply ExtractionOutput JSON; the adapter validates shape, not truth of evidence. Source IDs and multi-source evidence schema still require agreement. Rawan/Salma: replace test catalog IDs and agree ESCO URI mapping. Sohila: configure TLS, secret storage, timeouts, payload limits and safe logging. Never send raw CV URLs or unnecessary personal data to this endpoint. Demo endpoint uses mock data only. No proficiency scores are generated.

Security is preliminary shared-key authentication, not production security certification. Real integration and security tests remain pending.
