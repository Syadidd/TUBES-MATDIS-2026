import time

from algoritma.greedy import greedy_coloring, greedy_trace
from graph_data import edges, node_names, nodes
from validate import count_colors, find_conflicts, is_valid_coloring

REPEAT = 5000


def main() -> None:
    print("=== GREEDY - Decision-Based Cat Rescue Graph ===")
    print(f"Node: {len(nodes)} | Edge: {len(edges)} (arah edge diabaikan)\n")

    coloring, steps = greedy_trace(nodes, edges)

    print("Jejak langkah (urutan N1..N25):")
    header = f"{'Lgk':>3}  {'Node':<5} {'Deg':>3}  {'WarnaTetangga':<14} {'Warna':>5}"
    print(header)
    print("-" * len(header))
    for s in steps:
        print(f"{s['step']:>3}  {s['node']:<5} {s['degree']:>3}  {str(s['neighbor_colors']):<14} {s['color']:>5}")

    print("\nHasil warna per node:")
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
        greedy_coloring(nodes, edges)
    mean_us = (time.perf_counter() - t0) / REPEAT * 1e6
    print(f"Waktu eksekusi     : {mean_us:.1f} mikrodetik (rata-rata {REPEAT} kali jalan, tanpa trace)")

    print("\nSensitivitas terhadap urutan node:")
    for label in ("input", "degree"):
        print(f"  urutan {label:<7}: {count_colors(greedy_coloring(nodes, edges, order=label))} warna")


if __name__ == "__main__":
    main()