"""Panel bawah (toolbar) dan panel kanan (Information)."""
from __future__ import annotations

import re

import flet as ft

from . import theme
from .state import ALGORITHMS, BENCHMARK_RUNS, ColoringService

ZOOM_MENU = [0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
# Lebar relatif tombol algoritma (sebanding dengan lebar teksnya)
ALGORITHM_FLEX = {"Greedy": 80, "Welsh-Powell": 127, "DSATUR": 90}


def _divider() -> ft.Container:
    return ft.Container(width=1, height=32, bgcolor=theme.BORDER)


# ==========================================================================
# Toolbar
# ==========================================================================
class Toolbar:
    TEAL_HOVER = "#245A63"  # teal sedikit lebih gelap untuk Run All saat disorot

    def __init__(self, handlers: dict):
        """`handlers`: on_scenario, on_algorithm(name), on_run_all, on_benchmark,
        on_zoom_in, on_zoom_out, on_zoom_set(value), on_fit, on_reset."""
        self.h = handlers
        self.mounted = False
        self.current_zoom = 1.0

        # Lebar relatif (flex) tiap kontrol: toolbar mengisi seluruh lebar jendela.
        self.scenario_dd = ft.Dropdown(
            value="Real World",
            options=[ft.DropdownOption(key=s, text=s) for s in theme.SCENARIO_OPTIONS],
            on_select=lambda e: self.h["on_scenario"](self.scenario_dd.value),
            expand=150, height=40, dense=True, enable_search=False,
            filled=True, fill_color=theme.SURFACE,
            border_color=theme.BTN_BORDER, border_radius=8,
            text_size=14, color=theme.TEXT,
            content_padding=ft.Padding.symmetric(horizontal=12, vertical=0),
        )

        # Kotak persen: label biasa yang di-center (selalu sejajar dengan panah).
        # Diklik -> berubah jadi kolom ketik; Enter atau klik di luar -> kembali ke label.
        self.editing = False
        self.zoom_label = ft.Text("100%", size=14, weight=ft.FontWeight.W_600, color=theme.TEXT)
        self.zoom_input = ft.TextField(
            value="100",
            autofocus=True,
            border=ft.InputBorder.NONE,
            text_align=ft.TextAlign.CENTER,
            text_size=14,
            text_style=ft.TextStyle(weight=ft.FontWeight.W_600, color=theme.TEXT),
            content_padding=ft.Padding.symmetric(horizontal=4, vertical=10),
            keyboard_type=ft.KeyboardType.NUMBER,
            input_filter=ft.NumbersOnlyInputFilter(),
            on_submit=self._apply_typed_zoom,
            on_blur=self._apply_typed_zoom,
        )
        self.zoom_box = ft.Container(
            width=84, height=40,
            alignment=ft.Alignment.CENTER,
            ink=True,
            tooltip="Click to type a zoom value (50-300)",
            on_click=self._begin_edit,
            content=self.zoom_label,
        )

        zoom_items = [
            ft.PopupMenuItem(content=ft.Text(f"{int(z * 100)}%"),
                             on_click=lambda e, z=z: self.h["on_zoom_set"](z))
            for z in ZOOM_MENU
        ]
        zoom_items.append(ft.PopupMenuItem(content=ft.Text("Fit to Screen"),
                                           on_click=lambda e: self.h["on_fit"]()))

        def sep() -> ft.Container:
            return ft.Container(width=1, height=22, bgcolor=theme.BTN_BORDER)

        zoom_group = ft.Container(
            height=40,
            bgcolor=theme.BTN_BG,
            border=ft.Border.all(1, theme.BTN_BORDER),
            border_radius=ft.BorderRadius.all(8),
            padding=ft.Padding.symmetric(horizontal=2),
            content=ft.Row(
                [
                    self._icon_button(ft.Icons.REMOVE, "Zoom out", lambda e: self.h["on_zoom_out"]()),
                    sep(),
                    self._icon_button(ft.Icons.ADD, "Zoom in", lambda e: self.h["on_zoom_in"]()),
                    sep(),
                    self.zoom_box,
                    sep(),
                    ft.Container(
                        width=34, height=40, alignment=ft.Alignment.CENTER,
                        content=ft.PopupMenuButton(
                            tooltip="Zoom presets",
                            items=zoom_items,
                            content=ft.Icon(ft.Icons.ARROW_DROP_DOWN, size=22, color=theme.TEXT),
                        ),
                    ),
                ],
                spacing=0, tight=True, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

        row = ft.Row(
            [
                ft.Text("Scenario:", size=15, weight=ft.FontWeight.W_700, color=theme.TEXT),
                self.scenario_dd,
                _divider(),
                *[self._button(name, lambda e, n=name: self.h["on_algorithm"](n),
                               flex=ALGORITHM_FLEX[name])
                  for name in ALGORITHMS],
                _divider(),
                self._button("Run All", lambda e: self.h["on_run_all"](), primary=True, flex=84),
                _divider(),
                self._button(f"Benchmark ({BENCHMARK_RUNS:,} Runs)",
                             lambda e: self.h["on_benchmark"](), flex=182),
                _divider(),
                zoom_group,
                _divider(),
                self._button("Reset", lambda e: self.h["on_reset"](), flex=70),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self.view = ft.Container(
            content=row,
            bgcolor="#F4F2EE",
            border=ft.Border.all(1, theme.BORDER),
            border_radius=ft.BorderRadius.all(14),
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        )

    @staticmethod
    def _button(label: str, on_click, primary: bool = False, flex: int = 1) -> ft.Button:
        """Tombol abu muda; saat kursor di atasnya berubah jadi teal palet."""
        rest_bg = theme.TEAL if primary else theme.BTN_BG
        hover_bg = Toolbar.TEAL_HOVER if primary else theme.TEAL
        rest_fg = "#FFFFFF" if primary else theme.TEXT
        return ft.Button(
            content=ft.Text(label, size=14, weight=ft.FontWeight.W_600, no_wrap=True),
            on_click=on_click,
            height=40,
            expand=flex,
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.HOVERED: hover_bg, ft.ControlState.DEFAULT: rest_bg},
                color={ft.ControlState.HOVERED: "#FFFFFF", ft.ControlState.DEFAULT: rest_fg},
                side={ft.ControlState.HOVERED: ft.BorderSide(1, hover_bg),
                      ft.ControlState.DEFAULT: ft.BorderSide(1, theme.TEAL if primary else theme.BTN_BORDER)},
                animation_duration=120,
                elevation=0,
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=12),
            ),
        )

    @staticmethod
    def _icon_button(icon, tooltip: str, on_click) -> ft.IconButton:
        return ft.IconButton(
            icon=icon, icon_size=20, tooltip=tooltip, on_click=on_click,
            width=36, height=36,
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.HOVERED: theme.TEAL, ft.ControlState.DEFAULT: "#00000000"},
                icon_color={ft.ControlState.HOVERED: "#FFFFFF", ft.ControlState.DEFAULT: theme.TEXT},
                shape=ft.RoundedRectangleBorder(radius=6),
            ),
        )

    def _begin_edit(self, e=None) -> None:
        """Ganti label persen dengan kolom ketik."""
        if self.editing:
            return
        self.editing = True
        self.zoom_input.value = str(round(self.current_zoom * 100))
        self.zoom_box.content = self.zoom_input
        self.zoom_box.update()

    def _end_edit(self) -> None:
        self.editing = False
        self.zoom_box.content = self.zoom_label
        if self.mounted:
            self.zoom_box.update()

    def _apply_typed_zoom(self, e=None) -> None:
        """Baca angka yang diketik. Di luar 50-300 dibatasi oleh kanvas;
        input kosong atau tidak valid mengembalikan nilai zoom saat ini."""
        if not self.editing:
            return
        text = (self.zoom_input.value or "").strip()
        self._end_edit()
        if text.isdigit():
            self.h["on_zoom_set"](int(text) / 100)
        else:
            self.set_zoom(self.current_zoom)

    def set_zoom(self, zoom: float) -> None:
        self.current_zoom = zoom
        self.zoom_label.value = f"{round(zoom * 100)}%"
        if self.mounted:
            self.zoom_label.update()


