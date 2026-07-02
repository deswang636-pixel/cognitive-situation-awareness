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
