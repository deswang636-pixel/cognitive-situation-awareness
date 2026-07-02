"""Human-readable cognitive reasoning traces for SAMP scenarios."""

from pathlib import Path
from typing import Any

import yaml

from evaluator import Evaluator
from evidence import Evidence
from hypothesis_generator import Hypothesis
from observation import Observation


ARROW = "\u2193"


def generate_reasoning_trace(
    scenario_path: str | Path,
    output_dir: str | Path = "docs/reasoning_traces",
) -> dict[str, str]:
    """Generate a complete Markdown reasoning trace for one scenario."""
    path = Path(scenario_path)
    scenario_name = _scenario_name(path)
    evaluator, observations = Evaluator.from_yaml(path)

    lines = [
        f"# Reasoning Trace: {scenario_name}",
        "",
        "This trace explains the cognitive reasoning cycle used by SAMP.",
        "It is intended for human interpretation in a research report.",
        "",
        "For each observation, the trace follows:",
        "",
        "```text",
        "Observation",
        ARROW,
        "Belief update",
        ARROW,
        "Projection",
        ARROW,
        "Hypothesis generation",
        "```",
        "",
    ]

    previous_evidence_count = 0
    for step_number, observation in enumerate(observations, start=1):
        before_beliefs = dict(evaluator.beliefs.suspicion)
        hypotheses = evaluator.observe(observation)
        after_beliefs = dict(evaluator.beliefs.suspicion)
        evidence_records = _new_evidence_records(evaluator, previous_evidence_count)
        previous_evidence_count += len(evidence_records)
        projection = evaluator.awareness.projections.get(observation.service_id, [])

        lines.extend(
            _format_step(
                step_number,
                observation,
                before_beliefs,
                after_beliefs,
                evidence_records,
                projection,
                hypotheses,
            )
        )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    trace_path = output_path / f"{path.stem}_reasoning_trace.md"
    trace_path.write_text("\n".join(lines), encoding="utf-8")
    return {"markdown": str(trace_path)}


def generate_all_reasoning_traces(
    scenario_dir: str | Path = "scenarios",
    output_dir: str | Path = "docs/reasoning_traces",
) -> dict[str, dict[str, str]]:
    """Generate Markdown reasoning traces for every scenario YAML file."""
    scenario_paths = sorted(Path(scenario_dir).glob("*.yaml"))
    return {
        path.stem: generate_reasoning_trace(path, output_dir)
        for path in scenario_paths
    }


def _format_step(
    step_number: int,
    observation: Observation,
    before_beliefs: dict[str, float],
    after_beliefs: dict[str, float],
    evidence_records: list[Evidence],
    projection: list[str],
    hypotheses: list[Hypothesis],
) -> list[str]:
    lines = [
        f"## Observation {step_number}",
        "",
        "### Observation",
        "",
        f"- Service: `{observation.service_id}`",
        f"- Cue type: `{observation.observation_type}`",
        f"- Severity: `{observation.severity}`",
        f"- Timestamp: `{observation.timestamp}`",
        f"- Message: {observation.message}",
        "",
        ARROW,
        "",
        "### Perception Stage",
        "",
        (
            "SAMP records the cue as a perceived symptom associated with "
            f"`{observation.service_id}`."
        ),
        "",
        ARROW,
        "",
        "### Comprehension Stage: Belief Update",
        "",
        "The model interprets the cue through the service dependency graph.",
        "",
        "| Service | Before | After | Change |",
        "|---|---:|---:|---:|",
    ]

    for service_id in sorted(after_beliefs):
        before = before_beliefs.get(service_id, 0.0)
        after = after_beliefs[service_id]
        change = round(after - before, 10)
        lines.append(f"| {service_id} | {before} | {after} | {change} |")

    lines.extend(
        [
            "",
            "Inference details:",
            "",
        ]
    )
    for evidence in evidence_records:
        lines.append(
            "- `{stage}` via `{rule}`: `{source}` changed `{target}` by {delta}. {description}".format(
                stage=evidence.stage,
                rule=evidence.rule,
                source=evidence.source_service_id or "",
                target=evidence.target_service_id,
                delta=evidence.delta,
                description=evidence.description,
            )
        )

    lines.extend(
        [
            "",
            ARROW,
            "",
            "### Projection Stage",
            "",
        ]
    )
    if projection:
        lines.append(
            "Projected downstream impacts from "
            f"`{observation.service_id}`: {', '.join(f'`{item}`' for item in projection)}."
        )
    else:
        lines.append(
            f"No downstream impacts are projected from `{observation.service_id}`."
        )

    lines.extend(
        [
            "",
            ARROW,
            "",
            "### Hypothesis Generation",
            "",
            "The model ranks candidate explanations from the updated belief state.",
            "",
            "| Rank | Service | Score | Explanation |",
            "|---:|---|---:|---|",
        ]
    )
    for rank, hypothesis in enumerate(hypotheses, start=1):
        lines.append(
            f"| {rank} | {hypothesis.service_id} | {hypothesis.score} | {hypothesis.explanation} |"
        )

    lines.extend(["", "---", ""])
    return lines


def _new_evidence_records(evaluator: Evaluator, previous_count: int) -> list[Evidence]:
    records = []
    for service_id in sorted(evaluator.beliefs.evidence_records):
        records.extend(evaluator.beliefs.explain_records(service_id))
    return sorted(records, key=lambda item: (item.timestamp, item.target_service_id))[
        previous_count:
    ]


def _scenario_name(path: Path) -> str:
    with path.open("r", encoding="utf-8") as stream:
        loaded = yaml.safe_load(stream)
    if isinstance(loaded, dict) and "name" in loaded:
        return str(loaded["name"])
    return path.stem
