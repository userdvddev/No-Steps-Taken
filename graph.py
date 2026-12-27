import heapq
import json
from dataclasses import dataclass, field
from pathlib import Path


# nodes = buildings, edges = walkways
@dataclass
class Node:
    #A campus building or landmark and whether its entrance is step-free.
    building: str
    step_free: bool


@dataclass
class Edge:
    #A walkway connecting two buildings with travel time and terrain attributes.
    from_node: str
    to_node: str
    time: int
    step_free: bool
    steep_slope: bool
    flatness: bool


@dataclass
class RouteResult:
    #Result returned by Dijkstra / find_route.

    found: bool
    path: list[str] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    total_time: int = 0
    needs_help: bool = False
    help_buildings: list[str] = field(default_factory=list)
    help_edges: list[Edge] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class Graph:
    #Undirected, weighted adjacency-list graph for campus wheelchair routing.   
    def __init__(self, json_path: str | Path | None = None) -> None:
        self.nodes: dict[str, Node] = {}
        self.edges: dict[str, list[Edge]] = {}
        self.unique_edges: list[Edge] = []
        if json_path is not None:
            self.load(json_path)

    #Add a building node and initialize its adjacency list.
    def add_node(self, building: str, step_free: bool) -> None:
        self.nodes[building] = Node(building=building, step_free=bool(step_free))
        self.edges.setdefault(building, [])

    #Add an undirected walkway between two existing buildings.
    def add_edge(
        self,
        from_node: str,
        to_node: str,
        time: int,
        step_free: bool,
        steep_slope: bool,
        flatness: bool,
    ) -> None:

        if from_node not in self.nodes or to_node not in self.nodes:
            raise ValueError(f"Both endpoints must exist before adding edge: {from_node!r} -> {to_node!r}")
        if time < 0:
            raise ValueError(f"Travel time must be non-negative, got {time!r}")

        forward = Edge(from_node, to_node, int(time), bool(step_free), bool(steep_slope), bool(flatness))
        reverse = Edge(to_node, from_node, int(time), bool(step_free), bool(steep_slope), bool(flatness))

        self.edges[from_node].append(forward)
        if from_node != to_node:
            self.edges[to_node].append(reverse)
        self.unique_edges.append(forward)

    #Load buildings and undirected walkways from a JSON file.
    def load(self, json_path: str | Path) -> None:
        with Path(json_path).open("r", encoding="utf-8") as file:
            data = json.load(file)

        self.nodes.clear()
        self.edges.clear()
        self.unique_edges.clear()

        for name, info in data["nodes"].items():
            self.add_node(name, info.get("step_free", True))

        for item in data["edges"]:
            self.add_edge(
                from_node=item["from"],
                to_node=item["to"],
                time=item["time"],
                step_free=item.get("step_free", True),
                steep_slope=item.get("steep_slope", False),
                flatness=item.get("flatness", False),
            )
        
    #Return all building names in map order.
    def get_buildings(self) -> list[str]:
        return list(self.nodes.keys())

    #Return each undirected walkway once for display and tables.
    def get_unique_edges(self) -> list[Edge]:

        return list(self.unique_edges)


    #Check whether a walkway passes the active UI filter checkboxes.
    @staticmethod
    def edge_allowed(
        edge: Edge,
        *,
        absolute_path: bool = False,
        require_step_free: bool = True,
        avoid_steep_slope: bool = True,
        require_flatness: bool = False,
    ) -> bool:
        
        if absolute_path:
            return True
        if require_step_free and not edge.step_free:
            return False
        if avoid_steep_slope and edge.steep_slope:
            return False
        if require_flatness and not edge.flatness:
            return False
        return True

    #Collect plain-language notices for endpoints and non-accessible segments.
    def _route_warnings(self, start: str, end: str, edges: list[Edge]) -> list[str]:
        
        warnings: list[str] = []
        if not self.nodes[start].step_free:
            warnings.append(f"{start} entrance may have steps.")
        if end != start and not self.nodes[end].step_free:
            warnings.append(f"{end} entrance may have steps.")
        for edge in edges:
            if not edge.step_free:
                warnings.append(f"Path from {edge.from_node} to {edge.to_node} has steps.")
            if edge.steep_slope:
                warnings.append(f"Path from {edge.from_node} to {edge.to_node} has a steep slope.")
        return warnings

    #Find the fastest valid path from start to end using Dijkstra's algorithm.
    def dijkstra(
        self,
        start: str,
        end: str,
        *,
        absolute_path: bool = False,
        require_step_free: bool = True,
        avoid_steep_slope: bool = True,
        require_flatness: bool = False,
    ) -> RouteResult:
        if start not in self.nodes or end not in self.nodes:
            raise ValueError(f"Unknown start or end building: {start!r} -> {end!r}")

        if start == end:
            return RouteResult(
                found=True,
                path=[start],
                edges=[],
                total_time=0,
                warnings=self._route_warnings(start, end, []),
            )

        # Standard Dijkstra setup: track shortest known time, previous edge, and visited nodes.
        dist: dict[str, float] = {node: float("inf") for node in self.nodes}
        parent_edge: dict[str, Edge] = {}
        visited: set[str] = set()

        dist[start] = 0
        pq: list[tuple[int, str]] = [(0, start)]

        while pq:
            current_time, current_node = heapq.heappop(pq)
            if current_time != dist[current_node]:
                continue
            if current_node in visited:
                continue
            visited.add(current_node)

            if current_node == end:
                break

            for edge in self.edges[current_node]:
                neighbor = edge.to_node
                if neighbor in visited:
                    continue
                if not self.edge_allowed(
                    edge,
                    absolute_path=absolute_path,
                    require_step_free=require_step_free,
                    avoid_steep_slope=avoid_steep_slope,
                    require_flatness=require_flatness,
                ):
                    continue

                new_time = current_time + edge.time
                if new_time < dist[neighbor]:
                    dist[neighbor] = new_time
                    parent_edge[neighbor] = edge
                    heapq.heappush(pq, (new_time, neighbor))

        if dist[end] == float("inf"):
            return RouteResult(found=False)

        # Reconstruct the path backwards from destination to start.
        path: list[str] = [end]
        route_edges: list[Edge] = []
        curr = end
        while curr != start:
            edge = parent_edge[curr]
            route_edges.append(edge)
            curr = edge.from_node
            path.append(curr)

        path.reverse()
        route_edges.reverse()

        return RouteResult(
            found=True,
            path=path,
            edges=route_edges,
            total_time=int(dist[end]),
            warnings=self._route_warnings(start, end, route_edges),
        )

    def find_route(
        self,
        start: str,
        end: str,
        *,
        absolute_path: bool = False,
        require_step_free: bool = True,
        avoid_steep_slope: bool = True,
        require_flatness: bool = False,
    ) -> RouteResult:

        #Two-pass route finder:
        #Tries finding a route using all active constraints.
        #If no step-free route exists, retry allowing steps and flag where help is needed.

        result = self.dijkstra(
            start,
            end,
            absolute_path=absolute_path,
            require_step_free=require_step_free,
            avoid_steep_slope=avoid_steep_slope,
            require_flatness=require_flatness,
        )
        if result.found:
            return result

        if require_step_free and not absolute_path:
            fallback = self.dijkstra(
                start,
                end,
                absolute_path=False,
                require_step_free=False,
                avoid_steep_slope=avoid_steep_slope,
                require_flatness=require_flatness,
            )
            if fallback.found:
                fallback.needs_help = True
                fallback.help_edges = [e for e in fallback.edges if not e.step_free]
                fallback.help_buildings = [
                    b for b in dict.fromkeys(fallback.path) if not self.nodes[b].step_free
                ]
                return fallback

        return RouteResult(found=False)


CampusGraph = Graph
