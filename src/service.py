"""Domain entity for services in an incident scenario."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Service:
    """A service and the services it depends on."""

    service_id: str
    name: str
    dependencies: tuple[str, ...] = field(default_factory=tuple)
    criticality: float = 1.0

    def __post_init__(self) -> None:
        if not self.service_id:
            raise ValueError("service_id is required")
        if not self.name:
            raise ValueError("name is required")
        if self.criticality <= 0.0:
            raise ValueError("criticality must be positive")
