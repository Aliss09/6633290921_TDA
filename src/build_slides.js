/**
 * build_slides.js
 * ================
 * สร้างไฟล์พรีเซนต์ TDA Assignment เป็น .pptx
 *
 *   วิ่งจาก root: node src/build_slides.js
 *   ผลลัพธ์ → results/presentation.pptx
 *
 * ธีม: "Topology Lab" — dark navy (#0F1B2D) + teal accent (#00D9C0) + coral (#FF6B6B)
 * Layout 16:9 (LAYOUT_WIDE 13.3" × 7.5")
 */

const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");

const ROOT = path.resolve(__dirname, "..");
const RESULTS = path.join(ROOT, "results");
const ASSETS = path.join(RESULTS, "slide_assets");
const ANIM = path.join(RESULTS, "animations");

// ── Color palette ──────────────────────────────────────────────────
const COLOR = {
    bgDark:      "0F1B2D",   // navy พื้นหลังหลัก
    bgLight:     "FFFFFF",   // ขาว สำหรับ content slide
    bgPanel:     "1A2A44",   // navy เข้มกว่า panel
    accent:      "00D9C0",   // teal — สีเด่น
    accent2:     "FF6B6B",   // coral — accent ที่สอง
    h1Detected:  "5BFFAA",   // เขียว fluorescent — pass marker
    text:        "1E293B",   // เทา-น้ำเงิน body
    textLight:   "FFFFFF",
    textMuted:   "94A3B8",
    border:      "E2E8F0",
};

const FONT = {
    title: "Cambria",
    body:  "Calibri",
    mono:  "Consolas",
};

// ── สร้าง presentation ──────────────────────────────────────────────
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";  // 13.3" × 7.5"
pres.author = "Computing Topology · TDA Assignment";
pres.title  = "Topological Data Analysis";
const W = 13.3, H = 7.5;


// ─── Helper — สร้าง footer + page number ───────────────────────────
function addFooter(slide, pageNum, totalPages) {
    slide.addShape(pres.shapes.LINE, {
        x: 0.5, y: H - 0.55, w: W - 1.0, h: 0,
        line: { color: COLOR.border, width: 0.5 },
    });
    slide.addText("Computing Topology · TDA Assignment", {
        x: 0.5, y: H - 0.45, w: 6, h: 0.3,
        fontSize: 9, fontFace: FONT.body, color: COLOR.textMuted, margin: 0,
    });
    slide.addText(`${pageNum} / ${totalPages}`, {
        x: W - 1.5, y: H - 0.45, w: 1.0, h: 0.3,
        fontSize: 9, fontFace: FONT.body, color: COLOR.textMuted,
        align: "right", margin: 0,
    });
}

function addDarkFooter(slide, pageNum, totalPages) {
    slide.addText("Computing Topology · TDA Assignment", {
        x: 0.5, y: H - 0.45, w: 6, h: 0.3,
        fontSize: 9, fontFace: FONT.body, color: COLOR.textMuted, margin: 0,
    });
    slide.addText(`${pageNum} / ${totalPages}`, {
        x: W - 1.5, y: H - 0.45, w: 1.0, h: 0.3,
        fontSize: 9, fontFace: FONT.body, color: COLOR.textMuted,
        align: "right", margin: 0,
    });
}

// ─── Helper — title bar สำหรับ content slide ───────────────────────
function addTitle(slide, text, subtitle = null) {
    slide.addText(text, {
        x: 0.5, y: 0.4, w: W - 1, h: 0.7,
        fontSize: 32, fontFace: FONT.title, bold: true, color: COLOR.bgDark,
        margin: 0,
    });
    if (subtitle) {
        slide.addText(subtitle, {
            x: 0.5, y: 1.05, w: W - 1, h: 0.35,
            fontSize: 14, fontFace: FONT.body, color: COLOR.accent, italic: true,
            margin: 0,
        });
    }
    // teal accent square ทางซ้ายของ title
    slide.addShape(pres.shapes.RECTANGLE, {
        x: 0.5, y: 0.42, w: 0.08, h: 0.6,
        fill: { color: COLOR.accent }, line: { color: COLOR.accent },
    });
}


const TOTAL_PAGES = 12;

