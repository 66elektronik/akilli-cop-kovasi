"""
10 ayrı 3D baskı parçasını (.stl) tek bir 2x5 görsel katalogda render eder:
cad/parcalar_3d_baski/parca_katalogu.png
"""
import os
import trimesh
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

PARTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parcalar_3d_baski")

PARTS_META = [
    ("01_merkez_taban_ve_kablo_omurgasi", "01. Merkez Taban & Kablo Tüneli", "#475569"),
    ("02_cikabilir_kutu_metal_sol",       "02. Metal Çekmece Kutusu (Sol)",  "#64748b"),
    ("03_cikabilir_kutu_cam_orta",        "03. Cam Çekmece Kutusu (Orta)",   "#16a34a"),
    ("04_cikabilir_kutu_kagit_sag",       "04. Kağıt Çekmece Kutusu (Sağ)",  "#2563eb"),
    ("05_doner_yonlendirme_olugu",        "05. Döner Huni & 38° Oluk",       "#ea580c"),
    ("06_ust_kapali_ayristirma_kulesi",   "06. Kapalı Kule & Kablo Bacası",  "#94a3b8"),
    ("07_ust_kamera_kapagi",              "07. Kapalı Üst Kamera Kapağı",    "#334155"),
    ("08_dusurme_klapesi_tilt_tabla",     "08. Ø117mm Düşürme Klapesi",      "#cbd5e1"),
    ("09_arka_elektronik_kutusu",         "09. Arka Elektronik Kutusu",      "#1e293b"),
    ("10_elektronik_kutusu_kapagi",       "10. Elektronik Kutu Kapağı",      "#475569"),
]

fig = plt.figure(figsize=(20, 8.5), dpi=160)
fig.patch.set_facecolor("#ffffff")
fig.suptitle("AKILLI ÇÖP KOVASI — 3D YAZICI İÇİN 10 AYRI PARÇA KATALOĞU (TÜMÜ ≤ 220×220×230 mm)",
             fontsize=15, fontweight="bold", color="#0f172a", y=0.97)

for idx, (stem, title, col) in enumerate(PARTS_META):
    ax = fig.add_subplot(2, 5, idx + 1, projection="3d")
    stl_path = os.path.join(PARTS_DIR, f"{stem}.stl")
    mesh = trimesh.load_mesh(stl_path)
    verts = mesh.vertices
    faces = mesh.faces
    tris = verts[faces]

    # Basit yönlü gölgeleme (shading)
    v1 = tris[:, 1] - tris[:, 0]
    v2 = tris[:, 2] - tris[:, 0]
    normals = np.cross(v1, v2)
    norms = np.linalg.norm(normals, axis=1, keepdims=True) + 1e-9
    normals = normals / norms
    light = np.array([0.45, -0.55, 0.70])
    light = light / np.linalg.norm(light)
    intensity = 0.45 + 0.55 * np.clip(normals @ light, 0.0, 1.0)

    base_rgb = np.array(matplotlib.colors.to_rgb(col))
    face_colors = np.clip(intensity[:, None] * base_rgb[None, :], 0.0, 1.0)

    poly = Poly3DCollection(tris, facecolors=face_colors, edgecolors="none", linewidths=0.0)
    ax.add_collection3d(poly)

    ext = mesh.extents
    max_range = max(ext) * 0.58
    mid = (verts.min(axis=0) + verts.max(axis=0)) * 0.5
    ax.set_xlim(mid[0] - max_range, mid[0] + max_range)
    ax.set_ylim(mid[1] - max_range, mid[1] + max_range)
    ax.set_zlim(mid[2] - max_range, mid[2] + max_range)
    ax.view_init(elev=26, azim=-52)
    ax.set_axis_off()
    ax.set_title(f"{title}\n({ext[0]:.0f} × {ext[1]:.0f} × {ext[2]:.0f} mm)",
                 fontsize=8.8, fontweight="bold", color="#1e293b", pad=-4)

plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.93])
out_png = os.path.join(PARTS_DIR, "parca_katalogu.png")
fig.savefig(out_png, dpi=160)
plt.close(fig)
print(f"Saved: {out_png}")
