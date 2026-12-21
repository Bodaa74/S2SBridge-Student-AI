from typing import Literal
from uuid import UUID

from fastapi import Depends, HTTPException
from pydantic import BaseModel, HttpUrl

from app.api.routes import get_normalizer
from app.api.security import require_service_key
from app.main import create_app
from app.schemas.student import ExtractionOutput, ExtractionStatus
from app.services.pipeline import analyze

app = create_app()

VerificationStatus = Literal["not_checked", "insufficient_evidence"]

# Mock verification outcomes for specific CV versions and skills.
DEMO_VERIFICATION: dict[tuple[str, str], VerificationStatus] = {
    ("demo-weak", "TEST-SKILL-001"): "insufficient_evidence",
    ("demo-mixed", "TEST-SKILL-001"): "insufficient_evidence",
}


class AnalysisRequest(BaseModel):
    student_profile_id: UUID
    cv_version_id: str
    cv_url: HttpUrl


class AnalysisSkill(BaseModel):
    catalog_skill_id: str
    esco_uri: str | None = None
    name: str
    evidence: list[str]
    verification_status: VerificationStatus
    verified_score: float | None = None


class AnalysisResponse(BaseModel):
    student_profile_id: UUID
    cv_version_id: str
    extraction_status: ExtractionStatus
    skills: list[AnalysisSkill]
    unmatched: list[str]
    error: str | None


def demo_extraction(version: str) -> ExtractionOutput:
    if version == "demo-failed":
        return ExtractionOutput(
            extraction_status="failed",
            error="unreadable_cv",
        )

    samples = {
        "demo-ok": [
            ("JS", "Built a JS dashboard"),
            ("JavaScript", "Used JavaScript in APIs"),
            ("ZorvexTool99", "Used ZorvexTool99"),
        ],
        "demo-empty": [],
        "demo-weak": [
            ("JS", "Skills: JS"),
        ],
        "demo-mixed": [
            ("JS", "Skills: JS"),
            ("Machine Learning", "Built a machine learning project"),
        ],
    }

    if version not in samples:
        raise HTTPException(status_code=422, detail="Unknown demo CV version")

    return ExtractionOutput(
        extraction_status="success",
        skills=[
            {"name": name, "evidence": evidence}
            for name, evidence in samples[version]
        ],
    )


@app.post("/analyze-student", response_model=AnalysisResponse, tags=["Demo"], dependencies=[Depends(require_service_key)])
def analyze_student(request: AnalysisRequest, normalizer=Depends(get_normalizer)):
    extraction = demo_extraction(request.cv_version_id)
    result = analyze(extraction, normalizer)

    return AnalysisResponse(
        student_profile_id=request.student_profile_id,
        cv_version_id=request.cv_version_id,
        extraction_status=result.extraction_status,
        skills=[
            AnalysisSkill(
                catalog_skill_id=skill.skill_id,
                esco_uri=normalizer.by_id[skill.skill_id].get("esco_uri"),
                name=skill.name,
                evidence=skill.evidence,
                verification_status=DEMO_VERIFICATION.get(
                    (request.cv_version_id, skill.skill_id),
                    "not_checked",
                ),
            )
            for skill in result.skills
        ],
        unmatched=result.unmatched,
        error=result.error,
    )