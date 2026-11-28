import itertools
import random

import pytest

from algoritma.dsatur import dsatur, dsatur_trace
from graph_data import edges as cat_edges, nodes as cat_nodes
from validate import count_colors, find_conflicts, is_valid_coloring

def test_graf_kucing_ukuran():
    assert len(cat_nodes) == 25
    assert len(cat_edges) == 27
    assert len({frozenset(e) for e in cat_edges}) == 27  


def test_graf_kucing_valid_dan_tiga_warna():
    coloring = dsatur(cat_nodes, cat_edges)
    assert is_valid_coloring(cat_nodes, cat_edges, coloring)
    assert count_colors(coloring) == 3


def test_graf_kucing_batas_bawah_tiga_warna_dari_segitiga():
    pairs = {frozenset(e) for e in cat_edges}
    assert frozenset(("N14", "N15")) in pairs
    assert frozenset(("N14", "N16")) in pairs
    assert frozenset(("N15", "N16")) in pairs


def test_akses_alternatif_hanya_lewat_akses_utama():
    assert ("N13", "N15") not in cat_edges
    n15_neighbors = {v for u, v in cat_edges if u == "N15"} | {u for u, v in cat_edges if v == "N15"}
    assert n15_neighbors == {"N14", "N16"}


def test_graf_kucing_node_pertama_n4():
    _, steps = dsatur_trace(cat_nodes, cat_edges)
    assert steps[0]["node"] == "N4"
    assert steps[0]["color"] == 0
    assert steps[0]["saturation_ties"] == cat_nodes 
    assert steps[0]["degree_ties"] == ["N4", "N11", "N14", "N16", "N18"]
    assert steps[0]["tie_break"] == "urutan_input"


def test_graf_kucing_semua_node_dipilih_sekali():
    _, steps = dsatur_trace(cat_nodes, cat_edges)
    assert [s["step"] for s in steps] == list(range(1, 26))
    assert sorted(s["node"] for s in steps) == sorted(cat_nodes)


def test_deterministik():
    assert dsatur(cat_nodes, cat_edges) == dsatur(cat_nodes, cat_edges)
    assert dsatur_trace(cat_nodes, cat_edges)[1] == dsatur_trace(cat_nodes, cat_edges)[1]

@pytest.mark.parametrize(
    "n, edge_list, expected",
    [
        (3, [(0, 1), (1, 2), (0, 2)], 3),                      
        (4, list(itertools.combinations(range(4), 2)), 4),      
        (5, [(i, (i + 1) % 5) for i in range(5)], 3),           
        (6, [(i, (i + 1) % 6) for i in range(6)], 2),           
        (4, [(0, 1), (1, 2), (2, 3)], 2),                       
        (5, [(0, i) for i in range(1, 5)], 2),                 
    ],
)
def test_bilangan_kromatik_graf_kecil(n, edge_list, expected):
    coloring = dsatur(list(range(n)), edge_list)
    assert is_valid_coloring(range(n), edge_list, coloring)
    assert count_colors(coloring) == expected


