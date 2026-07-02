# model_design_improvements.md

This file does **not** replace your existing `model_design.md`.

Instead, it contains only the targeted edits I recommend. Copy these into the
appropriate locations in your existing document.

---

## 1. Move "Scope and Design Constraints"

Immediately after:

```md
## Scope and Design Constraints
```

insert:

```md
SAMP is intended to be a proof-of-concept cognitive science model rather than a
production incident diagnosis system.

The project focuses on modeling how situation awareness develops during
infrastructure incident diagnosis through explicit cognitive representations and
computational procedures. It does not attempt to maximize diagnostic accuracy
or replace existing root cause analysis tools.

To keep the project manageable, the prototype uses simplified Kubernetes and
Istio incident scenarios with rule-based reasoning. This allows the evaluation
to focus on representation evolution, hypothesis refinement, and
explainability, which are the primary research objectives of this project.
```

Remove the duplicated copy that currently appears after the Architecture section.

---

## 2. Improve the Architecture introduction

Replace:

```md
SAMP uses a small layered architecture because the research question depends on
keeping representations and computations distinguishable.
```

with

```md
SAMP uses a small layered architecture because the research question depends on
keeping representations and computations distinguishable.

This separation follows the Computational-Representational Understanding of Mind
(CRUM), where cognition is modeled as computational procedures operating over
explicit internal representations. Rather than combining all reasoning into a
single component, SAMP exposes each representational stage so that the
cognitive process remains observable and explainable.
```

---

## 3. Improve "Graph as a Mental Model"

Replace the first paragraph with:

```md
The dependency graph is included not simply because infrastructure systems are
naturally graph-structured, but because experienced operators often reason
about service dependencies through an internal mental model of those
relationships. When failures occur, symptoms observed in one service are
interpreted in the context of connected services rather than in isolation.

This allows the prototype to represent an important cognitive principle:
observations become meaningful only when interpreted through structured prior
knowledge.
```

---

## 4. Improve "Belief State as Working Interpretation"

Append this paragraph after the bullet list:

```md
Although simplified, this representation captures an important cognitive idea:
beliefs evolve incrementally as additional observations become available rather
than being reconstructed from scratch after every new event. This gradual
refinement mirrors how operators continuously update their understanding of an
incident as new evidence arrives.
```

---

## 5. Improve "Evidence as Explanation"

Replace the opening paragraph with:

```md
The evidence trace is a core component of the cognitive model rather than
simply an implementation detail for debugging or visualization. Experienced
operators can usually explain which observations caused them to revise their
understanding of a system. SAMP preserves this reasoning process by recording
each inference as structured evidence.
```

---

## 6. Add one Tradeoff

Append this bullet:

```md
- Research clarity over implementation complexity:
  The prototype intentionally favors a compact architecture that makes
  cognitive concepts easy to interpret rather than implementing every aspect of
  real-world incident response.
```

---

## 7. Add one Limitation

Append this bullet:

```md
- The model has not been evaluated against human reasoning data.
  Consequently, its cognitive fidelity is argued conceptually rather than
  empirically.
```

---

## 8. Improve the Future Work ending

Replace the last paragraph with:

```md
Another interesting direction would be to compare the prototype with human
operators through user studies. Such studies could evaluate whether the
reasoning process produced by the model resembles how experienced site
reliability engineers develop and revise situation awareness during real
incidents.

More broadly, future work could investigate whether explicit computational
representations of situation awareness can serve as useful cognitive models in
other operational domains, such as robotics, healthcare, or emergency
response.

Ultimately, the goal of this project is not to replace human reasoning during
incident response, but to better understand how cognitive representations
contribute to situation awareness in complex operational environments.
```

---

## Optional Recommendation

I recommend keeping **either** the Cognitive Science Mapping table **or** the
detailed bullet list that follows it, but not both. They communicate almost the
same information. If you keep both, consider shortening the bullets to avoid
repetition.
