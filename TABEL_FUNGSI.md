# Tabel Fungsi — Cat Rescue Graph Simulator

Status: **ada** = sudah ditulis di kode GUI, **belum ada** = menunggu kiriman data atau algoritma dari anggota lain.

Singkatan: `GraphData` dan `AppState` ada di `gui/state.py`. `canvas` = objek `GraphCanvas`, `info` = objek `InfoPanel`, `toolbar` = objek `Toolbar`.

## 1. Data graf (ada)

`graph_data.py` adalah file milik tim dan **tidak diubah** oleh GUI. Tambahan khusus GUI (posisi node, skenario) ada di `gui_layout.py`, sehingga `graph_data.py` boleh diganti kapan saja tanpa merusak GUI. `SCENARIOS` masih **dummy** (mengikuti rentang legenda pada mockup) sampai data skenario dikirim.

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| graph_data.py | - | `nodes` (variabel) | menyimpan 25 ID node, N1 sampai N25 | - | `list[str]` | - | GraphLoader.load, algoritma 1–3 |
| graph_data.py | - | `edges` (variabel) | menyimpan **27** edge berarah (dokumen fitur menyebut 26) | - | `list[tuple[str, str]]` | - | GraphLoader.load, algoritma 1–3 |
| graph_data.py | - | `node_names` (variabel) | menyimpan nama tiap node | - | `dict {"N1": "Suara aneh terdengar"}` | - | GraphLoader.load (menjadi nama di Node Inspector) |
| gui_layout.py | - | `NODE_POSITIONS` (variabel) | menyimpan koordinat (x, y) tiap node, ditata tangan dengan jarak antar node 80 sehingga seluruh graf muat pada zoom 100% bahkan di jendela terkecil | - | `dict {"N1": (x, y)}` | - | GraphLoader.load |
| gui_layout.py | - | `SCENARIOS` (variabel, dummy) | menyimpan anggota node tiap skenario; node yang tidak tercantum dianggap Shared Trunk | - | `dict {"Real World": {"nodes": [...]}}` | - | GraphLoader.load |
| gui_layout.py | - | `NODE_DESCRIPTIONS` (variabel, opsional, masih kosong) | menyimpan deskripsi node untuk Node Inspector | - | `dict {"N1": "..."}` | - | GraphLoader.load |

## 2. Algoritma (`algorithms/`)

Status: Greedy, DSATUR, dan Welsh-Powell **ada** dan dipakai persis seperti yang dikirim tim (tidak diubah). `validate.py` adalah helper validasi dari tim.

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| algorithms/greedy.py | - | `greedy_coloring(nodes, edges, order=None)` | mewarnai graf dengan Greedy menurut urutan daftar node (N1 sampai N25); warna dimulai dari 0 | `nodes: list[str]`, `edges: list[tuple]`, `order` (opsional) | `dict {"N1": 0, ...}` | greedy_trace | ColoringService.run_once, ColoringService.benchmark |
| algorithms/greedy.py | - | `greedy_trace(nodes, edges, order=None)` | Greedy yang sama beserta jejak tiap langkah (belum dipakai GUI) | sama | `(dict, list[dict])` | _build_adjacency, _resolve_order | greedy_coloring |
| algorithms/greedy.py | - | `_build_adjacency(nodes, edges)` | memeriksa input dan membangun adjacency list tak berarah | `nodes`, `edges` | `(list, dict[node, set])` | - | greedy_trace |
| algorithms/greedy.py | - | `_resolve_order(node_list, adjacency, order)` | menentukan urutan pemrosesan node (input, derajat, atau daftar eksplisit) | `node_list`, `adjacency`, `order` | `list` | - | greedy_trace |
| algorithms/dsatur.py | - | `dsatur(nodes, edges)` | mewarnai graf dengan DSATUR; warna dimulai dari 0 | `nodes: list[str]`, `edges: list[tuple]` | `dict {"N1": 0, ...}` | _build_adjacency, _dsatur_core | ColoringService.run_once, ColoringService.benchmark |
| algorithms/dsatur.py | - | `_dsatur_core(node_list, adjacency)` | inti DSATUR: memilih node dengan saturation terbesar, seri dipecah dengan jumlah tetangga yang belum diwarnai, lalu urutan daftar | `node_list`, `adjacency` | `dict` | - | dsatur |
| algorithms/dsatur.py | - | `dsatur_trace(nodes, edges)` | DSATUR yang sama beserta jejak tiap langkah (belum dipakai GUI) | sama | `(dict, list[dict])` | _build_adjacency | (belum dipakai GUI) |
| algorithms/dsatur.py | - | `_build_adjacency(nodes, edges)` | memeriksa input dan membangun adjacency list tak berarah | `nodes`, `edges` | `(list, dict[node, set])` | - | dsatur, dsatur_trace |
| algorithms/welsh_powell.py | - | `welsh_powell(nodes, edges)` | mewarnai graf dengan Welsh-Powell: node diurutkan menurut derajat terbesar, lalu satu warna diisi per putaran; warna dimulai dari 0 | `nodes: list[str]`, `edges: list[tuple]` | `dict {"N1": 0, ...}` | welsh_powell_trace | ColoringService.run_once, ColoringService.benchmark |
| algorithms/welsh_powell.py | - | `welsh_powell_trace(nodes, edges)` | Welsh-Powell yang sama beserta jejak tiap langkah (belum dipakai GUI) | sama | `(dict, list[dict])` | _build_adjacency, _sort_by_degree | welsh_powell |
| algorithms/welsh_powell.py | - | `_sort_by_degree(node_list, adjacency)` | mengurutkan node dari derajat terbesar ke terkecil (seri mengikuti urutan input) | `node_list`, `adjacency` | `list` | - | welsh_powell_trace |
| algorithms/welsh_powell.py | - | `_build_adjacency(nodes, edges)` | memeriksa input dan membangun adjacency list tak berarah | `nodes`, `edges` | `(list, dict[node, set])` | - | welsh_powell_trace |
| algorithms/validate.py | - | `find_conflicts(edges, coloring)` | mencari edge yang kedua ujungnya berwarna sama | `edges: Iterable[tuple]`, `coloring: dict` | `list[tuple]` | - | GraphData.conflicts, is_valid_coloring |
| algorithms/validate.py | - | `is_valid_coloring(nodes, edges, coloring)` | memeriksa semua node berwarna bilangan bulat dan tidak ada konflik (belum ditampilkan GUI pada eksekusi biasa) | `nodes`, `edges`, `coloring` | `bool` | find_conflicts | (belum dipakai GUI) |
| algorithms/validate.py | - | `count_colors(coloring)` | menghitung jumlah warna berbeda yang dipakai | `coloring: dict` | `int` | - | ColoringResult.color_count |

