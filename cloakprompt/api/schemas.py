"""Request and response models for the cloakprompt HTTP API."""

from typing import Dict, List

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"


class PatternInfo(BaseModel):
    name: str
    category: str
    description: str = ""
    placeholder: str
    regex: str | None = None


class PatternsResponse(BaseModel):
    total_patterns: int
    categories: Dict[str, int]
    patterns: List[PatternInfo]


class RedactRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text to redact")
    include_details: bool = Field(False, description="Include per-match redaction details")


class RedactionDetail(BaseModel):
    pattern_name: str
    start_pos: int = Field(..., description="Match start offset in the text as seen by this pattern")
    end_pos: int = Field(..., description="Match end offset in the text as seen by this pattern")
    replacement: str


class RedactResponse(BaseModel):
    redacted_text: str
    total_redactions: int
    redactions: List[RedactionDetail] = []
