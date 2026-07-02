# SAMP Architecture

SAMP follows a small clean-architecture style for a research prototype.

## Domain Layer

- `Service` represents a system component and its declared dependencies.
- `Observation` represents a cue perceived during incident diagnosis.
- `BeliefState` represents the model's current cognitive state.
- `Evidence` represents a typed explanatory trace for a belief update.
- `SituationAwarenessState` groups perception history, belief-state
  comprehension, and impact projection.

## Application Layer

- `Evaluator` coordinates scenario loading, belief updates, and hypothesis
  generation.
- `research_evaluation.py` replays scenarios for research reporting. It records
  observations, belief-state evolution, hypothesis evolution, evidence traces,
  and projected impacts. These outputs are for cognitive interpretation, not
  software performance measurement.
- `visualization.py` turns scenario and evaluation artifacts into static figures
  for paper writing.

## Infrastructure Boundary

- `DependencyGraph` wraps NetworkX so graph details are kept out of the
  hypothesis rules.
- YAML scenario loading is isolated in `evaluator.py`.

## Reasoning Rules

The prototype avoids machine learning. It uses deterministic rules:

- direct observations increase suspicion for the observed service;
- symptoms also increase suspicion for upstream dependencies;
- normal availability observations can reduce suspicion as contradictory
  evidence;
- downstream dependency traversal projects likely service impacts;
- affected dependencies support root-cause hypotheses;
- each hypothesis includes explanation text derived from the belief state;
- typed `Evidence` records preserve the situation-awareness stage, rule, delta,
  timestamp, and source cue behind each belief change.

## Mapping Cognitive Science to System Components

| Cognitive Science Concept | Prototype Component |
|---------------------------|---------------------|
| CRUM | Explicit representations and computational rules |
| Mental Models | DependencyGraph |
| Situation Awareness | SituationAwarenessState |
| Problem Solving | HypothesisGenerator |
| Explainability | Evidence |
| Belief Revision | BeliefState |

## Situation-Awareness Mapping

- Perception: `SituationAwarenessState.perceive()` records observations as cues
  from the incident environment. Direct observations also create
  perception-stage evidence.
- Comprehension: `SituationAwarenessState.comprehend()` delegates to
  `BeliefState` to update suspicion values using the service dependency graph
  and contradiction rules.
- Projection: `SituationAwarenessState.project()` returns downstream services
  that may be affected by a suspected service.

`SituationAwarenessState.observe()` remains the backward-compatible full-cycle
method. It calls perception, comprehension, and projection in sequence for one
observation.

## Research Evaluation Outputs

The evaluation framework generates two artifacts per scenario:

- structured JSON for reproducible analysis and plotting;
- Markdown summaries suitable for report tables.

The generated sections are organized around cognitive reasoning artifacts:

- observations as perceived cues;
- belief state evolution as changing internal representation;
- hypothesis evolution as diagnostic problem solving;
- evidence trace as an explainable record of rule applications;
- projected impacts as the projection stage of situation awareness.

## Scenario Expectations

Expanded YAML scenarios include an `expected` section for research validation.
These expectations describe the intended cognitive reasoning process:

- expected belief-state values after each observation;
- expected top hypotheses after each observation;
- expected projected impacts accumulated during the scenario.

The tests use these fields to check that SAMP preserves the modeled reasoning
trace for database outage, Istio routing failure, network partition, and bad
deployment scenarios.

## Figures

The visualization module generates PNG and PDF figures in `docs/figures/`.
Each scenario receives four figure types:

- dependency graph;
- belief-state evolution;
- hypothesis evolution;
- situation-awareness stage trace.

The figures use deterministic graph layout, high-resolution export, restrained
colors, and simple labels so they can be used in an IEEE-style paper draft.

## Reasoning Traces

`reasoning_trace.py` exports human-readable Markdown traces for each scenario.
For every observation, the trace explicitly follows the cognitive sequence:

```text
Observation
↓
Belief update
↓
Projection
↓
Hypothesis generation
```

Each step includes the perception stage, comprehension-stage belief changes,
projection-stage downstream impacts, and ranked hypotheses with explanations.
