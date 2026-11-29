# Tabel Fungsi — Cat Rescue Graph Simulator

Status: **ada** = sudah ditulis di kode GUI, **belum ada** = menunggu kiriman data atau algoritma dari anggota lain.

Singkatan: `GraphData` dan `AppState` ada di `gui/state.py`. `canvas` = objek `GraphCanvas`, `info` = objek `InfoPanel`, `toolbar` = objek `Toolbar`.

## 1. Data graf bersama (belum ada)

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| graph_data.py | - | `nodes` (variabel) | menyimpan 25 ID node, N1 sampai N25 | - | `list[str]` | - | GraphLoader.load, algoritma anggota 1–3 (untuk uji sendiri) |
| graph_data.py | - | `edges` (variabel) | menyimpan 26 edge berarah | - | `list[tuple[str, str]]` | - | GraphLoader.load |
| graph_data.py | - | `NODE_INFO` (variabel) | menyimpan nama dan deskripsi tiap node untuk panel informasi | - | `dict {"N1": {"name", "description"}}` | - | GraphLoader.load |
| graph_data.py | - | `SCENARIOS` (variabel) | menyimpan anggota node tiap skenario (Real World, Early Rescue, Alternative Access) | - | `dict {"Real World": {"nodes": [...]}}` | - | GraphLoader.load |
| graph_data.py | - | `NODE_POSITIONS` (variabel) | menyimpan koordinat (x, y) tiap node di kanvas | - | `dict {"N1": (x, y)}` | - | GraphLoader.load |

## 2. Algoritma (belum ada, dikerjakan anggota 1–3)

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| algorithms/greedy.py | - | `greedy_coloring(nodes, edges)` | mewarnai graf dengan Greedy, urutan node N1 sampai N25 | `nodes: list[str]`, `edges: list[tuple]` | `dict {"N1": 0, ...}` berisi 25 node | (diisi anggota 1) | ColoringService._call |
| algorithms/welsh_powell.py | - | `welsh_powell(nodes, edges)` | mewarnai graf dengan Welsh-Powell, node diurutkan menurut derajat tertinggi | sama | sama | (diisi anggota 2) | ColoringService._call, ColoringService.benchmark |
| algorithms/dsatur.py | - | `dsatur(nodes, edges)` | mewarnai graf dengan DSATUR, node dipilih menurut saturation degree tertinggi | sama | sama | (diisi anggota 3) | ColoringService._call, ColoringService.benchmark |

## 3. Titik masuk

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| main.py | - | `main(page)` | mengatur jendela (judul, ukuran, ukuran minimum) lalu membuat dan menampilkan aplikasi | `page: ft.Page` | - | App.__init__, App.build | `ft.run` |
| main.py | App | `__init__(page)` | memuat graf, membuat layanan pewarnaan, kanvas, panel, toolbar, dan menyambungkan semua callback | `page: ft.Page` | - | GraphLoader.load, ColoringService.__init__, GraphCanvas.__init__, InfoPanel.__init__, Toolbar.__init__ | main |
| main.py | App | `build()` | menyusun layout (kanvas dan panel di atas, toolbar di bawah), menandai panel siap diperbarui, menampilkan error awal bila graf gagal dimuat | - | - | show_error | main |
| main.py | App | `show_error(message)` | menampilkan pesan error (snackbar merah) | `message: str` | - | `page.show_dialog` | build, _require_graph, on_algorithm, on_run_all, on_benchmark |
| main.py | App | `_require_graph()` | memeriksa graf sudah dimuat, bila belum menampilkan error | - | `bool` | show_error | on_algorithm, on_run_all, on_benchmark |
| main.py | App | `on_zoom_changed(zoom)` | meneruskan perubahan zoom ke label zoom di toolbar | `zoom: float` | - | Toolbar.set_zoom | GraphCanvas.set_zoom, GraphCanvas.fit, GraphCanvas.reset_view |
| main.py | App | `on_node_selected(node)` | menyimpan node terpilih (atau membatalkan pilihan), mengganti panel ke info node, menggambar ulang | `node: str atau None` | - | GraphCanvas.render, InfoPanel.refresh | GraphCanvas._on_tap_down |
| main.py | App | `on_scenario(value)` | mengganti skenario yang disorot, tanpa mengubah graf maupun pewarnaan | `value: str` | - | GraphCanvas.render | Toolbar (dropdown Scenario) |
| main.py | App | `on_algorithm(name)` | menjalankan satu algoritma satu kali, menyimpan hasilnya, menampilkan warna dan ringkasan | `name: str` | - | _require_graph, ColoringService.run_once, show_error, GraphCanvas.render, InfoPanel.refresh | Toolbar (tombol Greedy, Welsh-Powell, DSATUR) |
| main.py | App | `on_run_all()` | menjalankan ketiga algoritma satu kali, menampilkan tabel perbandingan | - | - | _require_graph, ColoringService.run_all, show_error, GraphCanvas.render, InfoPanel.refresh | Toolbar (tombol Run All) |
| main.py | App | `on_benchmark()` | menjalankan benchmark 1.000 kali untuk ketiga algoritma, mengisi kolom rata-rata waktu | - | - | _require_graph, ColoringService.benchmark, show_error, GraphCanvas.render, InfoPanel.refresh | Toolbar (tombol Benchmark) |
| main.py | App | `on_pick_algorithm(name)` | mengganti pewarnaan yang tampil di graf dengan hasil algoritma yang dipilih dari tabel perbandingan | `name: str` | - | GraphCanvas.render, InfoPanel.refresh | InfoPanel._compare_section (klik baris) |
| main.py | App | `on_reset()` | menghapus pewarnaan, pilihan node, dan hasil, lalu mengembalikan tampilan ke 100% | - | - | AppState.reset, GraphCanvas.reset_view, InfoPanel.refresh | Toolbar (tombol Reset) |

