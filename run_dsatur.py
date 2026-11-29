import random
import statistics
import time

from algoritma.dsatur import dsatur, dsatur_trace
from graph_data import edges, node_names, nodes
from validate import count_colors, find_conflicts, is_valid_coloring

REPEAT = 5000   # satu kali jalan hanya mikrodetik -> ratakan banyak pengulangan
ROUNDS = 5      # median beberapa putaran agar tidak terpengaruh lonjakan sesaat
N_ACAK = 3000   # jumlah urutan acak untuk uji ketahanan aturan seri
SEED = 2026


def uji_ketahanan() -> None:
    try:
        from algoritma.greedy import greedy_coloring
    except ImportError:
        greedy_coloring = None

    rng = random.Random(SEED)
    hasil_dsatur, hasil_greedy = {}, {}
    for _ in range(N_ACAK):
        urutan = list(nodes)
        rng.shuffle(urutan)

        warna = dsatur(urutan, edges)
        assert is_valid_coloring(nodes, edges, warna)
        k = count_colors(warna)
        hasil_dsatur[k] = hasil_dsatur.get(k, 0) + 1

        if greedy_coloring is not None:
            warna = greedy_coloring(nodes, edges, order=urutan)
            assert is_valid_coloring(nodes, edges, warna)
            k = count_colors(warna)
            hasil_greedy[k] = hasil_greedy.get(k, 0) + 1

    print(f"\nKetahanan terhadap aturan seri ({N_ACAK} urutan acak, seed {SEED}):")
    print(f"  DSATUR : jumlah warna -> {dict(sorted(hasil_dsatur.items()))}")
    if greedy_coloring is not None:
        print(f"  Greedy : jumlah warna -> {dict(sorted(hasil_greedy.items()))}")
    print("  (hanya berlaku untuk graf ini; bukan bukti umum)")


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

    putaran = []
    for _ in range(ROUNDS):
        t0 = time.perf_counter()
        for _ in range(REPEAT):
            dsatur(nodes, edges)  # inti tanpa jejak
        putaran.append((time.perf_counter() - t0) / REPEAT * 1e6)
    print(
        f"Waktu eksekusi     : {statistics.median(putaran):.1f} mikrodetik "
        f"(median {ROUNDS} putaran x {REPEAT} kali jalan, inti tanpa jejak)"
    )

    uji_ketahanan()


if __name__ == "__main__":
    main()