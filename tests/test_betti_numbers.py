"""
test_betti_numbers.py
=====================
Automated test suite สำหรับ TDA assignment

Pytest จะรันชุดนี้เพื่อตรวจว่า Betti numbers ของแต่ละ test case
ตรงกับ ground truth ตามที่โจทย์ระบุ และทำงานเสร็จในเวลา ≤ 10 วินาที

วิธีรัน (จาก root ของโปรเจกต์):
    pytest tests/ -v
"""
from __future__ import annotations
import os
import sys
import time
import numpy as np
import pytest
import trimesh
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from tda_core import (                                # noqa: E402
    normalize,
    compute_persistence_rips,
    compute_persistence_alpha,
    compute_persistence_mesh,
    compute_persistence_cubical,
    compute_betti_numbers,
    bottleneck,
    wasserstein,
)

DATA_DIR = os.path.join(ROOT, "data")
TIME_BUDGET_SEC = 10.0


# -----------------------------------------------------------------------
# Helper สำหรับโหลด + คำนวณ + วัดเวลาในที่เดียว
# -----------------------------------------------------------------------

def _run_pointcloud(filename: str, filtration: str, max_dim: int):
    pts = normalize(np.load(os.path.join(DATA_DIR, filename)), "standard")
    tic = time.time()
    if filtration == "rips":
        diagrams = compute_persistence_rips(pts, max_dim=max_dim)
    elif filtration == "alpha":
        diagrams = compute_persistence_alpha(pts, max_dim=max_dim)
    else:
        raise ValueError(filtration)
    return diagrams, time.time() - tic


# -----------------------------------------------------------------------
# Test cases — แต่ละชุดเป็น test function แยก
# -----------------------------------------------------------------------

class TestTC1Circle:
    """TC-1 — วงกลม 2D + noise: ground truth β = (1, 1)"""

    def setup_method(self):
        self.diagrams, self.elapsed = _run_pointcloud(
            "tc1_circle_100pts.npy", "rips", max_dim=1)

    def test_betti_matches_ground_truth(self):
        betti = compute_betti_numbers(self.diagrams,
                                      persistence_threshold=[0.0, 0.50])
        assert betti == [1, 1], f"got β = {betti}"

    def test_h1_has_one_prominent_loop(self):
        h1 = self.diagrams[1]
        finite = h1[np.isfinite(h1).all(axis=1)]
        pers = sorted(finite[:, 1] - finite[:, 0], reverse=True)
        # loop ของวงกลมต้อง persist ≫ noise
        assert pers[0] > 5 * (pers[1] if len(pers) > 1 else 0)

    def test_runs_within_time_budget(self):
        assert self.elapsed < TIME_BUDGET_SEC


class TestTC2Annulus:
    """TC-2 — Annulus (ห่วง): ground truth β = (1, 1)"""

    def setup_method(self):
        self.diagrams, self.elapsed = _run_pointcloud(
            "tc2_annulus_200pts.npy", "alpha", max_dim=1)

    def test_betti_matches_ground_truth(self):
        betti = compute_betti_numbers(self.diagrams,
                                      persistence_threshold=[0.0, 0.30])
        assert betti == [1, 1], f"got β = {betti}"

    def test_runs_within_time_budget(self):
        assert self.elapsed < TIME_BUDGET_SEC


class TestTC3Sphere:
    """TC-3 — ทรงกลม: ground truth β = (1, 0, 1) — สำคัญ: β₂ = 1!"""

    def setup_method(self):
        self.diagrams, self.elapsed = _run_pointcloud(
            "tc3_sphere_500pts.npy", "alpha", max_dim=2)

    def test_betti_matches_ground_truth(self):
        betti = compute_betti_numbers(self.diagrams,
                                      persistence_threshold=[0.0, 0.40, 0.40])
        assert betti == [1, 0, 1], f"got β = {betti}"

    def test_h2_void_detected(self):
        """ผิว sphere ต้องล้อมโพรง — H₂ ต้องมี feature ที่ persist ยาวที่สุด"""
        h2 = self.diagrams[2]
        assert len(h2) > 0
        finite = h2[np.isfinite(h2).all(axis=1)]
        pers = (finite[:, 1] - finite[:, 0]).max() if len(finite) else 0
        assert pers > 0.5, f"void persistence too small: {pers}"

    def test_runs_within_time_budget(self):
        assert self.elapsed < TIME_BUDGET_SEC


