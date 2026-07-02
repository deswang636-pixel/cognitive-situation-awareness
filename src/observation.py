"""Domain entity for incident observations."""

from dataclasses import dataclass
from enum import StrEnum


class ObservationType(StrEnum):
    """Kinds of observations that can affect situation awareness."""

    LATENCY = "latency"
    ERROR_RATE = "error_rate"
    AVAILABILITY = "availability"
    SATURATION = "saturation"
    OPERATOR_NOTE = "operator_note"


@dataclass(frozen=True)
class Observation:
    """A timestamped cue about one service during incident diagnosis."""

    service_id: str
    observation_type: ObservationType
    severity: float
    message: str
    timestamp: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.severity <= 1.0:
            raise ValueError("severity must be between 0.0 and 1.0")
        if self.timestamp < 0.0:
            raise ValueError("timestamp must be greater than or equal to 0.0")
