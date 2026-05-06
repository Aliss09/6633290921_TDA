"""
animations.py
=============
สร้าง GIF animation สามแบบเพื่อช่วย visualize concept ของ TDA:

  1. animate_rips_filtration()          — ε ขยายขึ้น เห็น Rips complex ค่อย ๆ เกิด
                                          พร้อม Betti numbers (β₀, β₁) แบบ realtime
  2. animate_rotating_3d()              — หมุน point cloud 3D (sphere / torus)
  3. animate_persistence_buildup()      — จุดบน persistence diagram ปรากฏตามเวลา

วิธีใช้ (จาก root ของโปรเจกต์):
    python src/animations.py

จะสร้าง 4 ไฟล์ใน results/animations/:
    tc1_rips_filtration.gif
    tc3_sphere_rotating.gif
    tc4_torus_rotating.gif
    tc1_persistence_buildup.gif
"""
from __future__ import annotations
import os
import sys
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.animation as anim
from matplotlib.patches import Circle, Polygon
from matplotlib.collections import PatchCollection, LineCollection
from scipy.spatial.distance import pdist, squareform
from scipy.spatial import Delaunay

# ─── ตั้ง matplotlib ให้ใช้ font ที่รองรับภาษาไทย ───────────────────
# DejaVu Sans (default ของ matplotlib) ไม่มี glyph ภาษาไทย → title ไทยจะเป็นกล่อง
# FreeSerif ที่มีในระบบ Linux ส่วนใหญ่ รองรับทั้ง Latin, Greek (β), และ Thai
import matplotlib.font_manager as fm
_THAI_TTF = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
if os.path.exists(_THAI_TTF):
    fm.fontManager.addfont(_THAI_TTF)
    matplotlib.rcParams["font.family"] = "FreeSerif"
    matplotlib.rcParams["mathtext.fontset"] = "stix"  # คง symbol คณิตให้สวย

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tda_core import (                                # noqa: E402
    normalize, compute_persistence_rips, compute_persistence_alpha,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANIM_DIR = os.path.join(ROOT, "results", "animations")
os.makedirs(ANIM_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Helper: นับ Betti จาก simplicial complex แบบ on-the-fly
# ---------------------------------------------------------------------------

def _count_components(n_vertices: int, edges: list[tuple[int, int]]) -> int:
    """นับ connected component ผ่าน union-find"""
    parent = list(range(n_vertices))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    return len({find(i) for i in range(n_vertices)})


def _count_loops(n_vertices: int,
                 edges: list[tuple[int, int]],
                 triangles: list[tuple[int, int, int]]) -> int:
    """β₁ = E − V + C − T_filled  (Euler characteristic ของ 2-complex)
    = ขอบ − จุด + จำนวน component − triangle ที่เติม
    เทคนิคนี้ใช้ได้กับ 2-complex เท่านั้น (พอใช้สำหรับ visualize 2D)
    """
    C = _count_components(n_vertices, edges)
    return len(edges) - n_vertices + C - len(triangles)


# ---------------------------------------------------------------------------
# 1. Vietoris–Rips filtration animation
# ---------------------------------------------------------------------------

def animate_rips_filtration(points: np.ndarray,
                            output_path: str,
                            n_frames: int = 60,
                            eps_max: float | None = None,
                            fps: int = 8,
                            title: str = "Vietoris–Rips Filtration"):
    """แสดง ε ขยายขึ้น — เห็น ball, edge, triangle ค่อย ๆ ปรากฏ
    พร้อม Betti numbers ที่อัพเดต realtime

    Parameters
    ----------
    points : np.ndarray, shape (N, 2)
    output_path : str — path สำหรับ save .gif
    n_frames : int — จำนวนเฟรม (ε แบ่ง n_frames ขั้น)
    eps_max : float | None — ε ปลายทาง (auto = สเกลของ data)
    """
    assert points.shape[1] == 2, "Rips animation รองรับ 2D point cloud"

    # ระยะ pairwise สำหรับ filtration
    dists = squareform(pdist(points))
    if eps_max is None:
        eps_max = float(dists.max() * 0.45)
    eps_values = np.linspace(0.01, eps_max, n_frames)

    # ตั้ง figure: ซ้ายเป็น filtration, ขวาเป็น diagram
    fig, (ax_filt, ax_diag) = plt.subplots(1, 2, figsize=(11, 5.5))
    ax_filt.set_aspect("equal")
    margin = 0.3
    ax_filt.set_xlim(points[:, 0].min() - margin, points[:, 0].max() + margin)
    ax_filt.set_ylim(points[:, 1].min() - margin, points[:, 1].max() + margin)
    ax_filt.set_title("ε-balls + Rips complex")
    ax_filt.grid(alpha=0.2)

    # คำนวณ persistence ล่วงหน้า เพื่อพล็อตทีละจุดบน diagram
    diagrams = compute_persistence_rips(points, max_dim=1, max_edge=eps_max * 2.2)
    h0, h1 = diagrams[0], diagrams[1]

    ax_diag.plot([0, eps_max], [0, eps_max], "k--", alpha=0.4, linewidth=1)
    ax_diag.set_xlim(-eps_max * 0.05, eps_max * 1.05)
    ax_diag.set_ylim(-eps_max * 0.05, eps_max * 1.15)
    ax_diag.set_xlabel("birth")
    ax_diag.set_ylabel("death")
    ax_diag.set_title("Persistence Diagram")
    ax_diag.grid(alpha=0.3)

    # Artists ที่จะ animate
    pt_scatter = ax_filt.scatter(points[:, 0], points[:, 1], s=12, c="black",
                                 zorder=3)
    ball_collection = PatchCollection([], facecolors="#1f77b4", alpha=0.18,
                                      edgecolors="none", zorder=1)
    ax_filt.add_collection(ball_collection)
    edge_collection = LineCollection([], colors="#1f77b4", linewidths=0.8,
                                     alpha=0.6, zorder=2)
    ax_filt.add_collection(edge_collection)
    tri_collection = PatchCollection([], facecolors="#aaccee", alpha=0.35,
                                     edgecolors="none", zorder=1.5)
    ax_filt.add_collection(tri_collection)

    h0_scatter = ax_diag.scatter([], [], s=30, c="#1f77b4", alpha=0.7,
                                 label=r"$H_0$ (components)",
                                 edgecolors="white", linewidths=0.5)
    h1_scatter = ax_diag.scatter([], [], s=35, c="#d62728", alpha=0.85,
                                 label=r"$H_1$ (loops)",
                                 edgecolors="white", linewidths=0.5)
    ax_diag.legend(loc="lower right", fontsize=9)

    # ε vertical line บน diagram
    eps_line = ax_diag.axvline(0, color="gray", linewidth=1, alpha=0.5)

    info_text = ax_filt.text(0.02, 0.98, "", transform=ax_filt.transAxes,
                             va="top", fontsize=11, fontfamily="monospace",
                             bbox=dict(boxstyle="round,pad=0.4",
                                       facecolor="white", alpha=0.85,
                                       edgecolor="gray"))

    n = len(points)

    # --- pre-compute Delaunay เพื่อเร่งความเร็ว: triangle ที่อาจปรากฏ ---
    try:
        delaunay = Delaunay(points)
        candidate_tris = delaunay.simplices
    except Exception:
        candidate_tris = np.empty((0, 3), dtype=int)

    def update(frame_idx: int):
        eps = eps_values[frame_idx]
        radius = eps / 2.0  # rips: edge เกิดเมื่อ ball intersect

        # ── ε-balls ──
        balls = [Circle(points[i], radius) for i in range(n)]
        ball_collection.set_paths(balls)

        # ── edges: pair ที่ระยะ ≤ eps ──
        edges = []
        edge_segments = []
        for i in range(n):
            for j in range(i + 1, n):
                if dists[i, j] <= eps:
                    edges.append((i, j))
                    edge_segments.append([points[i], points[j]])
        edge_collection.set_segments(edge_segments)

        # ── triangles: 3-simplex จาก Rips (ทุก pair ของ vertex ≤ ε) ──
        # เพื่อความเร็ว: ใช้แค่ Delaunay candidates
        triangles = []
        tri_polys = []
        for a, b, c in candidate_tris:
            if (dists[a, b] <= eps and dists[b, c] <= eps and dists[a, c] <= eps):
                triangles.append((int(a), int(b), int(c)))
                tri_polys.append(Polygon([points[a], points[b], points[c]]))
        tri_collection.set_paths(tri_polys)

        # ── Betti numbers (ใช้ Euler characteristic ของ 2-complex) ──
        beta0 = _count_components(n, edges)
        beta1 = _count_loops(n, edges, triangles)
        beta1 = max(beta1, 0)

        # ── update diagram: แสดงจุดที่ "ปรากฏ" (birth ≤ eps) ──
        born0 = h0[h0[:, 0] <= eps]
        born1 = h1[h1[:, 0] <= eps]
        # death = min(eps, actual_death)
        born0_clip = born0.copy()
        born0_clip[:, 1] = np.where(np.isfinite(born0[:, 1]),
                                    np.minimum(born0[:, 1], eps), eps)
        born1_clip = born1.copy()
        born1_clip[:, 1] = np.where(np.isfinite(born1[:, 1]),
                                    np.minimum(born1[:, 1], eps), eps)
        h0_scatter.set_offsets(born0_clip if len(born0_clip) else np.empty((0, 2)))
        h1_scatter.set_offsets(born1_clip if len(born1_clip) else np.empty((0, 2)))

        eps_line.set_xdata([eps, eps])

        info_text.set_text(f"ε = {eps:.3f}\nβ₀ = {beta0}\nβ₁ = {beta1}\n"
                           f"|edges| = {len(edges)}\n|tris| = {len(triangles)}")

        return (ball_collection, edge_collection, tri_collection,
                h0_scatter, h1_scatter, eps_line, info_text)

    fig.suptitle(title, fontsize=13, y=1.00)
    fig.tight_layout()

    ani = anim.FuncAnimation(fig, update, frames=n_frames,
                             interval=1000 // fps, blit=False)
    ani.save(output_path, writer=anim.PillowWriter(fps=fps), dpi=90)
    plt.close(fig)
    print(f"  saved → {output_path}")


# ---------------------------------------------------------------------------
# 2. Rotating 3D point cloud
# ---------------------------------------------------------------------------

def animate_rotating_3d(points: np.ndarray,
                        output_path: str,
                        n_frames: int = 60,
                        fps: int = 12,
                        title: str = "3D point cloud",
                        elev: float = 20):
    """หมุน 3D point cloud รอบแกน z แล้ว save เป็น GIF"""
    assert points.shape[1] == 3
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_subplot(111, projection="3d")
    ax.scatter(points[:, 0], points[:, 1], points[:, 2],
               s=6, c="#1f77b4", alpha=0.7, edgecolors="none")
    ax.set_title(title, fontsize=12)

    # ตั้ง box ให้สมส่วน
    rng = np.ptp(points, axis=0).max()
    mid = points.mean(axis=0)
    ax.set_xlim(mid[0] - rng/2, mid[0] + rng/2)
    ax.set_ylim(mid[1] - rng/2, mid[1] + rng/2)
    ax.set_zlim(mid[2] - rng/2, mid[2] + rng/2)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])

    def update(i):
        ax.view_init(elev=elev, azim=i * 360 / n_frames)
        return (ax,)

    ani = anim.FuncAnimation(fig, update, frames=n_frames,
                             interval=1000 // fps, blit=False)
    ani.save(output_path, writer=anim.PillowWriter(fps=fps), dpi=90)
    plt.close(fig)
    print(f"  saved → {output_path}")


# ---------------------------------------------------------------------------
# 3. Persistence diagram building up
# ---------------------------------------------------------------------------

def animate_persistence_buildup(diagrams: list[np.ndarray],
                                output_path: str,
                                n_frames: int = 60,
                                fps: int = 10,
                                title: str = "Persistence Diagram (build-up)"):
    """แสดง diagram ค่อย ๆ ปรากฏตาม filtration value"""
    # สร้าง list ของ (birth, death, dim) เรียงตาม birth time
    all_pts = []
    for k, d in enumerate(diagrams):
        for b, dth in d:
            if not np.isfinite(dth):
                continue   # ข้าม essential class ในการ animate
            all_pts.append((b, dth, k))
    all_pts.sort(key=lambda x: x[0])
    if not all_pts:
        print(f"  skip {output_path} (no finite features)")
        return

    cap = max(p[1] for p in all_pts) * 1.1

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.plot([0, cap], [0, cap], "k--", alpha=0.4, linewidth=1)
    ax.set_xlim(-cap*0.05, cap)
    ax.set_ylim(-cap*0.05, cap)
    ax.set_xlabel("birth")
    ax.set_ylabel("death")
    ax.grid(alpha=0.3)
    ax.set_title(title, fontsize=12)

    colors = ["#1f77b4", "#d62728", "#2ca02c"]
    labels = [r"$H_0$", r"$H_1$", r"$H_2$"]

    scatters = [ax.scatter([], [], s=35, c=colors[k], alpha=0.8,
                           label=labels[k], edgecolors="white", linewidths=0.5)
                for k in range(3)]
    ax.legend(loc="lower right", fontsize=10)

    eps_line = ax.axvline(0, color="gray", linewidth=1, alpha=0.5)
    info = ax.text(0.02, 0.98, "", transform=ax.transAxes, va="top",
                   fontsize=10, fontfamily="monospace",
                   bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                             alpha=0.8, edgecolor="gray"))

    eps_values = np.linspace(0, cap, n_frames)

    def update(i):
        eps = eps_values[i]
        per_dim = [[] for _ in range(3)]
        for b, dth, k in all_pts:
            if b <= eps and k < 3:
                per_dim[k].append([b, min(dth, eps)])
        for k in range(3):
            scatters[k].set_offsets(per_dim[k] if per_dim[k] else np.empty((0,2)))
        eps_line.set_xdata([eps, eps])
        info.set_text(f"ε = {eps:.2f}\n" +
                      "\n".join(f"|{labels[k][1:-1]}| = {len(per_dim[k])}"
                                for k in range(3)))
        return scatters + [eps_line, info]

    ani = anim.FuncAnimation(fig, update, frames=n_frames,
                             interval=1000 // fps, blit=False)
    ani.save(output_path, writer=anim.PillowWriter(fps=fps), dpi=90)
    plt.close(fig)
    print(f"  saved → {output_path}")


# ---------------------------------------------------------------------------
# Main — สร้าง animation ทั้งหมด
# ---------------------------------------------------------------------------

def main():
    print("กำลังสร้าง animations ทั้งหมด ...\n")

    DATA = os.path.join(ROOT, "data")

    # 1. Rips filtration บน TC-1 (วงกลม)
    print("[1/4] Rips filtration animation (TC-1 circle)")
    pts = normalize(np.load(os.path.join(DATA, "tc1_circle_100pts.npy")),
                    "standard")
    animate_rips_filtration(
        pts, os.path.join(ANIM_DIR, "tc1_rips_filtration.gif"),
        n_frames=50, fps=6,
        title="TC-1: Vietoris–Rips filtration บนวงกลม + noise")

    # 2. Rotating sphere
    print("\n[2/4] Rotating 3D — TC-3 sphere")
    pts3 = np.load(os.path.join(DATA, "tc3_sphere_500pts.npy"))
    animate_rotating_3d(pts3, os.path.join(ANIM_DIR, "tc3_sphere_rotating.gif"),
                        n_frames=48, fps=12,
                        title="TC-3: Sphere — β = (1, 0, 1)")

    # 3. Rotating torus
    print("\n[3/4] Rotating 3D — TC-4 torus")
    pts4 = np.load(os.path.join(DATA, "tc4_torus_1000pts.npy"))
    animate_rotating_3d(pts4, os.path.join(ANIM_DIR, "tc4_torus_rotating.gif"),
                        n_frames=48, fps=12,
                        title="TC-4: Torus — β = (1, 2, 1)", elev=30)

    # 4. Persistence build-up — torus เห็นชัดสุดเพราะมี H₀, H₁, H₂ ครบ
    print("\n[4/4] Persistence diagram build-up (TC-4 torus)")
    diagrams = compute_persistence_alpha(normalize(pts4, "standard"), max_dim=2)
    animate_persistence_buildup(
        diagrams, os.path.join(ANIM_DIR, "tc4_persistence_buildup.gif"),
        n_frames=50, fps=8,
        title="TC-4 Torus — Persistence diagram build-up")

    print("\nสร้าง animation ครบทุกไฟล์แล้ว")


if __name__ == "__main__":
    main()
