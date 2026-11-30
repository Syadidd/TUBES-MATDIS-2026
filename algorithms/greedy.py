from typing import Dict, Hashable, Iterable, List, Optional, Sequence, Tuple, Union

Node = Hashable
Edge = Tuple[Node, Node]
Order = Union[None, str, Sequence[Node]]


def _build_adjacency(
    nodes: Iterable[Node], edges: Iterable[Edge]
) -> Tuple[List[Node], Dict[Node, set]]:
    """Validasi input dan bangun adjacency list tak berarah."""
    node_list = list(nodes)
    if len(set(node_list)) != len(node_list):
        raise ValueError("Daftar nodes mengandung node duplikat.")

    adjacency: Dict[Node, set] = {n: set() for n in node_list}
    for edge in edges:
        u, v = edge
        if u not in adjacency or v not in adjacency:
            raise ValueError(f"Edge {edge} menyebut node yang tidak ada di daftar nodes.")
        if u == v:
            raise ValueError(
                f"Self-loop pada node {u!r}: graf dengan self-loop tidak dapat diwarnai."
            )
        adjacency[u].add(v)  # set -> edge duplikat / terbalik otomatis menyatu
        adjacency[v].add(u)
    return node_list, adjacency


def _resolve_order(
    node_list: List[Node], adjacency: Dict[Node, set], order: Order
) -> List[Node]:
    """None/'input' = urutan daftar nodes; 'degree' = derajat terbesar dulu
    (seri -> urutan input); atau daftar node eksplisit (harus permutasi dari nodes)."""
    if order is None or order == "input":
        return list(node_list)
    if order == "degree":
        position = {n: i for i, n in enumerate(node_list)}
        return sorted(node_list, key=lambda n: (-len(adjacency[n]), position[n]))
    if isinstance(order, str):
        raise ValueError(f"order {order!r} tidak dikenal (pakai None, 'input', 'degree', atau daftar node).")
    explicit = list(order)
    if len(explicit) != len(node_list) or set(explicit) != set(node_list):
        raise ValueError("order eksplisit harus berisi tepat semua node, masing-masing sekali.")
    return explicit


def greedy_trace(
    nodes: Sequence[Node], edges: Iterable[Edge], order: Order = None
) -> Tuple[Dict[Node, int], List[dict]]:
    """Greedy coloring + jejak tiap langkah.

    Setiap node (sesuai urutan) diberi warna terkecil (0, 1, 2, ...) yang belum
    dipakai tetangganya yang sudah berwarna.
    """
    node_list, adjacency = _build_adjacency(nodes, edges)
    sequence = _resolve_order(node_list, adjacency, order)

    colors: Dict[Node, int] = {}
    steps: List[dict] = []

    for node in sequence:
        neighbor_colors = sorted({colors[m] for m in adjacency[node] if m in colors})
        color = 0
        while color in neighbor_colors:
            color += 1
        colors[node] = color
        steps.append(
            {
                "step": len(steps) + 1,
                "node": node,
                "degree": len(adjacency[node]),
                "neighbor_colors": neighbor_colors,
                "color": color,
                "colors_used": len(set(colors.values())),
                "reason": (
                    f"warna tetangga {neighbor_colors}; warna terkecil yang belum dipakai = {color}"
                ),
            }
        )

    return {n: colors[n] for n in node_list}, steps


def greedy_coloring(
    nodes: Sequence[Node], edges: Iterable[Edge], order: Order = None
) -> Dict[Node, int]:
    """Pewarnaan Greedy. Kontrak tim: greedy_coloring(nodes, edges) -> {node: warna}."""
    coloring, _ = greedy_trace(nodes, edges, order)
    return coloring