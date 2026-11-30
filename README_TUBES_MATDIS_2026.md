# TUBES MATDIS 2026 — Graph Coloring Simulator

## Anggota Kelompok:
1. (2515224104) Irham Fathifaza 
2. (251524105) Ivanka Bunga Aulia
3. (251524123) Syadida Tsaqifa Nada
4. (251524124) Zahra Azkiya Rahmani

Aplikasi visualisasi **Graph Coloring** untuk memodelkan tahapan penanganan kasus kucing yang terjebak di plafon rumah warga. Proyek ini membandingkan hasil pewarnaan graf menggunakan tiga algoritma: **Greedy, Welsh-Powell, dan DSATUR**.

Aplikasi menyediakan visualisasi graf, pemilihan skenario, hasil pewarnaan, informasi node, serta simulasi perubahan graf untuk melihat bagaimana hasil pewarnaan berubah ketika edge ditutup atau ditambahkan.

## Tujuan

- Memodelkan tahapan penanganan kasus sebagai graf.
- Menerapkan dan membandingkan tiga algoritma Graph Coloring.
- Menampilkan hasil pewarnaan graf secara visual.
- Memeriksa validitas pewarnaan dan konflik antar-node.
- Mengamati dampak perubahan edge terhadap hasil algoritma.

## Algoritma

### 1. Greedy
Node diproses sesuai urutan input. Setiap node diberi warna terkecil yang belum digunakan oleh tetangga yang sudah diwarnai.

### 2. Welsh-Powell
Node diurutkan berdasarkan degree (derajat) dari yang terbesar ke terkecil. Node dengan derajat sama mempertahankan urutan input. Algoritma kemudian mengisi satu warna dengan node-node yang tidak saling bertetangga, lalu beralih ke warna berikutnya.

### 3. DSATUR
Pemilihan node didasarkan pada saturation degree, yaitu jumlah warna berbeda yang digunakan tetangga node yang sudah diwarnai. Jika nilai saturation sama, dipilih node dengan jumlah tetangga yang belum diwarnai paling banyak. Jika masih seri, urutan input digunakan.

## Fitur

- Visualisasi graf dan node pada canvas.
- Pemilihan skenario.
- Menjalankan algoritma satu per satu.
- Menjalankan seluruh algoritma untuk perbandingan.
- Benchmark performa algoritma.
- Panel informasi node dan algoritma.
- Menampilkan hasil warna node dan kelompok warna.
- Validasi pewarnaan serta deteksi edge konflik.
- Simulasi gangguan graf:
  - menutup edge yang tersedia;
  - menambahkan edge;
  - memulihkan graf ke kondisi awal.
- Kontrol zoom dan Fit to Screen.

## Studi Kasus

Kasus yang digunakan adalah **penanganan kucing terjebak di plafon rumah warga oleh Damkar Kabupaten Banjar**. Model graf berisi 25 node (N1–N25) dan 27 edge.

Node merepresentasikan tahapan atau keputusan dalam proses penanganan. Edge merepresentasikan hubungan langsung antar-tahapan. Untuk Graph Coloring, edge diperlakukan sebagai hubungan konflik tak berarah: dua node yang terhubung tidak boleh memiliki warna yang sama.

> Warna pada model merepresentasikan fase atau slot kerja, bukan durasi, biaya, maupun kapasitas. Edge menggunakan bobot seragam dan tidak ada bobot waktu/biaya individual.

## Teknologi

- Python
- Flet — antarmuka aplikasi
- Graph Coloring — algoritma Greedy, Welsh-Powell, dan DSATUR
- Pytest — pengujian algoritma

## Persyaratan

- Python yang mendukung versi Flet yang digunakan di lingkungan project.
- Package `flet`.
- (Opsional untuk menjalankan pengujian) `pytest`.

## Instalasi dan Menjalankan

1. Clone repository:

   ```bash
   git clone <URL-REPOSITORY>
   cd TUBES-MATDIS-2026
   ```

2. Install dependency:

   ```bash
   pip install flet
   ```

   Untuk menjalankan pengujian:

   ```bash
   pip install pytest
   ```

3. Jalankan aplikasi utama:

   ```bash
   python main.py
   ```

## Cara Menggunakan

1. Jalankan aplikasi melalui `main.py`.
2. Pilih skenario graf dari toolbar.
3. Pilih algoritma **Greedy**, **Welsh-Powell**, atau **DSATUR** untuk melihat hasilnya.
4. Gunakan **Run All** untuk membandingkan hasil seluruh algoritma.
5. Gunakan **Benchmark** untuk mengukur performa algoritma.
6. Klik node untuk melihat informasi node.
7. Gunakan fitur simulasi graf dinamis untuk menutup atau menambahkan edge.
8. Pilih **Restore** untuk mengembalikan graf ke kondisi awal.
9. Gunakan kontrol zoom atau **Fit to Screen** untuk menyesuaikan tampilan graf.

## Struktur Repository

```text
TUBES-MATDIS-2026/
├── algorithms/
│   ├── greedy.py
│   ├── welsh_powell.py
│   ├── dsatur.py
│   ├── validate.py
│   └── __init__.py
├── gui/
│   ├── canvas.py
│   ├── panels.py
│   ├── state.py
│   └── theme.py
├── test/
│   ├── test_greedy.py
│   ├── test_welsh_powell.py
│   └── test_dsatur.py
├── graph_data.py
├── gui_layout.py
├── case_kucing.yaml
├── main.py
├── run_greedy.py
├── run_welsh_powell.py
├── run_dsatur.py
└── README.md
```

## Pengujian

Test algoritma tersedia pada folder `test/`. Jalankan:

```bash
pytest
```

Pengujian mencakup validitas hasil pewarnaan, jumlah warna, konflik edge, serta perilaku algoritma pada graf yang digunakan.

## Tim

Tambahkan nama anggota tim dan pembagian tugas di bagian ini.

---

## Catatan

README ini menjelaskan aplikasi utama yang dijalankan melalui `main.py` dan struktur kode pada repository. Pastikan dependency dan instruksi menjalankan script eksperimen (`run_*.py`) disesuaikan dengan struktur package terbaru apabila script tersebut digunakan.
