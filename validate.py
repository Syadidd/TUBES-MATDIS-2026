from typing import Dict, Hashable, Iterable, List, Tuple

Node = Hashable
Edge = Tuple[Node, Node]


def find_conflicts(edges: Iterable[Edge], coloring: Dict[Node, int]) -> List[Edge]:
    """Daftar edge yang kedua ujungnya bewarna sama (kosong = tidak ada konflik).
    Arah edge diabaikan. Self-loop selalu dianggap konflik."""
    return [(u, v) for u, v in edges if coloring.get(u) == coloring.get(v)]


def is_valid_coloring(
    nodes: Iterable[Node], edges: Iterable[Edge], coloring: Dict[Node, int]
) -> bool:
    """True jika setiap node punya warna (int) dan tidak ada edge konflik."""
    nodes = list(nodes)
    edges = list(edges)
    if any(not isinstance(coloring.get(n), int) for n in nodes):
        return False
    return not find_conflicts(edges, coloring)


def count_colors(coloring: Dict[Node, int]) -> int:
    """Jumlah warna berbeda yang dipakai."""
    return len(set(coloring.values()))