// ════════════════════════════════════════════════════════════════════
// Slide 1 — Title slide
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    s.background = { color: COLOR.bgDark };

    // Decorative circles (cluster of points → topology motif)
    const dotPositions = [
        [1.0, 1.0], [1.4, 1.3], [0.9, 1.7], [1.5, 1.9], [1.2, 2.3], [0.7, 2.1],
        [11.8, 5.5], [12.3, 5.2], [11.5, 5.9], [12.0, 6.1], [12.5, 5.7],
    ];
    dotPositions.forEach(([x, y]) => {
        s.addShape(pres.shapes.OVAL, {
            x: x, y: y, w: 0.08, h: 0.08,
            fill: { color: COLOR.accent }, line: { color: COLOR.accent },
        });
    });
    // Topological loop as decoration
    s.addShape(pres.shapes.OVAL, {
        x: 0.5, y: 0.7, w: 1.6, h: 1.8,
        fill: { type: "solid", color: COLOR.accent, transparency: 92 },
        line: { color: COLOR.accent, width: 1.5 },
    });

    // เลขรหัสวิชา/หัวข้อย่อยมุมบนซ้าย
    s.addText("COMPUTING TOPOLOGY · ASSIGNMENT", {
        x: 0.5, y: 0.5, w: 8, h: 0.3,
        fontSize: 11, fontFace: FONT.body, bold: true,
        color: COLOR.accent, charSpacing: 4, margin: 0,
    });

    // Main title
    s.addText("Topological", {
        x: 0.5, y: 2.4, w: W - 1, h: 1.1,
        fontSize: 64, fontFace: FONT.title, bold: true, color: COLOR.textLight,
        margin: 0,
    });
    s.addText("Data Analysis", {
        x: 0.5, y: 3.5, w: W - 1, h: 1.1,
        fontSize: 64, fontFace: FONT.title, bold: true, color: COLOR.accent,
        margin: 0,
    });

    s.addText("วิเคราะห์รูปทรงข้อมูลด้วย Persistent Homology", {
        x: 0.5, y: 4.8, w: W - 1, h: 0.5,
        fontSize: 20, fontFace: FONT.body, color: COLOR.textMuted, italic: true,
        margin: 0,
    });

    // Stats strip ที่ด้านล่าง
    const stats = [
        ["6/6", "Test cases passed"],
        ["19/19", "Unit tests passed"],
        ["4", "Filtration types"],
        ["β₀ β₁ β₂", "Betti numbers computed"],
    ];
    stats.forEach(([num, label], i) => {
        const x = 0.5 + i * 3.1;
        s.addText(num, {
            x: x, y: 5.8, w: 2.8, h: 0.6,
            fontSize: 28, fontFace: FONT.title, bold: true,
            color: COLOR.accent, margin: 0,
        });
        s.addText(label, {
            x: x, y: 6.4, w: 2.8, h: 0.3,
            fontSize: 11, fontFace: FONT.body, color: COLOR.textMuted, margin: 0,
        });
    });

    addDarkFooter(s, 1, TOTAL_PAGES);
}


// ════════════════════════════════════════════════════════════════════
// Slide 2 — โจทย์ / ภาพรวม
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    s.background = { color: COLOR.bgLight };
    addTitle(s, "โจทย์: รูปทรงของข้อมูลคืออะไร?",
             "From point cloud to topology");

    // คำถามหลักเป็น callout box ใหญ่
    s.addShape(pres.shapes.RECTANGLE, {
        x: 0.5, y: 1.7, w: W - 1, h: 1.4,
        fill: { color: COLOR.bgDark }, line: { color: COLOR.bgDark },
    });
    s.addShape(pres.shapes.RECTANGLE, {
        x: 0.5, y: 1.7, w: 0.12, h: 1.4,
        fill: { color: COLOR.accent }, line: { color: COLOR.accent },
    });
    s.addText([
        { text: "“", options: { fontSize: 36, color: COLOR.accent, bold: true } },
        { text: "เมื่อมีข้อมูลเป็น point cloud ขนาดใหญ่ — จุดเหล่านั้น", options: {} },
        { text: " 'มีรูปทรง' ", options: { color: COLOR.accent, bold: true } },
        { text: "อย่างไร?", options: {} },
        { text: "  มีรูหรือเปล่า? มีกี่รู? เป็นแบบ 1D หรือ 2D?", options: { breakLine: true } },
        { text: "”", options: { fontSize: 36, color: COLOR.accent, bold: true } },
    ], {
        x: 0.9, y: 1.85, w: W - 1.8, h: 1.1,
        fontSize: 18, fontFace: FONT.body, color: COLOR.textLight,
        valign: "middle", margin: 0,
    });

    // 3-step process
    const steps = [
        { num: "1", title: "Build complex",
          desc: "สร้าง simplicial complex จาก point cloud ผ่าน filtration" },
        { num: "2", title: "Track features",
          desc: "ติดตามว่า component, loop, void เกิดและตายเมื่อ ε เปลี่ยน" },
        { num: "3", title: "Count Betti",
          desc: "นับ feature ที่ persist จริง → β₀, β₁, β₂" },
    ];
    steps.forEach((step, i) => {
        const x = 0.5 + i * 4.2;
        // Number circle
        s.addShape(pres.shapes.OVAL, {
            x: x + 0.2, y: 3.5, w: 0.7, h: 0.7,
            fill: { color: COLOR.accent }, line: { color: COLOR.accent },
        });
        s.addText(step.num, {
            x: x + 0.2, y: 3.5, w: 0.7, h: 0.7,
            fontSize: 22, fontFace: FONT.title, bold: true,
            color: COLOR.bgDark, align: "center", valign: "middle", margin: 0,
        });
        // Title
        s.addText(step.title, {
            x: x + 1.05, y: 3.5, w: 3.0, h: 0.4,
            fontSize: 18, fontFace: FONT.title, bold: true, color: COLOR.bgDark, margin: 0,
        });
        // Desc
        s.addText(step.desc, {
            x: x + 1.05, y: 3.9, w: 3.0, h: 0.8,
            fontSize: 11, fontFace: FONT.body, color: COLOR.text, margin: 0,
        });
    });

    // คำว่า "Topological invariants" ด้านล่าง
    s.addText([
        { text: "หัวใจ: ", options: { bold: true, color: COLOR.accent2 } },
        { text: "topological invariants — feature ที่อยู่รอดเมื่อ ", options: {} },
        { text: "ε ", options: { italic: true } },
        { text: "เปลี่ยน คือรูปทรงจริงของข้อมูล", options: {} },
    ], {
        x: 0.5, y: 5.5, w: W - 1, h: 0.5,
        fontSize: 14, fontFace: FONT.body, color: COLOR.text, italic: true, margin: 0,
    });

    addFooter(s, 2, TOTAL_PAGES);
}


