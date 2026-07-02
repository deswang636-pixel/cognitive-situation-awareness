from belief_state import BeliefState
from dependency_graph import DependencyGraph
from evidence import SituationAwarenessStage
from observation import Observation, ObservationType
from service import Service


def test_belief_state_updates_direct_and_upstream_suspicion() -> None:
    graph = DependencyGraph(
        [
            Service("database", "Database"),
            Service("api", "API", dependencies=("database",)),
        ]
    )
    beliefs = BeliefState(graph)

    beliefs.update(
        Observation(
            service_id="api",
            observation_type=ObservationType.LATENCY,
            severity=0.5,
            message="API latency is elevated.",
            timestamp=1.0,
        )
    )

    assert beliefs.suspicion["api"] == 0.5
    assert beliefs.suspicion["database"] == 0.3
    assert "upstream dependency" in beliefs.explain("database")[0]

    records = beliefs.explain_records("api")
    assert records[0].stage == SituationAwarenessStage.PERCEPTION
    assert records[0].rule == "direct_observation"


def test_belief_state_revises_suspicion_with_contradictory_evidence() -> None:
    graph = DependencyGraph([Service("api", "API")])
    beliefs = BeliefState(graph)
    beliefs.update(
        Observation(
            service_id="api",
            observation_type=ObservationType.ERROR_RATE,
            severity=0.8,
            message="API errors are high.",
            timestamp=1.0,
        )
    )

    beliefs.update(
        Observation(
            service_id="api",
            observation_type=ObservationType.AVAILABILITY,
            severity=0.0,
            message="API health check is normal.",
            timestamp=2.0,
        )
    )

    assert beliefs.suspicion["api"] == 0.3
    assert "contradictory availability" in beliefs.explain("api")[-1]
    assert beliefs.explain_records("api")[-1].delta == -0.5


def test_belief_state_projects_downstream_impacts() -> None:
    graph = DependencyGraph(
        [
            Service("database", "Database"),
            Service("api", "API", dependencies=("database",)),
            Service("web", "Web", dependencies=("api",)),
        ]
    )
    beliefs = BeliefState(graph)

    assert beliefs.project_impacts("database") == ["api", "web"]
