"""Typed evidence records for explainable cognitive traces."""

from dataclasses import dataclass
from enum import StrEnum


class SituationAwarenessStage(StrEnum):
    """Endsley's situation-awareness stages used by the prototype."""

    PERCEPTION = "perception"
    COMPREHENSION = "comprehension"
    PROJECTION = "projection"


@dataclass(frozen=True)
class Evidence:
    """Structured evidence that explains a belief-state change."""

    stage: SituationAwarenessStage
    target_service_id: str
    rule: str
    description: str
    delta: float
    timestamp: float
    source_service_id: str | None = None