// ════════════════════════════════════════════════════════════════════
// Slide 3 — Filtration types
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    s.background = { color: COLOR.bgLight };
    addTitle(s, "Filtration: เริ่มจากเล็ก ขยายไปใหญ่",
             "4 ประเภทที่ใช้ในงานนี้");

    const filts = [
        { name: "Vietoris–Rips", input: "Point cloud (any dim)",
          how: "Edge เกิดเมื่อระยะ ≤ ε ;  triangle เมื่อทุกคู่เชื่อม",
          tc: "TC-1 Circle" },
        { name: "Alpha Complex", input: "Point cloud 2D / 3D",
          how: "ใช้ Delaunay triangulation — แม่นยำ + ประหยัด memory",
          tc: "TC-2, TC-3, TC-4" },
        { name: "Simplex Tree", input: "Polygonal mesh (.obj)",
          how: "ใส่ triangle ตรง ๆ ; filtration = 0 ทุก simplex",
          tc: "TC-5 Cube mesh" },
        { name: "Cubical Complex", input: "Grayscale image",
          how: "Sublevel-set: pixel เข้ามาตามค่าความเข้ม (มืด → สว่าง)",
          tc: "TC-6 Circle image" },
    ];

    // 2x2 grid ของ filtration cards
    filts.forEach((f, i) => {
        const col = i % 2, row = Math.floor(i / 2);
        const x = 0.5 + col * 6.2;
        const y = 1.7 + row * 2.5;
        // card
        s.addShape(pres.shapes.RECTANGLE, {
            x: x, y: y, w: 6.0, h: 2.2,
            fill: { color: COLOR.bgLight },
            line: { color: COLOR.border, width: 1 },
            shadow: { type: "outer", blur: 8, offset: 2, angle: 90,
                      color: "000000", opacity: 0.06 },
        });
        // accent left bar
        s.addShape(pres.shapes.RECTANGLE, {
            x: x, y: y, w: 0.1, h: 2.2,
            fill: { color: COLOR.accent }, line: { color: COLOR.accent },
        });
        // name
        s.addText(f.name, {
            x: x + 0.3, y: y + 0.15, w: 5.5, h: 0.4,
            fontSize: 18, fontFace: FONT.title, bold: true,
            color: COLOR.bgDark, margin: 0,
        });
        // input
        s.addText(`Input: ${f.input}`, {
            x: x + 0.3, y: y + 0.6, w: 5.5, h: 0.3,
            fontSize: 11, fontFace: FONT.mono, color: COLOR.accent2, margin: 0,
        });
        // how
        s.addText(f.how, {
            x: x + 0.3, y: y + 0.95, w: 5.5, h: 0.7,
            fontSize: 11, fontFace: FONT.body, color: COLOR.text, margin: 0,
        });
        // applied to
        s.addText([
            { text: "Used in: ", options: { color: COLOR.textMuted } },
            { text: f.tc, options: { bold: true, color: COLOR.bgDark } },
        ], {
            x: x + 0.3, y: y + 1.7, w: 5.5, h: 0.35,
            fontSize: 11, fontFace: FONT.body, margin: 0,
        });
    });

    addFooter(s, 3, TOTAL_PAGES);
}


