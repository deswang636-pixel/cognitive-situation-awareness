# SAMP Design Notes

## Purpose

SAMP investigates how a computational model can represent and update situation
awareness during incident diagnosis using cognitive representations.

## Modeling Commitments

- The model represents services and dependencies as a directed graph.
- The belief state stores current suspicion scores and evidence.
- Observations update beliefs through explicit rules.
- Hypotheses are generated without machine learning.
- Explanations are first-class outputs, not an afterthought.

## Open Questions

- Which cognitive theory of situation awareness should guide the update rules?
- How should conflicting observations reduce or reshape beliefs?
- What evaluation metric best compares model hypotheses to a human diagnosis?

## Design Rationale

Several design decisions were made to keep the prototype aligned with cognitive science rather than software engineering goals.

First, the prototype uses explicit symbolic representations instead of machine learning models. This allows every belief update and hypothesis to be inspected and explained, consistent with the Computational-Representational Understanding of Mind (CRUM).

Second, the prototype uses simplified Kubernetes/Istio incident scenarios. The purpose is not to simulate every operational detail but to provide representative situations in which cognitive representations can be evaluated.

Finally, the reasoning engine is intentionally rule-based. Although more sophisticated statistical or learning-based approaches are possible, rule-based reasoning provides greater transparency and makes it easier to relate computational behavior to cognitive science theories.

## Current Limitations

SAMP is intentionally simplified.

The prototype models situation awareness using static service dependencies and rule-based belief updates. It does not model dynamic infrastructure changes, uncertainty in topology knowledge, or learning from previous incidents.

These simplifications are intentional because the project focuses on understanding cognitive representations rather than maximizing diagnostic accuracy.