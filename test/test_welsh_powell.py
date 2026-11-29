import itertools
import random

import pytest

from algoritma.welsh_powell import welsh_powell, welsh_powell_trace
from graph_data import edges as cat_edges, nodes as cat_nodes
from validate import count_colors, find_conflicts, is_valid_coloring


def test_graf_kucing_valid_dan_tiga_warna():
    coloring = welsh_powell(cat_nodes, cat_edges)
    assert set(coloring) == set(cat_nodes)
    assert is_valid_coloring(cat_nodes, cat_edges, coloring)
    assert count_colors(coloring) == 3
    assert find_conflicts(cat_edges, coloring) == []


def test_graf_kucing_batas_bawah_tiga_dari_segitiga():
    pairs = {frozenset(e) for e in cat_edges}
    assert {frozenset(("N14", "N15")), frozenset(("N14", "N16")), frozenset(("N15", "N16"))} <= pairs


def test_trace_lengkap_dan_urut_derajat_per_putaran():
    coloring, steps = welsh_powell_trace(cat_nodes, cat_edges)
    assert [s["step"] for s in steps] == list(range(1, 26))
    assert len(steps) == len(cat_nodes)
    assert steps[0]["node"] == "N4"  # derajat 3 pertama pada daftar nodes
    assert steps[0]["color"] == 0 and steps[0]["neighbor_colors"] == []
    assert steps[-1]["colors_used"] == count_colors(coloring)

    # Pada setiap putaran warna, derajat node harus terurut dari terbesar ke terkecil
    for warna in range(count_colors(coloring)):
        derajat_putaran = [s["degree"] for s in steps if s["color"] == warna]
        assert derajat_putaran == sorted(derajat_putaran, reverse=True)

    for s in steps:
        assert s["color"] not in s["neighbor_colors"]


def test_deterministik():
    assert welsh_powell(cat_nodes, cat_edges) == welsh_powell(cat_nodes, cat_edges)
    assert welsh_powell_trace(cat_nodes, cat_edges)[1] == welsh_powell_trace(cat_nodes, cat_edges)[1]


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
    coloring = welsh_powell(list(range(n)), edge_list)
    assert is_valid_coloring(range(n), edge_list, coloring)
    assert count_colors(coloring) == expected


def test_graf_kosong_dan_tanpa_edge():
    assert welsh_powell([], []) == {}
    assert welsh_powell(["a", "b", "c"], []) == {"a": 0, "b": 0, "c": 0}


def test_node_terisolasi_dan_graf_tidak_terhubung():
    nodes = ["a", "b", "c", "d", "e"]
    edge_list = [("a", "b"), ("c", "d")]
    coloring = welsh_powell(nodes, edge_list)
    assert is_valid_coloring(nodes, edge_list, coloring)
    assert coloring["e"] == 0 and count_colors(coloring) == 2


def test_edge_duplikat_dan_terbalik_diabaikan():
    nodes = ["a", "b"]
    assert welsh_powell(nodes, [("a", "b"), ("a", "b"), ("b", "a")]) == welsh_powell(nodes, [("a", "b")])


def test_input_tidak_valid_ditolak():
    with pytest.raises(ValueError):
        welsh_powell(["a", "b"], [("a", "a")])  # self-loop
    with pytest.raises(ValueError):
        welsh_powell(["a", "b"], [("a", "z")])  # node tak dikenal
    with pytest.raises(ValueError):
        welsh_powell(["a", "a"], [])  # node duplikat


def test_acak_valid_dan_tidak_melebihi_delta_plus_satu():
    rng = random.Random(1979)
    for _ in range(200):
        n = rng.randint(1, 30)
        nodes = list(range(n))
        p = rng.choice([0.1, 0.3, 0.6, 0.9])
        edge_list = [e for e in itertools.combinations(nodes, 2) if rng.random() < p]
        coloring = welsh_powell(nodes, edge_list)
        assert is_valid_coloring(nodes, edge_list, coloring)
        max_deg = max((sum(1 for e in edge_list if v in e) for v in nodes), default=0)
        assert count_colors(coloring) <= max_deg + 1