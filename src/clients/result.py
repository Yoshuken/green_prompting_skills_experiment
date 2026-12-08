from dataclasses import dataclass
from typing import Any


@dataclass
class ModelResult:
    """Response fields saved for each model."""
    output_text: str | None = None
    response_model: str | None = None
    response_id: str | None = None
    finish_reason: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    usage: dict[str, Any] | None = None
    impacts: dict[str, Any] | None = None


def serialize_impacts(response: object) -> dict[str, Any] | None:
    '''get the ecologits impacts json and return a dict'''
    impacts = getattr(response, "impacts", None)
    return impacts.model_dump(mode="json") if impacts else None