## 3. Titik masuk

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| main.py | - | `main(page)` | mengatur jendela (judul, ukuran, ukuran minimum), mode terang tetap (tidak mengikuti mode gelap sistem agar menu tidak hitam), tema menu dengan latar dari palet, mendaftarkan font dari `assets/fonts`, lalu membuat dan menampilkan aplikasi | `page: ft.Page` | - | App.__init__, App.build | `ft.run` |
| main.py | App | `__init__(page)` | memuat graf, membuat layanan pewarnaan, kanvas, panel, toolbar, dan menyambungkan semua callback | `page: ft.Page` | - | GraphLoader.load, ColoringService.__init__, GraphCanvas.__init__, InfoPanel.__init__, Toolbar.__init__ | main |
| main.py | App | `build()` | menyusun layout (kanvas dan panel di atas, toolbar di bawah), menandai panel siap diperbarui, menampilkan error awal bila graf gagal dimuat | - | - | show_error | main |
| main.py | App | `show_error(message)` | menampilkan pesan error (snackbar merah) | `message: str` | - | `page.show_dialog` | build, _require_graph, on_algorithm, on_run_all, on_benchmark |
| main.py | App | `_require_graph()` | memeriksa graf sudah dimuat, bila belum menampilkan error | - | `bool` | show_error | on_algorithm, on_run_all, on_benchmark |
| main.py | App | `on_zoom_changed(zoom)` | meneruskan perubahan zoom ke label zoom di toolbar | `zoom: float` | - | Toolbar.set_zoom | GraphCanvas.set_zoom, GraphCanvas.fit, GraphCanvas.reset_view |
| main.py | App | `on_node_selected(node)` | menyimpan node terpilih (atau membatalkan pilihan), menggambar ulang kanvas, memperbarui Node Inspector | `node: str atau None` | - | GraphCanvas.render, InfoPanel.refresh | GraphCanvas._on_tap_down, InfoPanel (klik chip tetangga) |
| main.py | App | `on_scenario(value)` | mengganti skenario yang disorot (Full Graph atau satu skenario beserta seluruh jalurnya), tanpa mengubah graf maupun pewarnaan | `value: str` | - | GraphCanvas.render | Toolbar (dropdown Scenario) |
| main.py | App | `on_algorithm(name)` | menjalankan satu algoritma satu kali, menyimpan hasilnya, menampilkan warna pada graf dan metrik pada panel (pilihan node dipertahankan) | `name: str` | - | _require_graph, ColoringService.run_once, show_error, GraphCanvas.render, InfoPanel.refresh | Toolbar (tombol Greedy, Welsh-Powell, DSATUR) |
| main.py | App | `on_run_all()` | menjalankan ketiga algoritma satu kali dan menampilkan tabel perbandingan dari yang berhasil | - | - | _require_graph, ColoringService.run_all, _show_results | Toolbar (tombol Run All) |
| main.py | App | `on_benchmark()` | menjalankan benchmark 1.000 kali dan mengisi kolom rata-rata waktu dari algoritma yang berhasil | - | - | _require_graph, ColoringService.benchmark, _show_results | Toolbar (tombol Benchmark) |
| main.py | App | `_show_results(results, errors)` | menampilkan pesan error bila ada algoritma gagal atau belum ada, lalu menampilkan hasil yang berhasil (tabel perbandingan dan warna pada graf) | `results: dict`, `errors: list[str]` | - | show_error, GraphCanvas.render, InfoPanel.refresh | on_run_all, on_benchmark |
| main.py | App | `on_pick_algorithm(name)` | mengganti pewarnaan yang tampil di graf dengan hasil algoritma yang dipilih dari tabel perbandingan | `name: str` | - | GraphCanvas.render, InfoPanel.refresh | InfoPanel._compare_section (klik baris) |
| main.py | App | `on_dyn_pick(which, value)` | menyimpan node A atau B yang dipilih untuk simulasi gangguan | `which: str`, `value: str` | - | - | InfoPanel._node_dd (dropdown) |
| main.py | App | `disturb(kind)` | menutup (`"close"`) atau menambah (`"add"`) edge antara node A dan B; menaikkan waktu t, mencatat log, menyimpan jumlah warna sebelum gangguan, dan menandai belum ada algoritma yang dihitung ulang; kesalahan ditampilkan sebagai pesan | `kind: str` | - | _require_graph, GraphData.close_edge, GraphData.add_edge, show_error, GraphCanvas.render, InfoPanel.refresh | InfoPanel._dynamic_card (tombol Close edge dan Add edge) |
| main.py | App | `on_restore()` | memulihkan graf asli dan mengosongkan data simulasi, pewarnaan tetap | - | - | GraphData.restore, AppState.clear_dynamic, GraphCanvas.render, InfoPanel.refresh | InfoPanel._dynamic_card (tombol Restore) |
| main.py | App | `on_reset()` | memulihkan graf ke edge asli, menghapus pewarnaan, pilihan node, hasil, dan data simulasi, mengembalikan skenario ke Full Graph (semua jalur tersorot), lalu menampilkan graf di zoom 100% | - | - | GraphData.restore, AppState.reset, Toolbar.set_scenario, GraphCanvas.reset_view, InfoPanel.refresh | Toolbar (tombol Reset) |

