"""Rule-based hypothesis generation for incident diagnosis."""

from dataclasses import dataclass

from belief_state import BeliefState
from dependency_graph import DependencyGraph


@dataclass(frozen=True)
class Hypothesis:
    """A possible incident diagnosis with an explanation."""

    service_id: str
    score: float
    explanation: str


class HypothesisGenerator:
    """Generate explainable hypotheses from graph structure and beliefs."""

    def __init__(self, graph: DependencyGraph) -> None:
        self._graph = graph

    def generate(self, beliefs: BeliefState, limit: int = 3) -> list[Hypothesis]:
        """Rank likely root-cause services using deterministic rules."""
        hypotheses: list[Hypothesis] = []

        for service_id, suspicion in beliefs.suspicion.items():
            if suspicion <= 0.0:
                continue

            service = self._graph.service(service_id)
            affected_dependents = self._affected_dependents(service_id, beliefs)
            score = suspicion * service.criticality + 0.1 * affected_dependents
            reasons = beliefs.explain(service_id)
            dependency_note = (
                f"{affected_dependents} dependent service(s) also show suspicion"
            )
            explanation = "; ".join([*reasons, dependency_note])
            hypotheses.append(
                Hypothesis(
                    service_id=service_id,
                    score=round(score, 4),
                    explanation=explanation,
                )
            )

        return sorted(hypotheses, key=lambda item: item.score, reverse=True)[:limit]

    def _affected_dependents(self, service_id: str, beliefs: BeliefState) -> int:
        dependents = self._graph.downstream_dependents(service_id)
        return sum(1 for dependent in dependents if beliefs.suspicion[dependent] > 0.0)
