from pathlib import Path

from visualization import generate_scenario_figures


def test_generate_scenario_figures_writes_publication_outputs(tmp_path: Path) -> None:
    outputs = generate_scenario_figures("scenarios/database_outage.yaml", tmp_path)

    assert set(outputs) == {
        "dependency_graph",
        "belief_state_evolution",
        "hypothesis_evolution",
        "situation_awareness_stages",
    }

    for paths in outputs.values():
        assert len(paths) == 2
        for path in paths:
            figure_path = Path(path)
            assert figure_path.exists()
            assert figure_path.suffix in {".png", ".pdf"}
            assert figure_path.stat().st_size > 0
