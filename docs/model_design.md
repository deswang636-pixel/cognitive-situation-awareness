# SAMP Model Design

## Research Question

SAMP asks:

> How can a computational model represent and update situation awareness during
> incident diagnosis using cognitive representations?

The project is not trying to build a production incident-management or root
cause analysis system. Its purpose is to make a small cognitive model visible:
what the model perceives, how it interprets those cues, how it projects likely
impacts, and how it forms candidate explanations.

The design therefore prioritizes interpretability over predictive power. Every
state change is meant to be inspectable as a cognitive step, not hidden inside a
statistical model.

## Architecture

SAMP uses a small layered architecture because the research question depends on
keeping representations and computations distinguishable.

```mermaid
flowchart TB
    Scenario[YAML Scenario] --> Evaluator[Evaluator]
    Evaluator --> SA[SituationAwarenessState]
    SA --> Perception[Perception: observations]
    SA --> Comprehension[Comprehension: belief update]
    SA --> Projection[Projection: downstream impacts]
    Comprehension --> Belief[BeliefState]
    Belief --> HypGen[HypothesisGenerator]
    Projection --> HypGen
    HypGen --> Hypotheses[Ranked Hypotheses]
    Belief --> Evidence[Evidence Trace]
    Hypotheses --> Reports[JSON, Markdown, Figures]
    Evidence --> Reports
```

The important design choice is that SAMP separates the modeled world from the
model's cognitive state:

- `Service` and `DependencyGraph` represent the external structure of the
  incident environment.
- `Observation` represents cues perceived from that environment.
- `BeliefState` represents the model's internal interpretation of those cues.
- `Evidence` records why each belief changed.
- `Hypothesis` represents candidate explanations generated from the current
  belief state.

This separation supports the cognitive science goal because it lets the final
report discuss what is represented, how computation transforms it, and where
the model is limited.

## Cognitive Science Mapping

SAMP is designed around CRUM: cognition as computation over representations.
The model contains explicit symbolic and numeric representations, and the
reasoning process consists of deterministic operations over those
representations.

```mermaid
flowchart LR
    Cue[Environmental cue] --> Obs[Observation representation]
    Obs --> Belief[Belief state update]
    Graph[Dependency mental model] --> Belief
    Belief --> Projection[Projected impacts]
    Belief --> Hypothesis[Candidate explanations]
    Projection --> Hypothesis
    Hypothesis --> Explanation[Explainable diagnosis trace]
```

The mapping is:

- Mental representation: the service dependency graph functions as a simplified
  mental model of infrastructure relationships.
- Perception: observations encode cues such as latency, availability, and error
  rate.
- Comprehension: the belief state interprets cues in relation to the dependency
  graph.
- Projection: downstream traversal estimates which services may be affected
  next.
- Problem solving: hypothesis generation ranks possible explanations from the
  current belief state.
- Explanation: evidence records preserve the rule, source, target, stage, and
  belief delta for each inference.

The model is deliberately rule-based. That choice is not a claim that humans
reason only with rules. It is a methodological choice for a course prototype:
the rules make the cognitive interpretation visible and auditable.

## Design Rationale

### Explicit Situation Awareness Stages

SAMP models situation awareness as a staged cycle:

```mermaid
sequenceDiagram
    participant Env as Incident Environment
    participant SA as SituationAwarenessState
    participant B as BeliefState
    participant H as HypothesisGenerator

    Env->>SA: Observation
    SA->>SA: Perception
    SA->>B: Comprehension
    B->>SA: Updated beliefs and evidence
    SA->>SA: Projection
    SA->>H: Current belief state
    H->>SA: Ranked hypotheses
```

The separate methods `perceive`, `comprehend`, and `project` are intentionally
lightweight. They do not add complex capability; they make the cognitive stages
explicit so the model can be discussed in the language of situation awareness.

### Graph as a Mental Model

The dependency graph is not included merely because infrastructure systems have
graphs. It is included because human diagnosis often depends on an internal
model of relationships: if service A depends on service B, symptoms in A may be
understood as evidence about B.

This lets the prototype represent a key cognitive idea: symptoms are not
interpreted in isolation. They are interpreted through structured prior
knowledge.

