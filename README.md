<p align="center"><strong>S2S Bridge</strong></p>
<h1 align="center">Student AI</h1>

<p align="center"><em>CV skill normalization with FastAPI</em></p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#try-the-demo">Demo</a> ·
  <a href="#endpoints">API reference</a> ·
  <a href="#tests">Tests</a>
</p>

**Student AI** normalizes skills extracted from a student’s CV. It matches names and aliases to catalog IDs, groups mentions of the same skill, and preserves their evidence. Unknown or ambiguous names appear in `unmatched`.

| Extracted mention | Catalog match | Evidence kept |
| --- | --- | --- |
| `JS` | `TEST-SKILL-001` · JavaScript | Built a JS dashboard |
| `JavaScript` | `TEST-SKILL-001` · JavaScript | Used JavaScript in APIs |

Both mentions appear in the response as **one skill with two evidence snippets**.

## Quick start

From the project root, use the active Python virtual environment:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.demo_api:app --reload --port 8001
```

Open [Swagger UI for the demo](http://127.0.0.1:8001/docs).

<details>
<summary>Run the base service on port 8000</summary>

The base service exposes `/health`, `/normalize` and `/v1/analyze-student`.

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Open [Swagger UI for the base service](http://127.0.0.1:8000/docs). If you need to customize local settings, copy `.env.example` to `.env`.

</details>

## Try the demo

In Swagger, open `POST /analyze-student`, select **Try it out**, and submit:

```json
{
  "student_profile_id": "a21de756-18e4-4cad-a409-1c85c03d0377",
  "cv_version_id": "demo-mixed",
  "cv_url": "https://files.example.test/demo"
}
```

The demo validates the URL format and uses the selected sample as its data source. Change `cv_version_id` to try any of the following scenarios.

| CV version | Observed result |
|---|---|
| `demo-ok` | `JS` and `JavaScript` resolve to one skill with both evidence snippets. `ZorvexTool99` appears in `unmatched`. |
| `demo-empty` | Extraction returns `success`, an empty skills list, and `error: null`. |
| `demo-failed` | Extraction returns `failed` with the reason `unreadable_cv`. |
| `demo-weak` | JavaScript appears with `verification_status: insufficient_evidence` and `verified_score: null`. |
| `demo-mixed` | JavaScript returns `insufficient_evidence` and Machine Learning returns `not_checked` in the same response. Both scores are `null`. |

## Endpoints

| Endpoint | Behavior |
|---|---|
| `GET /health` | Reports service health. |
| `POST /normalize` | Accepts extracted skill names and evidence. Returns normalized skills, unmatched names, and extraction status. The current response sets `verified` to `false`. |
| `POST /analyze-student` | Accepts a student profile ID, CV version ID, and CV URL. In the demo, the version ID selects a predefined extraction result. The response includes verification status for each skill. |

A successful extraction may return an empty skills list. A failed extraction must include an error reason. The backend can distinguish these cases by reading `extraction_status`.

## Tests

```powershell
python -m pytest -q
```

On 21 December 2026, all five demo scenarios were exercised manually in Swagger. The automated suite reported `8 passed, 1 warning`. The warning was a `TestClient` dependency deprecation warning.

## Integration status

Exact, alias and optional semantic matching are implemented. The catalog in `app/data/skills_catalog.json` uses test IDs. CV extraction and verification outcomes in the demo use predefined samples. API field names are provisional.

The next integration steps are to connect Omar’s extraction output and Rawan’s skills catalog, map catalog IDs to backend skill IDs, and confirm that the .NET backend saves the result to the correct student profile. ESCO integration remains pending; optional semantic matching is implemented.


## Integration preparation (v0.2)

See [provisional API contract](docs/API_CONTRACT.md). The new POST /v1/analyze-student accepts structured extraction rather than fetching CV URLs. The existing demo remains a mock. The backend must deduplicate persistence by analysis_id and enforce student ownership.

Settings in .env.example control semantic matching, threshold, margin and optional embedding cache. Semantic matching defaults off; 0.55 is the default threshold, while 0.45 was used in calibration. Set a random SERVICE_API_KEY outside source control; non-development/test environments require at least 32 characters. Send X-Service-Key on analysis endpoints. Deploy behind HTTPS with restricted network access. Do not log student payloads or secrets.

### Evaluation baseline

- 15 existing tests passed locally before integration changes.
- Calibration: 26/26 synthetic cases.
- Holdout: 16/20; precision 100%, recall 50%, F1 66.67%.
- Four-skill demo catalog; these are not production accuracy figures.

Run:
```powershell
python -m pytest -q
python -m scripts.evaluate_matching
python -m scripts.evaluate_holdout --cache-dir .cache/embeddings
```

New integration tests cover authentication, repeated requests, evidence grouping, invalid input and failed extraction. The user verified 20/20 tests locally in 2.08 seconds before the OpenAPI documentation regression test was added. Real extraction, ESCO, source-level evidence verification and .NET persistence remain pending.

### Manual integration verification

Six scenarios passed locally in Swagger: successful normalization, failed extraction with redacted error, empty extraction, invalid UUID (422), repeated identical requests (200), and authentication (missing/wrong key 401, correct key 200). These tests use the demo catalog and structured mock extraction, not real CV extraction or backend persistence.

The API now documents 401, 422 and 500 with a string `detail` field. A new OpenAPI regression test is included; rerun pytest after pulling. See [integration handoff](docs/INTEGRATION_HANDOFF.md).
