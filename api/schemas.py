
from typing import Any
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    q: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="Natural language question about air quality data"
    )


class AskResponse(BaseModel):
    answer: str

    sources: list[dict[str, Any]] = Field(
        default_factory=list,
        description="SQL and vector retrieval evidence"
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Heuristic confidence score, not a calibrated probability"
    )


class HealthResponse(BaseModel):
    status: str
    service: str
