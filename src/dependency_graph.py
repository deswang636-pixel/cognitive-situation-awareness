"""NetworkX-backed service dependency graph."""

from collections.abc import Iterable

import networkx as nx

from service import Service


class DependencyGraph:
    """Represent service dependencies for incident reasoning.

    Edges point from dependency to dependent service. For example, if
    ``checkout`` depends on ``payments``, the graph contains
    ``payments -> checkout``.
    """

    def __init__(self, services: Iterable[Service]) -> None:
        self._services = {service.service_id: service for service in services}
        self._graph = nx.DiGraph()
        self._build_graph()

    @property
    def services(self) -> dict[str, Service]:
        """Return services keyed by identifier."""
        return dict(self._services)

    def dependencies_of(self, service_id: str) -> set[str]:
        """Return direct dependencies for a service."""
        self._require_service(service_id)
        return set(self._graph.predecessors(service_id))

    def dependents_of(self, service_id: str) -> set[str]:
        """Return direct services that depend on a service."""
        self._require_service(service_id)
        return set(self._graph.successors(service_id))

    def upstream_dependencies(self, service_id: str) -> set[str]:
        """Return all transitive upstream dependencies for a service."""
        self._require_service(service_id)
        return nx.ancestors(self._graph, service_id)

    def downstream_dependents(self, service_id: str) -> set[str]:
        """Return all transitive downstream dependents for a service."""
        self._require_service(service_id)
        return nx.descendants(self._graph, service_id)

    def service(self, service_id: str) -> Service:
        """Return one service by identifier."""
        self._require_service(service_id)
        return self._services[service_id]

    def _build_graph(self) -> None:
        for service in self._services.values():
            self._graph.add_node(service.service_id)

        for service in self._services.values():
            for dependency_id in service.dependencies:
                if dependency_id not in self._services:
                    msg = f"unknown dependency '{dependency_id}' for '{service.service_id}'"
                    raise ValueError(msg)
                self._graph.add_edge(dependency_id, service.service_id)

        if not nx.is_directed_acyclic_graph(self._graph):
            raise ValueError("service dependency graph must be acyclic")

    def _require_service(self, service_id: str) -> None:
        if service_id not in self._services:
            raise KeyError(f"unknown service '{service_id}'")
