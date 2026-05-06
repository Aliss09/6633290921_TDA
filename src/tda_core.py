"""
tda_core.py
===========
โมดูลหลักของ TDA — ครอบคลุม filtration ทุกประเภทที่โจทย์ระบุ:

  • Vietoris–Rips      (point cloud 2D/3D)
  • Alpha complex      (point cloud 2D/3D, แม่นยำกว่า Rips บน topology)
  • Simplex Tree       (จาก mesh)
  • Cubical complex    (จาก image, sublevel-set filtration)

ฟังก์ชันหลัก
------------
  compute_persistence_*()  → persistence diagram  (list ของ array (birth, death))
  compute_betti_numbers()  → ตัด feature ที่ persist > threshold เพื่อนับ β₀, β₁, β₂
  bottleneck()             → ระยะห่างระหว่าง diagram แบบ bottleneck
  wasserstein()            → ระยะห่างแบบ Wasserstein (q=2)

Author: Computing Topology – TDA Assignment
"""
from __future__ import annotations
from typing import List, Sequence
import numpy as np
import gudhi as gd
from sklearn.preprocessing import StandardScaler


# ---------------------------------------------------------------------------
# 1. Preprocessing
# ---------------------------------------------------------------------------

def normalize(points: np.ndarray, method: str = "standard") -> np.ndarray:
    """ปรับขนาด point cloud ให้อยู่ในช่วงมาตรฐาน

    Parameters
    ----------
    points : np.ndarray, shape (N, d)
    method : "standard" (z-score) หรือ "minmax"
    """
    pts = np.asarray(points, dtype=float)
    if method == "standard":
        return StandardScaler().fit_transform(pts)
    if method == "minmax":
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        rng = np.where(hi - lo == 0, 1, hi - lo)
        return (pts - lo) / rng
    raise ValueError(f"unknown method: {method}")


# ---------------------------------------------------------------------------
# 2. Persistent homology calculators
# ---------------------------------------------------------------------------

def compute_persistence_rips(points: np.ndarray,
                             max_dim: int = 2,
                             max_edge: float | None = None
                             ) -> List[np.ndarray]:
    """Vietoris–Rips persistence (ใช้ ripser ผ่าน GUDHI)

    Returns
    -------
    diagrams : list[np.ndarray]
        diagrams[k] คือ persistence diagram ของ H_k — shape (m, 2)
        คอลัมน์ 0 = birth, คอลัมน์ 1 = death (อาจเป็น ∞)
    """
    if max_edge is None:
        # ใช้ระยะ pairwise-max เพื่อให้ filtration ครอบคลุมทั้ง dataset
        from scipy.spatial.distance import pdist
        max_edge = float(pdist(points).max() * 1.05)

    rips = gd.RipsComplex(points=points, max_edge_length=max_edge)
    st = rips.create_simplex_tree(max_dimension=max_dim + 1)
    st.compute_persistence()
    return _gudhi_to_diagrams(st, max_dim)


def compute_persistence_alpha(points: np.ndarray,
                              max_dim: int = 2
                              ) -> List[np.ndarray]:
    """Alpha-complex persistence — ดีสำหรับ data 2D/3D ที่ต้องการ topology แม่นยำ

    หมายเหตุ: Alpha complex ของ GUDHI ใช้ filtration value = (รัศมี)² แต่เพื่อ
    ความเข้ากันกับ diagram อื่น เราคืนค่า √filt เพื่อให้ตีความเป็น scale ระยะทาง
    """
    alpha = gd.AlphaComplex(points=points)
    st = alpha.create_simplex_tree()
    st.compute_persistence()
    diagrams = _gudhi_to_diagrams(st, max_dim)
    return [np.where(np.isfinite(d), np.sqrt(np.maximum(d, 0)), d) for d in diagrams]


def compute_persistence_mesh(vertices: np.ndarray,
                             faces: np.ndarray,
                             max_dim: int = 2) -> List[np.ndarray]:
    """Persistence จาก mesh ผ่าน Simplex Tree

    ใส่เฉพาะ 2-simplex (triangle) — GUDHI จะเติม edge และ vertex เป็น face
    อัตโนมัติ; ทุก simplex มี filtration = 0 (mesh ปรากฏพร้อมกัน) ทำให้
    persistence diagram มีเฉพาะ essential class — ตรงกับ Betti number ของ
    underlying space

    หมายเหตุสำคัญ: ต้องเรียก compute_persistence(persistence_dim_max=True)
    ไม่งั้น GUDHI จะคำนวณ homology แค่ถึง dim n-1 (ไม่มี H₂ ของ surface)
    """
    st = gd.SimplexTree()
    for tri in faces:
        a, b, c = int(tri[0]), int(tri[1]), int(tri[2])
        st.insert([a, b, c], filtration=0.0)
    # ตรวจให้แน่ใจว่า vertex ที่ "ลอย" ไม่อยู่ใน triangle ใดยังอยู่
    for v_idx in range(len(vertices)):
        st.insert([v_idx], filtration=0.0)
    st.compute_persistence(persistence_dim_max=True)
    return _gudhi_to_diagrams(st, max_dim)