## 4. State, data, dan logika (`gui/state.py`)

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| gui/state.py | GraphData | `_scenario_nodes(name)` | mengambil himpunan node milik satu skenario | `name: str` | `set[str]` | - | branch_of |
| gui/state.py | GraphData | `branch_of(node)` | menentukan cabang sebuah node; node yang tidak ada di skenario mana pun dianggap Shared Trunk | `node: str` | `str` (nama cabang) | _scenario_nodes | branch_nodes, GraphCanvas._edge_shapes, GraphCanvas._node_shapes, InfoPanel._node_section |
| gui/state.py | GraphData | `scenario_path(scenario)` | menghitung jalur lengkap sebuah skenario: node miliknya ditambah jalur bersama di hulu titik masuknya (node milik skenario yang tidak punya induk di dalam skenario itu); node penggabungan seperti pemeriksaan akhir tidak menarik cabang lain ikut tersorot; skenario tanpa node dianggap seluruh graf | `scenario: str` | `(set[str], set[tuple])` | _scenario_nodes | GraphCanvas._compute_active |
| gui/state.py | GraphData | `branch_nodes(branch)` | mengambil daftar node milik satu cabang | `branch: str` | `list[str]` | branch_of | InfoPanel._legend_section |
| gui/state.py | GraphData | `neighbors(node)` | mengambil tetangga node, arah edge diabaikan | `node: str` | `list[str]` | - | degree, GraphCanvas._node_shapes, InfoPanel._node_section |
| gui/state.py | GraphData | `degree(node)` | menghitung derajat node | `node: str` | `int` | neighbors | InfoPanel._node_section |
| gui/state.py | GraphData | `is_modified` (property) | menandakan graf sedang diubah oleh simulasi gangguan (ada edge ditutup atau ditambah) | - | `bool` | - | GraphCanvas.render, InfoPanel._dynamic_status, InfoPanel._dynamic_card |
| gui/state.py | GraphData | `_find_edge(a, b)` | mencari edge antara dua node, arah diabaikan | `a: str`, `b: str` | `tuple` atau `None` | - | close_edge, add_edge |
| gui/state.py | GraphData | `close_edge(a, b)` | menutup edge (gangguan); edge baru dari simulasi yang ditutup langsung hilang dari daftar tambahan; edge yang tidak ada memunculkan `DisturbanceError` | `a: str`, `b: str` | `str` (label log, misalnya "closed N4–N11") | _find_edge | App.disturb |
| gui/state.py | GraphData | `add_edge(a, b)` | menambah edge konflik baru, atau membuka kembali edge yang tadinya ditutup; node sama, node tidak dikenal, atau edge yang sudah ada memunculkan `DisturbanceError` | `a: str`, `b: str` | `str` (label log) | _find_edge | App.disturb |
| gui/state.py | GraphData | `restore()` | mengembalikan graf ke edge asli dari `graph_data.py` | - | - | - | App.on_restore, App.on_reset |
| gui/state.py | GraphData | `conflicts(coloring)` | mencari edge saat ini yang kedua ujungnya berwarna sama, memakai `find_conflicts` milik tim; dipakai hanya pada simulasi gangguan, bukan pada eksekusi biasa | `coloring: dict` | `list[tuple]` | validate.find_conflicts | GraphCanvas.render, InfoPanel._dynamic_status |
| gui/state.py | GraphData | `max_degree` (property) | menghitung derajat terbesar pada graf saat ini | - | `int` | degree | InfoPanel._model_card |
| gui/state.py | GraphData | `density` (property) | menghitung kepadatan graf (2E dibagi V(V−1)) | - | `float` | - | (disediakan untuk ringkasan model) |
| gui/state.py | GraphLoader | `load()` | memuat graf: `nodes`, `edges`, `node_names` dari `graph_data.py`, dan posisi, skenario, deskripsi dari `gui_layout.py` (bila tidak ada di sana, dicari di `graph_data.py`); memeriksa edge merujuk node yang ada dan semua node punya posisi | - | `GraphData`, atau `GraphDataError` | `_import` | App.__init__ |
| gui/state.py | GraphLoader | `_import(name)` | mengimpor modul; mengembalikan `None` bila modul itu sendiri tidak ada | `name: str` | modul atau `None` | `importlib.import_module` | load |
| gui/state.py | ColoringResult | `color_count` (property) | menghitung jumlah warna yang dipakai dengan `count_colors` milik tim | - | `int` | - | ColoringService.comparison_summary, InfoPanel._result_section, InfoPanel._compare_section |
| gui/state.py | ColoringService | `__init__(graph)` | menyimpan graf yang dipakai semua algoritma | `graph: GraphData` | - | - | App.__init__ |
| gui/state.py | ColoringService | `_load_function(name)` | mengimpor fungsi algoritma berdasarkan tabel `ALGORITHMS` | `name: str` | fungsi, atau `ColoringError` | `importlib.import_module` | run_once, benchmark |
| gui/state.py | ColoringService | `_check(name, coloring)` | memastikan hasil berupa dict yang memuat semua node dengan nilai angka | `name: str`, `coloring` | `dict {node: int}`, atau `ColoringError` | - | run_once |
| gui/state.py | ColoringService | `normalize(coloring)` | mengubah nilai warna jadi 0, 1, 2, ... sehingga awal indeks (0 atau 1) dari algoritma tidak berpengaruh | `coloring: dict` | `dict` | - | run_once |
| gui/state.py | ColoringService | `run_once(name)` | menjalankan satu algoritma satu kali; waktu hanya mengukur pemanggilan fungsi algoritma (impor modul dan penyalinan data tidak ikut) | `name: str` | `ColoringResult` | _load_function, _check, normalize | run_all, benchmark, App.on_algorithm |
| gui/state.py | ColoringService | `run_all()` | menjalankan ketiga algoritma satu kali; algoritma yang gagal atau belum ada dicatat sebagai pesan dan tidak menghentikan yang lain | - | `(dict {nama: ColoringResult}, list[str])` | run_once | App.on_run_all |
| gui/state.py | ColoringService | `benchmark(runs=1000)` | menjalankan tiap algoritma 1.000 kali dan menghitung rata-rata waktunya; algoritma yang gagal atau belum ada dicatat sebagai pesan | `runs: int` | `(dict {nama: ColoringResult} dengan time_avg terisi, list[str])` | run_once, _load_function | App.on_benchmark |
| gui/state.py | ColoringService | `group_by_color(coloring)` | mengelompokkan node per warna untuk tabel Color dan Nodes, urut angka (N2 sebelum N10) | `coloring: dict` | `list[(int, list[str])]` | - | InfoPanel._result_section |
| gui/state.py | ColoringService | `comparison_summary(results)` | menyusun ringkasan otomatis dari hasil nyata: Basic (Greedy) dibanding Advance (Welsh-Powell, DSATUR) dari sisi jumlah warna, lalu algoritma tercepat (rata-rata benchmark bila ada, bila tidak satu kali jalan) | `results: dict` | `str` | ALGORITHM_INFO | InfoPanel._compare_result |
| gui/state.py | AppState | `coloring` (property) | mengambil pewarnaan milik algoritma yang sedang ditampilkan | - | `dict` atau `None` | - | GraphCanvas._node_shapes, InfoPanel._node_section |
| gui/state.py | AppState | `reset()` | menghapus pewarnaan, pilihan node, hasil, dan data simulasi gangguan; skenario tidak diubah | - | - | clear_dynamic | App.on_reset |
| gui/state.py | AppState | `clear_dynamic()` | mengosongkan penghitung waktu t, log gangguan, dan pembanding sebelum-sesudah | - | - | - | reset, App.on_restore |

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
| gui/canvas.py | GraphCanvas | `__init__(state, on_node_selected, on_zoom_changed)` | membuat kanvas statis (lapisan dot grid, lapisan graf, pesan kosong) dan menyambungkan event klik dan scroll; tidak ada event geser | `state: AppState`, dua callback | - | - | App.__init__ |
| gui/canvas.py | GraphCanvas | `_to_screen(node)` | mengubah posisi dunia node menjadi posisi layar menurut zoom dan geseran | `node: str` | `(x, y)` | - | _hit_test, _edge_shapes, _node_shapes |
| gui/canvas.py | GraphCanvas | `_bounds()` | menghitung batas kotak seluruh posisi node | - | `(x0, y0, x1, y1)` | - | _center_graph, fit |
| gui/canvas.py | GraphCanvas | `_center_graph()` | menggeser tampilan supaya graf berada di tengah kanvas | - | - | _bounds | fit, reset_view |
| gui/canvas.py | GraphCanvas | `set_zoom(value)` | mengatur zoom (dibatasi 50% sampai 100%); graf selalu ditengahkan | `value: float` | - | _center_graph, on_zoom_changed, render | zoom_in, zoom_out, _on_scroll, App (menu persen zoom dan input ketik) |
| gui/canvas.py | GraphCanvas | `zoom_in()` | naik ke level zoom berikutnya | - | - | set_zoom | App (tombol +) |
| gui/canvas.py | GraphCanvas | `zoom_out()` | turun ke level zoom sebelumnya | - | - | set_zoom | App (tombol −) |
| gui/canvas.py | GraphCanvas | `fit()` | mengatur zoom agar seluruh graf terlihat di kanvas (dalam batas 50% sampai 100%) | - | - | _bounds, _center_graph, on_zoom_changed, render | App (menu Fit to Screen) |
| gui/canvas.py | GraphCanvas | `reset_view()` | mengembalikan zoom 100% dengan graf di tengah | - | - | _center_graph, on_zoom_changed, render | _on_resize, App.on_reset |
| gui/canvas.py | GraphCanvas | `_on_resize(e)` | menyimpan ukuran kanvas, menggambar dot grid, lalu menatanya: pertama kali ke tampilan awal, selanjutnya graf ditengahkan ulang | `e: CanvasResizeEvent` | - | _draw_grid, reset_view, _center_graph, render | Flet (event ukuran kanvas) |
| gui/canvas.py | GraphCanvas | `_on_scroll(e)` | zoom dengan roda mouse (50%–100%), graf tetap di tengah | `e: ScrollEvent` | - | set_zoom | Flet (event scroll) |
| gui/canvas.py | GraphCanvas | `_on_tap_down(e)` | mendeteksi node yang diklik dan meneruskannya ke aplikasi | `e: TapEvent` | - | _hit_test, on_node_selected | Flet (event klik) |
| gui/canvas.py | GraphCanvas | `_hit_test(px, py)` | mencari node pada posisi layar tertentu | `px: float`, `py: float` | `str` atau `None` | _to_screen | _on_tap_down |
| gui/canvas.py | GraphCanvas | `_draw_grid()` | menggambar dot grid halus (satu bentuk `Points` berisi semua titik) | - | - | - | _on_resize |
| gui/canvas.py | GraphCanvas | `_compute_active()` | menentukan node dan edge yang disorot: Full Graph = semua; skenario terpilih = seluruh jalurnya termasuk jalur bersama, dengan satu warna jalur | - | - | GraphData.scenario_path | render |
| gui/canvas.py | GraphCanvas | `render()` | menyusun ulang semua bentuk: edge ditutup, edge, dan node; pada graf yang diubah, edge yang kedua ujungnya berwarna sama ditandai merah | - | - | _compute_active, _closed_edge_shapes, _edge_shapes, _node_shapes, GraphData.conflicts | set_zoom, fit, reset_view, _on_resize, App (semua perubahan tampilan) |
| gui/canvas.py | GraphCanvas | `_edge_shapes(a, b, conflict)` | menggambar satu edge berarah; saat skenario dipilih, semua edge pada jalurnya memakai warna skenario itu, sisanya redup; tebal dan gaya garis mengikuti cabang tujuan (Shared Trunk tipis, Real World tebal penuh, Early Rescue putus-putus, Alternative Access titik-titik); edge tambahan dari simulasi berwarna merah muda; edge konflik merah tebal | `a: str`, `b: str`, `conflict: bool` | `list` bentuk kanvas | _to_screen, GraphData.branch_of, theme.blend, theme.EDGE_STYLES | render |
| gui/canvas.py | GraphCanvas | `_closed_edge_shapes(a, b)` | menggambar edge yang ditutup: garis putus-putus pudar dengan tanda silang di tengah | `a: str`, `b: str` | `list` bentuk kanvas | _to_screen | render |
| gui/canvas.py | GraphCanvas | `_node_shapes(node, in_conflict)` | menggambar satu node: bayangan lembut, cincin luar berwarna cabang, isi (warna hasil pewarnaan atau putih), garis tepi, sorotan node terpilih dan tetangganya, serta label ID; node pada edge konflik mendapat cincin merah |  `node: str`, `in_conflict: bool` | `list` bentuk kanvas | _to_screen, AppState.coloring, GraphData.branch_of, GraphData.neighbors, theme.color_for_index, theme.blend, theme.text_on | render |

