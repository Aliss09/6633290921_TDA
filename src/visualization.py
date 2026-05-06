"""
visualization.py
================
Helper functions สำหรับสร้างกราฟทั้งหมดในแบบฝึกหัด

  • plot_point_cloud   — แสดง point cloud 2D หรือ 3D
  • plot_diagram       — persistence diagram (จุดบนระนาบ birth-death)
  • plot_barcode       — persistence barcode (แท่งแนวนอน)
  • plot_combined      — แสดงทั้ง point cloud + diagram + barcode ในรูปเดียว
"""
from __future__ import annotations
from typing import Sequence
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401  (ลงทะเบียน 3D projection)

# สีประจำ dimension — ให้สอดคล้องกันทุกกราฟ
DIM_COLORS = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd"]
DIM_LABELS = [r"$H_0$ (components)",
              r"$H_1$ (loops)",
              r"$H_2$ (voids)",
              r"$H_3$"]


def _replace_inf(diagrams: Sequence[np.ndarray]) -> tuple[list, float]:
    """แทน ∞ ด้วยค่ามากพอเพื่อพล็อตได้, คืน (diagrams_clean, axis_max)"""
    finite_max = 0.0
    for d in diagrams:
        if len(d) and np.isfinite(d).any():
            finite_max = max(finite_max, float(np.nanmax(d[np.isfinite(d)])))
    if finite_max == 0:
        finite_max = 1.0
    cap = finite_max * 1.2
    cleaned = []
    for d in diagrams:
        if len(d) == 0:
            cleaned.append(d)
            continue
        d2 = d.copy()
        mask = ~np.isfinite(d2[:, 1])
        d2[mask, 1] = cap
        cleaned.append(d2)
    return cleaned, cap


def plot_point_cloud(points: np.ndarray, ax=None, title: str = ""):
    """พล็อต point cloud (2D หรือ 3D) บน ax ที่ให้มา"""
    if ax is None:
        fig = plt.figure(figsize=(5, 5))
        ax = fig.add_subplot(111, projection="3d" if points.shape[1] == 3 else None)
    if points.shape[1] == 2:
        ax.scatter(points[:, 0], points[:, 1], s=8, c="#1f77b4", alpha=0.7)
        ax.set_aspect("equal")
    else:
        ax.scatter(points[:, 0], points[:, 1], points[:, 2],
                   s=4, c="#1f77b4", alpha=0.6)
    ax.set_title(title)
    return ax


def plot_diagram(diagrams: Sequence[np.ndarray], ax=None, title: str = ""):
    """พล็อต persistence diagram — จุดบนระนาบ (birth, death)"""
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 5))
    cleaned, cap = _replace_inf(diagrams)
    ax.plot([0, cap], [0, cap], "k--", linewidth=1, alpha=0.5)
    for k, d in enumerate(cleaned):
        if len(d) == 0:
            continue
        ax.scatter(d[:, 0], d[:, 1], s=28, alpha=0.8,
                   color=DIM_COLORS[k % len(DIM_COLORS)],
                   label=DIM_LABELS[k % len(DIM_LABELS)],
                   edgecolors="white", linewidths=0.5)
    ax.set_xlabel("birth")
    ax.set_ylabel("death")
    ax.set_title(title or "Persistence Diagram")
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(alpha=0.3)
    ax.set_xlim(-cap * 0.05, cap)
    ax.set_ylim(-cap * 0.05, cap * 1.05)
    return ax


def plot_barcode(diagrams: Sequence[np.ndarray], ax=None, title: str = ""):
    """พล็อต persistence barcode — แต่ละ feature เป็นแท่งแนวนอน"""
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 4))
    cleaned, cap = _replace_inf(diagrams)
    y = 0
    for k, d in enumerate(cleaned):
        for b, dth in d:
            ax.hlines(y=y, xmin=b, xmax=dth,
                      colors=DIM_COLORS[k % len(DIM_COLORS)],
                      linewidth=2.2, alpha=0.85)
            y += 1
    # legend แบบ proxy
    handles = [plt.Line2D([0], [0], color=DIM_COLORS[k % len(DIM_COLORS)],
                          lw=2.2, label=DIM_LABELS[k])
               for k in range(len(diagrams)) if len(diagrams[k])]
    if handles:
        ax.legend(handles=handles, loc="lower right", fontsize=9)
    ax.set_xlabel("filtration value")
    ax.set_ylabel("feature index")
    ax.set_title(title or "Persistence Barcode")
    ax.set_xlim(0, cap)
    ax.grid(alpha=0.3, axis="x")
    return ax


def plot_combined(points: np.ndarray | None,
                  diagrams: Sequence[np.ndarray],
                  title: str,
                  betti: Sequence[int] | None = None,
                  expected_betti: Sequence[int] | None = None,
                  save_path: str | None = None,
                  image: np.ndarray | None = None):
    """พล็อตรวม: (1) point cloud หรือภาพ (2) diagram (3) barcode

    ถ้าให้ `points` มา → พล็อต scatter
    ถ้าให้ `image` มา  → พล็อตรูปภาพแทน
    ถ้าทั้งสองเป็น None → พล็อตข้อความว่า "mesh data" แทน
    """
    fig = plt.figure(figsize=(15, 5))

    # ── (1) ── ข้อมูล input
    if points is not None and image is None:
        ax1 = (fig.add_subplot(131, projection="3d")
               if points.shape[1] == 3 else fig.add_subplot(131))
        plot_point_cloud(points, ax=ax1, title="Input data")
    elif image is not None:
        ax1 = fig.add_subplot(131)
        ax1.imshow(image, cmap="gray")
        ax1.set_title("Input image")
        ax1.axis("off")
    else:
        ax1 = fig.add_subplot(131)
        ax1.text(0.5, 0.5, "(mesh)", ha="center", va="center",
                 transform=ax1.transAxes, fontsize=14)
        ax1.axis("off")

    # ── (2) ── persistence diagram
    ax2 = fig.add_subplot(132)
    plot_diagram(diagrams, ax=ax2, title="Persistence Diagram")

    # ── (3) ── barcode
    ax3 = fig.add_subplot(133)
    plot_barcode(diagrams, ax=ax3, title="Persistence Barcode")

    # หัวเรื่องรวม + ข้อความ Betti
    suptitle = title
    if betti is not None:
        suptitle += f"   |   computed β = {tuple(betti)}"
        if expected_betti is not None:
            ok = "✓" if list(betti) == list(expected_betti) else "✗"
            suptitle += f"   |   expected β = {tuple(expected_betti)} {ok}"
    fig.suptitle(suptitle, fontsize=12, y=1.02)
    fig.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    return fig
