"""Proposed JSON contracts (field details are suggestions, to be agreed with Sohila and Omar)."""
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class ExtractionStatus(str, Enum):
    success = "success"
    failed = "failed"


class ExtractedSkill(BaseModel):
    name: str = Field(min_length=1)
    evidence: str = ""


class ExtractionOutput(BaseModel):
    """What Omar's extraction module returns (mock shape)."""

    extraction_status: ExtractionStatus
    skills: List[ExtractedSkill] = Field(default_factory=list)
    error: Optional[str] = None

    @model_validator(mode="after")
    def failed_needs_reason(self):
        if self.extraction_status == ExtractionStatus.failed and not self.error:
            raise ValueError("failed extraction must include an error reason")
        return self


class NormalizedSkill(BaseModel):
    skill_id: str
    name: str
    evidence: List[str]
    verified: bool = False  # stays False until assessments exist


class NormalizationResult(BaseModel):
    extraction_status: ExtractionStatus
    skills: List[NormalizedSkill] = Field(default_factory=list)
    unmatched: List[str] = Field(default_factory=list)
    error: Optional[str] = None