## 7. Panel dan toolbar (`gui/panels.py`)

| modul | kelas | fungsi / method | tanggung jawab | input | output | memanggil | dipanggil oleh |
|---|---|---|---|---|---|---|---|
| gui/panels.py | - | `_divider()` | membuat garis pemisah vertikal antar kelompok tombol | - | `ft.Container` | - | Toolbar.__init__ |
| gui/panels.py | Toolbar | `__init__(handlers)` | membangun satu baris kontrol: dropdown Scenario, tiga tombol algoritma, Run All, Benchmark, grup zoom (−, +, kolom input persen, menu preset), Reset | `handlers: dict` callback | - | _button, _divider | App.__init__ |
| gui/panels.py | Toolbar | `_button(label, on_click, primary, flex, accent, height)` | membuat tombol: abu muda saat diam dan teal saat kursor di atasnya; Run All teal penuh (`primary`); Benchmark beraksen emas (`accent="gold"`); tombol Close edge beraksen merah (`accent="red"`); `flex` menentukan lebar relatif, `height` tinggi tombol | `label: str`, `on_click`, `primary: bool`, `flex: int`, `accent: str atau None`, `height: int` | `ft.Button` | - | Toolbar.__init__, InfoPanel._dynamic_card |
| gui/panels.py | Toolbar | `_icon_button(icon, tooltip, on_click)` | membuat tombol ikon zoom (− dan +) dengan efek hover teal yang sama | `icon`, `tooltip: str`, `on_click` | `ft.IconButton` | - | Toolbar.__init__ |
| gui/panels.py | Toolbar | `set_scenario(value)` | menyamakan dropdown Scenario dengan state (dipakai saat Reset) | `value: str` | - | - | App.on_reset |
| gui/panels.py | Toolbar | `_begin_edit(e)` | mengganti label persen dengan kolom ketik saat kotak persen diklik | `e: event` (tidak dipakai) | - | - | Flet (klik kotak persen) |
| gui/panels.py | Toolbar | `_end_edit()` | mengembalikan kotak persen menjadi label biasa | - | - | - | _apply_typed_zoom |
| gui/panels.py | Toolbar | `_apply_typed_zoom(e)` | membaca angka yang diketik (Enter atau klik di luar), meneruskannya ke kanvas; angka di luar 50–100 dibatasi, input kosong atau bukan angka mengembalikan nilai saat ini | `e: event` (tidak dipakai) | - | _end_edit, App.on_zoom_set (yaitu GraphCanvas.set_zoom), set_zoom | Flet (event on_submit dan on_blur kolom ketik) |
| gui/panels.py | Toolbar | `set_zoom(zoom)` | memperbarui teks persen pada label zoom dan menyimpan zoom saat ini | `zoom: float` | - | - | App.on_zoom_changed, _apply_typed_zoom |
| gui/panels.py | - | `_pill_row(controls)` | membuat baris chip (misalnya tetangga node) yang turun ke baris berikutnya bila penuh | `controls: list` | `ft.Row` | - | InfoPanel._inspector_card |
| gui/panels.py | - | `_menu_option(key, mono)` | membuat pilihan dropdown dengan teks teal gelap dari palet; latar menu diatur pada dropdown dan tema (tint teal muda, bukan hitam) | `key: str`, `mono: bool` | `ft.DropdownOption` | - | Toolbar.__init__, InfoPanel._node_dd |
| gui/panels.py | - | `_tiles_row(tiles)` | menyusun kartu metrik sejajar | `tiles: list` | `ft.Row` | - | InfoPanel._single_result |
| gui/panels.py | InfoPanel | `__init__(state, handlers)` | membuat kerangka panel: header teal "Information" selebar panel, dan isi di bawahnya yang bisa di-scroll; `handlers` memuat callback (pilih algoritma, pilih node, pilih node simulasi, tutup edge, tambah edge, pulihkan graf) | `state: AppState`, `handlers: dict` | - | refresh | App.__init__ |
| gui/panels.py | InfoPanel | `refresh()` | menyusun ulang isi panel: alert (bila data kosong) dan empat blok (Node Inspector, hasil algoritma, simulasi graf dinamis, model graf dan pipeline) dengan latar berselang-seling ganjil dan genap | - | - | _alert, _inspector_card, _results_card, _dynamic_card, _model_card | __init__, App.on_node_selected, App.on_algorithm, App.on_pick_algorithm, App.on_reset, App.disturb, App.on_restore, App._show_results, InfoPanel._toggle_model |
| gui/panels.py | InfoPanel | `_card(title, controls, trailing)` | membuat kartu bagian dengan judul yang lebih gelap dan tebal (Poppins Bold), batas halus, dan latar tipis | `title: str`, `controls: list`, `trailing` (opsional) | `ft.Container` | - | _inspector_card, _results_card, _single_result, _compare_result |
| gui/panels.py | InfoPanel | `_muted(text)` | membuat teks keterangan redup (placeholder) | `text: str` | `ft.Text` | - | _inspector_card, _results_card |
| gui/panels.py | InfoPanel | `_kv(label, value_control)` | membuat satu baris label dan nilai | `label: str`, `value_control` | `ft.Row` | - | _inspector_card |
| gui/panels.py | InfoPanel | `_dot(color, size)` | membuat titik warna kecil | `color: str`, `size: int` | `ft.Container` | - | _inspector_card |
| gui/panels.py | InfoPanel | `_alert()` | menampilkan data yang hilang (misalnya graph_data.py) sebagai kartu peringatan bergaya, bukan teks error mentah | - | `ft.Container` | - | refresh |
| gui/panels.py | InfoPanel | `_inspector_card()` | menampilkan Node Inspector: ID, nama, deskripsi, skenario, derajat, tetangga (chip yang bisa diklik), dan warna yang diberikan | - | `ft.Container` | _card, _muted, _kv, _dot, _pill_row, GraphData.branch_of, GraphData.neighbors, theme.color_for_index, theme.label_for_index, on_select_node | refresh |
| gui/panels.py | InfoPanel | `_tile(value, label)` | membuat kartu metrik (angka besar dan label) | `value: str`, `label: str` | `ft.Container` | - | _single_result |
| gui/panels.py | InfoPanel | `_results_card()` | memilih tampilan hasil: satu algoritma, perbandingan, atau placeholder | - | `ft.Container` | _single_result, _compare_result, _card, _muted | refresh |
| gui/panels.py | InfoPanel | `_single_result()` | menampilkan metrik satu algoritma (jumlah warna, waktu eksekusi, total node, rata-rata benchmark bila ada) dan tabel Color dan Nodes dengan lingkaran warna, label "Color N", dan daftar node yang sejajar | - | `ft.Container` | _card, _tile, _tiles_row, ColoringService.group_by_color, theme.color_for_index, theme.label_for_index, theme.format_time | _results_card |
| gui/panels.py | InfoPanel | `_compare_result()` | menampilkan tabel perbandingan (nama beserta tag Basic atau Advance, jumlah warna, waktu 1 kali, rata-rata 1.000 kali) dan ringkasan otomatis Basic vs Advance | - | `ft.Container` | _card, _kind_tag, ColoringService.comparison_summary, theme.format_time, on_pick_algorithm | _results_card |
| gui/panels.py | InfoPanel | `_kind_tag(name)` | membuat tag kecil Basic (Greedy) atau Advance (Welsh-Powell, DSATUR) menurut `ALGORITHM_INFO` | `name: str` | `ft.Container` | - | _compare_result, _model_card |
| gui/panels.py | InfoPanel | `_node_dd(value, which)` | membuat dropdown pilihan node untuk simulasi gangguan; perubahan dikirim lewat callback `on_dyn_pick` | `value: str atau None`, `which: str` ("a" atau "b") | `ft.Dropdown` | - | _dynamic_card |
| gui/panels.py | InfoPanel | `_banner(text, bg, border, fg, icon)` | membuat kotak pesan berwarna (merah, kuning, atau teal) | `text: str`, warna, `icon` | `ft.Container` | - | _dynamic_status |
| gui/panels.py | InfoPanel | `_dynamic_status()` | menentukan pesan status setelah gangguan: merah bila pewarnaan lama punya konflik (tidak layak), kuning bila tidak ada konflik tetapi mungkin tidak lagi minimal, teal bila sudah dihitung ulang dari nol | - | `ft.Control` atau `None` | _banner, _muted, GraphData.conflicts | _dynamic_card |
| gui/panels.py | InfoPanel | `_dynamic_report()` | menampilkan tabel jumlah warna sebelum dan sesudah gangguan untuk algoritma yang sudah dihitung ulang, beserta catatan bahwa ketiganya menghitung ulang dari nol | - | `ft.Column` atau `None` | - | _dynamic_card |
| gui/panels.py | InfoPanel | `_dynamic_card()` | menampilkan kartu Dynamic Graph Simulation: penghitung waktu t, dua dropdown node, tombol Close edge dan Add edge, status, laporan sebelum-sesudah, log gangguan, tombol Restore | - | `ft.Container` | _card, _node_dd, _dynamic_status, _dynamic_report, Toolbar._button, on_close_edge, on_add_edge, on_restore | refresh |
| gui/panels.py | InfoPanel | `_toggle_model(e)` | membuka atau menutup kartu Graph Model dan Pipeline | `e: event` (tidak dipakai) | - | refresh | Flet (klik judul kartu) |
| gui/panels.py | InfoPanel | `_model_card()` | menampilkan kartu yang bisa dilipat: ringkasan model graf (jumlah vertex, edge, derajat maksimum, jenis graf) dan pipeline Input (tabel adjacency Node dan Neighbors yang melebar mengikuti panel, dengan jarak di kanan agar scrollbar tidak menimpa teks), Process (aturan tiap algoritma dengan tag Basic atau Advance), Output (jumlah warna dan waktu) | - | `ft.Container` | _tile, _tiles_row, _kind_tag, _toggle_model, GraphData.neighbors, GraphData.max_degree | refresh |

