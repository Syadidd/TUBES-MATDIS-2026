"""Warna, label, dan helper tampilan yang dipakai seluruh GUI."""

# --- Permukaan & teks ---------------------------------------------------
PAGE_BG = "#E2E8F0"
SURFACE = "#FFFFFF"
CANVAS_BG = "#FDFDFC"
GRID = "#E7E9E7"
BORDER = "#CFCFC9"
TEXT = "#1E2226"
TEXT_MUTED = "#5A6168"
ERROR = "#B3261E"

# --- Tombol (semua tombol, termasuk zoom, memakai warna yang sama) -------
BTN_BG = "#E9E8E3"
BTN_BORDER = "#C8C7C0"

# --- Warna cabang skenario (sesuai mockup) -------------------------------
TEAL = "#2E6F7A"
GOLD = "#D4A62A"
SAGE = "#8FA39A"
TRUNK = "#B8BEBA"

TRUNK_NAME = "Shared Trunk"
SCENARIO_NAMES = ["Real World", "Early Rescue", "Alternative Access"]
FULL_GRAPH = "Full Graph"
SCENARIO_OPTIONS = SCENARIO_NAMES + [FULL_GRAPH]

BRANCH_COLORS = {
    TRUNK_NAME: TRUNK,
    "Real World": TEAL,
    "Early Rescue": GOLD,
    "Alternative Access": SAGE,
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
