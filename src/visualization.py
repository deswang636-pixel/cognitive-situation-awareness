"""Publication-oriented visualizations for SAMP evaluation artifacts."""

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import networkx as nx
import yaml

from research_evaluation import evaluate_scenario


FIGURE_DPI = 300
FIGURE_FORMATS = ("png", "pdf")


def generate_scenario_figures(
    scenario_path: str | Path,
    output_dir: str | Path = "docs/figures",
) -> dict[str, list[str]]:
    """Generate all report figures for one scenario."""
    path = Path(scenario_path)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    scenario = _load_scenario(path)
    evaluation = evaluate_scenario(path)
    stem = path.stem

    figures = {
        "dependency_graph": _save_figure(
            _plot_dependency_graph(scenario),
            output_path / f"{stem}_dependency_graph",
        ),
        "belief_state_evolution": _save_figure(
            _plot_belief_state_evolution(evaluation),
            output_path / f"{stem}_belief_state_evolution",
        ),
        "hypothesis_evolution": _save_figure(
            _plot_hypothesis_evolution(evaluation),
            output_path / f"{stem}_hypothesis_evolution",
        ),
        "situation_awareness_stages": _save_figure(
            _plot_situation_awareness_stages(evaluation),
            output_path / f"{stem}_situation_awareness_stages",
        ),
    }
    return figures


def generate_all_figures(
    scenario_dir: str | Path = "scenarios",
    output_dir: str | Path = "docs/figures",
) -> dict[str, dict[str, list[str]]]:
    """Generate figures for every scenario YAML file."""
    scenario_paths = sorted(Path(scenario_dir).glob("*.yaml"))
    return {
        path.stem: generate_scenario_figures(path, output_dir)
        for path in scenario_paths
    }


def _plot_dependency_graph(scenario: dict[str, Any]) -> plt.Figure:
    graph = nx.DiGraph()
    labels: dict[str, str] = {}
    criticality: dict[str, float] = {}

    for service in scenario["services"]:
        service_id = str(service["id"])
        graph.add_node(service_id)
        labels[service_id] = str(service["name"])
        criticality[service_id] = float(service.get("criticality", 1.0))

    for service in scenario["services"]:
        service_id = str(service["id"])
        for dependency_id in service.get("dependencies", []):
            graph.add_edge(str(dependency_id), service_id)

    fig, ax = plt.subplots(figsize=(6.8, 4.2), constrained_layout=True)
    pos = nx.spring_layout(graph, seed=7, k=1.4)
    node_values = [criticality[node] for node in graph.nodes]

    nx.draw_networkx_edges(
        graph,
        pos,
        ax=ax,
        arrows=True,
        arrowstyle="-|>",
        arrowsize=16,
        width=1.4,
        edge_color="#4d4d4d",
    )
    nx.draw_networkx_nodes(
        graph,
        pos,
        ax=ax,
        node_size=1700,
        node_color=node_values,
        cmap="viridis",
        vmin=0.8,
        vmax=max(1.8, max(node_values, default=1.0)),
        linewidths=1.0,
        edgecolors="#202020",
    )
    nx.draw_networkx_labels(
        graph,
        pos,
        labels={node: _wrap_label(label) for node, label in labels.items()},
        ax=ax,
        font_size=8,
        font_weight="bold",
    )
    ax.set_title(f"Service Dependency Graph: {scenario['name']}", fontsize=11)
    ax.axis("off")
    return fig


