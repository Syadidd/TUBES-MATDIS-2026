import statistics
import time

from algoritma.welsh_powell import welsh_powell, welsh_powell_trace
from graph_data import edges, node_names, nodes
from validate import count_colors, find_conflicts, is_valid_coloring

REPEAT = 5000
ROUNDS = 5


def main() -> None:
    print("=== WELSH-POWELL - Decision-Based Cat Rescue Graph ===")
    print(f"Node: {len(nodes)} | Edge: {len(edges)} (arah edge diabaikan)\n")

    coloring, steps = welsh_powell_trace(nodes, edges)

    print("Jejak langkah (urut derajat terbesar -> terkecil, per putaran warna):")
    header = f"{'Lgk':>3}  {'Node':<5} {'Deg':>3}  {'WarnaTetangga':<14} {'Warna':>5}  Alasan"
    print(header)
    print("-" * len(header))
    for s in steps:
        print(
            f"{s['step']:>3}  {s['node']:<5} {s['degree']:>3}  "
            f"{str(s['neighbor_colors']):<14} {s['color']:>5}  {s['reason']}"
        )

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

    putaran = []
    for _ in range(ROUNDS):
        t0 = time.perf_counter()
        for _ in range(REPEAT):
            welsh_powell(nodes, edges)
        putaran.append((time.perf_counter() - t0) / REPEAT * 1e6)
    print(
        f"Waktu eksekusi     : {statistics.median(putaran):.1f} mikrodetik "
        f"(median {ROUNDS} putaran x {REPEAT} kali jalan, tanpa trace)"
    )


if __name__ == "__main__":
    main()