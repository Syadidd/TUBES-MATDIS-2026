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
        adjacency[u].add(v)  # set -> edge duplikat / terbalik otomatis menyatu
        adjacency[v].add(u)
    return node_list, adjacency


def dsatur_trace(
    nodes: Sequence[Node], edges: Iterable[Edge]
) -> Tuple[Dict[Node, int], List[dict]]:
   
    node_list, adjacency = _build_adjacency(nodes, edges)

    colors: Dict[Node, int] = {}
    uncolored: List[Node] = list(node_list)  # urutan input terjaga
    steps: List[dict] = []

    while uncolored:
        saturation = {}
        uncolored_degree = {}
        for n in uncolored:
            saturation[n] = len({colors[m] for m in adjacency[n] if m in colors})
            uncolored_degree[n] = sum(1 for m in adjacency[n] if m not in colors)

        max_sat = max(saturation.values())
        sat_ties = [n for n in uncolored if saturation[n] == max_sat]
        max_deg = max(uncolored_degree[n] for n in sat_ties)
        deg_ties = [n for n in sat_ties if uncolored_degree[n] == max_deg]
        chosen = deg_ties[0]  # paling awal di daftar nodes

        if len(sat_ties) == 1:
            tie_break = "saturation"
            reason = f"saturation tertinggi ({max_sat}), tidak ada yang seri"
        elif len(deg_ties) == 1:
            tie_break = "derajat_uncolored"
            reason = (
                f"seri saturation {max_sat} antara {sat_ties}; "
                f"dipilih derajat uncolored terbesar ({max_deg})"
            )
        else:
            tie_break = "urutan_input"
            reason = (
                f"seri saturation {max_sat} dan derajat uncolored {max_deg} "
                f"antara {deg_ties}; dipilih yang paling awal di daftar nodes"
            )

        neighbor_colors = sorted({colors[m] for m in adjacency[chosen] if m in colors})
        color = 0
        while color in neighbor_colors:
            color += 1

        colors[chosen] = color
        uncolored.remove(chosen)

        steps.append(
            {
                "step": len(steps) + 1,
                "node": chosen,
                "saturation": saturation,
                "uncolored_degree": uncolored_degree,
                "max_saturation": max_sat,
                "saturation_ties": sat_ties,
                "degree_ties": deg_ties,
                "tie_break": tie_break,
                "neighbor_colors": neighbor_colors,
                "color": color,
                "colors_used": len(set(colors.values())),
                "reason": reason,
            }
        )

    return {n: colors[n] for n in node_list}, steps


def dsatur(nodes: Sequence[Node], edges: Iterable[Edge]) -> Dict[Node, int]:
    """Pewarnaan DSATUR. Kontrak tim: dsatur(nodes, edges) -> {node: warna}."""
    coloring, _ = dsatur_trace(nodes, edges)
    return coloring