// ════════════════════════════════════════════════════════════════════
// Slide 4 — Live demo: Rips filtration animation
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    s.background = { color: COLOR.bgDark };

    s.addShape(pres.shapes.RECTANGLE, {
        x: 0.5, y: 0.42, w: 0.08, h: 0.6,
        fill: { color: COLOR.accent }, line: { color: COLOR.accent },
    });
    s.addText("Live Demo: Vietoris–Rips Filtration", {
        x: 0.5, y: 0.4, w: W - 1, h: 0.7,
        fontSize: 32, fontFace: FONT.title, bold: true, color: COLOR.textLight,
        margin: 0,
    });
    s.addText("ε ขยายขึ้น → เห็น loop เกิดและตาย", {
        x: 0.5, y: 1.05, w: W - 1, h: 0.35,
        fontSize: 14, fontFace: FONT.body, color: COLOR.accent, italic: true,
        margin: 0,
    });

    // 3 still frames in a row
    const frames = [
        { f: "rips_start.png", lab: "ε ต่ำ", desc: "จุดยังแยกกัน — β₀ สูง" },
        { f: "rips_mid.png",   lab: "ε กลาง", desc: "edges เชื่อม — β₀ = 1, loop noise เกิด" },
        { f: "rips_end.png",   lab: "ε สูง", desc: "noise ตาย เหลือ loop หลัก — β₁ = 1" },
    ];
    frames.forEach((fr, i) => {
        const x = 0.5 + i * 4.25;
        const path_ = path.join(ASSETS, fr.f);
        if (fs.existsSync(path_)) {
            s.addImage({
                path: path_,
                x: x, y: 1.7, w: 4.0, h: 2.0,
            });
        }
        // Label below
        s.addShape(pres.shapes.RECTANGLE, {
            x: x, y: 3.75, w: 4.0, h: 0.5,
            fill: { color: COLOR.accent },
            line: { color: COLOR.accent },
        });
        s.addText(fr.lab, {
            x: x, y: 3.75, w: 4.0, h: 0.5,
            fontSize: 14, fontFace: FONT.title, bold: true,
            color: COLOR.bgDark, align: "center", valign: "middle", margin: 0,
        });
        s.addText(fr.desc, {
            x: x, y: 4.3, w: 4.0, h: 0.6,
            fontSize: 11, fontFace: FONT.body, color: COLOR.textLight,
            align: "center", margin: 0,
        });
    });

    // Key insight box
    s.addShape(pres.shapes.RECTANGLE, {
        x: 0.5, y: 5.3, w: W - 1, h: 1.4,
        fill: { color: COLOR.bgPanel }, line: { color: COLOR.bgPanel },
    });
    s.addText([
        { text: "Key insight: ", options: { color: COLOR.accent, bold: true,
                                            fontSize: 16 } },
        { text: "loop ที่ ", options: { color: COLOR.textLight } },
        { text: '"persist"', options: { color: COLOR.accent2, italic: true } },
        { text: " ผ่านหลายระดับของ ε คือ feature จริง — ไม่ใช่ noise",
          options: { color: COLOR.textLight, breakLine: true } },
        { text: "ในวงกลมนี้: loop หลักอยู่ตั้งแต่ ε ≈ 0.4 ถึง ε ≈ 2.0 → persistence ≈ 1.66",
          options: { color: COLOR.textMuted, italic: true, fontSize: 13 } },
    ], {
        x: 0.9, y: 5.45, w: W - 1.8, h: 1.1,
        fontSize: 14, fontFace: FONT.body, valign: "middle", margin: 0,
    });

    addDarkFooter(s, 4, TOTAL_PAGES);
}


