"""Provisional boundary for Omar's structured output; no document fetching."""
from app.schemas.student import ExtractionOutput, ExtractionStatus

def adapt_extraction(payload: dict) -> ExtractionOutput:
    result = ExtractionOutput.model_validate(payload)
    if result.extraction_status == ExtractionStatus.failed:
        return ExtractionOutput(extraction_status="failed", error="extraction_failed")
    if result.error:
        raise ValueError("Successful extraction cannot contain an error")
    return result