## Catatan integrasi

1. **Nama fungsi algoritma** (`greedy_coloring`, `dsatur`, dan nantinya `welsh_powell`) dicatat di satu tempat: dictionary `ALGORITHMS` di `gui/state.py`. Bila nama fungsi dari anggota 1–3 berbeda, cukup ubah di situ.
2. **Jumlah edge:** `graph_data.py` dari tim berisi 27 edge, sedangkan dokumen fitur menyebut 26. GUI memakai data apa adanya.
3. **Awal indeks warna (0 atau 1)** tidak berpengaruh, karena `ColoringService.normalize` mengubahnya menjadi 0, 1, 2, ...
4. **Arah edge:** GUI menggambar panah, tetapi `GraphData.neighbors` mengabaikan arah. Algoritma tetap harus memperlakukan edge sebagai tidak berarah sendiri, karena GUI meneruskan `edges` apa adanya.
5. **Cabang node:** node yang tidak tercantum di salah satu skenario di `SCENARIOS` dianggap Shared Trunk (N1–N5 pada mockup).
6. **Font:** file font ada di `assets/fonts` dan didaftarkan lewat `theme.FONTS`. Poppins untuk judul, label bagian, dan tombol; Lato untuk teks isi; IBM Plex Mono untuk data (ID node, angka, waktu). Aplikasi harus dijalankan dari `main.py` agar folder `assets` terbaca.
7. **Simulasi graf dinamis:** pada pewarnaan graf tidak ada bobot edge, sehingga "gangguan" berarti edge ditutup (konflik hilang) atau ditambah (konflik baru). Setelah gangguan, semua algoritma menjalankan ulang dari nol pada edge terbaru. Pemeriksaan konflik hanya muncul pada simulasi ini, bukan pada eksekusi biasa.
8. **Klasifikasi Basic dan Advance** mengikuti brief video: Greedy = Basic, Welsh-Powell dan DSATUR = Advance. Teks aturan tiap algoritma ada di `ALGORITHM_INFO` (`gui/state.py`) dan harus sesuai dengan implementasi anggota 1–3.
9. **Pembagian file data:** `graph_data.py` milik tim tidak diubah. Posisi node dan skenario ada di `gui_layout.py`. Bila nanti `graph_data.py` diganti, GUI tetap berjalan selama `nodes` dan `edges`-nya memakai ID yang sama.
10. **Graf statis dan batas zoom:** graf tidak bisa digeser dan selalu berada di tengah, sehingga gambar hanya disusun ulang saat state berubah. Zoom dibatasi 50% sampai 100% (konstanta `ZOOM_MIN` dan `ZOOM_MAX` di `gui/canvas.py`); pada 100% seluruh graf sudah terlihat.
11. **Sorotan skenario:** skenario terpilih menyorot seluruh jalurnya: node miliknya ditambah jalur bersama di hulu titik masuknya (`GraphData.scenario_path`). Pada `SCENARIOS` dummy, Early Rescue menyorot N1–N19, N21–N23, N25 (kucing masih hidup sampai pemeriksaan akhir) dan hanya N20 serta N24 yang redup. Hasilnya menyesuaikan setelah data skenario asli dikirim.
12. **File tim tidak diubah:** `greedy.py`, `dsatur.py`, `welsh_powell.py`, dan `validate.py` di folder `algorithms` sama persis dengan yang dikirim.