## 4. State, data, dan logika (`gui/state.py`)

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| gui/state.py | GraphData | `_scenario_nodes(name)` | mengambil himpunan node milik satu skenario | `name: str` | `set[str]` | - | branch_of |
| gui/state.py | GraphData | `branch_of(node)` | menentukan cabang sebuah node; node yang tidak ada di skenario mana pun dianggap Shared Trunk | `node: str` | `str` (nama cabang) | _scenario_nodes | branch_nodes, GraphCanvas._edge_shapes, GraphCanvas._node_shapes, InfoPanel._node_section |
| gui/state.py | GraphData | `branch_nodes(branch)` | mengambil daftar node milik satu cabang | `branch: str` | `list[str]` | branch_of | InfoPanel._legend_section |
| gui/state.py | GraphData | `neighbors(node)` | mengambil tetangga node, arah edge diabaikan | `node: str` | `list[str]` | - | degree, GraphCanvas._node_shapes, InfoPanel._node_section |
| gui/state.py | GraphData | `degree(node)` | menghitung derajat node | `node: str` | `int` | neighbors | InfoPanel._node_section |
| gui/state.py | GraphLoader | `load()` | membuka `graph_data.py`, memeriksa isinya (atribut lengkap, edge merujuk node yang ada, semua node punya posisi) | - | `GraphData`, atau `GraphDataError` | `importlib.import_module` | App.__init__ |
| gui/state.py | ColoringResult | `color_count` (property) | menghitung jumlah warna yang dipakai | - | `int` | - | ColoringService.comparison_summary, InfoPanel._result_section, InfoPanel._compare_section |
| gui/state.py | ColoringService | `__init__(graph)` | menyimpan graf yang dipakai semua algoritma | `graph: GraphData` | - | - | App.__init__ |
| gui/state.py | ColoringService | `_load_function(name)` | mengimpor fungsi algoritma berdasarkan tabel `ALGORITHMS` | `name: str` | fungsi, atau `ColoringError` | `importlib.import_module` | _call, benchmark |
| gui/state.py | ColoringService | `_call(name)` | memanggil algoritma dengan salinan `nodes` dan `edges`; error dari algoritma dibungkus jadi `ColoringError` | `name: str` | hasil mentah algoritma | _load_function | run_once |
| gui/state.py | ColoringService | `_check(name, coloring)` | memastikan hasil berupa dict yang memuat semua node dengan nilai angka | `name: str`, `coloring` | `dict {node: int}`, atau `ColoringError` | - | run_once |
| gui/state.py | ColoringService | `normalize(coloring)` | mengubah nilai warna jadi 0, 1, 2, ... sehingga awal indeks (0 atau 1) dari algoritma tidak berpengaruh | `coloring: dict` | `dict` | - | run_once |
| gui/state.py | ColoringService | `run_once(name)` | menjalankan satu algoritma satu kali dan mengukur waktunya | `name: str` | `ColoringResult` | _call, _check, normalize | run_all, benchmark, App.on_algorithm |
| gui/state.py | ColoringService | `run_all()` | menjalankan ketiga algoritma satu kali | - | `dict {nama: ColoringResult}` | run_once | App.on_run_all |
| gui/state.py | ColoringService | `benchmark(runs=1000)` | menjalankan tiap algoritma 1.000 kali dan menghitung rata-rata waktunya | `runs: int` | `dict {nama: ColoringResult}` dengan `time_avg` terisi | run_once, _load_function | App.on_benchmark |
| gui/state.py | ColoringService | `group_by_color(coloring)` | mengelompokkan node per warna untuk tabel Color dan Nodes, urut angka (N2 sebelum N10) | `coloring: dict` | `list[(int, list[str])]` | - | InfoPanel._result_section |
| gui/state.py | ColoringService | `comparison_summary(results)` | menyusun teks ringkasan otomatis dari hasil nyata (jumlah warna dan waktu tercepat) | `results: dict` | `str` | - | InfoPanel._compare_section |
| gui/state.py | AppState | `coloring` (property) | mengambil pewarnaan milik algoritma yang sedang ditampilkan | - | `dict` atau `None` | - | GraphCanvas._node_shapes, InfoPanel._node_section |
| gui/state.py | AppState | `reset()` | menghapus pewarnaan, pilihan node, dan hasil; skenario tidak diubah | - | - | - | App.on_reset |

