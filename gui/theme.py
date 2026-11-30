"""Warna, label, dan helper tampilan yang dipakai seluruh GUI."""

# --- Font (file ada di assets/fonts, semuanya berlisensi OFL) -------------
# Poppins    : judul, label bagian, tombol
# Lato       : teks isi
# IBM Plex Mono : data (ID node, angka, waktu, daftar node)
F_HEAD = "Poppins-Medium"
F_HEAD_BOLD = "Poppins-SemiBold"
F_HEAD_HEAVY = "Poppins-Bold"
F_BODY = "Lato-Regular"
F_BODY_BOLD = "Lato-Bold"
F_MONO = "IBMPlexMono-Medium"
F_MONO_BOLD = "IBMPlexMono-SemiBold"
FONTS = {name: f"fonts/{name}.ttf" for name in
         (F_HEAD, F_HEAD_BOLD, F_HEAD_HEAVY, F_BODY, F_BODY_BOLD, F_MONO, F_MONO_BOLD)}

# --- Permukaan & teks ---------------------------------------------------
PAGE_BG = "#E2E8F0"
SURFACE = "#FFFFFF"
CANVAS_BG = "#FFFFFF"
GRID = "#CBD5E1"  # warna titik pada dot grid
BORDER = "#CBD5E1"
CARD_BG = "#F8FAFC"
CARD_ALT = "#F1F5F9"   # blok genap: sedikit lebih gelap, kontras halus
HEADING = "#334155"    # judul blok informasi
MENU_TEXT = "#24505A"  # teks pilihan dropdown: teal gelap dari palet
MENU_BG = "#E6EEEF"    # latar menu dropdown dan menu popup: tint teal sangat muda dari palet
TEAL_DARK = "#245A63"  # teal gelap untuk label node di Node Inspector dan hover Run All
TOOLBAR_BG = "#F8FAFC"
TEXT = "#1E2226"
TEXT_MUTED = "#5A6168"
ERROR = "#B3261E"

# --- Tombol (semua tombol, termasuk zoom, memakai warna yang sama) -------
BTN_BG = "#EEF2F7"
BTN_BORDER = "#CBD5E1"
GOLD_TEXT = "#5C4400"

# --- Alert / status ------------------------------------------------------
ALERT_BG = "#FEF3C7"
ALERT_BORDER = "#F5C26B"
ALERT_TEXT = "#92400E"
SHADOW = "#0F172A"

# --- Simulasi gangguan ---------------------------------------------------
DANGER = "#DC2626"
DANGER_BG = "#FEE2E2"
DANGER_BORDER = "#F5A3A3"
DANGER_TEXT = "#991B1B"
EDGE_ADDED = "#E11D48"
EDGE_CLOSED = "#94A3B8"

# --- Warna cabang skenario (sesuai mockup) -------------------------------
TEAL = "#2E6F7A"
GOLD = "#D4A62A"
SAGE = "#8FA39A"
TRUNK = "#B8BEBA"

TRUNK_NAME = "Shared Trunk"
SCENARIO_NAMES = ["Real World", "Early Rescue", "Alternative Access"]
FULL_GRAPH = "Full Graph"
SCENARIO_OPTIONS = [FULL_GRAPH] + SCENARIO_NAMES

BRANCH_COLORS = {
    TRUNK_NAME: TRUNK,
    "Real World": TEAL,
    "Early Rescue": GOLD,
    "Alternative Access": SAGE,
}

# Gaya garis edge per cabang: (tebal, jenis). Jenis: None = penuh.
EDGE_STYLES = {
    TRUNK_NAME: (2.5, None),
    "Real World": (3.5, None),
    "Early Rescue": (3.0, "dashed"),
    "Alternative Access": (3.5, "dotted"),
}

# --- Warna hasil pewarnaan: warna berbeda-beda, tanpa deret biru ---------
NODE_PALETTE = [
    "#E53935",  # merah
    "#43A047",  # hijau
    "#FB8C00",  # oranye
    "#8E24AA",  # ungu
    "#FDD835",  # kuning
    "#00ACC1",  # cyan
    "#EC407A",  # pink
    "#6D4C41",  # coklat
]

NODE_UNCOLORED = "#FFFFFF"
NODE_BORDER = "#1E2226"


def color_for_index(index: int) -> str:
    """Warna node untuk indeks warna ke-`index` (0, 1, 2, ...)."""
    return NODE_PALETTE[index % len(NODE_PALETTE)]


def label_for_index(index: int) -> str:
    """Label legenda: indeks 0 -> 'Color 1'."""
    return f"Color {index + 1}"


def _to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def blend(hex_color: str, background: str, alpha: float) -> str:
    """Campur `hex_color` ke `background` (alpha 0..1) -> hex solid."""
    r1, g1, b1 = _to_rgb(hex_color)
    r2, g2, b2 = _to_rgb(background)
    r = round(r1 * alpha + r2 * (1 - alpha))
    g = round(g1 * alpha + g2 * (1 - alpha))
    b = round(b1 * alpha + b2 * (1 - alpha))
    return f"#{r:02X}{g:02X}{b:02X}"


def text_on(hex_color: str) -> str:
    """Putih atau hitam, mana yang terbaca di atas `hex_color`."""
    r, g, b = _to_rgb(hex_color)
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return TEXT if luminance > 150 else "#FFFFFF"


def format_time(seconds: float | None) -> str:
    """Format waktu: '-', '12.3 µs', atau '0.45 ms'."""
    if seconds is None:
        return "-"
    micro = seconds * 1_000_000
    if micro < 1000:
        return f"{micro:.1f} µs"
    return f"{micro / 1000:.2f} ms"
