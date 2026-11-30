"""Data aplikasi, pemuat graf bersama, dan layanan pewarnaan.

Modul ini tidak menyentuh Flet: hanya data dan logika, supaya mudah diuji.
"""
from __future__ import annotations

import importlib
import re
import time
from dataclasses import dataclass, field

from algorithms.validate import count_colors, find_conflicts   # helper validasi milik tim

from . import theme

# Nama fungsi algoritma ditulis di satu tempat ini.
# Ubah di sini jika nama fungsi dari anggota lain berbeda.
ALGORITHMS = {
    "Greedy": ("algorithms.greedy", "greedy_coloring"),
    "Welsh-Powell": ("algorithms.welsh_powell", "welsh_powell"),
    "DSATUR": ("algorithms.dsatur", "dsatur"),
}

BENCHMARK_RUNS = 1000

# Klasifikasi sesuai brief: Greedy = Basic, Welsh-Powell dan DSATUR = Advance.
ALGORITHM_INFO = {
    "Greedy": {
        "kind": "Basic",
        "rule": "Visits nodes in the listed order (N1 to N25) and gives each one the "
                "smallest color not used by its already-colored neighbors.",
    },
    "Welsh-Powell": {
        "kind": "Advance",
        "rule": "Sorts nodes by degree (highest first), then fills one color at a "
                "time with nodes that are not adjacent to each other.",
    },
    "DSATUR": {
        "kind": "Advance",
        "rule": "Always colors the node that sees the most distinct neighbor colors "
                "(saturation degree) next; ties go to the node with more uncolored "
                "neighbors, then to the earlier node in the list.",
    },
}


class GraphDataError(Exception):
    """graph_data.py hilang atau isinya tidak sesuai format.

    `title` = judul singkat untuk alert, `detail` = penjelasan satu kalimat.
    """

    def __init__(self, title: str, detail: str = ""):
        super().__init__(f"{title}. {detail}".strip())
        self.title = title
        self.detail = detail


