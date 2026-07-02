# Cognitive Design Review: SAMP

## Purpose of This Review

This document reviews the current Situation Awareness Modeling Prototype
(SAMP) as a graduate research prototype for Georgia Tech CS6795 Cognitive
Science. The review treats SAMP as a model of human situation awareness during
infrastructure incident diagnosis, not as a production root cause analysis
system.

The guiding research question is:

> How can a computational model represent and update situation awareness during
> incident diagnosis using cognitive representations?

## Current Architecture

SAMP is organized as a small, rule-based Python system with clean separation
between domain objects, graph structure, cognitive state, inference, and
scenario evaluation.

- `observation.py` defines perceived cues from the environment. An
  `Observation` records the affected service, observation type, severity,
  message, and timestamp.
- `service.py` defines the infrastructure entities being reasoned about. A
  `Service` has an identifier, name, dependencies, and criticality.
- `dependency_graph.py` wraps a NetworkX directed graph. Dependencies point
  from upstream dependency to downstream dependent service.
- `belief_state.py` maintains the model's current suspicion scores and evidence
  strings. It updates direct, upstream, and downstream beliefs after each
  observation.
- `hypothesis_generator.py` ranks possible diagnoses using deterministic rules.
  It combines belief strength, service criticality, and affected dependents.
- `evaluator.py` acts as an application service. It loads YAML scenarios,
  constructs the dependency graph, applies observations, and returns
  hypotheses.
- `scenarios/checkout_incident.yaml` provides a concrete incident diagnosis
  scenario involving database, payments, checkout, and web services.

The architecture is appropriately simple for the current research stage. The
main cognitive loop is:

1. Perceive an observation.
2. Update an internal belief state.
3. Propagate implications through a dependency representation.
4. Generate ranked explanatory hypotheses.
5. Expose evidence for inspection.

## Correspondence to CRUM

CRUM, the Computational-Representational Understanding of Mind, emphasizes that
cognition can be understood in terms of mental representations and computational
procedures operating over those representations.

SAMP already has a clear CRUM-like structure:

- Representations:
  - `Service` represents entities in the diagnosed environment.
  - `DependencyGraph` represents structural relationships among services.
  - `Observation` represents perceived environmental cues.
  - `BeliefState` represents the model's current internal cognitive state.
  - `Hypothesis` represents candidate explanations for the incident.
- Computation:
  - `BeliefState.update()` transforms observations into changed suspicion
    scores.
  - `DependencyGraph.upstream_dependencies()` and
    `downstream_dependents()` support relational inference.
  - `HypothesisGenerator.generate()` computes ranked candidate diagnoses.
  - `Evaluator.evaluate()` sequences the cognitive update cycle over time.

This is a strong fit for CRUM at the prototype level because the system does
not hide reasoning inside a trained model. The representational commitments and
computational rules are explicit and inspectable.

## Mental Representations

The current implementation includes several plausible mental representations:

- A graph-based mental model of the environment:
  `DependencyGraph` functions like an operator's internal model of which
  services depend on which other services.
- A cue representation:
  `Observation` encodes perceived symptoms such as latency or error rate.
- A graded belief representation:
  `BeliefState.suspicion` stores continuous suspicion values from `0.0` to
  `1.0`, approximating degrees of confidence or concern.
- An evidential trace:
  `BeliefState.evidence` stores reasons that support each suspicion score.
- Candidate explanations:
  `Hypothesis` stores a possible diagnosis, a score, and an explanation.

These structures support a cognitive interpretation: the model perceives cues,
updates an internal state, and forms possible explanations.

## Situation Awareness

Situation awareness is often described in terms of perception, comprehension,
and projection.

SAMP already covers parts of this cycle:

- Perception:
  Observations represent perceived cues from the incident environment.
- Comprehension:
  Belief updates interpret observations in the context of service dependencies.
  For example, latency at `checkout` can increase suspicion for upstream
  services such as `payments` or `database`.
- Projection:
  The current system has a limited projection mechanism. Downstream dependents
  receive suspicion when an upstream service is observed, which approximates
  anticipating possible impact propagation.

The system is therefore most developed for perception and comprehension, with
only an early version of projection.

## Problem Solving

SAMP models incident diagnosis as a structured problem-solving process:

- The problem space consists of services and dependency relationships.
- Observations provide constraints or evidence.
- Belief updates narrow the search space by increasing suspicion on plausible
  services.
- Hypothesis generation ranks candidate causes.
- Explanations preserve a trace of why a candidate is considered plausible.

