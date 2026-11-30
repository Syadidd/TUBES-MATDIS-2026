"""Tambahan khusus GUI. Bagian data graf (nodes, edges, node_names) ada di graph_data.py
milik tim dan tidak diubah, sehingga file itu boleh diganti kapan saja tanpa merusak GUI.

  - NODE_POSITIONS : koordinat (x, y) tiap node, ditata tangan.
  - SCENARIOS      : DUMMY, disusun dari alur cerita, sampai data skenario asli dikirim. Node yang tidak tercantum dianggap Shared Trunk.
  - NODE_DESCRIPTIONS (opsional) : deskripsi tiap node untuk Node Inspector.
"""

# Tata letak berlapis: baris atas N1-N10, lalu N11-N14, balik ke kiri N15-N18,
# lalu bercabang (kucing hidup di atas, tidak bernyawa di bawah) dan bertemu di N25.
NODE_POSITIONS = {
    **{f"N{i}": ((i - 1) * 80, 0) for i in range(1, 11)},
    "N11": (480, 170), "N12": (560, 170), "N13": (640, 170), "N14": (720, 170),
    "N15": (720, 340), "N16": (640, 340), "N17": (560, 340), "N18": (480, 340),
    "N19": (400, 255), "N21": (320, 255), "N22": (240, 255), "N23": (160, 255),
    "N20": (400, 425), "N24": (320, 425),
    "N25": (160, 340),
}

SCENARIOS = {
    "Real World": {"nodes": [f"N{i}" for i in range(6, 16)]},
    # Early Rescue: kucing masih hidup, jalurnya lanjut sampai pemeriksaan akhir (N19, N21-N23, N25)
    "Early Rescue": {"nodes": [f"N{i}" for i in range(16, 20)] + ["N21", "N22", "N23", "N25"]},
    # Alternative Access: kucing tidak bernyawa (N20, N24); N25 = pemeriksaan akhir bersama
    "Alternative Access": {"nodes": ["N20", "N24", "N25"]},
}

NODE_DESCRIPTIONS = {}   # contoh: {"N1": "Pemilik rumah mendengar suara dari plafon."}