### Belief State as Working Interpretation

The belief state stores suspicion values for services. These values are not
probabilities. They are graded indicators of current concern. This avoids
overstating the mathematical precision of the prototype while still allowing
beliefs to change over time.

The belief state supports three cognitive behaviors:

- accumulating evidence;
- revising beliefs when contradictory cues appear;
- preserving an evidence trace for later explanation.

### Evidence as Explanation

The evidence trace exists because explainability is part of the cognitive model,
not merely a user-interface feature. A human diagnostician can often explain
which cue changed their interpretation. SAMP mirrors that by recording each rule
application as typed evidence.

This supports academic reporting because the reasoning trace can be inspected
step by step:

```text
Observation
Belief update
Projection
Hypothesis generation
```

### Rule-Based Hypothesis Generation

The hypothesis generator uses deterministic scoring from suspicion,
criticality, and affected dependents. The purpose is not to produce an optimal
root cause. The purpose is to demonstrate how a model can transform a cognitive
state into candidate explanations.

The ranking rule is intentionally simple so that the project can focus on the
relationship between representation and reasoning.

## Implementation Decisions

### YAML Scenarios

Scenarios are stored as YAML so that the modeled incidents are readable as
research stimuli. Each scenario includes a topology, observations, and expected
reasoning outputs. This makes the scenarios suitable for inclusion in a paper
as experimental cases.

### NetworkX

NetworkX is used for graph traversal because service dependencies are central
to the cognitive representation. Using a graph library keeps the implementation
small and lets the project focus on the meaning of the representation rather
than graph mechanics.

### Markdown, JSON, and Figures

The evaluation framework produces:

- JSON for structured analysis and reproducibility;
- Markdown for report-ready reasoning tables;
- PNG and PDF figures for paper inclusion.

These outputs are not performance reports. They are cognitive artifacts:
belief evolution, hypothesis evolution, evidence traces, and stage traces.

### No Machine Learning

The project avoids machine learning, Bayesian inference, and LLM-based
reasoning. This keeps the model's assumptions visible. For CS6795, the key
question is how representations and rules can model cognition, not how well a
trained model can classify incidents.

## Tradeoffs

SAMP makes several deliberate tradeoffs:

- Interpretability over realism:
  The reasoning rules are simplified so that each inference can be explained.
- Cognitive fidelity over operational accuracy:
  The scenarios illustrate situation awareness rather than production outage
  handling.
- Small model over broad coverage:
  The system handles a limited set of cue types and incident patterns.
- Determinism over uncertainty modeling:
  Deterministic outputs make traces easy to compare, but they do not capture
  full human uncertainty.
- Symbolic structure over learned behavior:
  The model exposes representations clearly, but it cannot discover new
  patterns from data.

These tradeoffs are appropriate for a proof-of-concept because the objective is
to support a cognitive science argument, not to outperform monitoring tools.

## Limitations

The model has important limitations:

- Suspicion scores are heuristic and should not be interpreted as calibrated
  probabilities.
- The dependency graph is assumed to be correct and complete.
- Observation severity is hand-authored in scenarios.
- Belief revision is minimal and only captures simple contradictory
  availability evidence.
- Projection only follows downstream graph structure; it does not simulate
  time, capacity, recovery, or cascading failure dynamics.
- The model does not represent attention, workload, memory limits, expertise,
  or competing goals.
- Hypothesis generation uses a simple ranking formula that is cognitively
  interpretable but not empirically validated.

These limitations define useful future work. They also keep the current model
honest: SAMP is a compact demonstration of computational cognitive modeling,
not a comprehensive theory of human incident response.

## Why This Architecture Supports the Project Goal

The architecture supports the research question because it aligns each major
software object with a cognitive role:

- observations are perceived cues;
- the dependency graph is structured prior knowledge;
- the belief state is the current mental interpretation;
- evidence is the trace of cognitive transformation;
- projections represent anticipated consequences;
- hypotheses represent candidate problem solutions.

This makes the prototype useful for a CS6795 final report. The project can show
not only what answer the model gives, but how the answer emerges from
representations and computations over time.
