from pathlib import Path

from evaluator import Evaluator


def test_evaluator_loads_yaml_scenario_and_generates_hypotheses() -> None:
    scenario_path = Path("scenarios/checkout_incident.yaml")
    evaluator, observations = Evaluator.from_yaml(scenario_path)

    hypotheses = evaluator.evaluate(observations)

    assert observations
    assert hypotheses
    assert hypotheses[0].score > 0.0
    assert hypotheses[0].explanation
    assert evaluator.awareness.observations == observations