def compute_persistence_cubical(image: np.ndarray,
                                max_dim: int = 2) -> List[np.ndarray]:
    """Cubical complex / sublevel-set filtration — สำหรับ image grayscale

    Parameters
    ----------
    image : np.ndarray (H, W) — ค่า pixel เป็น filtration value
            (จุดที่ค่าน้อยจะปรากฏก่อน — feature เกิดจากบริเวณมืด)
    """
    cc = gd.CubicalComplex(top_dimensional_cells=image)
    cc.compute_persistence()
    diagrams_raw = cc.persistence()  # list[(dim, (birth, death))]
    out: List[List[List[float]]] = [[] for _ in range(max_dim + 1)]
    for dim, (b, d) in diagrams_raw:
        if dim <= max_dim:
            out[dim].append([b, d])
    return [np.array(x) if x else np.empty((0, 2)) for x in out]


def _gudhi_to_diagrams(st: "gd.SimplexTree",
                       max_dim: int) -> List[np.ndarray]:
    """แปลง persistence ใน SimplexTree เป็น list of arrays ตาม dimension

    ใช้ `persistence_intervals_in_dimension(k)` แทน `st.persistence()` เพราะ
    การเรียก `st.persistence()` ซ้ำจะ reset state — ทำให้ flag
    `persistence_dim_max=True` ที่ตั้งใน compute_persistence() ก่อนหน้านี้
    ถูก override (และ H_n ของ n-complex จะหายไป)
    """
    out: List[np.ndarray] = []
    for k in range(max_dim + 1):
        intervals = st.persistence_intervals_in_dimension(k)
        out.append(np.asarray(intervals) if len(intervals) else np.empty((0, 2)))
    return out


# ---------------------------------------------------------------------------
# 3. Betti numbers จาก persistence diagrams
# ---------------------------------------------------------------------------

def compute_betti_numbers(diagrams: Sequence[np.ndarray],
                          persistence_threshold: float | Sequence[float] = 0.10,
                          h0_essential_only: bool = True
                          ) -> List[int]:
    """นับ Betti numbers จาก persistence diagrams

    หลักการ:
      • β₀ (connected components) — ในทางทฤษฎี = จำนวน *essential* class
        (death = ∞) ของ H₀ filtration; finite H₀ class คือ pair ของ
        component ที่ "เกิด" แล้ว "ตาย" จากการ merge — ไม่ใช่ component
        จริงของ underlying space  (ตั้ง h0_essential_only=False เพื่อ
        นับด้วย threshold วิธีเดียวกับมิติอื่นๆ)
      • β_k สำหรับ k≥1 — นับ feature ที่ death−birth ≥ threshold
        หรือ death = ∞ (essential)

    Parameters
    ----------
    diagrams : list[np.ndarray]
    persistence_threshold : float หรือ list[float]
        ค่าตัด noise สำหรับ H_k k ≥ 1
        ถ้าเป็น list ให้ threshold ต่อ dimension (index i = H_i)
    h0_essential_only : bool
        True (default) — β₀ = จำนวน essential class ของ H₀ เท่านั้น

    Returns
    -------
    [β₀, β₁, β₂, ...]
    """
    # normalize threshold ให้เป็น list
    if isinstance(persistence_threshold, (int, float)):
        thresholds = [persistence_threshold] * len(diagrams)
    else:
        thresholds = list(persistence_threshold)
        while len(thresholds) < len(diagrams):
            thresholds.append(thresholds[-1])

    betti = []
    for k, dgm in enumerate(diagrams):
        if len(dgm) == 0:
            betti.append(0)
            continue
        essential = np.isinf(dgm[:, 1]) | np.isnan(dgm[:, 1])
        if k == 0 and h0_essential_only:
            n_ess = int(np.sum(essential))
            betti.append(max(n_ess, 1))
        else:
            finite = ~essential
            long_finite = finite & ((dgm[:, 1] - dgm[:, 0]) >= thresholds[k])
            betti.append(int(np.sum(essential) + np.sum(long_finite)))
    return betti


# ---------------------------------------------------------------------------
# 4. Distance metrics
# ---------------------------------------------------------------------------

def bottleneck(d1: np.ndarray, d2: np.ndarray) -> float:
    """Bottleneck distance ระหว่างสอง diagram (dimension เดียว)"""
    # gudhi ต้องการ array shape (n,2) — กรอง ∞ ออกเพราะ gudhi ไม่รองรับ
    a = d1[np.isfinite(d1).all(axis=1)] if len(d1) else d1
    b = d2[np.isfinite(d2).all(axis=1)] if len(d2) else d2
    return gd.bottleneck_distance(a.tolist(), b.tolist())


def wasserstein(d1: np.ndarray, d2: np.ndarray, order: int = 2) -> float:
    """Wasserstein-q distance (ใช้ persim)"""
    from persim import wasserstein as _w
    a = d1[np.isfinite(d1).all(axis=1)] if len(d1) else np.empty((0, 2))
    b = d2[np.isfinite(d2).all(axis=1)] if len(d2) else np.empty((0, 2))
    return float(_w(a, b))
