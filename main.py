"""Cat Rescue Graph Simulator - titik masuk aplikasi. Jalankan: python main.py"""
import os

import flet as ft

from gui import theme
from gui.canvas import GraphCanvas
from gui.panels import InfoPanel, Toolbar
from gui.state import (AppState, ColoringError, ColoringService, DisturbanceError,
                       GraphDataError, GraphLoader)


class App:
    def __init__(self, page: ft.Page):
        self.page = page
        self.state = AppState()
        self.service = None

        try:
            self.state.graph = GraphLoader.load()
            self.service = ColoringService(self.state.graph)
        except GraphDataError as exc:
            self.state.load_error_title = exc.title
            self.state.load_error = exc.detail or exc.title

        self.canvas = GraphCanvas(self.state, self.on_node_selected, self.on_zoom_changed)
        self.info = InfoPanel(self.state, {
            "on_pick_algorithm": self.on_pick_algorithm,
            "on_select_node": self.on_node_selected,
            "on_dyn_pick": self.on_dyn_pick,
            "on_close_edge": lambda: self.disturb("close"),
            "on_add_edge": lambda: self.disturb("add"),
            "on_restore": self.on_restore,
        })
        self.toolbar = Toolbar({
            "on_scenario": self.on_scenario,
            "on_algorithm": self.on_algorithm,
            "on_run_all": self.on_run_all,
            "on_benchmark": self.on_benchmark,
            "on_zoom_in": self.canvas.zoom_in,
            "on_zoom_out": self.canvas.zoom_out,
            "on_zoom_set": self.canvas.set_zoom,
            "on_fit": self.canvas.fit,
            "on_reset": self.on_reset,
        })

    def build(self) -> None:
        self.page.add(
            ft.Column(
                [
                    ft.Row([self.canvas.view, self.info.view], spacing=12, expand=True,
                           vertical_alignment=ft.CrossAxisAlignment.STRETCH),
                    self.toolbar.view,
                ],
                spacing=12, expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            )
        )
        self.toolbar.mounted = True
        self.info.mounted = True

    # -- pesan --------------------------------------------------------
    def show_error(self, message: str) -> None:
        self.page.show_dialog(ft.SnackBar(
            content=ft.Text(message, color="#FFFFFF"), bgcolor=theme.ERROR))

    def _require_graph(self) -> bool:
        if self.state.graph is None:
            self.show_error("Load the graph data first (graph_data.py).")
            return False
        return True

    # -- callback kanvas ----------------------------------------------
    def on_zoom_changed(self, zoom: float) -> None:
        self.toolbar.set_zoom(zoom)

    def on_node_selected(self, node) -> None:
        self.state.selected_node = node
        self.canvas.render()
        self.info.refresh()

    # -- callback toolbar ---------------------------------------------
    def on_scenario(self, value: str) -> None:
        self.state.scenario = value
        self.canvas.render()

    def on_algorithm(self, name: str) -> None:
        if not self._require_graph():
            return
        try:
            result = self.service.run_once(name)
        except ColoringError as exc:
            self.show_error(str(exc))
            return
        previous = self.state.results.get(name)
        if previous:
            result.time_avg = previous.time_avg
        self.state.results[name] = result
        self.state.fresh.add(name)
        self.state.active_algorithm = name
        self.state.results_view = "single"
        self.canvas.render()
        self.info.refresh()

    def on_run_all(self) -> None:
        if not self._require_graph():
            return
        results, errors = self.service.run_all()
        self._show_results(results, errors)

    def on_benchmark(self) -> None:
        if not self._require_graph():
            return
        results, errors = self.service.benchmark()
        self._show_results(results, errors)

    def _show_results(self, results: dict, errors: list) -> None:
        """Tampilkan hasil yang berhasil; algoritma yang gagal atau belum ada dilaporkan."""
        if errors:
            self.show_error(" ".join(errors))
        if not results:
            return
        self.state.results = results
        self.state.fresh = set(results)
        if self.state.active_algorithm not in results:
            self.state.active_algorithm = next(iter(results))
        self.state.results_view = "compare"
        self.canvas.render()
        self.info.refresh()

    def on_pick_algorithm(self, name: str) -> None:
        self.state.active_algorithm = name
        self.canvas.render()
        self.info.refresh()

    # -- simulasi graf dinamis ----------------------------------------
    def on_dyn_pick(self, which: str, value: str) -> None:
        if which == "a":
            self.state.dyn_a = value
        else:
            self.state.dyn_b = value

    def disturb(self, kind: str) -> None:
        """Tutup atau tambah edge pada waktu t berikutnya."""
        if not self._require_graph():
            return
        a, b = self.state.dyn_a, self.state.dyn_b
        if not a or not b:
            self.show_error("Pick both nodes first.")
            return
        graph = self.state.graph
        try:
            label = graph.close_edge(a, b) if kind == "close" else graph.add_edge(a, b)
        except DisturbanceError as exc:
            self.show_error(str(exc))
            return
        st = self.state
        st.dyn_t += 1
        st.dyn_log.append(f"t{st.dyn_t}: {label}")
        st.baseline = {n: r.color_count for n, r in st.results.items()}  # solusi sebelum gangguan
        st.fresh = set()                                                 # belum dihitung ulang
        self.canvas.render()
        self.info.refresh()

    def on_restore(self) -> None:
        if self.state.graph is None:
            return
        self.state.graph.restore()
        self.state.clear_dynamic()
        self.canvas.render()
        self.info.refresh()

    def on_reset(self) -> None:
        if self.state.graph is not None:
            self.state.graph.restore()
        self.state.reset()
        self.state.scenario = theme.FULL_GRAPH      # semua jalur skenario kembali tersorot
        self.toolbar.set_scenario(theme.FULL_GRAPH)
        self.canvas.reset_view()
        self.info.refresh()


def main(page: ft.Page) -> None:
    page.title = "Cat Rescue Graph Simulator"
    page.fonts = theme.FONTS                      # file ada di assets/fonts
    page.theme_mode = ft.ThemeMode.LIGHT          # jangan mengikuti mode gelap sistem (menu jadi hitam)
    page.theme = ft.Theme(
        font_family=theme.F_BODY,
        popup_menu_theme=ft.PopupMenuTheme(color=theme.MENU_BG),
        dropdown_theme=ft.DropdownTheme(menu_style=ft.MenuStyle(bgcolor=theme.MENU_BG)),
    )
    page.bgcolor = theme.PAGE_BG
    page.padding = 12
    page.window.width = 1440
    page.window.height = 860
    page.window.min_width = 1280
    page.window.min_height = 720
    App(page).build()


if __name__ == "__main__":
    assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    ft.run(main, assets_dir=assets)
