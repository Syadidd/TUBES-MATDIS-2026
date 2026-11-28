import itertools
import random

import pytest

from algoritma.greedy import greedy_coloring, greedy_trace
from graph_data import edges as cat_edges, nodes as cat_nodes
from validate import count_colors, find_conflicts, is_valid_coloring


def test_graf_kucing_valid_dan_tiga_warna():
    coloring = greedy_coloring(cat_nodes, cat_edges)
    assert set(coloring) == set(cat_nodes)
    assert is_valid_coloring(cat_nodes, cat_edges, coloring)
    assert count_colors(coloring) == 3
    assert find_conflicts(cat_edges, coloring) == []


def test_graf_kucing_hasil_urutan_natural():
    coloring = greedy_coloring(cat_nodes, cat_edges)
    assert coloring["N1"] == 0 and coloring["N2"] == 1
    assert coloring["N16"] == 2  # satu-satunya node warna ke-3 (segitiga N14-N15-N16)
    assert [n for n, c in coloring.items() if c == 2] == ["N16"]


def test_graf_kucing_batas_bawah_tiga_dari_segitiga():
    pairs = {frozenset(e) for e in cat_edges}
    assert {frozenset(("N14", "N15")), frozenset(("N14", "N16")), frozenset(("N15", "N16"))} <= pairs


def test_graf_kucing_ukuran():
    assert len(cat_nodes) == 25 and len(cat_edges) == 27


def test_trace_lengkap_dan_berurutan():
    coloring, steps = greedy_trace(cat_nodes, cat_edges)
    assert [s["step"] for s in steps] == list(range(1, 26))
    assert [s["node"] for s in steps] == cat_nodes
    assert steps[0]["color"] == 0 and steps[0]["neighbor_colors"] == []
    assert steps[-1]["colors_used"] == count_colors(coloring)
    for s in steps:
        assert s["color"] not in s["neighbor_colors"]


def test_urutan_derajat_dan_eksplisit_tetap_valid():
    for order in ("input", "degree", list(reversed(cat_nodes))):
        coloring = greedy_coloring(cat_nodes, cat_edges, order=order)
        assert is_valid_coloring(cat_nodes, cat_edges, coloring)
        assert count_colors(coloring) >= 3


def test_urutan_derajat_node_pertama_berderajat_tertinggi():
    _, steps = greedy_trace(cat_nodes, cat_edges, order="degree")
    assert steps[0]["node"] == "N4"  # derajat 3, paling awal di input di antara seri
    assert [s["degree"] for s in steps] == sorted((s["degree"] for s in steps), reverse=True)


def test_acak_selalu_valid_pada_graf_kucing():
    rng = random.Random(2026)
    order = list(cat_nodes)
    seen = set()
    for _ in range(1000):
        rng.shuffle(order)
        coloring = greedy_coloring(cat_nodes, cat_edges, order=list(order))
        assert is_valid_coloring(cat_nodes, cat_edges, coloring)
        seen.add(count_colors(coloring))
    assert min(seen) == 3  # tidak pernah di bawah bilangan kromatik
    assert 4 in seen  # urutan buruk bisa memakai lebih dari minimum


def test_deterministik():
    assert greedy_coloring(cat_nodes, cat_edges) == greedy_coloring(cat_nodes, cat_edges)
    assert greedy_trace(cat_nodes, cat_edges)[1] == greedy_trace(cat_nodes, cat_edges)[1]


@pytest.mark.parametrize(
    "n, edge_list, expected",
    [
        (3, [(0, 1), (1, 2), (0, 2)], 3),                       # segitiga K3
        (4, list(itertools.combinations(range(4), 2)), 4),      # K4
        (5, [(i, (i + 1) % 5) for i in range(5)], 3),           # siklus ganjil C5
        (6, [(i, (i + 1) % 6) for i in range(6)], 2),           # siklus genap C6
        (4, [(0, 1), (1, 2), (2, 3)], 2),                       # lintasan
        (5, [(0, i) for i in range(1, 5)], 2),                  # bintang
    ],
)
def test_bilangan_kromatik_graf_kecil(n, edge_list, expected):
    coloring = greedy_coloring(list(range(n)), edge_list)
    assert is_valid_coloring(range(n), edge_list, coloring)
    assert count_colors(coloring) == expected


def test_greedy_tidak_selalu_optimal_bergantung_urutan():
    # K3,3 dikurangi perfect matching (bipartit, chi = 2): urutan buruk memakai 3 warna
    a = [f"a{i}" for i in range(3)]
    b = [f"b{i}" for i in range(3)]
    edge_list = [(a[i], b[j]) for i in range(3) for j in range(3) if i != j]
    nodes = a + b
    bad = ["a0", "b0", "a1", "b1", "a2", "b2"]
    assert count_colors(greedy_coloring(nodes, edge_list, order=bad)) == 3
    assert count_colors(greedy_coloring(nodes, edge_list, order=nodes)) == 2


def test_graf_kosong_dan_tanpa_edge():
    assert greedy_coloring([], []) == {}
    assert greedy_coloring(["a", "b", "c"], []) == {"a": 0, "b": 0, "c": 0}


def test_node_terisolasi_dan_graf_tidak_terhubung():
    nodes = ["a", "b", "c", "d", "e"]
    edge_list = [("a", "b"), ("c", "d")]
    coloring = greedy_coloring(nodes, edge_list)
    assert is_valid_coloring(nodes, edge_list, coloring)
    assert coloring["e"] == 0 and count_colors(coloring) == 2


def test_edge_duplikat_dan_terbalik_diabaikan():
    nodes = ["a", "b"]
    assert greedy_coloring(nodes, [("a", "b"), ("a", "b"), ("b", "a")]) == greedy_coloring(nodes, [("a", "b")])


def test_input_tidak_valid_ditolak():
    with pytest.raises(ValueError):
        greedy_coloring(["a", "b"], [("a", "a")])  # self-loop
    with pytest.raises(ValueError):
        greedy_coloring(["a", "b"], [("a", "z")])  # node tak dikenal
    with pytest.raises(ValueError):
        greedy_coloring(["a", "a"], [])  # node duplikat
    with pytest.raises(ValueError):
        greedy_coloring(["a", "b"], [], order=["a"])  # order tidak lengkap
    with pytest.raises(ValueError):
        greedy_coloring(["a", "b"], [], order="acak")  # order tidak dikenal


def test_acak_valid_dan_tidak_melebihi_delta_plus_satu():
    rng = random.Random(1979)
    for _ in range(200):
        n = rng.randint(1, 30)
        nodes = list(range(n))
        p = rng.choice([0.1, 0.3, 0.6, 0.9])
        edge_list = [e for e in itertools.combinations(nodes, 2) if rng.random() < p]
        coloring = greedy_coloring(nodes, edge_list)
        assert is_valid_coloring(nodes, edge_list, coloring)
        max_deg = max((sum(1 for e in edge_list if v in e) for v in nodes), default=0)
        assert count_colors(coloring) <= max_deg + 1