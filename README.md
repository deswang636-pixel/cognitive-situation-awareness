# Situation Awareness Modeling Prototype (SAMP)

SAMP is a proof-of-concept computational model developed for Georgia Tech's CS6795 (Cognitive Science).

Rather than building a production root cause analysis system, SAMP investigates how cognitive science concepts can be translated into computational representations for infrastructure incident diagnosis.

This repository also contains a Quart/PostgreSQL attendance and RSVP management
web application under `src/attendance_app/`. That app is independent from the
cognitive modeling prototype and can be run locally or with Docker Compose.

## Research Question

How can a computational model represent and update situation awareness during incident diagnosis using cognitive representations?

## Research Motivation

Modern cloud-native systems often contain hundreds of interconnected microservices, making incident diagnosis increasingly difficult. Human operators rarely reason about alerts independently. Instead, they construct and continuously revise internal representations of system relationships as new observations become available.

SAMP models this reasoning process using explicit representations, rule-based belief updates, and explainable hypothesis generation.

## Requirements

- Python 3.12
- NetworkX
- PyYAML
- pytest
- type hints

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run tests:

```powershell
python -m pytest
```

Generate research-report evaluation artifacts:

```powershell
python scripts/run_evaluation.py
```

This writes structured JSON and Markdown summaries to `outputs/evaluations/`.
The `scenarios/` directory includes four report-oriented cases with expected
reasoning traces: database outage, Istio routing failure, network partition,
and bad deployment.

Generate publication-oriented figures:

```powershell
python scripts/generate_figures.py
```

This writes PNG and PDF figures to `docs/figures/` for dependency graphs,
belief-state evolution, hypothesis evolution, and situation-awareness stage
traces.

Generate complete human-readable reasoning traces:

```powershell
python scripts/generate_reasoning_traces.py
```

This writes Markdown traces to `docs/reasoning_traces/`. Each observation is
expanded as observation, belief update, projection, and hypothesis generation.

## Attendance Web App Startup

### Docker Compose

Start PostgreSQL and the Quart app:

```powershell
docker compose up --build
```

The web app is served at `http://localhost:8000`.

The container applies migrations, seeds the default admin, then starts
Hypercorn:

```text
alembic upgrade head
python -m quart --app attendance_app.app:create_app seed
python -m hypercorn attendance_app.asgi:app --bind 0.0.0.0:8000
```

Default seeded admin login:

```text
Email: admin@example.com
Password: admin123
```

Health endpoint:

```text
http://localhost:8000/health
```

### Local SQLite Development

```powershell
$env:PYTHONPATH="src"
$env:DATABASE_URL="sqlite+aiosqlite:///local.db"
python -m quart --app attendance_app.app:create_app init-db
python -m quart --app attendance_app.app:create_app seed
python -m hypercorn attendance_app.asgi:app --bind 127.0.0.1:8000
```

### Local PostgreSQL Development

Set `DATABASE_URL` to an async SQLAlchemy URL, for example:

```text
postgresql+asyncpg://samp:samp@localhost:5432/samp
```

Then run:

```powershell
alembic upgrade head
python -m quart --app attendance_app.app:create_app seed
python -m hypercorn attendance_app.asgi:app --bind 127.0.0.1:8000
```

### Web App Features

- session-based admin and coach authentication
- CSRF protection for forms
- admin coach management
- student CSV import
- class creation, coach assignment, and student enrollment
- session scheduling
- signed RSVP links and RSVP updates
- invitation email generation as notification logs
- coach roster and attendance recording
- attendance history, reports, CSV export
- idempotent reminder generation

## Structure

```text
.
|-- README.md
|-- requirements.txt
|-- pyproject.toml
|-- docs/
|   `-- architecture.md
|-- scenarios/
|   `-- checkout_incident.yaml
|-- src/
|   |-- evidence.py
|   |-- observation.py
|   |-- service.py
|   |-- dependency_graph.py
|   |-- belief_state.py
|   |-- hypothesis_generator.py
|   |-- situation_awareness.py
|   `-- evaluator.py
`-- tests/
    |-- test_belief_state.py
    |-- test_dependency_graph.py
    |-- test_evaluator.py
    `-- test_hypothesis_generator.py
```

## Clean Architecture

The prototype separates responsibilities:

- `observation.py` and `service.py`: domain entities.
- `evidence.py`: typed explanation records tied to situation-awareness stages.
- `dependency_graph.py`: graph abstraction over service relationships.
- `belief_state.py`: mutable cognitive state about suspected service health.
- `situation_awareness.py`: perception, comprehension, and projection state.
- `hypothesis_generator.py`: rule-based diagnosis logic.
- `evaluator.py`: application service that loads scenarios and coordinates the
  update cycle.
- `research_evaluation.py`: research-report artifacts showing observations,
  belief evolution, hypothesis evolution, evidence traces, and projected
  impacts.
- `visualization.py`: matplotlib and NetworkX figures for academic reporting.

## Reasoning Approach

SAMP represents incident diagnosis as an explainable cognitive loop:

1. `SituationAwarenessState.perceive()` records incoming observations.
2. `SituationAwarenessState.comprehend()` updates suspicion scores.
3. Dependency structure propagates suspicion to plausible upstream causes.
4. Contradictory evidence can revise suspicion downward.
5. `SituationAwarenessState.project()` estimates likely downstream impacts.
6. A rule-based generator ranks hypotheses and records explanations.
7. The evaluator returns hypotheses and the current belief state for inspection.
