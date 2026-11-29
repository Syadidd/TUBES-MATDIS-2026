"""
Algoritma Welsh-Powell untuk Graph Coloring.

Langkah algoritma:
1. Hitung derajat (degree) setiap node.
2. Urutkan semua node berdasarkan derajat terbesar ke terkecil
   (jika derajat sama/seri, pertahankan urutan input).
3. Mulai dari warna 0, telusuri daftar node yang sudah terurut:
   - Warnai setiap node yang belum memiliki warna dan tidak bertetangga
     dengan node lain yang sudah diberi warna aktif saat ini.
4. Lanjut ke warna berikutnya (1, 2, ...) dan ulangi langkah 3 hingga
   seluruh node terwarnai.

welsh_powell()       : fungsi inti sesuai kontrak tim -> {node: warna}
welsh_powell_trace() : fungsi + jejak langkah pewarnaan untuk analisis/laporan
"""

from typing import Dict, Hashable, Iterable, List, Sequence, Tuple

Node = Hashable
Edge = Tuple[Node, Node]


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
        adjacency[u].add(v)
        adjacency[v].add(u)
    return node_list, adjacency


def _sort_by_degree(
    node_list: List[Node], adjacency: Dict[Node, set]
) -> List[Node]:
    """Urutkan node dari derajat terbesar ke terkecil (seri -> urutan input)."""
    position = {n: i for i, n in enumerate(node_list)}
    return sorted(node_list, key=lambda n: (-len(adjacency[n]), position[n]))


def welsh_powell_trace(
    nodes: Sequence[Node], edges: Iterable[Edge]
) -> Tuple[Dict[Node, int], List[dict]]:
    """Welsh-Powell coloring + jejak tiap langkah pewarnaan."""
    node_list, adjacency = _build_adjacency(nodes, edges)
    sorted_nodes = _sort_by_degree(node_list, adjacency)

    colors: Dict[Node, int] = {}
    steps: List[dict] = []
    current_color = 0

    while len(colors) < len(sorted_nodes):
        colored_in_round: List[Node] = []

        for node in sorted_nodes:
            if node in colors:
                continue

            # Cek apakah ada tetangga yang sudah memakai current_color
            has_same_color_neighbor = any(
                colors.get(neighbor) == current_color for neighbor in adjacency[node]
            )

            if not has_same_color_neighbor:
                colors[node] = current_color
                colored_in_round.append(node)

                neighbor_colors = sorted(
                    {colors[m] for m in adjacency[node] if m in colors}
                )
                steps.append(
                    {
                        "step": len(steps) + 1,
                        "node": node,
                        "degree": len(adjacency[node]),
                        "color": current_color,
                        "neighbor_colors": neighbor_colors,
                        "colors_used": current_color + 1,
                        "reason": (
                            f"derajat {len(adjacency[node])}; tidak bertetangga dengan "
                            f"node berwarna {current_color} -> diberi warna {current_color}"
                        ),
                    }
                )

        current_color += 1

    return {n: colors[n] for n in node_list}, steps


def welsh_powell(
    nodes: Sequence[Node], edges: Iterable[Edge]
) -> Dict[Node, int]:
    """Pewarnaan Welsh-Powell. Kontrak tim: welsh_powell(nodes, edges) -> {node: warna}."""
    coloring, _ = welsh_powell_trace(nodes, edges)
    return coloring