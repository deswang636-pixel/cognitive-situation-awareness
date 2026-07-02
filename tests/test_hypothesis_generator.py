from belief_state import BeliefState
from dependency_graph import DependencyGraph
from hypothesis_generator import HypothesisGenerator
from observation import Observation, ObservationType
from service import Service


def test_hypothesis_generator_ranks_explainable_root_causes() -> None:
    graph = DependencyGraph(
        [
            Service("database", "Database", criticality=1.5),
            Service("api", "API", dependencies=("database",)),
        ]
    )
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

    hypotheses = HypothesisGenerator(graph).generate(beliefs)

    assert hypotheses[0].service_id == "database"
    assert "upstream dependency" in hypotheses[0].explanation
