import time

from dsatur import dsatur, dsatur_trace
from graph_data import edges, node_names, nodes
from validate import count_colors, find_conflicts, is_valid_coloring

REPEAT = 5000  # satu kali jalan hanya mikrodetik -> rata-ratakan banyak pengulangan


def main() -> None:
    print("=== DSATUR - Decision-Based Cat Rescue Graph ===")
    print(f"Node: {len(nodes)} | Edge: {len(edges)} (arah edge diabaikan)\n")

    coloring, steps = dsatur_trace(nodes, edges)

    print("Jejak langkah:")
    header = f"{'Lgk':>3}  {'Node':<5} {'Sat':>3} {'DegU':>4}  {'WarnaTetangga':<14} {'Warna':>5}  Alasan"
    print(header)
    print("-" * len(header))
    for s in steps:
        n = s["node"]
        print(
            f"{s['step']:>3}  {n:<5} {s['saturation'][n]:>3} {s['uncolored_degree'][n]:>4}  "
            f"{str(s['neighbor_colors']):<14} {s['color']:>5}  {s['reason']}"
        )
    print("(Sat = saturation degree, DegU = derajat di subgraf uncolored, saat dipilih)\n")

    print("Hasil warna per node:")
    for n in nodes:
        print(f"  {n:<4} warna {coloring[n]}  - {node_names.get(n, '')}")

    groups = {}
    for n, c in coloring.items():
        groups.setdefault(c, []).append(n)
    print("\nKelompok warna:")
    for c in sorted(groups):
        print(f"  Warna {c}: {', '.join(groups[c])}")

    conflicts = find_conflicts(edges, coloring)
    print(f"\nJumlah warna       : {count_colors(coloring)}")
    print(f"Edge konflik       : {conflicts if conflicts else 'tidak ada'}")
    print(f"Pewarnaan valid    : {is_valid_coloring(nodes, edges, coloring)}")

    t0 = time.perf_counter()
    for _ in range(REPEAT):
        dsatur(nodes, edges)
    mean_us = (time.perf_counter() - t0) / REPEAT * 1e6
    print(f"Waktu eksekusi     : {mean_us:.1f} mikrodetik (rata-rata {REPEAT} kali jalan, tanpa trace)")


if __name__ == "__main__":
    main()