## 5. Tema (`gui/theme.py`)

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| gui/theme.py | - | `color_for_index(index)` | memetakan indeks warna ke warna tampilan (8 warna berbeda, tanpa deret biru) | `index: int` | `str` (hex) | - | GraphCanvas._node_shapes, InfoPanel._result_section |
| gui/theme.py | - | `label_for_index(index)` | membuat label legenda, indeks 0 menjadi "Color 1" | `index: int` | `str` | - | InfoPanel._node_section, InfoPanel._result_section |
| gui/theme.py | - | `_to_rgb(hex_color)` | mengubah hex menjadi (r, g, b) | `hex_color: str` | `tuple[int, int, int]` | - | blend, text_on |
| gui/theme.py | - | `blend(hex_color, background, alpha)` | mencampur warna dengan latar untuk efek redup pada cabang yang tidak disorot | `hex_color: str`, `background: str`, `alpha: float` | `str` (hex) | _to_rgb | GraphCanvas._edge_shapes, GraphCanvas._node_shapes |
| gui/theme.py | - | `text_on(hex_color)` | memilih teks putih atau gelap agar terbaca di atas warna node | `hex_color: str` | `str` (hex) | _to_rgb | GraphCanvas._node_shapes |
| gui/theme.py | - | `format_time(seconds)` | memformat waktu menjadi "-", "µs", atau "ms" | `seconds: float atau None` | `str` | - | InfoPanel._result_section, InfoPanel._compare_section |

