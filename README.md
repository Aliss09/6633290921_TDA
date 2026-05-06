# TDA Assignment — วิเคราะห์รูปทรงข้อมูลด้วย Topological Data Analysis

แบบฝึกหัดวิชา **Computing Topology** ภาควิชาวิศวกรรมคอมพิวเตอร์ จุฬาลงกรณ์มหาวิทยาลัย

วิเคราะห์รูปทรงของข้อมูลด้วย persistent homology — คำนวณ Betti numbers (β₀, β₁, β₂)
ของชุดข้อมูล 6 รูปแบบ (point cloud 2D/3D, mesh, image) ด้วย filtration
4 ประเภท (Vietoris–Rips, Alpha complex, Simplex Tree จาก mesh, Cubical complex)

## 📁 โครงสร้างโปรเจกต์

```
tda_project/
├── src/
│   ├── tda_core.py         # โมดูลหลัก — persistence, Betti numbers, distances
│   ├── visualization.py    # plotting (point cloud, diagram, barcode)
│   ├── generate_data.py    # สร้างข้อมูลทดสอบทั้ง 6 ชุด
│   └── run_all_tests.py    # สคริปต์รัน TC ทั้งหมดและ save รูป
├── tests/
│   └── test_betti_numbers.py   # pytest test suite (19 tests)
├── data/                   # ข้อมูลทดสอบ TC-1 ถึง TC-6
├── results/                # รูปผลลัพธ์ + รายงาน PDF
├── notebook.ipynb          # Jupyter notebook แสดงผลครบทุก test case
├── requirements.txt
└── README.md
```

## 🚀 การติดตั้ง

```bash
# 1. (แนะนำ) สร้าง virtual environment
python -m venv venv
source venv/bin/activate            # macOS / Linux
# venv\Scripts\activate              # Windows

# 2. ติดตั้ง dependencies
pip install -r requirements.txt
```

หากบน Linux ติดตั้ง `gudhi` ไม่สำเร็จ ให้ลอง `pip install gudhi --no-build-isolation`
หรือใช้ conda: `conda install -c conda-forge gudhi`

## ▶️ วิธีใช้งาน

### 1. สร้างข้อมูลทดสอบ (TC-1 ถึง TC-6)

```bash
python src/generate_data.py
```

ผลลัพธ์จะอยู่ใน `data/`:
- `tc1_circle_100pts.npy` — วงกลม 2D (100 จุด, noise 10%)
- `tc2_annulus_200pts.npy` — annulus 2D (200 จุด)
- `tc3_sphere_500pts.npy` — sphere 3D (500 จุด)
- `tc4_torus_1000pts.npy` — torus 3D (1,000 จุด)
- `tc5_cube.obj` — cube mesh ปิดสนิท (488 verts, 972 faces)
- `tc6_circle_256.png` — ภาพวงกลม grayscale 256×256

### 2. รัน test cases ทั้งหมด + บันทึกรูป

```bash
python src/run_all_tests.py
```

จะคำนวณ persistence diagram, นับ Betti numbers, เปรียบเทียบกับ ground truth,
และ save ภาพเป็น `results/tc-*_result.png`

### 3. รัน automated tests (pytest)

```bash
pytest tests/ -v
```

ทดสอบ 19 รายการ ครอบคลุม:
- Betti numbers ตรงกับ ground truth ทั้ง 6 ชุด
- Persistence ของ feature เด่นแยกได้จาก noise
- เวลาคำนวณ < 10 วินาที/ชุด
- Bottleneck distance สมมาตรและเป็นศูนย์เมื่อ self-distance

### 4. เปิด Jupyter Notebook

```bash
jupyter notebook notebook.ipynb
```

แสดงผลครบทุก test case พร้อม persistence diagram และ barcode ในหน้าเดียว

### 5. สร้าง Animation GIF

```bash
python src/animations.py
```

จะสร้าง 4 ไฟล์ใน `results/animations/`:

- `tc1_rips_filtration.gif` — ε ขยายขึ้น เห็น ball/edge/triangle เกิดขึ้น
  พร้อม Betti numbers อัพเดต realtime และจุดบน persistence diagram โผล่ตาม
- `tc3_sphere_rotating.gif` — sphere 3D หมุน เห็นรูปทรงครบรอบ
- `tc4_torus_rotating.gif` — torus 3D หมุน เห็นรูตรงกลาง
- `tc4_persistence_buildup.gif` — persistence diagram H₀/H₁/H₂
  ค่อยๆ ปรากฏตามเวลา

## 📊 ผลลัพธ์ Test Cases

| TC | Shape | Filtration | Expected β | Computed β | Status |
|---|---|---|---|---|:---:|
| TC-1 | Circle 2D + noise | Vietoris–Rips | (1, 1) | (1, 1) | ✓ |
| TC-2 | Annulus 2D | Alpha | (1, 1) | (1, 1) | ✓ |
| TC-3 | Sphere 3D | Alpha* | (1, 0, 1) | (1, 0, 1) | ✓ |
| TC-4 | Torus 3D | Alpha | (1, 2, 1) | (1, 2, 1) | ✓ |
| TC-5 | Cube mesh | Simplex Tree | (1, 0, 1) | (1, 0, 1) | ✓ |
| TC-6 | Circle image | Cubical | (1, 1) | (1, 1) | ✓ |

\* TC-3: โจทย์แนะนำ Vietoris–Rips แต่ Rips dim-2 บน 500 จุดต้องใช้ memory > 8 GB
(จำนวน triangle ≈ ⁵⁰⁰C₃ ≈ 2×10⁷); Alpha complex ให้ผล topology เดียวกันและคำนวณได้ในเสี้ยววินาที

## 📐 หลักการสำคัญ

**β₀ counting:** β₀ ทางทฤษฎี = จำนวน *essential* class (death = ∞) ของ H₀
ไม่นับ finite class ที่เกิดจาก components ตาย/รวมตัวกันระหว่าง filtration

**Mesh persistence:** ต้องใช้ `compute_persistence(persistence_dim_max=True)`
มิฉะนั้น GUDHI จะคำนวณ homology แค่ dim n−1 และ H₂ ของ surface จะหายไป
นอกจากนี้ ต้อง dedup vertex ที่ขอบของแต่ละหน้าให้ใช้ index เดียวกัน
มิฉะนั้น mesh จะ "ไม่ปิด" ทาง topology

**Threshold ต่อ dimension:** persistence ของ feature ต่างมิติมีหน่วยและสเกล
ต่างกัน — ต้องตั้ง threshold แยกต่อมิติ (โค้ดของเรารองรับทั้ง scalar และ list)

## 📚 Library Stack

- [GUDHI](https://gudhi.inria.fr/) — Vietoris–Rips, Alpha, Simplex Tree, Cubical, bottleneck distance
- [Ripser / Persim](https://scikit-tda.org/) — Wasserstein distance
- [trimesh](https://trimsh.org/) — โหลด `.obj` mesh
- [scikit-learn](https://scikit-learn.org/) — StandardScaler

## 📄 License

โปรเจกต์นี้สร้างขึ้นเพื่อการศึกษาในวิชา 2110xxx Computing Topology
