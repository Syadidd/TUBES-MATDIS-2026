"""Data aplikasi, pemuat graf bersama, dan layanan pewarnaan.

Modul ini tidak menyentuh Flet: hanya data dan logika, supaya mudah diuji.
"""
from __future__ import annotations

import importlib
import re
import time
from dataclasses import dataclass, field

from . import theme

# Nama fungsi algoritma ditulis di satu tempat ini.
# Ubah di sini jika nama fungsi dari anggota lain berbeda.
ALGORITHMS = {
    "Greedy": ("algorithms.greedy", "greedy_coloring"),
    "Welsh-Powell": ("algorithms.welsh_powell", "welsh_powell"),
    "DSATUR": ("algorithms.dsatur", "dsatur"),
}

BENCHMARK_RUNS = 1000


class GraphDataError(Exception):
    """graph_data.py hilang atau isinya tidak sesuai format."""


class ColoringError(Exception):
    """Algoritma tidak ditemukan, gagal dijalankan, atau hasilnya tidak lengkap."""


# --------------------------------------------------------------------------
# Data graf
# --------------------------------------------------------------------------
@dataclass
class GraphData:
    nodes: list
    edges: list
    node_info: dict
    scenarios: dict
    positions: dict

    def _scenario_nodes(self, name: str) -> set:
        value = self.scenarios.get(name, [])
        if isinstance(value, dict):
            value = value.get("nodes", [])
        return set(value)

    def branch_of(self, node: str) -> str:
        """Nama cabang node. Node yang tidak ada di skenario mana pun = Shared Trunk."""
        for name in theme.SCENARIO_NAMES:
            if node in self._scenario_nodes(name):
                return name
        return theme.TRUNK_NAME

    def branch_nodes(self, branch: str) -> list:
        return [n for n in self.nodes if self.branch_of(n) == branch]

    def neighbors(self, node: str) -> list:
        """Tetangga tanpa memperhatikan arah edge."""
        result = []
        for a, b in self.edges:
            if a == node and b not in result:
                result.append(b)
            elif b == node and a not in result:
                result.append(a)
        return result

    def degree(self, node: str) -> int:
        return len(self.neighbors(node))


class GraphLoader:
    """Memuat graph_data.py (satu sumber data untuk GUI dan semua algoritma)."""

    @staticmethod
    def load() -> GraphData:
        try:
            module = importlib.import_module("graph_data")
        except ModuleNotFoundError as exc:
            raise GraphDataError(
                "graph_data.py not found. Add it next to main.py."
            ) from exc

        for attr in ("nodes", "edges", "NODE_POSITIONS"):
            if not hasattr(module, attr):
                raise GraphDataError(f"graph_data.py is missing '{attr}'.")

        nodes = list(module.nodes)
        edges = [tuple(e) for e in module.edges]
        positions = dict(module.NODE_POSITIONS)

        known = set(nodes)
        for a, b in edges:
            if a not in known or b not in known:
                raise GraphDataError(f"Edge ({a}, {b}) uses a node that is not in 'nodes'.")
        for n in nodes:
            if n not in positions:
                raise GraphDataError(f"NODE_POSITIONS has no entry for {n}.")

        return GraphData(
            nodes=nodes,
            edges=edges,
            node_info=dict(getattr(module, "NODE_INFO", {})),
            scenarios=dict(getattr(module, "SCENARIOS", {})),
            positions=positions,
        )


# --------------------------------------------------------------------------
# Hasil & layanan pewarnaan
# --------------------------------------------------------------------------
@dataclass
class ColoringResult:
    name: str
    coloring: dict          # node -> indeks warna 0, 1, 2, ... (sudah dinormalisasi)
    time_once: float        # detik, satu kali jalan
    time_avg: float | None = None  # detik, rata-rata benchmark

    @property
    def color_count(self) -> int:
        return len(set(self.coloring.values()))