// ════════════════════════════════════════════════════════════════════
// Slide 5 — TC-1 Circle
// ════════════════════════════════════════════════════════════════════
function addTCSlide(s, tcId, name, filtration, expectedBeta, computedBeta,
                    imageFile, insights, pageNum) {
    s.background = { color: COLOR.bgLight };
    addTitle(s, `${tcId}: ${name}`, `Filtration: ${filtration}`);

    // Result image
    const imgPath = path.join(RESULTS, imageFile);
    if (fs.existsSync(imgPath)) {
        s.addImage({
            path: imgPath,
            x: 0.5, y: 1.7, w: 8.5, h: 2.85,
        });
    }

    // Right side panel with results
    const panelX = 9.3;
    s.addShape(pres.shapes.RECTANGLE, {
        x: panelX, y: 1.7, w: 3.5, h: 2.85,
        fill: { color: COLOR.bgDark }, line: { color: COLOR.bgDark },
    });
    s.addText("RESULT", {
        x: panelX + 0.2, y: 1.85, w: 3.1, h: 0.3,
        fontSize: 11, fontFace: FONT.body, bold: true,
        color: COLOR.accent, charSpacing: 3, margin: 0,
    });
    s.addText("Expected β", {
        x: panelX + 0.2, y: 2.3, w: 3.1, h: 0.3,
        fontSize: 11, fontFace: FONT.body, color: COLOR.textMuted, margin: 0,
    });
    s.addText(`(${expectedBeta.join(", ")})`, {
        x: panelX + 0.2, y: 2.55, w: 3.1, h: 0.5,
        fontSize: 26, fontFace: FONT.mono, color: COLOR.textLight, bold: true, margin: 0,
    });
    s.addText("Computed β", {
        x: panelX + 0.2, y: 3.2, w: 3.1, h: 0.3,
        fontSize: 11, fontFace: FONT.body, color: COLOR.textMuted, margin: 0,
    });
    s.addText(`(${computedBeta.join(", ")})`, {
        x: panelX + 0.2, y: 3.45, w: 3.1, h: 0.5,
        fontSize: 26, fontFace: FONT.mono, color: COLOR.h1Detected, bold: true, margin: 0,
    });
    // Pass badge
    s.addShape(pres.shapes.RECTANGLE, {
        x: panelX + 0.2, y: 4.1, w: 1.6, h: 0.4,
        fill: { color: COLOR.h1Detected }, line: { color: COLOR.h1Detected },
    });
    s.addText("✓ PASS", {
        x: panelX + 0.2, y: 4.1, w: 1.6, h: 0.4,
        fontSize: 14, fontFace: FONT.title, bold: true,
        color: COLOR.bgDark, align: "center", valign: "middle", margin: 0,
    });

    // Insights
    s.addText("Key Observations", {
        x: 0.5, y: 4.8, w: W - 1, h: 0.4,
        fontSize: 16, fontFace: FONT.title, bold: true, color: COLOR.bgDark, margin: 0,
    });
    const bulletItems = insights.map((t, i) => ({
        text: t,
        options: { bullet: { code: "25CF" }, color: COLOR.text, fontSize: 13,
                   breakLine: i < insights.length - 1, paraSpaceAfter: 6 },
    }));
    s.addText(bulletItems, {
        x: 0.5, y: 5.25, w: W - 1, h: 1.5,
        fontFace: FONT.body, margin: 0,
    });

    addFooter(s, pageNum, TOTAL_PAGES);
}


{
    const s = pres.addSlide();
    addTCSlide(s, "TC-1", "Circle 2D + 10% noise", "Vietoris–Rips",
               [1, 1], [1, 1], "tc-1_result.png",
               ["100 จุดบนวงกลม + Gaussian noise — ground truth: 1 component, 1 loop",
                "Persistence diagram H₁ มีจุด 1 จุดที่ลอยไกล (persistence ≈ 1.66)",
                "จุดอื่นเกาะเส้นทแยงมุม → noise → ตัดทิ้งด้วย threshold 0.50",
                "เวลาคำนวณ: 0.07 วินาที"],
               5);
}


// ════════════════════════════════════════════════════════════════════
// Slide 6 — TC-3 Sphere (highlight memory issue)
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    addTCSlide(s, "TC-3", "Sphere 3D — surface enclosing void", "Alpha Complex *",
               [1, 0, 1], [1, 0, 1], "tc-3_result.png",
               ["500 จุดบนผิวทรงกลม — ground truth: 1 component, 0 loops, 1 void",
                "* โจทย์แนะนำ Vietoris–Rips แต่ Rips dim-2 ต้องใช้ memory > 8 GB",
                "  (จำนวน triangle ≈ ⁵⁰⁰C₃ ≈ 2 × 10⁷ ทำให้ process ถูก kill)",
                "Alpha Complex ใช้แค่ Delaunay simplices ≈ O(n) — เร็วและประหยัด memory",
                "H₂ persistence ของ void ≈ 1.19 — เด่นชัดมาก"],
               6);
}


// ════════════════════════════════════════════════════════════════════
// Slide 7 — TC-4 Torus (highlight: ซับซ้อนสุด)
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    addTCSlide(s, "TC-4", "Torus 3D — meridian + longitude loops", "Alpha Complex",
               [1, 2, 1], [1, 2, 1], "tc-4_result.png",
               ["1,000 จุดบนผิวโดนัท — ground truth: 1 component, 2 loops, 1 void",
                "Topology ที่ซับซ้อนที่สุดในชุดทดสอบ — ทดสอบทั้ง H₀, H₁, H₂",
                "H₁ มีจุดที่ลอยไกล 2 จุด: meridian (รอบท่อ) + longitude (รอบรูใหญ่)",
                "Persistence: 0.76 และ 0.34 — แยกออกจาก noise (ถัดไป 0.26) ชัดเจน"],
               7);
}


