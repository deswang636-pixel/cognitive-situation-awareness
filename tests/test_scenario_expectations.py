from pathlib import Path
from typing import Any

import pytest
import yaml

from evaluator import Evaluator

SCENARIOS = [
    Path("scenarios/database_outage.yaml"),
    Path("scenarios/istio_routing_failure.yaml"),
    Path("scenarios/network_partition.yaml"),
    Path("scenarios/bad_deployment.yaml"),
]


@pytest.mark.parametrize("scenario_path", SCENARIOS)
def test_scenario_expected_reasoning_process(scenario_path: Path) -> None:
    scenario = _load_yaml(scenario_path)
    evaluator, observations = Evaluator.from_yaml(scenario_path)
    expected = scenario["expected"]

    for index, observation in enumerate(observations):
        hypotheses = evaluator.observe(observation)
        expected_beliefs = expected["belief_evolution"][index]["belief_state"]
        expected_hypotheses = expected["hypotheses"][index]["top"]
        expected_projections = expected["projections"][index]["projected_impacts"]

        assert evaluator.beliefs is not None
        assert evaluator.beliefs.suspicion == expected_beliefs
        assert [item.service_id for item in hypotheses] == expected_hypotheses
        assert evaluator.awareness.projections == expected_projections


def test_all_expanded_scenarios_include_required_research_expectations() -> None:
    for scenario_path in SCENARIOS:
        scenario = _load_yaml(scenario_path)

        assert scenario["services"]
        assert scenario["observations"]
        assert scenario["expected"]["belief_evolution"]
        assert scenario["expected"]["hypotheses"]
        assert scenario["expected"]["projections"]


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        loaded = yaml.safe_load(stream)
    assert isinstance(loaded, dict)
    return loaded