## 6. Kanvas graf (`gui/canvas.py`)

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| gui/canvas.py | GraphCanvas | `__init__(state, on_node_selected, on_zoom_changed)` | membuat kanvas (lapisan grid, lapisan graf, pesan kosong) dan menyambungkan event klik, geser, scroll | `state: AppState`, dua callback | - | - | App.__init__ |
| gui/canvas.py | GraphCanvas | `_to_screen(node)` | mengubah posisi dunia node menjadi posisi layar menurut zoom dan geseran | `node: str` | `(x, y)` | - | _hit_test, _edge_shapes, _node_shapes |
| gui/canvas.py | GraphCanvas | `_bounds()` | menghitung batas kotak seluruh posisi node | - | `(x0, y0, x1, y1)` | - | _center_graph, fit |
| gui/canvas.py | GraphCanvas | `_center_graph()` | menggeser tampilan supaya graf berada di tengah kanvas | - | - | _bounds | fit, reset_view |
| gui/canvas.py | GraphCanvas | `set_zoom(value, anchor=None)` | mengatur zoom (dibatasi 50% sampai 300%) dengan titik anchor tetap di tempat | `value: float`, `anchor: (x, y)` | - | on_zoom_changed, render | zoom_in, zoom_out, _on_scroll, App (menu persen zoom) |
| gui/canvas.py | GraphCanvas | `zoom_in()` | naik ke level zoom berikutnya | - | - | set_zoom | App (tombol +) |
| gui/canvas.py | GraphCanvas | `zoom_out()` | turun ke level zoom sebelumnya | - | - | set_zoom | App (tombol −) |
| gui/canvas.py | GraphCanvas | `fit()` | mengatur zoom agar seluruh graf terlihat di kanvas | - | - | _bounds, _center_graph, on_zoom_changed, render | App (menu Fit to Screen) |
| gui/canvas.py | GraphCanvas | `reset_view()` | mengembalikan zoom 100% dengan graf di tengah | - | - | _center_graph, on_zoom_changed, render | _on_resize, App.on_reset |
| gui/canvas.py | GraphCanvas | `_on_resize(e)` | menyimpan ukuran kanvas, menggambar grid, dan menata tampilan awal saat pertama kali tampil | `e: CanvasResizeEvent` | - | _draw_grid, reset_view, render | Flet (event ukuran kanvas) |
| gui/canvas.py | GraphCanvas | `_on_scroll(e)` | zoom dengan roda mouse di sekitar posisi kursor (50–300%) | `e: ScrollEvent` | - | set_zoom | Flet (event scroll) |
| gui/canvas.py | GraphCanvas | `_on_pan_update(e)` | menggeser tampilan saat kanvas diseret | `e: DragUpdateEvent` | - | render | Flet (event geser) |
| gui/canvas.py | GraphCanvas | `_on_tap_down(e)` | mendeteksi node yang diklik dan meneruskannya ke aplikasi | `e: TapEvent` | - | _hit_test, on_node_selected | Flet (event klik) |
| gui/canvas.py | GraphCanvas | `_hit_test(px, py)` | mencari node pada posisi layar tertentu | `px: float`, `py: float` | `str` atau `None` | _to_screen | _on_tap_down |
| gui/canvas.py | GraphCanvas | `_draw_grid()` | menggambar garis grid latar | - | - | - | _on_resize |
| gui/canvas.py | GraphCanvas | `_is_active(branch)` | menentukan apakah cabang sedang disorot (Shared Trunk selalu aktif; Full Graph mengaktifkan semua) | `branch: str` | `bool` | - | _edge_shapes, _node_shapes |
| gui/canvas.py | GraphCanvas | `render()` | menyusun ulang semua bentuk edge dan node lalu menampilkannya | - | - | _edge_shapes, _node_shapes | set_zoom, fit, reset_view, _on_resize, _on_pan_update, App (semua perubahan tampilan) |
| gui/canvas.py | GraphCanvas | `_edge_shapes(a, b)` | menggambar satu edge berarah (garis dan kepala panah) dengan warna cabang tujuan, redup bila tidak aktif | `a: str`, `b: str` | `list` bentuk kanvas | _to_screen, GraphData.branch_of, _is_active, theme.blend | render |
| gui/canvas.py | GraphCanvas | `_node_shapes(node)` | menggambar satu node: isi (warna hasil pewarnaan atau putih), garis tepi, sorotan node terpilih dan tetangganya, serta label ID | `node: str` | `list` bentuk kanvas | _to_screen, AppState.coloring, GraphData.branch_of, GraphData.neighbors, _is_active, theme.color_for_index, theme.blend, theme.text_on | render |

