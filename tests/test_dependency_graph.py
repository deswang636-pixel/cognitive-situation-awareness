from dependency_graph import DependencyGraph
from service import Service


def test_dependency_graph_tracks_upstream_and_downstream_services() -> None:
    graph = DependencyGraph(
        [
            Service("database", "Database"),
            Service("api", "API", dependencies=("database",)),
            Service("web", "Web", dependencies=("api",)),
        ]
    )

    assert graph.dependencies_of("api") == {"database"}
    assert graph.upstream_dependencies("web") == {"api", "database"}
    assert graph.downstream_dependents("database") == {"api", "web"}
