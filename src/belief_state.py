"""Cognitive belief state for incident diagnosis."""

from dataclasses import dataclass, field

from dependency_graph import DependencyGraph
from evidence import Evidence, SituationAwarenessStage
from observation import Observation
from observation import ObservationType


@dataclass
class BeliefState:
    """Maintain suspicion scores and textual evidence for each service."""

    graph: DependencyGraph
    suspicion: dict[str, float] = field(default_factory=dict)
    evidence: dict[str, list[str]] = field(default_factory=dict)
    evidence_records: dict[str, list[Evidence]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for service_id in self.graph.services:
            self.suspicion.setdefault(service_id, 0.0)
            self.evidence.setdefault(service_id, [])
            self.evidence_records.setdefault(service_id, [])

    def update(self, observation: Observation) -> None:
        """Update beliefs using direct and dependency-based rules."""
        if observation.service_id not in self.graph.services:
            raise KeyError(f"unknown observed service '{observation.service_id}'")

        if self._is_contradictory(observation):
            self._decrease(
                observation.service_id,
                (1.0 - observation.severity) * 0.5,
                (
                    "contradictory availability observation: "
                    f"{observation.message}"
                ),
                observation,
                "contradictory_evidence",
            )
            return

        self._increase(
            observation.service_id,
            observation.severity,
            f"direct {observation.observation_type} observation: {observation.message}",
            observation,
            "direct_observation",
            SituationAwarenessStage.PERCEPTION,
        )

        upstream_weight = observation.severity * 0.6
        for upstream_id in self.graph.upstream_dependencies(observation.service_id):
            self._increase(
                upstream_id,
                upstream_weight,
                f"upstream dependency of observed service '{observation.service_id}'",
                observation,
                "upstream_dependency",
            )

        downstream_weight = observation.severity * 0.25
        for downstream_id in self.graph.downstream_dependents(observation.service_id):
            self._increase(
                downstream_id,
                downstream_weight,
                f"downstream service may be affected by '{observation.service_id}'",
                observation,
                "downstream_projection",
                SituationAwarenessStage.PROJECTION,
            )

    def explain(self, service_id: str) -> list[str]:
        """Return evidence supporting suspicion for one service."""
        if service_id not in self.evidence:
            raise KeyError(f"unknown service '{service_id}'")
        return list(self.evidence[service_id])

    def explain_records(self, service_id: str) -> list[Evidence]:
        """Return typed evidence records for one service."""
        if service_id not in self.evidence_records:
            raise KeyError(f"unknown service '{service_id}'")
        return list(self.evidence_records[service_id])

    def project_impacts(self, service_id: str) -> list[str]:
        """Project downstream services that could be affected by a service."""
        return sorted(self.graph.downstream_dependents(service_id))

    def _increase(
        self,
        service_id: str,
        amount: float,
        reason: str,
        observation: Observation,
        rule: str,
        stage: SituationAwarenessStage = SituationAwarenessStage.COMPREHENSION,
    ) -> None:
        current = self.suspicion[service_id]
        updated = round(min(1.0, current + amount), 10)
        self.suspicion[service_id] = updated
        self._record(service_id, updated - current, reason, observation, rule, stage)

    def _decrease(
        self,
        service_id: str,
        amount: float,
        reason: str,
        observation: Observation,
        rule: str,
    ) -> None:
        current = self.suspicion[service_id]
        delta = -min(current, amount)
        self.suspicion[service_id] = round(max(0.0, current - amount), 10)
        self._record(
            service_id,
            delta,
            reason,
            observation,
            rule,
            SituationAwarenessStage.COMPREHENSION,
        )

    def _record(
        self,
        service_id: str,
        delta: float,
        reason: str,
        observation: Observation,
        rule: str,
        stage: SituationAwarenessStage,
    ) -> None:
        self.evidence[service_id].append(reason)
        self.evidence_records[service_id].append(
            Evidence(
                stage=stage,
                target_service_id=service_id,
                source_service_id=observation.service_id,
                rule=rule,
                description=reason,
                delta=delta,
                timestamp=observation.timestamp,
            )
        )

    def _is_contradictory(self, observation: Observation) -> bool:
        return (
            observation.observation_type == ObservationType.AVAILABILITY
            and observation.severity <= 0.2
        )