class ColoringService:
    """Menjalankan algoritma, mengukur waktu, dan menyusun data tabel."""

    def __init__(self, graph: GraphData):
        self.graph = graph

    # -- memuat & memanggil algoritma --
    def _load_function(self, name: str):
        module_name, func_name = ALGORITHMS[name]
        try:
            module = importlib.import_module(module_name)
            return getattr(module, func_name)
        except (ModuleNotFoundError, AttributeError) as exc:
            raise ColoringError(
                f"{name}: function '{func_name}' not found in {module_name.replace('.', '/')}.py."
            ) from exc

    def _call(self, name: str):
        fn = self._load_function(name)
        try:
            return fn(list(self.graph.nodes), list(self.graph.edges))
        except Exception as exc:  # algoritma milik orang lain: tampilkan pesannya
            raise ColoringError(f"{name} failed: {exc}") from exc

    def _check(self, name: str, coloring) -> dict:
        if not isinstance(coloring, dict):
            raise ColoringError(f"{name} must return a dict {{node: color}}.")
        missing = [n for n in self.graph.nodes if n not in coloring]
        if missing:
            raise ColoringError(f"{name} did not color: {', '.join(missing)}.")
        try:
            return {n: int(coloring[n]) for n in self.graph.nodes}
        except (TypeError, ValueError) as exc:
            raise ColoringError(f"{name} returned a color that is not a number.") from exc

    @staticmethod
    def normalize(coloring: dict) -> dict:
        """Ubah nilai warna jadi 0, 1, 2, ... sehingga awal indeks (0/1) tidak berpengaruh."""
        rank = {v: i for i, v in enumerate(sorted(set(coloring.values())))}
        return {n: rank[v] for n, v in coloring.items()}

    # -- menjalankan --
    def run_once(self, name: str) -> ColoringResult:
        start = time.perf_counter()
        raw = self._call(name)
        elapsed = time.perf_counter() - start
        coloring = self.normalize(self._check(name, raw))
        return ColoringResult(name=name, coloring=coloring, time_once=elapsed)

    def run_all(self) -> dict:
        return {name: self.run_once(name) for name in ALGORITHMS}

    def benchmark(self, runs: int = BENCHMARK_RUNS) -> dict:
        """Jalankan tiap algoritma `runs` kali. Mengembalikan nama -> hasil dengan time_avg."""
        results = {}
        for name in ALGORITHMS:
            result = self.run_once(name)  # sekaligus memeriksa hasil
            fn = self._load_function(name)
            nodes, edges = list(self.graph.nodes), list(self.graph.edges)
            start = time.perf_counter()
            try:
                for _ in range(runs):
                    fn(nodes, edges)
            except Exception as exc:
                raise ColoringError(f"{name} failed: {exc}") from exc
            result.time_avg = (time.perf_counter() - start) / runs
            results[name] = result
        return results

    # -- data untuk tampilan --
    @staticmethod
    def group_by_color(coloring: dict) -> list:
        """[(indeks_warna, [node, ...]), ...] urut indeks; node urut angka (N2 < N10)."""
        groups: dict = {}
        for node, idx in coloring.items():
            groups.setdefault(idx, []).append(node)

        def key(n: str):
            m = re.search(r"\d+", n)
            return (int(m.group()) if m else 0, n)

        return [(idx, sorted(groups[idx], key=key)) for idx in sorted(groups)]

    @staticmethod
    def comparison_summary(results: dict) -> str:
        """Ringkasan otomatis dari hasil nyata."""
        if not results:
            return ""
        counts = {n: r.color_count for n, r in results.items()}
        if len(set(counts.values())) == 1:
            first = next(iter(counts.values()))
            text = f"All algorithms used {first} colors."
        else:
            best = min(counts.values())
            names = [n for n, c in counts.items() if c == best]
            text = f"{', '.join(names)} used the fewest colors ({best})."

        averaged = {n: r.time_avg for n, r in results.items() if r.time_avg is not None}
        if averaged:
            fastest = min(averaged, key=averaged.get)
            text += f" {fastest} had the lowest average time over {BENCHMARK_RUNS:,} runs."
        else:
            fastest = min(results, key=lambda n: results[n].time_once)
            text += f" {fastest} had the lowest single-run time."
        return text


# --------------------------------------------------------------------------
# State aplikasi
# --------------------------------------------------------------------------
@dataclass
class AppState:
    graph: GraphData | None = None
    load_error: str | None = None
    scenario: str = "Real World"
    selected_node: str | None = None
    active_algorithm: str | None = None
    results: dict = field(default_factory=dict)
    panel_mode: str = "guide"  # guide | node | result | compare

    @property
    def coloring(self) -> dict | None:
        if self.active_algorithm and self.active_algorithm in self.results:
            return self.results[self.active_algorithm].coloring
        return None

    def reset(self) -> None:
        """Hapus pewarnaan, pilihan node, dan hasil. Skenario tidak diubah."""
        self.selected_node = None
        self.active_algorithm = None
        self.results = {}
        self.panel_mode = "guide"