// ════════════════════════════════════════════════════════════════════
// Slide 8 — TC-5 Cube mesh (highlight: lessons learned)
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    addTCSlide(s, "TC-5", "Cube mesh (.obj) — closed surface", "Simplex Tree",
               [1, 0, 1], [1, 0, 1], "tc-5_result.png",
               ["488 vertex, 972 face — closed cube surface",
                "Pitfall 1: ต้อง dedup vertex ที่ขอบหน้าให้ใช้ index เดียวกัน",
                "  มิฉะนั้น mesh จะ \"ไม่ปิด\" ทาง topology แม้จะดูปิดด้วยตา",
                "Pitfall 2: ต้องเรียก compute_persistence(persistence_dim_max=True)",
                "  มิฉะนั้น GUDHI จะคำนวณแค่ dim n−1 และ H₂ ของ surface จะหายหมด"],
               8);
}


// ════════════════════════════════════════════════════════════════════
// Slide 9 — สรุปผลทั้ง 6 TC ในตารางเดียว
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    s.background = { color: COLOR.bgLight };
    addTitle(s, "สรุปผลรวม: 6 / 6 Test Cases Passed",
             "All 19 unit tests passed in 2.46 seconds");

    // Table
    const tableData = [
        [
            { text: "ID", options: { bold: true, color: COLOR.textLight, fill: { color: COLOR.bgDark } } },
            { text: "ประเภทข้อมูล", options: { bold: true, color: COLOR.textLight, fill: { color: COLOR.bgDark } } },
            { text: "Filtration", options: { bold: true, color: COLOR.textLight, fill: { color: COLOR.bgDark } } },
            { text: "Expected β", options: { bold: true, color: COLOR.textLight, fill: { color: COLOR.bgDark } } },
            { text: "Computed β", options: { bold: true, color: COLOR.textLight, fill: { color: COLOR.bgDark } } },
            { text: "Time (s)", options: { bold: true, color: COLOR.textLight, fill: { color: COLOR.bgDark } } },
            { text: "Status", options: { bold: true, color: COLOR.textLight, fill: { color: COLOR.bgDark } } },
        ],
        ["TC-1", "Circle 2D + noise", "Vietoris–Rips", "(1, 1)", "(1, 1)", "0.07",
         { text: "✓ PASS", options: { bold: true, color: "0F1B2D", fill: { color: COLOR.h1Detected } } }],
        ["TC-2", "Annulus 2D", "Alpha", "(1, 1)", "(1, 1)", "0.004",
         { text: "✓ PASS", options: { bold: true, color: "0F1B2D", fill: { color: COLOR.h1Detected } } }],
        ["TC-3", "Sphere 3D", "Alpha *", "(1, 0, 1)", "(1, 0, 1)", "0.018",
         { text: "✓ PASS", options: { bold: true, color: "0F1B2D", fill: { color: COLOR.h1Detected } } }],
        ["TC-4", "Torus 3D", "Alpha", "(1, 2, 1)", "(1, 2, 1)", "0.077",
         { text: "✓ PASS", options: { bold: true, color: "0F1B2D", fill: { color: COLOR.h1Detected } } }],
        ["TC-5", "Cube mesh (.obj)", "Simplex Tree", "(1, 0, 1)", "(1, 0, 1)", "0.005",
         { text: "✓ PASS", options: { bold: true, color: "0F1B2D", fill: { color: COLOR.h1Detected } } }],
        ["TC-6", "Circle image", "Cubical", "(1, 1)", "(1, 1)", "0.157",
         { text: "✓ PASS", options: { bold: true, color: "0F1B2D", fill: { color: COLOR.h1Detected } } }],
    ];
    s.addTable(tableData, {
        x: 0.5, y: 1.8, w: W - 1,
        colW: [0.9, 3.0, 2.2, 1.7, 1.7, 1.2, 1.6],
        rowH: 0.5,
        fontSize: 12, fontFace: FONT.body, color: COLOR.text,
        align: "center", valign: "middle",
        border: { type: "solid", pt: 0.5, color: COLOR.border },
    });

    // Big stats row at bottom
    const bottomStats = [
        { num: "6/6", lab: "Test cases", color: COLOR.accent },
        { num: "19/19", lab: "Unit tests", color: COLOR.accent },
        { num: "< 3s", lab: "Total runtime", color: COLOR.accent2 },
        { num: "100%", lab: "Match ground truth", color: COLOR.h1Detected },
    ];
    bottomStats.forEach((stat, i) => {
        const x = 0.5 + i * 3.1;
        s.addShape(pres.shapes.RECTANGLE, {
            x: x, y: 5.5, w: 2.9, h: 1.2,
            fill: { color: COLOR.bgDark }, line: { color: COLOR.bgDark },
        });
        s.addText(stat.num, {
            x: x, y: 5.55, w: 2.9, h: 0.7,
            fontSize: 32, fontFace: FONT.title, bold: true,
            color: stat.color, align: "center", valign: "middle", margin: 0,
        });
        s.addText(stat.lab, {
            x: x, y: 6.2, w: 2.9, h: 0.4,
            fontSize: 11, fontFace: FONT.body, color: COLOR.textMuted,
            align: "center", margin: 0,
        });
    });

    s.addText("* TC-3: ใช้ Alpha แทน Vietoris–Rips เนื่องจาก memory constraint (อธิบายในรายงาน)", {
        x: 0.5, y: 6.8, w: W - 1, h: 0.3,
        fontSize: 10, fontFace: FONT.body, color: COLOR.textMuted, italic: true, margin: 0,
    });

    addFooter(s, 9, TOTAL_PAGES);
}


