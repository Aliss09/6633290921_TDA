"""
generate_data.py
================
สร้างชุดข้อมูลทดสอบ TC-1 ถึง TC-6 ตาม spec ในโจทย์
รัน: python src/generate_data.py
ผลลัพธ์จะถูกบันทึกใน data/

Author: Computing Topology – TDA Assignment
"""
import os
import numpy as np
from PIL import Image, ImageDraw

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Seed เพื่อให้ผลลัพธ์ reproducible
RNG = np.random.default_rng(42)


def generate_tc1_circle(n: int = 100, noise: float = 0.10) -> np.ndarray:
    """TC-1: จุดรอบวงกลม 1 หน่วย + Gaussian noise 10%
    Ground truth: β₀=1, β₁=1
    """
    theta = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pts = np.column_stack([np.cos(theta), np.sin(theta)])
    pts += RNG.normal(scale=noise, size=pts.shape)
    return pts


def generate_tc2_annulus(n: int = 200,
                         r_inner: float = 0.5,
                         r_outer: float = 1.0) -> np.ndarray:
    """TC-2: สี่เหลี่ยมที่มีรูตรงกลาง (annulus) — ground truth: β₀=1, β₁=1
    สุ่มจุดในกล่อง [-1,1]² แล้วทิ้งจุดที่อยู่ในรูตรงกลาง
    """
    pts = []
    while len(pts) < n:
        cand = RNG.uniform(-r_outer, r_outer, size=(2 * n, 2))
        d = np.linalg.norm(cand, axis=1)
        keep = (d >= r_inner) & (d <= r_outer)
        pts.extend(cand[keep].tolist())
    return np.array(pts[:n])


def generate_tc3_sphere(n: int = 500, r: float = 1.0) -> np.ndarray:
    """TC-3: ทรงกลม (sphere) — พื้นผิวล้อมรอบโพรง
    Ground truth: β₀=1, β₁=0, β₂=1
    """
    # Marsaglia method — uniform บนผิวทรงกลม
    v = RNG.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return v * r


def generate_tc4_torus(n: int = 1000,
                       R: float = 2.0,
                       r: float = 0.7) -> np.ndarray:
    """TC-4: โดนัท (torus) — ground truth: β₀=1, β₁=2, β₂=1
    R = ระยะจากจุดศูนย์กลางถึงจุดศูนย์กลางของท่อ, r = รัศมีของท่อ
    """
    u = RNG.uniform(0, 2 * np.pi, n)  # มุมรอบ ๆ แกน z
    v = RNG.uniform(0, 2 * np.pi, n)  # มุมรอบท่อ
    x = (R + r * np.cos(v)) * np.cos(u)
    y = (R + r * np.cos(v)) * np.sin(u)
    z = r * np.sin(v)
    return np.column_stack([x, y, z])


def generate_tc5_cube_obj(path: str, n_per_face: int = 10) -> None:
    """TC-5: กล่อง cube ปิดสนิทเป็น .obj mesh
    Ground truth: β₀=1, β₁=0, β₂=1 (ผิวล้อมโพรง 1 อัน)

    เราใช้ subdivision: แต่ละหน้าแบ่งเป็น n_per_face × n_per_face
    เพื่อให้ ~ 500 vertex (n_per_face=10 ⇒ 6 หน้า × 100 = 600 ก่อน dedup)

    สำคัญ: ต้อง dedup vertex ที่ขอบ-ของ-หน้าทั้งสองข้างให้ใช้ index เดียวกัน
    มิฉะนั้น mesh จะไม่ปิดทาง topology (มี "ตะเข็บ" ตามขอบ)
    """
    faces_def = [
        ("xy_pos", lambda u, v: (u, v,  1.0)),  # z = +1
        ("xy_neg", lambda u, v: (u, v, -1.0)),  # z = -1
        ("xz_pos", lambda u, v: (u,  1.0, v)),  # y = +1
        ("xz_neg", lambda u, v: (u, -1.0, v)),  # y = -1
        ("yz_pos", lambda u, v: ( 1.0, u, v)),  # x = +1
        ("yz_neg", lambda u, v: (-1.0, u, v)),  # x = -1
    ]
    grid = np.linspace(-1, 1, n_per_face)

    # global vertex registry: round → index (1-indexed สำหรับ .obj)
    vmap: dict[tuple, int] = {}
    vertices: list[tuple[float, float, float]] = []

    def add_vertex(p):
        key = tuple(round(c, 6) for c in p)  # snap จุดที่ขอบของหน้าตรงกัน
        if key in vmap:
            return vmap[key]
        vertices.append(p)
        vmap[key] = len(vertices)  # 1-indexed
        return vmap[key]

    triangles: list[tuple[int, int, int]] = []
    for _, fn in faces_def:
        idx_grid = np.zeros((n_per_face, n_per_face), dtype=int)
        for i, u in enumerate(grid):
            for j, v in enumerate(grid):
                idx_grid[i, j] = add_vertex(fn(u, v))
        for i in range(n_per_face - 1):
            for j in range(n_per_face - 1):
                a = idx_grid[i, j]
                b = idx_grid[i + 1, j]
                c = idx_grid[i + 1, j + 1]
                d = idx_grid[i, j + 1]
                triangles.append((a, b, c))
                triangles.append((a, c, d))

    with open(path, "w") as f:
        f.write("# TC-5 cube mesh (closed) – ground truth β=(1,0,1)\n")
        for x, y, z in vertices:
            f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
        for a, b, c in triangles:
            f.write(f"f {a} {b} {c}\n")


def generate_tc6_circle_image(path: str,
                              size: int = 256,
                              radius: int = 80) -> None:
    """TC-6: ภาพ grayscale วงแหวน (วงกลมโปร่ง) ขนาด 256×256
    Ground truth (sublevel set filtration): β₁=1
    """
    img = Image.new("L", (size, size), color=255)  # พื้นขาว
    draw = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2
    # วาดวงกลมเป็นแถบดำ (ring): ขอบนอก − ขอบใน
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                 outline=0, width=6)
    img.save(path)


def main():
    print("กำลังสร้างข้อมูลทดสอบทั้งหมดในโฟลเดอร์ data/ ...")

    p1 = os.path.join(DATA_DIR, "tc1_circle_100pts.npy")
    np.save(p1, generate_tc1_circle())
    print(f"  ✓ TC-1 circle (2D)        → {p1}")

    p2 = os.path.join(DATA_DIR, "tc2_annulus_200pts.npy")
    np.save(p2, generate_tc2_annulus())
    print(f"  ✓ TC-2 annulus (2D)       → {p2}")

    p3 = os.path.join(DATA_DIR, "tc3_sphere_500pts.npy")
    np.save(p3, generate_tc3_sphere())
    print(f"  ✓ TC-3 sphere (3D)        → {p3}")

    p4 = os.path.join(DATA_DIR, "tc4_torus_1000pts.npy")
    np.save(p4, generate_tc4_torus())
    print(f"  ✓ TC-4 torus (3D)         → {p4}")

    p5 = os.path.join(DATA_DIR, "tc5_cube.obj")
    generate_tc5_cube_obj(p5)
    print(f"  ✓ TC-5 cube mesh (.obj)   → {p5}")

    p6 = os.path.join(DATA_DIR, "tc6_circle_256.png")
    generate_tc6_circle_image(p6)
    print(f"  ✓ TC-6 circle image (PNG) → {p6}")

    print("\nสร้างข้อมูลครบทั้ง 6 test case แล้ว")


if __name__ == "__main__":
    main()
