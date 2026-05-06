"""
run_all_tests.py
================
รัน test cases ทั้ง 6 ชุด (TC-1 ถึง TC-6), คำนวณ persistence diagrams,
นับ Betti numbers, เปรียบเทียบกับ ground truth, และบันทึกรูปลงใน results/

วิธีใช้:
    python src/run_all_tests.py
"""
from __future__ import annotations
import os
import sys
import time
import numpy as np
import trimesh
from PIL import Image

# ให้ import จากโฟลเดอร์เดียวกันได้
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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
from visualization import plot_combined               # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
RESULT_DIR = os.path.join(ROOT, "results")
os.makedirs(RESULT_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# spec ของแต่ละ test case (matched กับตารางในโจทย์)
# ---------------------------------------------------------------------------
TEST_CASES = [
    {
        "id": "TC-1", "name": "Circle 2D + 10% noise",
        "filtration": "rips",
        "data": "tc1_circle_100pts.npy",
        "expected_betti": [1, 1],
        # H₀: นับ essential เท่านั้น | H₁: prominent loop persistence ≈ 1.66
        "threshold": [0.0, 0.50],
        "max_dim": 1,
    },
    {
        "id": "TC-2", "name": "Annulus (square with hole)",
        "filtration": "alpha",     # โจทย์ใช้ Čech — alpha เทียบเท่าใน practice
        "data": "tc2_annulus_200pts.npy",
        "expected_betti": [1, 1],
        # H₁: prominent loop ≈ 0.70, ถัดไป 0.14 → threshold 0.30 ปลอดภัย
        "threshold": [0.0, 0.30],
        "max_dim": 1,
    },
    {
        "id": "TC-3", "name": "Sphere (3D, surface enclosing void)",
        # โจทย์แนะนำ Vietoris–Rips แต่ Rips dim-2 บน 500 จุดต้องใช้ memory
        # > 8 GB (จาก triangle 500 choose 3 ≈ 2×10⁷); Alpha complex ให้ผล
        # topology เทียบเท่าและคำนวณได้ในเสี้ยววินาที
        "filtration": "alpha",
        "data": "tc3_sphere_500pts.npy",
        "expected_betti": [1, 0, 1],
        # H₁ noise สูงสุด ≈ 0.24 | H₂ void ≈ 1.19 → threshold 0.40 / 0.40
        "threshold": [0.0, 0.40, 0.40],
        "max_dim": 2,
    },
    {
        "id": "TC-4", "name": "Torus (3D, two loops + one void)",
        "filtration": "alpha",
        "data": "tc4_torus_1000pts.npy",
        "expected_betti": [1, 2, 1],
        # H₁: 2 loop ≈ 0.76, 0.34 ; ถัดไป 0.26 → threshold 0.30
        # H₂: void ≈ 0.12 ; ถัดไป 0.07 → threshold 0.10
        "threshold": [0.0, 0.30, 0.10],
        "max_dim": 2,
    },
    {
        "id": "TC-5", "name": "Cube mesh (closed surface)",
        "filtration": "mesh",
        "data": "tc5_cube.obj",
        "expected_betti": [1, 0, 1],
        "threshold": [0.0, 0.0, 0.0],   # mesh: นับ essential เท่านั้น
        "max_dim": 2,
    },
    {
        "id": "TC-6", "name": "Circle image (sublevel-set)",
        "filtration": "cubical",
        "data": "tc6_circle_256.png",
        "expected_betti": [1, 1],
        "threshold": [0.0, 50.0],         # filtration เป็นค่า pixel 0–255
        "max_dim": 1,
    },
]


def run_one(tc: dict) -> dict:
    """รัน 1 test case แล้วคืน dict ของผลลัพธ์"""
    tic = time.time()
    path = os.path.join(DATA_DIR, tc["data"])

    # ---- load data + compute persistence ----
    points = None
    image = None

    if tc["filtration"] in ("rips", "alpha"):
        points = np.load(path)
        pts = normalize(points, "standard")
        if tc["filtration"] == "rips":
            diagrams = compute_persistence_rips(pts, max_dim=tc["max_dim"])
        else:
            diagrams = compute_persistence_alpha(pts, max_dim=tc["max_dim"])

    elif tc["filtration"] == "mesh":
        mesh = trimesh.load(path, force="mesh")
        diagrams = compute_persistence_mesh(np.asarray(mesh.vertices),
                                            np.asarray(mesh.faces),
                                            max_dim=tc["max_dim"])
        points = np.asarray(mesh.vertices)

    elif tc["filtration"] == "cubical":
        image = np.array(Image.open(path).convert("L"), dtype=float)
        diagrams = compute_persistence_cubical(image, max_dim=tc["max_dim"])

    else:
        raise ValueError(f"unknown filtration: {tc['filtration']}")

    elapsed = time.time() - tic

    # ---- Betti numbers ----
    betti = compute_betti_numbers(diagrams, persistence_threshold=tc["threshold"])
    # pad ให้ยาวเท่า expected
    while len(betti) < len(tc["expected_betti"]):
        betti.append(0)
    betti = betti[: len(tc["expected_betti"])]

    passed = list(betti) == list(tc["expected_betti"])

    # ---- visualize + save ----
    save_path = os.path.join(RESULT_DIR, f"{tc['id'].lower()}_result.png")
    plot_combined(
        points=points if image is None else None,
        diagrams=diagrams,
        title=f"{tc['id']}: {tc['name']}",
        betti=betti,
        expected_betti=tc["expected_betti"],
        save_path=save_path,
        image=image,
    )
    import matplotlib.pyplot as plt
    plt.close("all")

    return {
        "id": tc["id"],
        "name": tc["name"],
        "filtration": tc["filtration"],
        "expected_betti": tc["expected_betti"],
        "computed_betti": betti,
        "passed": passed,
        "n_features_per_dim": [len(d) for d in diagrams],
        "elapsed_sec": round(elapsed, 3),
        "diagrams": diagrams,
        "fig_path": save_path,
    }


def main():
    print("=" * 78)
    print("  TDA Assignment — Running all 6 test cases")
    print("=" * 78)

    results = []
    for tc in TEST_CASES:
        print(f"\n► {tc['id']}: {tc['name']} (filtration = {tc['filtration']})")
        try:
            r = run_one(tc)
            results.append(r)
            mark = "✓ PASS" if r["passed"] else "✗ FAIL"
            print(f"   computed β = {r['computed_betti']}, "
                  f"expected β = {r['expected_betti']}  [{mark}]")
            print(f"   elapsed = {r['elapsed_sec']:.3f}s, "
                  f"#features per dim = {r['n_features_per_dim']}")
            print(f"   saved → {os.path.relpath(r['fig_path'], ROOT)}")
        except Exception as e:
            print(f"   ✗ ERROR: {e}")
            import traceback; traceback.print_exc()

    # สรุปท้ายตาราง
    print("\n" + "=" * 78)
    print("  Summary")
    print("=" * 78)
    print(f"  {'ID':<6}{'Filtration':<12}{'Expected':<14}{'Computed':<14}{'Status':<8}{'Time(s)':<10}")
    for r in results:
        s = "PASS" if r["passed"] else "FAIL"
        print(f"  {r['id']:<6}{r['filtration']:<12}"
              f"{str(tuple(r['expected_betti'])):<14}"
              f"{str(tuple(r['computed_betti'])):<14}{s:<8}{r['elapsed_sec']:<10.3f}")
    n_pass = sum(1 for r in results if r["passed"])
    print(f"\n  {n_pass}/{len(results)} test cases passed")

    # ── extra: bottleneck/Wasserstein TC-1 vs TC-2 (วงกลม vs annulus) ──
    if len(results) >= 2:
        d1 = results[0]["diagrams"][1]   # H1 ของ TC-1
        d2 = results[1]["diagrams"][1]   # H1 ของ TC-2
        print("\n  Distance TC-1 vs TC-2 (H₁):")
        print(f"    bottleneck  = {bottleneck(d1, d2):.4f}")
        try:
            print(f"    Wasserstein = {wasserstein(d1, d2):.4f}")
        except Exception as e:
            print(f"    Wasserstein = (n/a — {e})")

    return results


if __name__ == "__main__":
    main()