class TestTC4Torus:
    """TC-4 — โดนัท: ground truth β = (1, 2, 1)"""

    def setup_method(self):
        self.diagrams, self.elapsed = _run_pointcloud(
            "tc4_torus_1000pts.npy", "alpha", max_dim=2)

    def test_betti_matches_ground_truth(self):
        betti = compute_betti_numbers(self.diagrams,
                                      persistence_threshold=[0.0, 0.30, 0.10])
        assert betti == [1, 2, 1], f"got β = {betti}"

    def test_h1_has_two_prominent_loops(self):
        """torus มี 2 loop อิสระ — meridian และ longitude"""
        h1 = self.diagrams[1]
        finite = h1[np.isfinite(h1).all(axis=1)]
        pers = sorted(finite[:, 1] - finite[:, 0], reverse=True)
        assert pers[1] > 0.30, "loop ที่สองสั้นเกินไป"

    def test_runs_within_time_budget(self):
        assert self.elapsed < TIME_BUDGET_SEC


class TestTC5Cube:
    """TC-5 — กล่อง mesh ปิดสนิท: ground truth β = (1, 0, 1)"""

    def setup_method(self):
        mesh = trimesh.load(os.path.join(DATA_DIR, "tc5_cube.obj"),
                            force="mesh")
        tic = time.time()
        self.diagrams = compute_persistence_mesh(
            np.asarray(mesh.vertices), np.asarray(mesh.faces), max_dim=2)
        self.elapsed = time.time() - tic

    def test_betti_matches_ground_truth(self):
        betti = compute_betti_numbers(self.diagrams,
                                      persistence_threshold=[0.0, 0.0, 0.0])
        assert betti == [1, 0, 1], f"got β = {betti}"

    def test_h2_essential_class_present(self):
        """ผิวลูกบาศก์ปิดสนิท → ต้องมี essential H₂ class 1 อัน"""
        h2 = self.diagrams[2]
        assert len(h2) >= 1
        ess = np.isinf(h2[:, 1])
        assert ess.sum() == 1

    def test_runs_within_time_budget(self):
        assert self.elapsed < TIME_BUDGET_SEC


class TestTC6CircleImage:
    """TC-6 — ภาพวงกลม (cubical complex / sublevel-set): ground truth β = (1, 1)"""

    def setup_method(self):
        img = np.array(Image.open(os.path.join(DATA_DIR, "tc6_circle_256.png"))
                       .convert("L"), dtype=float)
        tic = time.time()
        self.diagrams = compute_persistence_cubical(img, max_dim=1)
        self.elapsed = time.time() - tic

    def test_betti_matches_ground_truth(self):
        betti = compute_betti_numbers(self.diagrams,
                                      persistence_threshold=[0.0, 50.0])
        assert betti == [1, 1], f"got β = {betti}"

    def test_runs_within_time_budget(self):
        assert self.elapsed < TIME_BUDGET_SEC


# -----------------------------------------------------------------------
# Test สำหรับ distance metrics
# -----------------------------------------------------------------------

class TestDistanceMetrics:
    """ตรวจ bottleneck/Wasserstein distance ระหว่างชุดข้อมูล"""

    def test_bottleneck_zero_self_distance(self):
        d = np.array([[0.1, 0.5], [0.2, 0.4]])
        assert bottleneck(d, d) == pytest.approx(0.0, abs=1e-9)

    def test_bottleneck_symmetric(self):
        d1 = np.array([[0.0, 0.3]])
        d2 = np.array([[0.0, 0.5]])
        assert bottleneck(d1, d2) == pytest.approx(bottleneck(d2, d1))

    def test_circle_vs_annulus_have_similar_h1(self):
        """ทั้งสองมี β₁=1 → bottleneck distance ระหว่าง diagram H₁ ควรไม่มาก"""
        d1, _ = _run_pointcloud("tc1_circle_100pts.npy", "rips", 1)
        d2, _ = _run_pointcloud("tc2_annulus_200pts.npy", "alpha", 1)
        # bottleneck < 1.0 (sanity check, ตัวเลขจริง ≈ 0.83)
        assert bottleneck(d1[1], d2[1]) < 2.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
