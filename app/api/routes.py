from uuid import UUID
from fastapi import APIRouter, Depends, Request, HTTPException
from pydantic import BaseModel, Field
from app.api.security import require_service_key
from app.schemas.student import ExtractionOutput, NormalizationResult
from app.services.pipeline import analyze
from app.services.extraction_adapter import adapt_extraction
from app.services.skill_normalizer import SkillNormalizer

class ErrorResponse(BaseModel):
    detail: str

ERROR_RESPONSES = {
    401: {"model": ErrorResponse, "description": "Unauthorized", "content": {"application/json": {"example": {"detail": "Unauthorized"}}}},
    422: {"model": ErrorResponse, "description": "Invalid request or extraction state", "content": {"application/json": {"examples": {"invalid_request": {"value": {"detail": "Invalid request"}}, "invalid_extraction": {"value": {"detail": "Invalid extraction state"}}}}}},
    500: {"model": ErrorResponse, "description": "Internal service error", "content": {"application/json": {"example": {"detail": "Internal service error"}}}},
}

router = APIRouter()

def get_normalizer(request: Request) -> SkillNormalizer:
    return request.app.state.normalizer

@router.get("/health")
def health():
    return {"status": "ok", "service": "student-ai"}

@router.post("/normalize", response_model=NormalizationResult, dependencies=[Depends(require_service_key)], responses=ERROR_RESPONSES)
def normalize(payload: ExtractionOutput, normalizer: SkillNormalizer = Depends(get_normalizer)):
    try:
        extraction = adapt_extraction(payload.model_dump())
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid extraction state")
    return analyze(extraction, normalizer)

class IntegrationRequest(BaseModel):
    analysis_id: UUID
    student_profile_id: UUID
    cv_version_id: str = Field(min_length=1, max_length=128)
    extraction: ExtractionOutput

class IntegrationResponse(NormalizationResult):
    analysis_id: UUID
    student_profile_id: UUID
    cv_version_id: str

@router.post("/v1/analyze-student", response_model=IntegrationResponse, dependencies=[Depends(require_service_key)], responses=ERROR_RESPONSES)
def integrate(payload: IntegrationRequest, normalizer: SkillNormalizer = Depends(get_normalizer)):
    try:
        extraction = adapt_extraction(payload.extraction.model_dump())
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid extraction state")
    result = analyze(extraction, normalizer)
    return IntegrationResponse(**result.model_dump(), analysis_id=payload.analysis_id,
        student_profile_id=payload.student_profile_id, cv_version_id=payload.cv_version_id)