// ════════════════════════════════════════════════════════════════════
// Slide 10 — Lessons learned
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    s.background = { color: COLOR.bgLight };
    addTitle(s, "Lessons Learned", "ข้อสังเกตจากการ implement");

    const lessons = [
        {
            num: "01",
            title: "β₀ ≠ count of all H₀ classes",
            body: "β₀ ทางทฤษฎี = จำนวน essential class ของ H₀ เท่านั้น (death = ∞). Finite class คือ pair ของ component ที่ \"ตาย\" จากการ merge — ไม่ใช่ component จริง"
        },
        {
            num: "02",
            title: "Per-dimension threshold",
            body: "Persistence ของแต่ละมิติมีหน่วย/สเกลต่างกัน — ต้องตั้ง threshold แยก ฟังก์ชัน compute_betti_numbers() จึงรับ list ได้ ไม่ใช่ scalar เดียว"
        },
        {
            num: "03",
            title: "Vietoris–Rips memory blow-up",
            body: "Rips dim-2 บน N จุด ต้องเก็บ ᴺC₃ ≈ N³/6 triangle. N=500 → 2×10⁷ triangle (>8 GB). Alpha complex ใช้แค่ O(N) — ใช้ Alpha สำหรับ 3D เสมอ"
        },
        {
            num: "04",
            title: "GUDHI persistence_dim_max",
            body: "compute_persistence() default คำนวณแค่ dim n−1. ถ้าต้องการ Hₙ ของ n-complex (เช่น H₂ ของ surface) ต้องใส่ persistence_dim_max=True"
        },
    ];

    lessons.forEach((l, i) => {
        const col = i % 2, row = Math.floor(i / 2);
        const x = 0.5 + col * 6.2;
        const y = 1.7 + row * 2.4;
        // background card
        s.addShape(pres.shapes.RECTANGLE, {
            x: x, y: y, w: 6.0, h: 2.1,
            fill: { color: COLOR.bgLight },
            line: { color: COLOR.border, width: 1 },
            shadow: { type: "outer", blur: 8, offset: 2, angle: 90,
                      color: "000000", opacity: 0.06 },
        });
        // big number
        s.addText(l.num, {
            x: x + 0.2, y: y + 0.15, w: 1.2, h: 0.9,
            fontSize: 44, fontFace: FONT.title, bold: true,
            color: COLOR.accent, margin: 0,
        });
        // title
        s.addText(l.title, {
            x: x + 1.45, y: y + 0.2, w: 4.4, h: 0.5,
            fontSize: 16, fontFace: FONT.title, bold: true, color: COLOR.bgDark,
            margin: 0,
        });
        // body
        s.addText(l.body, {
            x: x + 1.45, y: y + 0.75, w: 4.4, h: 1.25,
            fontSize: 11, fontFace: FONT.body, color: COLOR.text, margin: 0,
        });
    });

    addFooter(s, 10, TOTAL_PAGES);
}


