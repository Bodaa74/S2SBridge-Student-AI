from app.schemas.student import (
    ExtractionOutput,
    ExtractionStatus,
    NormalizationResult,
)
from app.services.skill_normalizer import SkillNormalizer


def analyze(extraction: ExtractionOutput, normalizer: SkillNormalizer) -> NormalizationResult:
    """Failed extraction is passed through as failed (not as empty success)."""
    if extraction.extraction_status == ExtractionStatus.failed:
        return NormalizationResult(
            extraction_status=ExtractionStatus.failed, error=extraction.error
        )
    return normalizer.normalize(extraction.skills)