def _plot_belief_state_evolution(evaluation: dict[str, Any]) -> plt.Figure:
    steps = [item["step"] for item in evaluation["belief_state_evolution"]]
    services = sorted(evaluation["belief_state_evolution"][-1]["belief_state"])

    fig, ax = plt.subplots(figsize=(6.8, 4.0), constrained_layout=True)
    for service_id in services:
        values = [
            item["belief_state"][service_id]
            for item in evaluation["belief_state_evolution"]
        ]
        ax.plot(steps, values, marker="o", linewidth=1.8, label=service_id)

    ax.set_title(f"Belief State Evolution: {evaluation['scenario']['name']}", fontsize=11)
    ax.set_xlabel("Observation step")
    ax.set_ylabel("Suspicion")
    ax.set_xticks(steps)
    ax.set_ylim(0.0, 1.05)
    ax.grid(True, axis="y", alpha=0.28)
    ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
    return fig


def _plot_hypothesis_evolution(evaluation: dict[str, Any]) -> plt.Figure:
    steps = [item["step"] for item in evaluation["hypothesis_evolution"]]
    services = sorted(
        {
            hypothesis["service_id"]
            for item in evaluation["hypothesis_evolution"]
            for hypothesis in item["hypotheses"]
        }
    )

    fig, ax = plt.subplots(figsize=(6.8, 4.0), constrained_layout=True)
    for service_id in services:
        values = []
        for item in evaluation["hypothesis_evolution"]:
            score_by_service = {
                hypothesis["service_id"]: hypothesis["score"]
                for hypothesis in item["hypotheses"]
            }
            values.append(score_by_service.get(service_id, 0.0))
        ax.plot(steps, values, marker="s", linewidth=1.8, label=service_id)

    ax.set_title(f"Hypothesis Evolution: {evaluation['scenario']['name']}", fontsize=11)
    ax.set_xlabel("Observation step")
    ax.set_ylabel("Hypothesis score")
    ax.set_xticks(steps)
    ax.grid(True, axis="y", alpha=0.28)
    ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
    return fig


def _plot_situation_awareness_stages(evaluation: dict[str, Any]) -> plt.Figure:
    stages = ["perception", "comprehension", "projection"]
    steps = [step["step"] for step in evaluation["steps"]]
    counts = {stage: [] for stage in stages}

    previous_count = 0
    for step in evaluation["steps"]:
        trace = step["evidence_trace"]
        new_records = trace[previous_count:]
        previous_count = len(trace)
        for stage in stages:
            counts[stage].append(
                sum(1 for record in new_records if record["stage"] == stage)
            )

    fig, ax = plt.subplots(figsize=(6.8, 3.8), constrained_layout=True)
    bottom = [0 for _ in steps]
    colors = {
        "perception": "#0072B2",
        "comprehension": "#009E73",
        "projection": "#D55E00",
    }

    for stage in stages:
        ax.bar(
            steps,
            counts[stage],
            bottom=bottom,
            label=stage.title(),
            color=colors[stage],
            width=0.62,
        )
        bottom = [current + added for current, added in zip(bottom, counts[stage])]

    ax.set_title(
        f"Situation Awareness Stage Trace: {evaluation['scenario']['name']}",
        fontsize=11,
    )
    ax.set_xlabel("Observation step")
    ax.set_ylabel("Evidence records")
    ax.set_xticks(steps)
    ax.legend(frameon=False, ncols=3, loc="upper center", bbox_to_anchor=(0.5, -0.16))
    ax.grid(True, axis="y", alpha=0.22)
    return fig


def _save_figure(fig: plt.Figure, output_base: Path) -> list[str]:
    saved_paths = []
    for file_format in FIGURE_FORMATS:
        path = output_base.with_suffix(f".{file_format}")
        fig.savefig(path, dpi=FIGURE_DPI, bbox_inches="tight")
        saved_paths.append(str(path))
    plt.close(fig)
    return saved_paths


def _load_scenario(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        loaded = yaml.safe_load(stream)
    if not isinstance(loaded, dict):
        raise ValueError("scenario YAML must contain a mapping")
    return loaded


def _wrap_label(label: str) -> str:
    words = label.split()
    if len(words) <= 2:
        return label
    midpoint = len(words) // 2
    return " ".join(words[:midpoint]) + "\n" + " ".join(words[midpoint:])
