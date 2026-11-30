"""Panel bawah (toolbar) dan panel kanan (Information)."""
from __future__ import annotations

import re

import flet as ft

from . import theme
from .canvas import ZOOM_LEVELS
from .state import ALGORITHM_INFO, ALGORITHMS, BENCHMARK_RUNS, ColoringService

ZOOM_MENU = ZOOM_LEVELS   # 50% sampai 100% (graf statis)
# Lebar relatif tombol algoritma (sebanding dengan lebar teksnya)
ALGORITHM_FLEX = {"Greedy": 80, "Welsh-Powell": 127, "DSATUR": 90}


def _menu_option(key: str, mono: bool = False) -> ft.DropdownOption:
    """Pilihan dropdown dengan teks teal gelap dari palet (bukan hitam)."""
    return ft.DropdownOption(
        key=key, text=key,
        content=ft.Text(key, size=13, color=theme.MENU_TEXT,
                        font_family=theme.F_MONO if mono else theme.F_BODY_BOLD))


def _divider() -> ft.Container:
    return ft.Container(width=1, height=32, bgcolor=theme.BORDER)


# ==========================================================================
# Toolbar
# ==========================================================================
class Toolbar:
    TEAL_HOVER = theme.TEAL_DARK  # teal lebih gelap untuk Run All saat disorot

    def __init__(self, handlers: dict):
        """`handlers`: on_scenario, on_algorithm(name), on_run_all, on_benchmark,
        on_zoom_in, on_zoom_out, on_zoom_set(value), on_fit, on_reset."""
        self.h = handlers
        self.mounted = False
        self.current_zoom = 1.0

        # Lebar relatif (flex) tiap kontrol: toolbar mengisi seluruh lebar jendela.
        self.scenario_dd = ft.Dropdown(
            value=theme.FULL_GRAPH,
            options=[_menu_option(s) for s in theme.SCENARIO_OPTIONS],
            on_select=lambda e: self.h["on_scenario"](self.scenario_dd.value),
            expand=150, height=40, dense=True, enable_search=False,
            filled=True, fill_color=theme.SURFACE,
            border_color=theme.BTN_BORDER, border_radius=8,
            text_size=14, color=theme.MENU_TEXT,
            bgcolor=theme.MENU_BG,
            menu_style=ft.MenuStyle(bgcolor=theme.MENU_BG),
            text_style=ft.TextStyle(font_family=theme.F_BODY_BOLD, color=theme.MENU_TEXT),
            content_padding=ft.Padding.symmetric(horizontal=12, vertical=0),
        )

        # Kotak persen: label biasa yang di-center (selalu sejajar dengan panah).
        # Diklik -> berubah jadi kolom ketik; Enter atau klik di luar -> kembali ke label.
        self.editing = False
        self.zoom_label = ft.Text("100%", size=14, font_family=theme.F_MONO_BOLD, color=theme.TEXT)
        self.zoom_input = ft.TextField(
            value="100",
            autofocus=True,
            border=ft.InputBorder.NONE,
            text_align=ft.TextAlign.CENTER,
            text_size=14,
            text_style=ft.TextStyle(font_family=theme.F_MONO_BOLD, color=theme.TEXT),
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
            tooltip="Click to type a zoom value (50-100)",
            on_click=self._begin_edit,
            content=self.zoom_label,
        )

        zoom_items = [
            ft.PopupMenuItem(content=ft.Text(f'{int(z * 100)}%', color=theme.MENU_TEXT, font_family=theme.F_BODY_BOLD),
                             on_click=lambda e, z=z: self.h["on_zoom_set"](z))
            for z in ZOOM_MENU
        ]
        zoom_items.append(ft.PopupMenuItem(content=ft.Text('Fit to Screen', color=theme.MENU_TEXT, font_family=theme.F_BODY_BOLD),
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
                            bgcolor=theme.MENU_BG,
                            content=ft.Icon(ft.Icons.ARROW_DROP_DOWN, size=22, color=theme.TEXT),
                        ),
                    ),
                ],
                spacing=0, tight=True, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

        row = ft.Row(
            [
                ft.Text("Scenario:", size=14, font_family=theme.F_HEAD_BOLD, color=theme.TEXT),
                self.scenario_dd,
                _divider(),
                *[self._button(name, lambda e, n=name: self.h["on_algorithm"](n),
                               flex=ALGORITHM_FLEX[name])
                  for name in ALGORITHMS],
                _divider(),
                self._button("Run All", lambda e: self.h["on_run_all"](), primary=True, flex=84),
                _divider(),
                self._button(f"Benchmark ({BENCHMARK_RUNS:,} Runs)",
                             lambda e: self.h["on_benchmark"](), flex=182, accent="gold"),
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
            bgcolor=theme.TOOLBAR_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=ft.BorderRadius.all(14),
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        )

    @staticmethod
    def _button(label: str, on_click, primary: bool = False, flex: int = 1,
                accent: str | None = None, height: int = 40) -> ft.Button:
        """Tombol abu muda; saat kursor di atasnya berubah jadi teal palet.
        `primary` = teal penuh (Run All); `accent="gold"` = aksen emas (Benchmark)."""
        if accent == "gold":
            rest_bg = theme.blend(theme.GOLD, "#FFFFFF", 0.16)
            rest_fg, rest_side = theme.GOLD_TEXT, theme.GOLD
            hover_bg, hover_fg = theme.GOLD, theme.TEXT
        elif accent == "red":
            rest_bg = theme.DANGER_BG
            rest_fg, rest_side = theme.DANGER_TEXT, theme.DANGER_BORDER
            hover_bg, hover_fg = theme.DANGER, "#FFFFFF"
        elif primary:
            rest_bg, rest_fg, rest_side = theme.TEAL, "#FFFFFF", theme.TEAL
            hover_bg, hover_fg = Toolbar.TEAL_HOVER, "#FFFFFF"
        else:
            rest_bg, rest_fg, rest_side = theme.BTN_BG, theme.TEXT, theme.BTN_BORDER
            hover_bg, hover_fg = theme.TEAL, "#FFFFFF"
        return ft.Button(
            content=ft.Text(label, size=13, font_family=theme.F_HEAD, no_wrap=True),
            on_click=on_click,
            height=height,
            expand=flex,
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.HOVERED: hover_bg, ft.ControlState.DEFAULT: rest_bg},
                color={ft.ControlState.HOVERED: hover_fg, ft.ControlState.DEFAULT: rest_fg},
                side={ft.ControlState.HOVERED: ft.BorderSide(1, hover_bg),
                      ft.ControlState.DEFAULT: ft.BorderSide(1, rest_side)},
                animation_duration=120,
                elevation=0,
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=10),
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

    def set_scenario(self, value: str) -> None:
        """Samakan dropdown dengan pilihan dari chip legenda."""
        self.scenario_dd.value = value
        if self.mounted:
            self.scenario_dd.update()

    def set_zoom(self, zoom: float) -> None:
        self.current_zoom = zoom
        self.zoom_label.value = f"{round(zoom * 100)}%"
        if self.mounted:
            self.zoom_label.update()


