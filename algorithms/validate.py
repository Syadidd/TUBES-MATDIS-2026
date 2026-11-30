from typing import Dict, Hashable, Iterable, List, Tuple

Node = Hashable
Edge = Tuple[Node, Node]


def find_conflicts(edges: Iterable[Edge], coloring: Dict[Node, int]) -> List[Edge]:
    return [(u, v) for u, v in edges if coloring.get(u) == coloring.get(v)]


def is_valid_coloring(
    nodes: Iterable[Node], edges: Iterable[Edge], coloring: Dict[Node, int]
) -> bool:
    nodes = list(nodes)
    edges = list(edges)
    if any(not isinstance(coloring.get(n), int) for n in nodes):
        return False
    return not find_conflicts(edges, coloring)


def count_colors(coloring: Dict[Node, int]) -> int:
    return len(set(coloring.values()))