# ==========================================================================
# Panel Information
# ==========================================================================
class InfoPanel:
    def __init__(self, state, on_pick_algorithm):
        self.state = state
        self.on_pick_algorithm = on_pick_algorithm
        self.mounted = False

        header = ft.Container(
            content=ft.Text("Information", size=22, weight=ft.FontWeight.W_700, color="#FFFFFF"),
            bgcolor=theme.TEAL,
            padding=ft.Padding.symmetric(horizontal=20, vertical=14),
        )
        self.body = ft.Column(spacing=14, scroll=ft.ScrollMode.AUTO, expand=True)
        self.view = ft.Container(
            width=400,
            bgcolor=theme.SURFACE,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=ft.BorderRadius.all(14),
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Column(
                [header, ft.Container(self.body, padding=20, expand=True)],
                spacing=0, expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
        )
        self.refresh()

    # ------------------------------------------------------------------
    def refresh(self) -> None:
        mode = self.state.panel_mode
        sections = [
            ft.Text("Cat Rescue Graph Simulator", size=22, weight=ft.FontWeight.W_700,
                    color=theme.TEXT),
            ft.Text("Visualize the rescue area and compare graph coloring algorithms "
                    "for different scenarios.", size=14, color=theme.TEXT_MUTED),
            ft.Divider(height=1, color=theme.BORDER),
        ]
        if mode == "node" and self.state.selected_node:
            sections += self._node_section()
        elif mode == "result" and self.state.active_algorithm:
            sections += self._result_section()
        elif mode == "compare" and self.state.results:
            sections += self._compare_section()
        else:
            sections += self._guide_section()
        sections += [ft.Divider(height=1, color=theme.BORDER)] + self._legend_section()

        self.body.controls = sections
        if self.mounted:
            self.body.update()

    # ------------------------------------------------------------------
    @staticmethod
    def _heading(text: str) -> ft.Text:
        return ft.Text(text, size=18, weight=ft.FontWeight.W_700, color=theme.TEXT)

    def _guide_section(self) -> list:
        def step(n: int, text: str) -> ft.Row:
            return ft.Row(
                [
                    ft.Container(
                        width=30, height=30, bgcolor=theme.GOLD, shape=ft.BoxShape.CIRCLE,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Text(str(n), size=14, weight=ft.FontWeight.W_700, color="#FFFFFF"),
                    ),
                    ft.Text(text, size=14, color=theme.TEXT, expand=True),
                ],
                spacing=12, vertical_alignment=ft.CrossAxisAlignment.START,
            )

        return [
            self._heading("How to Use"),
            step(1, "Select a node to see its details (e.g., neighbors, degree, scenario)."),
            step(2, "Choose a scenario to highlight its branch (Real World, Early Rescue, "
                    "or Alternative Access)."),
            step(3, "Run a graph coloring algorithm (Greedy, Welsh-Powell, or DSATUR) or "
                    "Run All to compare the results."),
        ]

    def _node_section(self) -> list:
        graph, node = self.state.graph, self.state.selected_node
        info = graph.node_info.get(node, {})
        coloring = self.state.coloring

        def row(label: str, value: str) -> ft.Row:
            return ft.Row(
                [ft.Text(label, size=13, color=theme.TEXT_MUTED, width=90),
                 ft.Text(value, size=14, color=theme.TEXT, expand=True)],
                vertical_alignment=ft.CrossAxisAlignment.START,
            )

        rows = [
            self._heading(f"{node}" + (f" · {info['name']}" if info.get("name") else "")),
        ]
        if info.get("description"):
            rows.append(ft.Text(info["description"], size=14, color=theme.TEXT))
        rows += [
            row("Scenario", graph.branch_of(node)),
            row("Degree", str(graph.degree(node))),
            row("Neighbors", ", ".join(graph.neighbors(node)) or "-"),
        ]
        if coloring:
            idx = coloring[node]
            rows.append(row("Color", theme.label_for_index(idx)))
        return rows

    def _result_section(self) -> list:
        result = self.state.results[self.state.active_algorithm]
        graph = self.state.graph

        def row(label: str, value: str) -> ft.Row:
            return ft.Row(
                [ft.Text(label, size=14, color=theme.TEXT_MUTED, width=110),
                 ft.Text(value, size=14, weight=ft.FontWeight.W_600, color=theme.TEXT)],
            )

        items = [
            self._heading("Coloring Summary"),
            row("Algorithm", result.name),
            row("Total nodes", str(len(graph.nodes))),
            row("Colors used", str(result.color_count)),
            row("Run time", theme.format_time(result.time_once)),
            ft.Container(height=4),
            self._heading("Color Assignment"),
        ]
        for idx, nodes in ColoringService.group_by_color(result.coloring):
            items.append(ft.Row(
                [
                    ft.Container(width=16, height=16, bgcolor=theme.color_for_index(idx),
                                 shape=ft.BoxShape.CIRCLE,
                                 border=ft.Border.all(1, theme.NODE_BORDER)),
                    ft.Text(theme.label_for_index(idx), size=14, weight=ft.FontWeight.W_600,
                            color=theme.TEXT, width=70),
                    ft.Text(", ".join(nodes), size=13, color=theme.TEXT, expand=True),
                ],
                vertical_alignment=ft.CrossAxisAlignment.START,
            ))
        return items

    def _compare_section(self) -> list:
        results = self.state.results

        def cell(text, width=None, bold=False, expand=False, color=theme.TEXT) -> ft.Text:
            return ft.Text(text, size=13, width=None if expand else width, expand=expand,
                           weight=ft.FontWeight.W_700 if bold else ft.FontWeight.NORMAL,
                           color=color)

        header = ft.Row([cell("Algorithm", expand=True, bold=True),
                         cell("Colors", 50, True),
                         cell("1 run", 62, True),
                         cell(f"Avg ×{BENCHMARK_RUNS:,}", 78, True)], spacing=6)
        items = [self._heading("Algorithm Comparison"), header]
        for name, r in results.items():
            active = name == self.state.active_algorithm
            items.append(ft.Container(
                on_click=lambda e, n=name: self.on_pick_algorithm(n),
                bgcolor=theme.BTN_BG if active else None,
                border_radius=ft.BorderRadius.all(6),
                padding=ft.Padding.symmetric(horizontal=4, vertical=6),
                tooltip="Show this coloring on the graph",
                content=ft.Row([cell(name, expand=True, bold=active),
                                cell(str(r.color_count), 50),
                                cell(theme.format_time(r.time_once), 62),
                                cell(theme.format_time(r.time_avg), 78)], spacing=6),
            ))
        items.append(ft.Text(ColoringService.comparison_summary(results),
                             size=14, color=theme.TEXT))
        items.append(ft.Text("Click a row to show its coloring on the graph.",
                             size=12, color=theme.TEXT_MUTED))
        return items

    def _legend_section(self) -> list:
        graph = self.state.graph

        def range_label(branch: str) -> str:
            if graph is None:
                return ""
            nodes = graph.branch_nodes(branch)
            nums = [int(m.group()) for n in nodes if (m := re.search(r"\d+", n))]
            if not nodes:
                return ""
            if nums and len(nums) == len(nodes):
                return f" (N{min(nums)} – N{max(nums)})"
            return f" ({len(nodes)} nodes)"

        rows = [self._heading("Legend (Scenario Branch)")]
        for branch in [theme.TRUNK_NAME] + theme.SCENARIO_NAMES:
            rows.append(ft.Row(
                [
                    ft.Container(width=46, height=16, bgcolor=theme.BRANCH_COLORS[branch],
                                 border_radius=ft.BorderRadius.all(8)),
                    ft.Text(branch + range_label(branch), size=14, color=theme.TEXT),
                ],
                spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ))
        return rows