## 7. Panel dan toolbar (`gui/panels.py`)

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| gui/panels.py | - | `_divider()` | membuat garis pemisah vertikal antar kelompok tombol | - | `ft.Container` | - | Toolbar.__init__ |
| gui/panels.py | Toolbar | `__init__(handlers)` | membangun satu baris kontrol: dropdown Scenario, tiga tombol algoritma, Run All, Benchmark, grup zoom (−, +, kolom input persen, menu preset), Reset | `handlers: dict` callback | - | _button, _divider | App.__init__ |
| gui/panels.py | Toolbar | `_button(label, on_click, primary, flex)` | membuat tombol dengan gaya seragam; abu muda saat diam dan teal palet saat kursor di atasnya (Run All teal, menjadi teal gelap saat disorot); `flex` menentukan lebar relatif sehingga toolbar mengisi seluruh lebar jendela | `label: str`, `on_click`, `primary: bool`, `flex: int` | `ft.Button` | - | Toolbar.__init__ |
| gui/panels.py | Toolbar | `_icon_button(icon, tooltip, on_click)` | membuat tombol ikon zoom (− dan +) dengan efek hover teal yang sama | `icon`, `tooltip: str`, `on_click` | `ft.IconButton` | - | Toolbar.__init__ |
| gui/panels.py | Toolbar | `_begin_edit(e)` | mengganti label persen dengan kolom ketik saat kotak persen diklik | `e: event` (tidak dipakai) | - | - | Flet (klik kotak persen) |
| gui/panels.py | Toolbar | `_end_edit()` | mengembalikan kotak persen menjadi label biasa | - | - | - | _apply_typed_zoom |
| gui/panels.py | Toolbar | `_apply_typed_zoom(e)` | membaca angka yang diketik (Enter atau klik di luar), meneruskannya ke kanvas; angka di luar 50–300 dibatasi, input kosong atau bukan angka mengembalikan nilai saat ini | `e: event` (tidak dipakai) | - | _end_edit, App.on_zoom_set (yaitu GraphCanvas.set_zoom), set_zoom | Flet (event on_submit dan on_blur kolom ketik) |
| gui/panels.py | Toolbar | `set_zoom(zoom)` | memperbarui teks persen pada label zoom dan menyimpan zoom saat ini | `zoom: float` | - | - | App.on_zoom_changed, _apply_typed_zoom |
| gui/panels.py | InfoPanel | `__init__(state, on_pick_algorithm)` | membuat kerangka panel Information (header teal dan isi yang bisa di-scroll) | `state: AppState`, callback | - | refresh | App.__init__ |
| gui/panels.py | InfoPanel | `refresh()` | menyusun ulang isi panel menurut mode (panduan, node, hasil, perbandingan) dan menambahkan legenda cabang | - | - | _guide_section, _node_section, _result_section, _compare_section, _legend_section | __init__, App.on_node_selected, App.on_algorithm, App.on_run_all, App.on_benchmark, App.on_pick_algorithm, App.on_reset |
| gui/panels.py | InfoPanel | `_heading(text)` | membuat judul bagian | `text: str` | `ft.Text` | - | _guide_section, _node_section, _result_section, _compare_section, _legend_section |
| gui/panels.py | InfoPanel | `_guide_section()` | menampilkan "How to Use" tiga langkah | - | `list` kontrol | _heading | refresh |
| gui/panels.py | InfoPanel | `_node_section()` | menampilkan detail node terpilih: ID, nama, deskripsi, cabang, derajat, tetangga, warna | - | `list` kontrol | _heading, GraphData.branch_of, GraphData.degree, GraphData.neighbors, theme.label_for_index | refresh |
| gui/panels.py | InfoPanel | `_result_section()` | menampilkan Coloring Summary dan tabel Color dan Nodes untuk algoritma aktif | - | `list` kontrol | _heading, ColoringService.group_by_color, theme.color_for_index, theme.label_for_index, theme.format_time | refresh |
| gui/panels.py | InfoPanel | `_compare_section()` | menampilkan tabel perbandingan (jumlah warna, waktu 1 kali, rata-rata 1.000 kali) dan ringkasan | - | `list` kontrol | _heading, ColoringService.comparison_summary, theme.format_time, on_pick_algorithm | refresh |
| gui/panels.py | InfoPanel | `_legend_section()` | menampilkan legenda cabang skenario beserta rentang node (dihitung dari graf) | - | `list` kontrol | _heading, GraphData.branch_nodes | refresh |

## Catatan integrasi

1. **Nama fungsi algoritma** dicatat di satu tempat: dictionary `ALGORITHMS` di `gui/state.py`. Bila nama fungsi dari anggota 1–3 berbeda, cukup ubah di situ.
2. **Awal indeks warna (0 atau 1)** tidak berpengaruh, karena `ColoringService.normalize` mengubahnya menjadi 0, 1, 2, ...
3. **Arah edge:** GUI menggambar panah, tetapi `GraphData.neighbors` mengabaikan arah. Algoritma tetap harus memperlakukan edge sebagai tidak berarah sendiri, karena GUI meneruskan `edges` apa adanya.
4. **Cabang node:** node yang tidak tercantum di salah satu skenario di `SCENARIOS` dianggap Shared Trunk (N1–N5 pada mockup).
