from dependency_graph import DependencyGraph
from observation import Observation, ObservationType
from service import Service
from situation_awareness import SituationAwarenessState


def test_situation_awareness_state_tracks_observations_and_projection() -> None:
    graph = DependencyGraph(
        [
            Service("database", "Database"),
            Service("api", "API", dependencies=("database",)),
            Service("web", "Web", dependencies=("api",)),
        ]
    )
    state = SituationAwarenessState(graph)
    observation = Observation(
        service_id="database",
        observation_type=ObservationType.SATURATION,
        severity=0.6,
        message="Database CPU is saturated.",
        timestamp=1.0,
    )

    state.observe(observation)

    assert state.observations == [observation]
    assert state.projections["database"] == ["api", "web"]
    assert state.belief_state is not None
    assert state.belief_state.suspicion["database"] == 0.6


def test_situation_awareness_state_exposes_cognitive_stage_methods() -> None:
    graph = DependencyGraph(
        [
            Service("database", "Database"),
            Service("api", "API", dependencies=("database",)),
        ]
    )
    state = SituationAwarenessState(graph)
    observation = Observation(
        service_id="api",
        observation_type=ObservationType.LATENCY,
        severity=0.5,
        message="API latency is elevated.",
        timestamp=1.0,
    )

    perceived = state.perceive(observation)
    comprehended = state.comprehend(perceived)
    projected = state.project("database")

    assert state.observations == [observation]
    assert comprehended.suspicion["api"] == 0.5
    assert projected == ["api"]
    assert state.project_impacts("database") == ["api"]
