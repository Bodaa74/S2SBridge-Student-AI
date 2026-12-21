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

The base service exposes `/health` and `/normalize`.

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

Exact and alias matching are implemented. The catalog in `app/data/skills_catalog.json` uses test IDs. CV extraction and verification outcomes in the demo use predefined samples. API field names are provisional.

The next integration steps are to connect Omar’s extraction output and Rawan’s skills catalog, map catalog IDs to backend skill IDs, and confirm that the .NET backend saves the result to the correct student profile. ESCO integration and semantic matching are planned.
