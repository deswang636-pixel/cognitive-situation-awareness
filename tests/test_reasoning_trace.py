from pathlib import Path

from reasoning_trace import generate_all_reasoning_traces, generate_reasoning_trace


def test_generate_reasoning_trace_exports_stage_by_stage_markdown(
    tmp_path: Path,
) -> None:
    result = generate_reasoning_trace("scenarios/database_outage.yaml", tmp_path)
    trace_path = Path(result["markdown"])

    assert trace_path.exists()
    markdown = trace_path.read_text(encoding="utf-8")
    assert "Observation\n↓\nBelief update\n↓\nProjection\n↓\nHypothesis generation" in markdown
    assert "### Perception Stage" in markdown
    assert "### Comprehension Stage: Belief Update" in markdown
    assert "### Projection Stage" in markdown
    assert "### Hypothesis Generation" in markdown
    assert "Inference details:" in markdown
    assert "direct_observation" in markdown


def test_generate_all_reasoning_traces_exports_every_scenario(tmp_path: Path) -> None:
    results = generate_all_reasoning_traces("scenarios", tmp_path)

    assert {
        "bad_deployment",
        "checkout_incident",
        "database_outage",
        "istio_routing_failure",
        "network_partition",
    } == set(results)
    for result in results.values():
        assert Path(result["markdown"]).exists()
