"""Kanvas graf statis: dot grid, node, edge berarah, zoom (50-100%), dan klik node.

Graf tidak bisa digeser (tidak ada pan) dan selalu berada di tengah, sehingga gambar hanya
disusun ulang saat state berubah, bukan terus-menerus saat mouse bergerak."""
from __future__ import annotations

import math

import flet as ft
import flet.canvas as cv

from . import theme

NODE_RADIUS = 24          # satuan dunia; dikali zoom saat digambar
ZOOM_MIN = 0.5
ZOOM_MAX = 1.0   # graf statis: 100% sudah menampilkan seluruh graf
ZOOM_LEVELS = [0.5, 0.6, 0.75, 0.9, 1.0]
GRID_SPACING = 24
FIT_MARGIN = 60           # piksel kosong di tepi saat Fit to Screen


class GraphCanvas:
    def __init__(self, state, on_node_selected, on_zoom_changed):
        self.state = state
        self.on_node_selected = on_node_selected
        self.on_zoom_changed = on_zoom_changed

        self.zoom = 1.0
        self.ox = 0.0   # posisi layar titik asal dunia (0, 0)
        self.oy = 0.0
        self.width = 0.0
        self.height = 0.0
        self.ready = False  # True setelah kanvas dipasang dan ukurannya diketahui

        self.grid = cv.Canvas(left=0, top=0, right=0, bottom=0, on_resize=self._on_resize)
        self.layer = cv.Canvas(left=0, top=0, right=0, bottom=0)

        title = state.load_error_title or "No graph loaded"
        detail = state.load_error or "Graph data is not available."
        self.empty_hint = ft.Container(
            left=0, top=0, right=0, bottom=0,
            alignment=ft.Alignment.CENTER,
            visible=state.graph is None,
            content=ft.Container(
                width=360, padding=22,
                bgcolor=theme.CARD_BG,
                border=ft.Border.all(1, theme.BORDER),
                border_radius=ft.BorderRadius.all(14),
                content=ft.Column(
                    [
                        ft.Icon(ft.Icons.ACCOUNT_TREE, size=36, color=theme.TRUNK),
                        ft.Text("The graph will appear here", size=17,
                                font_family=theme.F_HEAD_BOLD, color=theme.TEXT),
                        ft.Text(f'{title}. {detail}', size=13, color=theme.TEXT_MUTED, text_align=ft.TextAlign.CENTER, font_family=theme.F_BODY),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8, tight=True,
                ),
            ),
        )

        detector = ft.GestureDetector(
            content=ft.Stack([self.grid, self.layer, self.empty_hint]),
            on_tap_down=self._on_tap_down,
            on_scroll=self._on_scroll,
            drag_interval=25,
            mouse_cursor=ft.MouseCursor.BASIC,
        )
        self.view = ft.Container(
            content=detector,
            bgcolor=theme.CANVAS_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=ft.BorderRadius.all(14),
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            expand=True,
        )

    # ------------------------------------------------------------------
    # Koordinat
    # ------------------------------------------------------------------
    def _to_screen(self, node: str) -> tuple[float, float]:
        x, y = self.state.graph.positions[node]
        return self.ox + x * self.zoom, self.oy + y * self.zoom

    def _bounds(self) -> tuple[float, float, float, float]:
        xs = [p[0] for p in self.state.graph.positions.values()]
        ys = [p[1] for p in self.state.graph.positions.values()]
        return min(xs), min(ys), max(xs), max(ys)

    def _center_graph(self) -> None:
        x0, y0, x1, y1 = self._bounds()
        self.ox = self.width / 2 - (x0 + x1) / 2 * self.zoom
        self.oy = self.height / 2 - (y0 + y1) / 2 * self.zoom

    # ------------------------------------------------------------------
    # Kontrol tampilan
    # ------------------------------------------------------------------
    def set_zoom(self, value: float) -> None:
        """Atur zoom (dibatasi 50-100%); graf tetap di tengah kanvas."""
        self.zoom = max(ZOOM_MIN, min(ZOOM_MAX, value))
        if self.state.graph is not None and self.ready:
            self._center_graph()
        self.on_zoom_changed(self.zoom)
        self.render()

    def zoom_in(self) -> None:
        nxt = next((z for z in ZOOM_LEVELS if z > self.zoom + 1e-6), ZOOM_MAX)
        self.set_zoom(nxt)

    def zoom_out(self) -> None:
        prev = next((z for z in reversed(ZOOM_LEVELS) if z < self.zoom - 1e-6), ZOOM_MIN)
        self.set_zoom(prev)

    def fit(self) -> None:
        """Sesuaikan zoom agar seluruh graf terlihat (tetap dalam 50-300%)."""
        if self.state.graph is None or not self.ready:
            return
        x0, y0, x1, y1 = self._bounds()
        bw = max(x1 - x0, 1) + 2 * NODE_RADIUS
        bh = max(y1 - y0, 1) + 2 * NODE_RADIUS
        z = min((self.width - FIT_MARGIN) / bw, (self.height - FIT_MARGIN) / bh)
        self.zoom = max(ZOOM_MIN, min(ZOOM_MAX, z))
        self._center_graph()
        self.on_zoom_changed(self.zoom)
        self.render()

    def reset_view(self) -> None:
        """Kembali ke 100% dengan graf di tengah."""
        self.zoom = 1.0
        if self.state.graph is not None and self.ready:
            self._center_graph()
        self.on_zoom_changed(self.zoom)
        self.render()

    # ------------------------------------------------------------------
    # Event
    # ------------------------------------------------------------------
    def _on_resize(self, e) -> None:
        self.width, self.height = e.width, e.height
        self._draw_grid()
        if not self.ready:
            self.ready = True
            self.reset_view()
        else:                      # graf statis: cukup ditengahkan ulang saat ukuran berubah
            if self.state.graph is not None:
                self._center_graph()
            self.render()

    def _on_scroll(self, e) -> None:
        if self.state.graph is None:
            return
        factor = 1.1 if e.scroll_delta.y < 0 else 1 / 1.1
        self.set_zoom(self.zoom * factor)

    def _on_tap_down(self, e) -> None:
        if self.state.graph is None:
            return
        self.on_node_selected(self._hit_test(e.local_position.x, e.local_position.y))

    def _hit_test(self, px: float, py: float) -> str | None:
        radius = NODE_RADIUS * self.zoom
        for node in reversed(self.state.graph.nodes):
            nx, ny = self._to_screen(node)
            if (px - nx) ** 2 + (py - ny) ** 2 <= radius ** 2:
                return node
        return None

    # ------------------------------------------------------------------
    # Menggambar
    # ------------------------------------------------------------------
    def _draw_grid(self) -> None:
        """Dot grid halus: satu bentuk `Points` berisi semua titik."""
        points = []
        y = GRID_SPACING / 2
        while y < self.height:
            x = GRID_SPACING / 2
            while x < self.width:
                points.append(ft.Offset(x, y))
                x += GRID_SPACING
            y += GRID_SPACING
        self.grid.shapes = [cv.Points(
            points=points,
            point_mode=cv.PointMode.POINTS,
            paint=ft.Paint(color=theme.GRID, stroke_width=2.4,
                           stroke_cap=ft.StrokeCap.ROUND, style=ft.PaintingStyle.STROKE),
        )]
        self.grid.update()

    def _compute_active(self) -> None:
        """Tentukan node dan edge yang disorot. Skenario terpilih menyorot SELURUH jalurnya,
        termasuk jalur bersama (node yang harus dilalui untuk mencapainya)."""
        graph, scenario = self.state.graph, self.state.scenario
        if scenario == theme.FULL_GRAPH:
            self._active_nodes, self._active_edges = set(graph.nodes), set(graph.edges)
            self._path_color = None
        else:
            self._active_nodes, self._active_edges = graph.scenario_path(scenario)
            self._path_color = theme.BRANCH_COLORS.get(scenario)

    def render(self) -> None:
        if not self.ready:
            return
        graph = self.state.graph
        if graph is None:
            self.layer.shapes = []
            self.layer.update()
            return

        self._compute_active()
        coloring = self.state.coloring
        conflicts = set()
        if graph.is_modified and coloring:   # hanya pada simulasi gangguan
            conflicts = {frozenset(e) for e in graph.conflicts(coloring)}
        conflict_nodes = {n for e in conflicts for n in e}

        shapes = []
        for a, b in graph.closed:
            shapes.extend(self._closed_edge_shapes(a, b))
        for a, b in graph.edges:
            shapes.extend(self._edge_shapes(a, b, frozenset((a, b)) in conflicts))
        for node in graph.nodes:
            shapes.extend(self._node_shapes(node, node in conflict_nodes))
        self.layer.shapes = shapes
        self.layer.update()

    def _edge_shapes(self, a: str, b: str, conflict: bool = False) -> list:
        graph = self.state.graph
        x1, y1 = self._to_screen(a)
        x2, y2 = self._to_screen(b)
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        r = NODE_RADIUS * self.zoom
        if dist <= 2 * r:
            return []
        ux, uy = dx / dist, dy / dist
        sx, sy = x1 + ux * r, y1 + uy * r
        ex, ey = x2 - ux * r, y2 - uy * r

        branch = graph.branch_of(b)
        color = self._path_color or theme.BRANCH_COLORS[branch]   # satu warna untuk seluruh jalur
        if (a, b) not in self._active_edges:
            color = theme.blend(theme.BRANCH_COLORS[branch], theme.CANVAS_BG, 0.3)
        base_width, kind = theme.EDGE_STYLES[branch]
        if (a, b) in graph.added:            # edge baru dari simulasi gangguan
            color, base_width, kind = theme.EDGE_ADDED, 3.5, None
        if conflict:                          # kedua ujung berwarna sama
            color, base_width, kind = theme.DANGER, 5.0, None
        width = max(1.5, base_width * self.zoom)
        dash = None
        if kind == "dashed":
            dash = [width * 3.2, width * 2.2]
        elif kind == "dotted":
            dash = [0.1, width * 2.4]
        line_paint = ft.Paint(color=color, stroke_width=width, style=ft.PaintingStyle.STROKE,
                              stroke_cap=ft.StrokeCap.ROUND, stroke_dash_pattern=dash)
        head_paint = ft.Paint(color=color, stroke_width=width, style=ft.PaintingStyle.STROKE,
                              stroke_cap=ft.StrokeCap.ROUND)

        head = 12 * self.zoom
        angle = math.atan2(dy, dx)
        shapes = [cv.Line(sx, sy, ex, ey, paint=line_paint)]
        for side in (+1, -1):
            a_ = angle + math.pi + side * math.radians(26)
            shapes.append(cv.Line(ex, ey, ex + head * math.cos(a_), ey + head * math.sin(a_),
                                  paint=head_paint))
        return shapes

    def _closed_edge_shapes(self, a: str, b: str) -> list:
        """Edge yang ditutup: garis putus-putus pudar dengan tanda silang di tengah."""
        x1, y1 = self._to_screen(a)
        x2, y2 = self._to_screen(b)
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        r = NODE_RADIUS * self.zoom
        if dist <= 2 * r:
            return []
        ux, uy = dx / dist, dy / dist
        width = max(1.5, 2.5 * self.zoom)
        paint = ft.Paint(color=theme.EDGE_CLOSED, stroke_width=width, style=ft.PaintingStyle.STROKE,
                         stroke_cap=ft.StrokeCap.ROUND, stroke_dash_pattern=[width * 3, width * 2.5])
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        k = 7 * self.zoom
        cross = ft.Paint(color=theme.DANGER, stroke_width=max(2, 2.6 * self.zoom),
                         style=ft.PaintingStyle.STROKE, stroke_cap=ft.StrokeCap.ROUND)
        return [
            cv.Line(x1 + ux * r, y1 + uy * r, x2 - ux * r, y2 - uy * r, paint=paint),
            cv.Line(mx - k, my - k, mx + k, my + k, paint=cross),
            cv.Line(mx - k, my + k, mx + k, my - k, paint=cross),
        ]

    def _node_shapes(self, node: str, in_conflict: bool = False) -> list:
        state, graph = self.state, self.state.graph
        x, y = self._to_screen(node)
        r = NODE_RADIUS * self.zoom
        z = self.zoom

        branch = graph.branch_of(node)
        coloring = state.coloring
        fill = theme.color_for_index(coloring[node]) if coloring else theme.NODE_UNCOLORED
        active = node in self._active_nodes

        border_color, border_width = theme.NODE_BORDER, 2.5 * min(z, 1.6)
        ring_color = theme.blend(self._path_color or theme.BRANCH_COLORS[branch], theme.CANVAS_BG, 0.6)
        if not active:
            border_color = theme.blend(theme.NODE_BORDER, theme.CANVAS_BG, 0.3)
            if not coloring:  # saat sudah diwarnai, isi node tetap penuh agar warna terlihat jelas
                fill = theme.blend(fill, theme.CANVAS_BG, 0.45)
            ring_color = theme.blend(theme.BRANCH_COLORS[branch], theme.CANVAS_BG, 0.2)

        selected = state.selected_node
        shapes = []

        # bayangan lembut (hanya node aktif)
        if active:
            for grow, alpha in ((4, 0.05), (2, 0.08), (0, 0.12)):
                shapes.append(cv.Circle(x + 1 * z, y + 3 * z, r + grow * z, ft.Paint(
                    color=theme.blend(theme.SHADOW, theme.CANVAS_BG, alpha),
                    style=ft.PaintingStyle.FILL)))

        # cincin luar berwarna cabang
        ring_width = max(1.2, 1.8 * z)
        if in_conflict:
            ring_color, ring_width = theme.DANGER, max(2.5, 3.2 * z)
        shapes.append(cv.Circle(x, y, r + 5 * z, ft.Paint(
            color=ring_color, stroke_width=ring_width, style=ft.PaintingStyle.STROKE)))

        if selected == node:
            shapes.append(cv.Circle(x, y, r + 10 * z, ft.Paint(
                color=theme.TEAL, stroke_width=3, style=ft.PaintingStyle.STROKE)))
            border_width *= 1.6
        elif selected and node in graph.neighbors(selected):
            border_color, border_width = theme.TEAL, 3.5 * min(z, 1.6)

        shapes.append(cv.Circle(x, y, r, ft.Paint(color=fill, style=ft.PaintingStyle.FILL)))
        shapes.append(cv.Circle(x, y, r, ft.Paint(
            color=border_color, stroke_width=border_width, style=ft.PaintingStyle.STROKE)))

        label_color = theme.text_on(fill) if active else theme.TEXT_MUTED
        shapes.append(cv.Text(
            x, y, node,
            style=ft.TextStyle(size=max(8, 13 * z), font_family=theme.F_MONO_BOLD, color=label_color),
            alignment=ft.Alignment.CENTER,
            text_align=ft.TextAlign.CENTER,
        ))
        return shapes
