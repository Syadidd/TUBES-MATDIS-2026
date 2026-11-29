"""Cat Rescue Graph Simulator - titik masuk aplikasi. Jalankan: python main.py"""
import flet as ft

from gui import theme
from gui.canvas import GraphCanvas
from gui.panels import InfoPanel, Toolbar
from gui.state import (AppState, ColoringError, ColoringService, GraphDataError,
                       GraphLoader)


class App:
    def __init__(self, page: ft.Page):
        self.page = page
        self.state = AppState()
        self.service = None

        try:
            self.state.graph = GraphLoader.load()
            self.service = ColoringService(self.state.graph)
        except GraphDataError as exc:
            self.state.load_error = str(exc)

        self.canvas = GraphCanvas(self.state, self.on_node_selected, self.on_zoom_changed)
        self.info = InfoPanel(self.state, self.on_pick_algorithm)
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
        if self.state.load_error:
            self.show_error(self.state.load_error)

    # -- pesan --------------------------------------------------------
    def show_error(self, message: str) -> None:
        self.page.show_dialog(ft.SnackBar(
            content=ft.Text(message, color="#FFFFFF"), bgcolor=theme.ERROR))

    def _require_graph(self) -> bool:
        if self.state.graph is None:
            self.show_error(self.state.load_error or "No graph loaded.")
            return False
        return True

    # -- callback kanvas ----------------------------------------------
    def on_zoom_changed(self, zoom: float) -> None:
        self.toolbar.set_zoom(zoom)

    def on_node_selected(self, node) -> None:
        self.state.selected_node = node
        if node:
            self.state.panel_mode = "node"
        else:  # klik area kosong: kembali ke hasil/panduan
            self.state.panel_mode = (
                "result" if self.state.active_algorithm else "guide")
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
        self.state.active_algorithm = name
        self.state.selected_node = None
        self.state.panel_mode = "result"
        self.canvas.render()
        self.info.refresh()

    def on_run_all(self) -> None:
        if not self._require_graph():
            return
        try:
            results = self.service.run_all()
        except ColoringError as exc:
            self.show_error(str(exc))
            return
        self.state.results = results
        self.state.active_algorithm = next(iter(results))
        self.state.selected_node = None
        self.state.panel_mode = "compare"
        self.canvas.render()
        self.info.refresh()

    def on_benchmark(self) -> None:
        if not self._require_graph():
            return
        try:
            results = self.service.benchmark()
        except ColoringError as exc:
            self.show_error(str(exc))
            return
        self.state.results = results
        if self.state.active_algorithm not in results:
            self.state.active_algorithm = next(iter(results))
        self.state.selected_node = None
        self.state.panel_mode = "compare"
        self.canvas.render()
        self.info.refresh()

    def on_pick_algorithm(self, name: str) -> None:
        self.state.active_algorithm = name
        self.canvas.render()
        self.info.refresh()

    def on_reset(self) -> None:
        self.state.reset()
        self.canvas.reset_view()
        self.info.refresh()


def main(page: ft.Page) -> None:
    page.title = "Cat Rescue Graph Simulator"
    page.bgcolor = theme.PAGE_BG
    page.padding = 12
    page.window.width = 1440
    page.window.height = 860
    page.window.min_width = 1280
    page.window.min_height = 720
    App(page).build()


if __name__ == "__main__":
    ft.run(main)