This corresponds to rule-based diagnostic reasoning rather than optimization or
machine learning. That is appropriate for the course goal because it keeps the
model aligned with cognitive-science concepts such as mental models,
explanation, and symbolic reasoning.

## Gaps and Limitations

The current prototype is a good starting point, but several gaps remain between
the implementation and richer cognitive-science concepts.

1. Situation awareness levels are implicit.
   The code performs perception, comprehension, and limited projection, but it
   does not label or separate those stages. This makes it harder to discuss the
   model in terms of situation-awareness theory.

2. Belief updates only increase suspicion.
   Human diagnosticians revise beliefs when new evidence contradicts prior
   assumptions. The current model has no decay, inhibition, contradiction, or
   belief revision rule.

3. Observations are simple scalar cues.
   `Observation.severity` is useful, but the model does not yet distinguish cue
   reliability, source, ambiguity, recency, or salience.

4. Mental representations are mostly environmental.
   The graph models infrastructure structure well, but the prototype does not
   yet represent the diagnostician's goals, attention, prior knowledge,
   uncertainty, or working-memory limits.

5. Hypothesis generation is deterministic but underspecified cognitively.
   The ranking rule is explainable, but the current scoring formula is not yet
   connected to a named cognitive mechanism such as spreading activation,
   means-ends analysis, recognition-primed decision making, or Bayesian belief
   revision.

6. Projection is shallow.
   Downstream propagation hints at future impact, but the system does not
   explicitly estimate likely future states or compare projected outcomes.

7. Explanations are evidence logs, not full cognitive explanations.
   The current explanation strings show which rules fired, but they do not yet
   distinguish observations, inferred causes, assumptions, uncertainty, and
   alternative explanations.

## Recommended Incremental Improvements

The system should not be rewritten. The current architecture is clear and
useful. Small additions can make the cognitive-science framing much stronger.

1. Add explicit situation-awareness stage labels.
   Keep the existing files, but document or tag each step as perception,
   comprehension, or projection. A lightweight `stage` field in explanation
   entries would make the model easier to analyze.

2. Replace evidence strings with a small typed evidence object.
   Instead of storing only strings in `BeliefState.evidence`, introduce an
   `Evidence` dataclass with fields such as `stage`, `source_service`,
   `target_service`, `rule`, and `description`. This would preserve
   explainability without changing the core algorithm.

3. Add cue reliability and recency.
   Extend `Observation` with optional `reliability` or `source` fields. Belief
   updates could weight high-confidence observations more strongly than weak or
   ambiguous ones.

4. Add a simple contradiction rule.
   Introduce one rule that can reduce suspicion, such as a normal availability
   observation decreasing suspicion for a service. This would make the belief
   state more cognitively realistic.

5. Make projection explicit.
   Add a small method such as `project_impacts(service_id)` that returns likely
   affected downstream services. This would clarify the projection component of
   situation awareness without changing hypothesis generation.

6. Document the cognitive interpretation of each rule.
   In `docs/architecture.md` or a new methods note, connect each rule to a
   cognitive idea: cue perception, spreading activation through a mental model,
   belief update, and hypothesis ranking.

7. Add scenario variants.
   Add one scenario where the apparent symptom is downstream and one where
   contradictory evidence changes the top hypothesis. This would support a
   stronger project report and make evaluation more meaningful.

## Summary

SAMP already embodies the core idea of a CRUM-style cognitive model: explicit
representations are transformed by explicit computational rules. Its service
dependency graph, observations, belief state, and hypotheses map naturally onto
mental representations, situation awareness, and diagnostic problem solving.

The main opportunity is not architectural restructuring. The next step is to
make the cognitive interpretation more explicit: label situation-awareness
stages, enrich evidence records, add limited belief revision, and clarify
projection. These changes would strengthen the research prototype while keeping
the current implementation small, transparent, and appropriate for CS6795.

## Implementation Note

The highest-priority incremental improvements from this review have now been
implemented without changing the prototype into a production RCA system:

- `SituationAwarenessState` explicitly groups perceived observations,
  comprehension through the belief state, and projected downstream impacts.
- `SituationAwarenessState.perceive()`, `.comprehend()`, and `.project()` make
  the situation-awareness stages explicit while preserving `.observe()` as the
  full-cycle method.
- `Evidence` records provide typed cognitive traces while `BeliefState.explain()`
  still returns strings for backward compatibility.
- A simple contradiction rule lowers suspicion when a normal availability cue is
  observed.
- `project_impacts()` makes the projection component of situation awareness
  explicit through downstream dependency traversal.
