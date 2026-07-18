"""Situation-awareness state abstraction for incident diagnosis."""

from dataclasses import dataclass, field

from belief_state import BeliefState
from dependency_graph import DependencyGraph
from observation import Observation


@dataclass
class SituationAwarenessState:
    """Track perception, comprehension, and projection state together."""

    graph: DependencyGraph
    belief_state: BeliefState | None = None
    observations: list[Observation] = field(default_factory=list)
    projections: dict[str, list[str]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.belief_state is None:
            self.belief_state = BeliefState(self.graph)

    def observe(self, observation: Observation) -> None:
        """Run the full situation-awareness cycle for one observation."""
        self.perceive(observation)
        self.comprehend(observation)
        self.project(observation.service_id)

    def perceive(self, observation: Observation) -> Observation:
        """Record a perceived cue from the incident environment."""
        self.observations.append(observation)
        return observation

    def comprehend(self, observation: Observation) -> BeliefState:
        """Interpret a perceived cue by updating the belief state."""
        assert self.belief_state is not None
        self.belief_state.update(observation)
        return self.belief_state

    def project(self, service_id: str) -> list[str]:
        """Project downstream services that could be affected."""
        return self.project_impacts(service_id)

    def project_impacts(self, service_id: str) -> list[str]:
        """Return likely downstream impacts for backward-compatible callers."""
        assert self.belief_state is not None
        impacts = self.belief_state.project_impacts(service_id)
        self.projections[service_id] = impacts
        return impacts