class DisturbanceError(Exception):
    """Perubahan graf (tutup/tambah edge) tidak valid."""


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
    original_edges: list = field(default_factory=list)
    closed: list = field(default_factory=list)   # edge yang ditutup (simulasi gangguan)
    added: list = field(default_factory=list)    # edge konflik baru (simulasi gangguan)

    # -- simulasi graf dinamis ------------------------------------------
    @property
    def is_modified(self) -> bool:
        return bool(self.closed or self.added)

    def _find_edge(self, a: str, b: str):
        for e in self.edges:
            if e == (a, b) or e == (b, a):
                return e
        return None

    def close_edge(self, a: str, b: str) -> str:
        """Tutup edge a-b (arah diabaikan). Mengembalikan label untuk log."""
        edge = self._find_edge(a, b)
        if edge is None:
            raise DisturbanceError(f"{a} and {b} are not connected, so there is no edge to close.")
        self.edges.remove(edge)
        if edge in self.added:
            self.added.remove(edge)
        else:
            self.closed.append(edge)
        return f"closed {edge[0]}–{edge[1]}"

    def add_edge(self, a: str, b: str) -> str:
        if a == b:
            raise DisturbanceError("Pick two different nodes.")
        if a not in self.nodes or b not in self.nodes:
            raise DisturbanceError("Unknown node.")
        if self._find_edge(a, b) is not None:
            raise DisturbanceError(f"{a} and {b} are already connected.")
        # menambah kembali edge yang sebelumnya ditutup = membuka kembali
        for e in list(self.closed):
            if e == (a, b) or e == (b, a):
                self.closed.remove(e)
                self.edges.append(e)
                return f"reopened {e[0]}–{e[1]}"
        self.edges.append((a, b))
        self.added.append((a, b))
        return f"added {a}–{b}"

    def restore(self) -> None:
        self.edges = list(self.original_edges)
        self.closed.clear()
        self.added.clear()

    def conflicts(self, coloring: dict) -> list:
        """Edge (saat ini) yang kedua ujungnya berwarna sama. Dipakai hanya pada simulasi gangguan."""
        return find_conflicts(self.edges, coloring)

    @property
    def max_degree(self) -> int:
        return max((self.degree(n) for n in self.nodes), default=0)

    @property
    def density(self) -> float:
        v = len(self.nodes)
        return 0.0 if v < 2 else 2 * len(self.edges) / (v * (v - 1))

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

    def scenario_path(self, scenario: str) -> tuple:
        """Jalur lengkap sebuah skenario: node miliknya DITAMBAH jalur bersama yang harus
        dilalui untuk masuk ke skenario itu (semua node di hulu titik masuknya).

        Titik masuk = node milik skenario yang tidak punya induk di dalam skenario itu.
        Penelusuran ke hulu hanya dari titik masuk, sehingga node penggabungan (misalnya
        pemeriksaan akhir yang dicapai dari dua cabang) tidak menarik cabang lain ikut tersorot.
        Mengembalikan (himpunan_node, himpunan_edge). Skenario tanpa node = seluruh graf."""
        own = self._scenario_nodes(scenario) & set(self.nodes)
        if not own:
            return set(self.nodes), set(self.edges)
        parents: dict = {}
        for a, b in self.edges:
            parents.setdefault(b, []).append(a)
        entries = [n for n in own if not any(p in own for p in parents.get(n, []))] or list(own)
        reached, stack = set(own), list(entries)
        reached.update(entries)
        while stack:
            for parent in parents.get(stack.pop(), []):
                if parent not in reached:
                    reached.add(parent)
                    stack.append(parent)
        return reached, {e for e in self.edges if e[0] in reached and e[1] in reached}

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
    """Memuat graf. Data inti dari graph_data.py (milik tim); tata letak dan skenario
    dari gui_layout.py. Keduanya boleh juga digabung di graph_data.py."""

    @staticmethod
    def _import(name: str):
        try:
            return importlib.import_module(name)
        except ModuleNotFoundError as exc:
            if exc.name != name:  # modul lain yang gagal diimpor di dalamnya
                raise
            return None

    @staticmethod
    def load() -> GraphData:
        core = GraphLoader._import("graph_data")
        if core is None:
            raise GraphDataError(
                "graph_data.py not found",
                "Add it next to main.py to load the graph.",
            )
        for attr in ("nodes", "edges"):
            if not hasattr(core, attr):
                raise GraphDataError("graph_data.py is incomplete", f"Missing '{attr}'.")
        layout = GraphLoader._import("gui_layout")

        def pick(attr, default=None):
            for module in (layout, core):
                if module is not None and hasattr(module, attr):
                    return getattr(module, attr)
            return default

        nodes = list(core.nodes)
        edges = [tuple(e) for e in core.edges]
        positions = pick("NODE_POSITIONS")
        if positions is None:
            raise GraphDataError("Node positions not found",
                                 "Add NODE_POSITIONS to gui_layout.py.")
        positions = dict(positions)

        known = set(nodes)
        for a, b in edges:
            if a not in known or b not in known:
                raise GraphDataError("graph_data.py has a bad edge",
                                     f"Edge ({a}, {b}) uses a node that is not in 'nodes'.")
        for n in nodes:
            if n not in positions:
                raise GraphDataError("gui_layout.py is incomplete",
                                     f"NODE_POSITIONS has no entry for {n}.")

        node_info = pick("NODE_INFO")
        if node_info is None:  # format tim: node_names (+ deskripsi opsional)
            names = getattr(core, "node_names", {})
            descriptions = pick("NODE_DESCRIPTIONS", {})
            node_info = {n: {"name": names.get(n, ""), "description": descriptions.get(n, "")}
                         for n in nodes}

        return GraphData(
            nodes=nodes,
            edges=edges,
            original_edges=list(edges),
            node_info=dict(node_info),
            scenarios=dict(pick("SCENARIOS", {})),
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
        return count_colors(self.coloring)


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
        """Jalankan satu algoritma satu kali. Waktu hanya mengukur pemanggilan fungsi
        (impor modul dan penyalinan data tidak ikut terhitung)."""
        fn = self._load_function(name)
        nodes, edges = list(self.graph.nodes), list(self.graph.edges)
        start = time.perf_counter()
        try:
            raw = fn(nodes, edges)
        except Exception as exc:  # algoritma milik orang lain: tampilkan pesannya
            raise ColoringError(f"{name} failed: {exc}") from exc
        elapsed = time.perf_counter() - start
        coloring = self.normalize(self._check(name, raw))
        return ColoringResult(name=name, coloring=coloring, time_once=elapsed)

    def run_all(self) -> tuple:
        """Jalankan semua algoritma satu kali. Algoritma yang gagal atau belum ada tidak
        menghentikan yang lain. Mengembalikan (hasil, daftar_pesan_error)."""
        results, errors = {}, []
        for name in ALGORITHMS:
            try:
                results[name] = self.run_once(name)
            except ColoringError as exc:
                errors.append(str(exc))
        return results, errors

    def benchmark(self, runs: int = BENCHMARK_RUNS) -> tuple:
        """Jalankan tiap algoritma `runs` kali dan hitung rata-rata waktunya.
        Mengembalikan (hasil_dengan_time_avg, daftar_pesan_error)."""
        results, errors = {}, []
        for name in ALGORITHMS:
            try:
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
            except ColoringError as exc:
                errors.append(str(exc))
        return results, errors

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
        """Ringkasan otomatis (dari hasil nyata): Basic vs Advance, jumlah warna, dan waktu."""
        if not results:
            return ""
        counts = {n: r.color_count for n, r in results.items()}
        basic = [n for n in results if ALGORITHM_INFO[n]["kind"] == "Basic"]
        advance = [n for n in results if ALGORITHM_INFO[n]["kind"] == "Advance"]

        parts = []
        if basic and advance:
            best_b = min(counts[n] for n in basic)
            best_a = min(counts[n] for n in advance)
            if best_a < best_b:
                saved = best_b - best_a
                parts.append(f"Advance saved {saved} color{'s' if saved > 1 else ''} "
                             f"compared with Basic ({best_a} vs {best_b}).")
            elif best_a == best_b:
                parts.append(f"Basic and Advance used the same number of colors ({best_b}), "
                             "so the Advance methods bring no color benefit on this graph.")
            else:
                parts.append(f"Basic used fewer colors ({best_b}) than Advance ({best_a}).")
        else:
            parts.append(f"Colors used: {min(counts.values())} to {max(counts.values())}.")

        averaged = all(r.time_avg is not None for r in results.values())
        times = {n: (r.time_avg if averaged else r.time_once) for n, r in results.items()}
        fastest = min(times, key=times.get)
        basis = f"average of {BENCHMARK_RUNS:,} runs" if averaged else "single run"
        parts.append(f"{fastest} was fastest ({basis}).")
        return " ".join(parts)


# --------------------------------------------------------------------------
# State aplikasi
# --------------------------------------------------------------------------
@dataclass
class AppState:
    graph: GraphData | None = None
    load_error_title: str | None = None
    load_error: str | None = None
    scenario: str = theme.FULL_GRAPH
    selected_node: str | None = None
    active_algorithm: str | None = None
    results: dict = field(default_factory=dict)
    results_view: str | None = None  # None | "single" | "compare"
    pipeline_open: bool = False
    # simulasi graf dinamis
    dyn_a: str | None = None
    dyn_b: str | None = None
    dyn_t: int = 0
    dyn_log: list = field(default_factory=list)
    baseline: dict = field(default_factory=dict)   # nama -> jumlah warna sebelum gangguan terakhir
    fresh: set = field(default_factory=set)        # algoritma yang sudah dihitung ulang setelah gangguan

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
        self.results_view = None
        self.clear_dynamic()

    def clear_dynamic(self) -> None:
        self.dyn_t = 0
        self.dyn_log = []
        self.baseline = {}
        self.fresh = set()
