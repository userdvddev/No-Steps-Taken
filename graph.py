import heapq
from dataclasses import dataclass
import json

#nodes = buildings, edges = paths
@dataclass
class Node:
    building: str
    step_free: bool

@dataclass
class Edge:
    from_node: str
    to_node: str
    time: int
    step_free: bool
    steep_slope: bool
    flatness: bool


class Graph:
    def __init__(self) -> None:
        self.Nodes: dict[str, Node] = {}
        self.AdjList:  dict[str, list[Edge]] = {}

    def load(self, path: str) -> None:
        with open(path, "r") as file:
            data = json.load(file)

        for name, info in data["nodes"].items(): #loads in all the nodes
            self.Nodes[name] = Node(name, info["step_free"])
            self.AdjList[name] = [] # every time we go through a node, we create an empty list for its edges

        for name in data["edges"]: # loads in all the edges 
            self.AdjList[name["from"]].append(Edge(name["from"], name["to"], name["time"], name["step_free"], name["steep_slope"], name["flatness"]))
            self.AdjList[name["to"]].append(Edge(name["to"], name["from"], name["time"], name["step_free"], name["steep_slope"], name["flatness"]))
        

    def dijkstra(self, start: str, end: str, step_free: bool = False, steep_slope: bool = False, flatness: bool = False) -> tuple[list[str],int,int]: #returns list of nodes in path, total time, number of edges
        if start not in self.Nodes or end not in self.Nodes:
            return [], 0, 0

        if step_free and not self.Nodes[start].step_free:
            return [], 0, 0
        
        dist = {}
        parent = {}
        edge_count = {}
        visited = set()

        for node in self.Nodes: # priming the nodes with infinite distance, no parent, and 0 edges
            dist[node] = float("inf")
            parent[node] = None
            edge_count[node] = 0

        dist[start] = 0

        prio_queue = []
        heapq.heappush(prio_queue, (0, start))

        while len(prio_queue) > 0: # looking at the node with the smallest distance from the start
            current_time, current_node = heapq.heappop(prio_queue)

            if current_node in visited:
                continue
            visited.add(current_node)

            if current_node == end: # found the node we were looking for, so we can stop searching
                break

            edges = self.AdjList[current_node]
            for i in range(len(edges)): # iterating through all the edges of the current node
                edge = edges[i]
                neighbor = edge.to_node

                if neighbor in visited:
                    continue

                if step_free == True:
                    if edge.step_free == False or self.Nodes[neighbor].step_free == False:
                        continue

                if flatness == True:
                    if edge.flatness == False:
                        continue

                if steep_slope == False:
                    if edge.steep_slope == True:
                        continue

                new_time = current_time + edge.time

                if new_time < dist[neighbor]: # if the new time is less than the current distance to the neighbor, we update the distance, parent, and edge count
                    dist[neighbor] = new_time
                    parent[neighbor] = current_node
                    edge_count[neighbor] = edge_count[current_node] + 1
                    heapq.heappush(prio_queue, (new_time, neighbor))

        if dist[end] == float("inf"): # if end is still infinite, we never found a valid way there
            return [], 0, 0

        path = []
        curr = end
        while curr is not None:
            path.append(curr)
            curr = parent[curr]
        path.reverse()

        return path, dist[end], edge_count[end]

    def find_route(self, start: str, end: str, step_free: bool = False, steep_slope: bool = False, flatness: bool = False) -> tuple[list[str], int, int, bool, list[str], list[tuple[str, str]]]:
        # returns:(path, total_time, edge_count, needs_help, help_buildings, help_edges)

        help_buildings = []
        help_edges = []

        # finding the path with the given constraints
        path, total_time, edges = self.dijkstra(start, end, step_free, steep_slope, flatness)

        if len(path) > 0:
            return path, total_time, edges, False, help_buildings, help_edges

        # does path exist if we ignore step_free constraint? (Pass 2)
        if step_free == True:
            path, total_time, edges = self.dijkstra(start, end, False, steep_slope, flatness)

            if len(path) > 0:
                # find buildings that are not step-free along the path
                for i in range(len(path)):
                    building_name = path[i]
                    if self.Nodes[building_name].step_free == False:
                        help_buildings.append(building_name)

                # find edges that are not step-free along the path
                for i in range(len(path) - 1):
                    u = path[i]
                    v = path[i + 1]

                    adj_edges = self.AdjList[u]
                    for j in range(len(adj_edges)):
                        if adj_edges[j].to_node == v:
                            if adj_edges[j].step_free == False:
                                help_edges.append((u, v))
                            break

                return path, total_time, edges, True, help_buildings, help_edges

        # can't find a path even if we ignore step_free constraint (Pass 3)
        return [], 0, 0, False, [], []    

if __name__ == "__main__":
    g = Graph()
    g.load("campus_data.json")