// ════════════════════════════════════════════════════════════════════
// Slide 11 — Tools / Stack
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    s.background = { color: COLOR.bgLight };
    addTitle(s, "Tech Stack & Deliverables");

    // Left half: tech stack
    s.addText("Libraries", {
        x: 0.5, y: 1.7, w: 6, h: 0.5,
        fontSize: 20, fontFace: FONT.title, bold: true, color: COLOR.bgDark, margin: 0,
    });

    const libs = [
        { name: "GUDHI", role: "Vietoris–Rips, Alpha, Cubical, Simplex Tree, bottleneck distance" },
        { name: "Ripser / Persim", role: "Wasserstein distance" },
        { name: "trimesh", role: "โหลดไฟล์ .obj mesh" },
        { name: "scikit-learn", role: "StandardScaler สำหรับ preprocessing" },
        { name: "matplotlib + Pillow", role: "Static plots + GIF animations" },
        { name: "pytest", role: "Automated testing (19 tests)" },
        { name: "reportlab", role: "PDF report generation พร้อม font ภาษาไทย" },
    ];

    libs.forEach((lib, i) => {
        const y = 2.3 + i * 0.5;
        s.addShape(pres.shapes.OVAL, {
            x: 0.5, y: y + 0.1, w: 0.18, h: 0.18,
            fill: { color: COLOR.accent }, line: { color: COLOR.accent },
        });
        s.addText(lib.name, {
            x: 0.85, y: y, w: 2.2, h: 0.4,
            fontSize: 14, fontFace: FONT.title, bold: true, color: COLOR.bgDark, margin: 0,
        });
        s.addText(lib.role, {
            x: 3.1, y: y, w: 3.5, h: 0.4,
            fontSize: 11, fontFace: FONT.body, color: COLOR.text, margin: 0,
        });
    });

    // Right half: deliverables
    s.addShape(pres.shapes.RECTANGLE, {
        x: 7.5, y: 1.7, w: 5.3, h: 5.0,
        fill: { color: COLOR.bgDark }, line: { color: COLOR.bgDark },
    });
    s.addText("Deliverables", {
        x: 7.7, y: 1.85, w: 5, h: 0.5,
        fontSize: 20, fontFace: FONT.title, bold: true, color: COLOR.accent, margin: 0,
    });

    const deliverables = [
        ["📁 src/", "7 ไฟล์ Python — core, viz, data gen, runner, animations"],
        ["🧪 tests/", "pytest test suite (19 tests)"],
        ["📊 data/", "ข้อมูลทดสอบ 6 ชุด"],
        ["🖼  results/", "PNG ทุก TC + GIF 4 ตัว + PDF report"],
        ["📓 notebook.ipynb", "Jupyter — แสดงผลครบทุก TC + GIF inline"],
        ["📄 report.pdf", "รายงาน 6 หน้า ภาษาไทย"],
        ["📋 README.md", "วิธีติดตั้งและรัน"],
    ];

    deliverables.forEach((d, i) => {
        const y = 2.5 + i * 0.55;
        s.addText(d[0], {
            x: 7.7, y: y, w: 1.8, h: 0.4,
            fontSize: 13, fontFace: FONT.mono, bold: true, color: COLOR.accent, margin: 0,
        });
        s.addText(d[1], {
            x: 9.5, y: y, w: 3.3, h: 0.4,
            fontSize: 11, fontFace: FONT.body, color: COLOR.textLight, margin: 0,
        });
    });

    addFooter(s, 11, TOTAL_PAGES);
}


// ════════════════════════════════════════════════════════════════════
// Slide 12 — Closing
// ════════════════════════════════════════════════════════════════════
{
    const s = pres.addSlide();
    s.background = { color: COLOR.bgDark };

    // Decoration: 3 topology shapes
    const torus = path.join(ASSETS, "tc4_torus_rotating_still.png");
    if (fs.existsSync(torus)) {
        s.addImage({ path: torus, x: 9.5, y: 0.8, w: 3.5, h: 3.5, transparency: 30 });
    }

    s.addText("Thank You", {
        x: 0.5, y: 2.2, w: 8, h: 1.4,
        fontSize: 80, fontFace: FONT.title, bold: true, color: COLOR.textLight,
        margin: 0,
    });
    s.addText("Questions?", {
        x: 0.5, y: 3.6, w: 8, h: 0.7,
        fontSize: 32, fontFace: FONT.title, color: COLOR.accent, italic: true,
        margin: 0,
    });

    // Quick summary line
    s.addShape(pres.shapes.LINE, {
        x: 0.5, y: 5.2, w: 5, h: 0,
        line: { color: COLOR.accent, width: 2 },
    });
    s.addText([
        { text: "TDA Pipeline: ", options: { bold: true, color: COLOR.accent } },
        { text: "point cloud / mesh / image  →  filtration  →  persistent homology  →  Betti numbers",
          options: { color: COLOR.textLight } },
    ], {
        x: 0.5, y: 5.4, w: 12, h: 0.5,
        fontSize: 14, fontFace: FONT.body, margin: 0,
    });

    s.addText([
        { text: "Result:  ", options: { color: COLOR.textMuted } },
        { text: "6/6 ", options: { color: COLOR.h1Detected, bold: true, fontSize: 18 } },
        { text: "test cases  •  ", options: { color: COLOR.textMuted } },
        { text: "19/19 ", options: { color: COLOR.h1Detected, bold: true, fontSize: 18 } },
        { text: "unit tests  •  100% match with ground truth", options: { color: COLOR.textMuted } },
    ], {
        x: 0.5, y: 5.95, w: 12, h: 0.5,
        fontSize: 14, fontFace: FONT.body, margin: 0,
    });

    addDarkFooter(s, 12, TOTAL_PAGES);
}


// ─── Save ──────────────────────────────────────────────────────────
const outPath = path.join(RESULTS, "presentation.pptx");
pres.writeFile({ fileName: outPath })
    .then(() => console.log(`✓ created → ${outPath}`));
