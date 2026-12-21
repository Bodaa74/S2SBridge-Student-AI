from fastapi import APIRouter, Depends, Request

from app.schemas.student import ExtractionOutput, NormalizationResult
from app.services.pipeline import analyze
from app.services.skill_normalizer import SkillNormalizer

router = APIRouter()


def get_normalizer(request: Request) -> SkillNormalizer:
    return request.app.state.normalizer


@router.get("/health")
def health():
    return {"status": "ok", "service": "student-ai"}


@router.post("/normalize", response_model=NormalizationResult)
def normalize(payload: ExtractionOutput, normalizer: SkillNormalizer = Depends(get_normalizer)):
    """Pure function of the input, so retrying the same request is safe."""
    return analyze(payload, normalizer)