def test_petersen_valid_dan_tiga_warna():
    outer = [(i, (i + 1) % 5) for i in range(5)]
    spokes = [(i, i + 5) for i in range(5)]
    inner = [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    edge_list = outer + spokes + inner
    coloring = dsatur(list(range(10)), edge_list)
    assert is_valid_coloring(range(10), edge_list, coloring)
    assert count_colors(coloring) == 3 

def test_graf_kosong():
    assert dsatur([], []) == {}


def test_tanpa_edge_semua_warna_nol():
    assert dsatur(["a", "b", "c"], []) == {"a": 0, "b": 0, "c": 0}


def test_node_terisolasi_dan_graf_tidak_terhubung():
    nodes = ["a", "b", "c", "d", "e"]
    edge_list = [("a", "b"), ("c", "d")] 
    coloring = dsatur(nodes, edge_list)
    assert is_valid_coloring(nodes, edge_list, coloring)
    assert coloring["e"] == 0
    assert count_colors(coloring) == 2


def test_edge_duplikat_dan_terbalik_diabaikan():
    nodes = ["a", "b"]
    assert dsatur(nodes, [("a", "b"), ("a", "b"), ("b", "a")]) == dsatur(nodes, [("a", "b")])


def test_self_loop_ditolak():
    with pytest.raises(ValueError):
        dsatur(["a", "b"], [("a", "a")])


def test_edge_ke_node_tak_dikenal_ditolak():
    with pytest.raises(ValueError):
        dsatur(["a", "b"], [("a", "z")])


def test_node_duplikat_ditolak():
    with pytest.raises(ValueError):
        dsatur(["a", "a"], [])

def test_seri_memakai_derajat_uncolored_bukan_derajat_awal():
    edge_list = [(0, 2), (0, 3), (0, 4), (1, 2), (1, 4)]
    coloring, steps = dsatur_trace(list(range(5)), edge_list)
    assert [s["node"] for s in steps] == [0, 2, 1, 3, 4]
    assert steps[3]["tie_break"] == "urutan_input"
    assert steps[3]["saturation_ties"] == [3, 4]
    assert coloring == {0: 0, 1: 0, 2: 1, 3: 1, 4: 1}


def _random_graph(rng, n, p):
    nodes = list(range(n))
    return nodes, [e for e in itertools.combinations(nodes, 2) if rng.random() < p]


def test_acak_selalu_valid_dan_tidak_melebihi_delta_plus_satu():
    rng = random.Random(2026)
    for _ in range(200):
        n = rng.randint(1, 30)
        nodes, edge_list = _random_graph(rng, n, rng.choice([0.1, 0.3, 0.6, 0.9]))
        coloring = dsatur(nodes, edge_list)
        assert is_valid_coloring(nodes, edge_list, coloring)
        max_deg = max((sum(1 for e in edge_list if v in e) for v in nodes), default=0)
        assert count_colors(coloring) <= max_deg + 1


def test_graf_bipartit_acak_selalu_maksimal_dua_warna():
    rng = random.Random(1979)
    for _ in range(200):
        a, b = rng.randint(1, 12), rng.randint(1, 12)
        left, right = [f"L{i}" for i in range(a)], [f"R{i}" for i in range(b)]
        edge_list = [(u, v) for u in left for v in right if rng.random() < 0.4]
        if rng.random() < 0.5: 
            edge_list = [(v, u) if rng.random() < 0.5 else (u, v) for u, v in edge_list]
        coloring = dsatur(left + right, edge_list)
        assert is_valid_coloring(left + right, edge_list, coloring)
        assert count_colors(coloring) <= 2


def test_validator_mendeteksi_konflik_dan_node_belum_berwarna():
    assert find_conflicts([("a", "b")], {"a": 0, "b": 0}) == [("a", "b")]
    assert is_valid_coloring(["a", "b"], [("a", "b")], {"a": 0, "b": 1})
    assert not is_valid_coloring(["a", "b"], [("a", "b")], {"a": 0, "b": 0})
    assert not is_valid_coloring(["a", "b"], [], {"a": 0}) 


def test_inti_tanpa_jejak_sama_dengan_dsatur_trace():
    rng = random.Random(7)
    for _ in range(200):
        n = rng.randint(1, 25)
        nodes, edge_list = _random_graph(rng, n, rng.choice([0.1, 0.3, 0.6]))
        assert dsatur(nodes, edge_list) == dsatur_trace(nodes, edge_list)[0]


def test_graf_kucing_selalu_tiga_warna_pada_urutan_acak():
    rng = random.Random(2026)
    for _ in range(500):
        urutan = list(cat_nodes)
        rng.shuffle(urutan)
        coloring = dsatur(urutan, cat_edges)
        assert is_valid_coloring(cat_nodes, cat_edges, coloring)
        assert count_colors(coloring) == 3
        assert coloring == dsatur_trace(urutan, cat_edges)[0]
