import json
from pathlib import Path

from research_evaluation import evaluate_scenario, evaluate_scenarios


def test_evaluate_scenario_writes_json_and_markdown_outputs(tmp_path: Path) -> None:
    result = evaluate_scenario("scenarios/checkout_incident.yaml", tmp_path)

    json_path = Path(result["outputs"]["json"])
    markdown_path = Path(result["outputs"]["markdown"])

    assert json_path.exists()
    assert markdown_path.exists()
    assert result["observations"]
    assert result["belief_state_evolution"]
    assert result["hypothesis_evolution"]
    assert result["evidence_trace"]
    assert result["projected_impacts"]

    persisted = json.loads(json_path.read_text(encoding="utf-8"))
    assert persisted["scenario"]["name"] == "Checkout latency incident"
    assert persisted["steps"][0]["observation"]["service_id"] == "checkout"

    markdown = markdown_path.read_text(encoding="utf-8")
    assert "## Belief State Evolution" in markdown
    assert "## Hypothesis Evolution" in markdown
    assert "## Evidence Trace" in markdown
    assert "## Projected Impacts" in markdown


def test_evaluate_scenarios_handles_multiple_paths(tmp_path: Path) -> None:
    results = evaluate_scenarios(["scenarios/checkout_incident.yaml"], tmp_path)

    assert len(results) == 1
    assert Path(results[0]["outputs"]["json"]).exists()
