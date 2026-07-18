"""Application service for running SAMP scenarios."""

from pathlib import Path
from typing import Any

import yaml

from belief_state import BeliefState
from dependency_graph import DependencyGraph
from hypothesis_generator import Hypothesis, HypothesisGenerator
from observation import Observation, ObservationType
from service import Service
from situation_awareness import SituationAwarenessState


class Evaluator:
    """Coordinate scenario loading, belief updates, and hypotheses."""

    def __init__(self, graph: DependencyGraph) -> None:
        self.graph = graph
        self.awareness = SituationAwarenessState(graph)
        assert self.awareness.belief_state is not None
        self.beliefs: BeliefState
        self.beliefs = self.awareness.belief_state
        self.generator = HypothesisGenerator(graph)

    def observe(self, observation: Observation) -> list[Hypothesis]:
        """Update beliefs from one observation and return current hypotheses."""
        self.awareness.observe(observation)
        return self.generator.generate(self.beliefs)

    def evaluate(self, observations: list[Observation]) -> list[Hypothesis]:
        """Evaluate a sequence of observations."""
        hypotheses: list[Hypothesis] = []
        for observation in observations:
            hypotheses = self.observe(observation)
        return hypotheses

    @classmethod
    def from_yaml(cls, path: str | Path) -> tuple["Evaluator", list[Observation]]:
        """Load services and observations from a YAML scenario file."""
        scenario = _load_yaml(path)
        services = [_service_from_dict(item) for item in scenario["services"]]
        observations = [_observation_from_dict(item) for item in scenario.get("observations", [])]
        return cls(DependencyGraph(services)), observations


def _load_yaml(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as stream:
        loaded = yaml.safe_load(stream)
    if not isinstance(loaded, dict):
        raise ValueError("scenario YAML must contain a mapping")
    return loaded


def _service_from_dict(data: dict[str, Any]) -> Service:
    return Service(
        service_id=str(data["id"]),
        name=str(data["name"]),
        dependencies=tuple(data.get("dependencies", [])),
        criticality=float(data.get("criticality", 1.0)),
    )


def _observation_from_dict(data: dict[str, Any]) -> Observation:
    return Observation(
        service_id=str(data["service_id"]),
        observation_type=ObservationType(str(data["type"])),
        severity=float(data["severity"]),
        message=str(data["message"]),
        timestamp=float(data["timestamp"]),
    )