# ==========================================================================
# Panel Information
# ==========================================================================
def _pill_row(controls: list) -> ft.Row:
    return ft.Row(controls, wrap=True, spacing=6, run_spacing=6)


class InfoPanel:
    def __init__(self, state, handlers: dict):
        """`handlers`: on_pick_algorithm(name), on_select_node(node),
        on_dyn_pick(which, value), on_close_edge(), on_add_edge(), on_restore()."""
        self.state = state
        self.h = handlers
        self.on_pick_algorithm = handlers["on_pick_algorithm"]
        self.on_select_node = handlers["on_select_node"]
        self.mounted = False

        self.body = ft.Column(
            spacing=14, scroll=ft.ScrollMode.AUTO, expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        header = ft.Container(
            content=ft.Text("Information", size=22, font_family=theme.F_HEAD_BOLD, color="#FFFFFF"),
            bgcolor=theme.TEAL,
            padding=ft.Padding.symmetric(horizontal=20, vertical=14),
        )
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
        sections = []
        if self.state.graph is None:
            sections.append(self._alert())
        cards = [
            self._inspector_card(),
            self._results_card(),
            self._dynamic_card(),
            self._model_card(),
        ]
        for i, card in enumerate(cards):   # blok ganjil dan genap berselang-seling, kontras halus
            card.bgcolor = theme.CARD_ALT if i % 2 else theme.CARD_BG
        sections += cards
        self.body.controls = sections
        if self.mounted:
            self.body.update()

    # -- potongan kecil -------------------------------------------------
    @staticmethod
    def _card(title: str, controls: list, trailing=None) -> ft.Container:
        head = [ft.Text(title.upper(), size=12, font_family=theme.F_HEAD_HEAVY,
                        color=theme.HEADING, expand=True)]
        if trailing is not None:
            head.append(trailing)
        return ft.Container(
            padding=ft.Padding.all(14),
            bgcolor=theme.CARD_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=ft.BorderRadius.all(12),
            content=ft.Column([ft.Row(head)] + controls, spacing=10,
                              horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        )

    @staticmethod
    def _muted(text: str) -> ft.Text:
        return ft.Text(text, size=13, color=theme.TEXT_MUTED, font_family=theme.F_BODY)

    @staticmethod
    def _kv(label: str, value_control) -> ft.Row:
        return ft.Row(
            [ft.Text(label, size=13, color=theme.TEXT_MUTED, width=92, font_family=theme.F_BODY), value_control],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    @staticmethod
    def _dot(color: str, size: int = 10) -> ft.Container:
        return ft.Container(width=size, height=size, bgcolor=color, shape=ft.BoxShape.CIRCLE)

    def _alert(self) -> ft.Container:
        title = self.state.load_error_title or "No graph loaded"
        detail = self.state.load_error or "Graph data is not available."
        return ft.Container(
            padding=ft.Padding.all(12),
            bgcolor=theme.ALERT_BG,
            border=ft.Border.all(1, theme.ALERT_BORDER),
            border_radius=ft.BorderRadius.all(12),
            content=ft.Row(
                [
                    ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, size=22, color=theme.ALERT_TEXT),
                    ft.Column(
                        [ft.Text(title, size=14, color=theme.ALERT_TEXT, font_family=theme.F_BODY_BOLD),
                         ft.Text(detail, size=13, color=theme.ALERT_TEXT, font_family=theme.F_BODY)],
                        spacing=2, expand=True),
                ],
                vertical_alignment=ft.CrossAxisAlignment.START, spacing=10,
            ),
        )

    # -- node inspector ---------------------------------------------------
    def _inspector_card(self) -> ft.Container:
        graph, node = self.state.graph, self.state.selected_node
        if graph is None:
            return self._card("Node Inspector", [self._muted("No graph loaded.")])
        if node is None:
            return self._card("Node Inspector",
                              [self._muted("Click a node on the graph to inspect it.")])

        info = graph.node_info.get(node, {})
        branch = graph.branch_of(node)
        neighbors = graph.neighbors(node)
        coloring = self.state.coloring

        head = ft.Row(
            [
                ft.Container(
                    padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                    bgcolor=theme.TEAL_DARK, border_radius=ft.BorderRadius.all(8),
                    content=ft.Text(node, size=14, font_family=theme.F_MONO_BOLD, color="#FFFFFF")),
                ft.Text(info.get('name', ''), size=15, color=theme.TEXT, expand=True, font_family=theme.F_BODY_BOLD),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=10,
        )
        rows = [head]
        if info.get("description"):
            rows.append(ft.Text(info['description'], size=13, color=theme.TEXT, font_family=theme.F_BODY))

        rows.append(self._kv("Scenario", ft.Row(
            [self._dot(theme.BRANCH_COLORS[branch]), ft.Text(branch, size=13, color=theme.TEXT, font_family=theme.F_BODY)],
            spacing=6, tight=True)))
        rows.append(self._kv("Degree", ft.Text(str(len(neighbors)), size=13,
                                               font_family=theme.F_MONO_BOLD, color=theme.TEXT)))

        chips = [
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=9, vertical=3),
                bgcolor=theme.SURFACE, border=ft.Border.all(1, theme.BORDER),
                border_radius=ft.BorderRadius.all(12), ink=True,
                tooltip=f"Select {n}",
                on_click=lambda e, n=n: self.on_select_node(n),
                content=ft.Text(n, size=12, font_family=theme.F_MONO, color=theme.TEXT))
            for n in neighbors
        ]
        rows.append(ft.Row(
            [ft.Text('Neighbors', size=13, color=theme.TEXT_MUTED, width=92, font_family=theme.F_BODY),
             ft.Container(_pill_row(chips) if chips else ft.Text('-', size=13, font_family=theme.F_BODY), expand=True)],
            vertical_alignment=ft.CrossAxisAlignment.START))

        if coloring:
            idx = coloring[node]
            color_ctrl = ft.Row(
                [ft.Container(width=14, height=14, bgcolor=theme.color_for_index(idx),
                              shape=ft.BoxShape.CIRCLE, border=ft.Border.all(1, theme.NODE_BORDER)),
                 ft.Text(f'{theme.label_for_index(idx)} · {self.state.active_algorithm}', size=13, color=theme.TEXT, font_family=theme.F_BODY)],
                spacing=6, tight=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        else:
            color_ctrl = ft.Text('Not colored yet', size=13, color=theme.TEXT_MUTED, font_family=theme.F_BODY)
        rows.append(self._kv("Assigned color", color_ctrl))
        return self._card("Node Inspector", rows)

    # -- hasil algoritma ----------------------------------------------------
    @staticmethod
    def _tile(value: str, label: str) -> ft.Container:
        return ft.Container(
            expand=1, padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            bgcolor=theme.SURFACE, border=ft.Border.all(1, theme.BORDER),
            border_radius=ft.BorderRadius.all(10),
            content=ft.Column(
                [ft.Text(value, size=18, font_family=theme.F_MONO_BOLD, color=theme.TEXT),
                 ft.Text(label, size=11, color=theme.TEXT_MUTED, font_family=theme.F_BODY)],
                spacing=0, tight=True),
        )

    def _results_card(self) -> ft.Container:
        view = self.state.results_view
        if view == "single" and self.state.active_algorithm in self.state.results:
            return self._single_result()
        if view == "compare" and self.state.results:
            return self._compare_result()
        return self._card("Algorithm Results",
                          [self._muted("Run an algorithm to see its result here.")])

    def _single_result(self) -> ft.Container:
        result = self.state.results[self.state.active_algorithm]
        tiles = [self._tile(str(result.color_count), "Colors used"),
                 self._tile(theme.format_time(result.time_once), "Run time"),
                 self._tile(str(len(self.state.graph.nodes)), "Total nodes")]
        items = [_tiles_row(tiles)]
        if result.time_avg is not None:
            items.append(ft.Text(f'Average over {BENCHMARK_RUNS:,} runs: {theme.format_time(result.time_avg)}', size=12, color=theme.TEXT_MUTED, font_family=theme.F_BODY))
        items.append(ft.Divider(height=1, color=theme.BORDER))
        for idx, nodes in ColoringService.group_by_color(result.coloring):
            # setiap kolom memakai tinggi baris yang sama (20 px) dan rata tengah vertikal,
            # sehingga lingkaran warna, label "Color N", dan baris pertama daftar node sejajar
            items.append(ft.Row(
                [
                    ft.Container(
                        width=20, height=20, alignment=ft.Alignment.CENTER,
                        content=ft.Container(width=14, height=14, bgcolor=theme.color_for_index(idx),
                                             shape=ft.BoxShape.CIRCLE,
                                             border=ft.Border.all(1, theme.NODE_BORDER))),
                    ft.Container(
                        width=64, height=20, alignment=ft.Alignment.CENTER_LEFT,
                        content=ft.Text(theme.label_for_index(idx), size=13, color=theme.TEXT,
                                        font_family=theme.F_BODY_BOLD)),
                    ft.Container(
                        expand=True, padding=ft.Padding.only(top=2),
                        content=ft.Text(", ".join(nodes), size=12, font_family=theme.F_MONO,
                                        color=theme.TEXT)),
                ],
                spacing=6, vertical_alignment=ft.CrossAxisAlignment.START,
            ))
        badge = ft.Text(f"{result.name} · {ALGORITHM_INFO[result.name]['kind']}", size=12,
                        font_family=theme.F_HEAD_BOLD, color=theme.TEAL)
        return self._card("Algorithm Results", items, trailing=badge)

    def _compare_result(self) -> ft.Container:
        results = self.state.results

        def cell(text, width=None, bold=False, expand=False, mono=False, head=False) -> ft.Text:
            if head:
                family = theme.F_HEAD
            elif mono:
                family = theme.F_MONO
            else:
                family = theme.F_BODY_BOLD if bold else theme.F_BODY
            return ft.Text(text, size=11 if head else 12, width=None if expand else width,
                           expand=expand, font_family=family, color=theme.TEXT)

        items = [ft.Row([cell("Algorithm", expand=True, head=True), cell("Colors", 46, head=True),
                         cell("1 run", 62, head=True),
                         cell(f"Avg ×{BENCHMARK_RUNS:,}", 76, head=True)],
                        spacing=6)]
        for name, r in results.items():
            active = name == self.state.active_algorithm
            items.append(ft.Container(
                on_click=lambda e, n=name: self.on_pick_algorithm(n),
                ink=True,
                bgcolor=theme.blend(theme.TEAL, "#FFFFFF", 0.14) if active else None,
                border_radius=ft.BorderRadius.all(6),
                padding=ft.Padding.symmetric(horizontal=4, vertical=6),
                tooltip="Show this coloring on the graph",
                content=ft.Row([ft.Row([cell(name, bold=True), self._kind_tag(name)],
                                       spacing=6, expand=True),
                                cell(str(r.color_count), 46, mono=True),
                                cell(theme.format_time(r.time_once), 62, mono=True),
                                cell(theme.format_time(r.time_avg), 76, mono=True)], spacing=6),
            ))
        items.append(ft.Text(ColoringService.comparison_summary(results), size=13, color=theme.TEXT, font_family=theme.F_BODY))
        items.append(ft.Text('Click a row to show its coloring on the graph.', size=11, color=theme.TEXT_MUTED, font_family=theme.F_BODY))
        return self._card("Algorithm Comparison", items)

    # -- tag Basic / Advance -----------------------------------------------------
    @staticmethod
    def _kind_tag(name: str) -> ft.Container:
        kind = ALGORITHM_INFO[name]["kind"]
        color = theme.SAGE if kind == "Basic" else theme.GOLD
        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=6, vertical=1),
            bgcolor=theme.blend(color, "#FFFFFF", 0.25),
            border=ft.Border.all(1, theme.blend(color, "#FFFFFF", 0.7)),
            border_radius=ft.BorderRadius.all(8),
            content=ft.Text(kind, size=10, font_family=theme.F_HEAD, color=theme.TEXT),
        )

    # -- simulasi graf dinamis -----------------------------------------------------
    def _node_dd(self, value, which: str) -> ft.Dropdown:
        dd = ft.Dropdown(
            value=value, expand=1, height=36, dense=True, enable_search=False,
            filled=True, fill_color=theme.SURFACE, border_color=theme.BORDER,
            border_radius=8, text_size=13,
            color=theme.MENU_TEXT,
            bgcolor=theme.MENU_BG,
            menu_style=ft.MenuStyle(bgcolor=theme.MENU_BG),
            text_style=ft.TextStyle(font_family=theme.F_MONO, color=theme.MENU_TEXT),
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=0),
            options=[_menu_option(n, mono=True) for n in self.state.graph.nodes],
        )
        dd.on_select = lambda e: self.h["on_dyn_pick"](which, dd.value)
        return dd

    @staticmethod
    def _banner(text: str, bg: str, border: str, fg: str, icon) -> ft.Container:
        return ft.Container(
            padding=ft.Padding.all(10), bgcolor=bg, border=ft.Border.all(1, border),
            border_radius=ft.BorderRadius.all(10),
            content=ft.Row(
                [ft.Icon(icon, size=18, color=fg),
                 ft.Text(text, size=12, color=fg, font_family=theme.F_BODY, expand=True)],
                spacing=8, vertical_alignment=ft.CrossAxisAlignment.START),
        )

    def _dynamic_status(self):
        st, graph = self.state, self.state.graph
        if not graph.is_modified:
            return None
        if not st.results:
            return self._muted("Run an algorithm to see how it reacts to the change.")
        coloring = st.coloring
        conflicts = graph.conflicts(coloring) if coloring else []
        if conflicts:
            shown = ", ".join(f"{a}–{b}" for a, b in conflicts[:4])
            more = f" +{len(conflicts) - 4} more" if len(conflicts) > 4 else ""
            k = len(set(coloring.values()))
            return self._banner(
                f"{len(conflicts)} conflict{'s' if len(conflicts) > 1 else ''} ({shown}{more}). "
                f"The {st.active_algorithm} coloring shown ({k} colors) is no longer feasible. "
                "Re-run to recompute it.",
                theme.DANGER_BG, theme.DANGER_BORDER, theme.DANGER_TEXT, ft.Icons.ERROR_OUTLINE)
        if st.active_algorithm in st.fresh:
            return self._banner(
                f"{st.active_algorithm} was recomputed from scratch on the modified graph.",
                theme.blend(theme.TEAL, "#FFFFFF", 0.12), theme.blend(theme.TEAL, "#FFFFFF", 0.5),
                theme.TEAL, ft.Icons.CHECK_CIRCLE_OUTLINE)
        return self._banner(
            "The graph changed. The coloring shown has no conflicts, but it may no longer be "
            "minimal. Re-run to find out.",
            theme.ALERT_BG, theme.ALERT_BORDER, theme.ALERT_TEXT, ft.Icons.WARNING_AMBER_ROUNDED)

    def _dynamic_report(self):
        st = self.state
        rows = [n for n in ALGORITHMS if n in st.fresh and n in st.baseline and n in st.results]
        if not rows:
            return None

        def cell(text, width=None, expand=False, head=False, mono=False):
            family = theme.F_HEAD if head else (theme.F_MONO if mono else theme.F_BODY_BOLD)
            return ft.Text(text, size=11 if head else 12, width=None if expand else width,
                           expand=expand, font_family=family, color=theme.TEXT)

        items = [ft.Row([cell("Algorithm", expand=True, head=True), cell("Before", 48, head=True),
                         cell("After", 44, head=True), cell("Change", 52, head=True)], spacing=6)]
        for n in rows:
            before, after = st.baseline[n], st.results[n].color_count
            delta = after - before
            change = "same" if delta == 0 else f"{delta:+d}"
            items.append(ft.Row([cell(n, expand=True), cell(str(before), 48, mono=True),
                                 cell(str(after), 44, mono=True), cell(change, 52, mono=True)],
                                spacing=6))
        items.append(ft.Text("All three algorithms recompute from scratch after a change; "
                             "none updates its previous solution incrementally.",
                             size=11, color=theme.TEXT_MUTED, font_family=theme.F_BODY))
        return ft.Column(items, spacing=6)

    def _dynamic_card(self) -> ft.Container:
        st, graph = self.state, self.state.graph
        if graph is None:
            return self._card("Dynamic Graph Simulation", [self._muted("No graph loaded.")])

        t_badge = ft.Text(f"t = {st.dyn_t}", size=12, font_family=theme.F_MONO_BOLD, color=theme.TEAL)
        controls = [
            ft.Text("Pick two nodes, then close their edge or add a new conflict edge.",
                    size=12, color=theme.TEXT_MUTED, font_family=theme.F_BODY),
            ft.Row([self._node_dd(st.dyn_a, "a"),
                    ft.Text("–", size=14, color=theme.TEXT_MUTED, font_family=theme.F_MONO),
                    self._node_dd(st.dyn_b, "b")], spacing=8,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Row([
                Toolbar._button("Close edge", lambda e: self.h["on_close_edge"](),
                                accent="red", height=34),
                Toolbar._button("Add edge", lambda e: self.h["on_add_edge"](), height=34),
            ], spacing=8),
        ]
        status = self._dynamic_status()
        if status is not None:
            controls.append(status)
        report = self._dynamic_report()
        if report is not None:
            controls.append(report)
        if st.dyn_log:
            controls.append(ft.Column(
                [ft.Text(line, size=11, font_family=theme.F_MONO, color=theme.TEXT_MUTED)
                 for line in st.dyn_log[-5:]], spacing=2))
        if graph.is_modified or st.dyn_log:
            controls.append(Toolbar._button("Restore original graph",
                                            lambda e: self.h["on_restore"](), height=34))
        return self._card("Dynamic Graph Simulation", controls, trailing=t_badge)

    # -- model graf + pipeline (bisa dilipat) ---------------------------------------
    def _toggle_model(self, e=None) -> None:
        self.state.pipeline_open = not self.state.pipeline_open
        self.refresh()

    def _model_card(self) -> ft.Container:
        st, graph = self.state, self.state.graph
        open_ = st.pipeline_open
        header = ft.Container(
            on_click=self._toggle_model, ink=True, border_radius=ft.BorderRadius.all(8),
            content=ft.Row(
                [ft.Text("GRAPH MODEL & PIPELINE", size=12, font_family=theme.F_HEAD_HEAVY,
                         color=theme.HEADING, expand=True),
                 ft.Icon(ft.Icons.EXPAND_LESS if open_ else ft.Icons.EXPAND_MORE,
                         size=20, color=theme.TEXT_MUTED)],
                vertical_alignment=ft.CrossAxisAlignment.CENTER),
        )
        controls = [header]
        if open_ and graph is not None:
            v, e = len(graph.nodes), len(graph.edges)
            controls.append(_tiles_row([
                self._tile(str(v), "Vertices"),
                self._tile(str(e), "Edges" + (" (modified)" if graph.is_modified else "")),
                self._tile(str(graph.max_degree), "Max degree"),
            ]))
            controls.append(ft.Text(
                "Vertex = a step in the rescue story. Edge = a link between two steps. Edges are "
                "drawn with arrows (directed, unweighted), but for coloring two linked vertices "
                "are neighbors in both directions and must get different colors.",
                size=12, color=theme.TEXT_MUTED, font_family=theme.F_BODY))

            def stage(label: str, color: str, body: list) -> ft.Container:
                return ft.Container(
                    padding=ft.Padding.only(left=10, top=10, bottom=10, right=4),
                    bgcolor=theme.SURFACE,
                    border=ft.Border.all(1, theme.BORDER), border_radius=ft.BorderRadius.all(10),
                    content=ft.Column(
                        [ft.Container(
                            padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                            bgcolor=theme.blend(color, "#FFFFFF", 0.22),
                            border_radius=ft.BorderRadius.all(8),
                            content=ft.Text(label, size=10, font_family=theme.F_HEAD_BOLD,
                                            color=theme.TEXT))] + body, spacing=6,
                        horizontal_alignment=ft.CrossAxisAlignment.START))

            # Tabel adjacency: kolom Node tetap, kolom Neighbors melebar mengikuti lebar panel
            # dan membungkus baris bila panjang. Ada jarak (gutter) di kanan baris supaya
            # scrollbar berada di tepi kanan, tidak menimpa teks.
            def adj_row(node_text, neighbors_text, head=False) -> ft.Container:
                family = theme.F_HEAD if head else theme.F_MONO
                return ft.Container(
                    padding=ft.Padding.only(right=16),
                    content=ft.Row(
                        [ft.Container(width=40, content=ft.Text(
                            node_text, size=11, font_family=theme.F_HEAD if head else theme.F_MONO_BOLD,
                            color=theme.TEXT)),
                         ft.Text(neighbors_text, size=11, font_family=family, color=theme.TEXT,
                                 expand=True)],
                        spacing=8, vertical_alignment=ft.CrossAxisAlignment.START))

            adj = [adj_row(n, ", ".join(graph.neighbors(n)) or "-") for n in graph.nodes]
            controls.append(stage("INPUT", theme.TEAL, [
                ft.Text(f"Adjacency list, {v} vertices, {e} edges (arrows ignored)",
                        size=12, font_family=theme.F_BODY, color=theme.TEXT_MUTED),
                adj_row("Node", "Neighbors", head=True),
                ft.Container(height=150, content=ft.Column(adj, spacing=3, scroll=ft.ScrollMode.AUTO)),
            ]))

            proc = []
            for name, info in ALGORITHM_INFO.items():
                active = name == st.active_algorithm
                proc.append(ft.Container(
                    padding=ft.Padding.all(6),
                    bgcolor=theme.blend(theme.TEAL, "#FFFFFF", 0.10) if active else None,
                    border_radius=ft.BorderRadius.all(8),
                    content=ft.Column([
                        ft.Row([ft.Text(name, size=12, font_family=theme.F_BODY_BOLD, color=theme.TEXT),
                                self._kind_tag(name)], spacing=6),
                        ft.Text(info["rule"], size=11, font_family=theme.F_BODY, color=theme.TEXT_MUTED),
                    ], spacing=2)))
            controls.append(stage("PROCESS", theme.GOLD, proc))

            if st.active_algorithm in st.results:
                r = st.results[st.active_algorithm]
                out = [ft.Text(f"{r.name}: {r.color_count} colors (objective value)", size=12,
                               font_family=theme.F_BODY_BOLD, color=theme.TEXT),
                       ft.Text(f"Run time {theme.format_time(r.time_once)}"
                               + (f", average {theme.format_time(r.time_avg)}" if r.time_avg else ""),
                               size=12, font_family=theme.F_MONO, color=theme.TEXT_MUTED)]
            else:
                out = [ft.Text("Run an algorithm to see colors used and run time.", size=12,
                               font_family=theme.F_BODY, color=theme.TEXT_MUTED)]
            controls.append(stage("OUTPUT", theme.SAGE, out))
        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=14, vertical=10),
            bgcolor=theme.CARD_BG, border=ft.Border.all(1, theme.BORDER),
            border_radius=ft.BorderRadius.all(12),
            content=ft.Column(controls, spacing=10,
                              horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        )


def _tiles_row(tiles: list) -> ft.Row:
    return ft.Row(tiles, spacing=8)
