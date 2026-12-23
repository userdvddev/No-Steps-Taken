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
        self.nodes: dict[str, Node] = {}
        self.edges:  dict[str, list[Edge]] = {}