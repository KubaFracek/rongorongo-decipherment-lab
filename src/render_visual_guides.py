"""
Academic monograph plates (black ink on pure white paper, Times New Roman serif
typography) for Rongorongo (Rapa Nui / Easter Island) using authentic Barthel
(1958) glyph forms from ClueSurf MarkRongoRongo-Regular.otf (SIL OFL 1.1).

Outputs:
  1. assets/rongorongo_script_primer_plates.png
  2. assets/rongorongo_glyph_atlas_discoveries.png
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_RR = ASSETS / "fonts" / "MarkRongoRongo-Regular.otf"
MAPPING_JSON = ASSETS / "fonts" / "mapping.json"

F_REG = Path(r"C:\Windows\Fonts\times.ttf")
F_BOLD = Path(r"C:\Windows\Fonts\timesbd.ttf")
F_ITAL = Path(r"C:\Windows\Fonts\timesi.ttf")

INK = "#000000"
MUTED = "#333333"
LIGHT = "#555555"
RULE = "#111111"
HAIR = "#B0B0B0"
TINT = "#F5F5F5"
RUBRIC = "#8B1E1E"

_RAW_MAP = json.loads(MAPPING_JSON.read_text(encoding="utf-8"))
SIGN: dict[str, str] = {
    entry["key"]: chr(int(entry["codepoint"][2:], 16))
    for entry in _RAW_MAP
}


def f_rr(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_RR), size)


def f_ser(size: int, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    if bold:
        return ImageFont.truetype(str(F_BOLD), size)
    if italic:
        return ImageFont.truetype(str(F_ITAL), size)
    return ImageFont.truetype(str(F_REG), size)


def center_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill=INK):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)


def draw_rr_glyph(draw: ImageDraw.ImageDraw, cx: float, cy: float, code: str, size: int, fill=INK):
    ch = SIGN[code]
    font = f_rr(size)
    bbox = draw.textbbox((0, 0), ch, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), ch, font=font, fill=fill)


def draw_token_tile(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    codes: list[str],
    label: str,
    fill="#FFFFFF",
    outline=RULE,
    glyph_col=INK,
    highlight_last: str | None = None,
):
    draw.rectangle((x, y, x + w, y + h), fill=fill, outline=outline, width=1)
    n = len(codes)
    if n == 1:
        gsize = int(min(w * 0.62, (h - 28) * 0.72))
        draw_rr_glyph(draw, x + w / 2, y + (h - 24) / 2 + 2, codes[0], gsize, fill=glyph_col)
    else:
        slot_w = (w - 14) / n
        gsize = int(min(slot_w * 0.78, (h - 28) * 0.64))
        for i, c in enumerate(codes):
            col = highlight_last if (highlight_last and i == n - 1) else glyph_col
            gx = x + 7 + slot_w * (i + 0.5)
            draw_rr_glyph(draw, gx, y + (h - 24) / 2 + 2, c, gsize, fill=col)
    center_text(draw, x + w / 2, y + h - 22, label, f_ser(13, bold=True), INK)


def draw_section_rule(draw: ImageDraw.ImageDraw, W: int, y: int, title: str, subtitle: str):
    draw.line((64, y, W - 64, y), fill=RULE, width=2)
    draw.text((64, y + 12), title, font=f_ser(22, bold=True), fill=INK)
    draw.text((64, y + 42), subtitle, font=f_ser(16, italic=True), fill=MUTED)


# ===========================================================================
# PLATE I: Rongorongo Script Primer & Authentic Tablet Specimens
# ===========================================================================
def build_primer_plate() -> None:
    W, H = 1900, 1520
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.line((64, 34, W - 64, 34), fill=RULE, width=3)
    draw.line((64, 40, W - 64, 40), fill=RULE, width=1)
    center_text(draw, W / 2, 54, "PLATE I.  THE RONGORONGO SCRIPT OF RAPA NUI: ARCHITECTURE & VERBATIM TABLET SPECIMENS", f_ser(26, bold=True), INK)
    center_text(draw, W / 2, 92, "Easter Island (~1200–1860 CE)  ·  26 Surviving Tablets (14,325 Decomposed Glyphs)  ·  Barthel (1958) Forms (MarkRongoRongo OFL)", f_ser(17, italic=True), MUTED)
    draw.line((64, 124, W - 64, 124), fill=RULE, width=1)

    # ---------------- SECTION 1 ----------------
    s1_y = 148
    draw_section_rule(
        draw, W, s1_y,
        "1.  Script Architecture: Pictorial Glyphs, Compound Ligatures (45.3% of Text) & Polynesian ABAB Reduplication",
        "Engraved on wood in reverse boustrophedon (tablet rotated 180° after each line); ligatures carry 2.47× higher internal bigram MI than cross-glyph transitions.",
    )
    p_y = s1_y + 78

    # 1A: Iconic Motifs
    draw.rectangle((64, p_y, 756, p_y + 198), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 410, p_y + 10, "(a) Recognizable Pictorial Motifs (Barthel Catalogue)", f_ser(16, bold=True), INK)
    icons = [("200", "200 · Human"), ("600", "600 · Bird"), ("700", "700 · Fish"), ("280", "280 · Turtle"), ("041", "041 · Moon")]
    for i, (c, lbl) in enumerate(icons):
        draw_token_tile(draw, 86 + i * 132, p_y + 42, 118, 118, [c], lbl, fill="#FFFFFF", outline=RULE)
    center_text(draw, 410, p_y + 168, "Mixed logosyllabic typology (Heaps β = 0.47–0.53): combines pictograms with syllabic signs.", f_ser(13, italic=True), MUTED)

    # 1B: Compound Ligatures
    draw.rectangle((780, p_y, 1344, p_y + 198), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 1062, p_y + 10, "(b) Compound Ligatures (45.3% of All Glyphs)", f_ser(16, bold=True), INK)
    draw_token_tile(draw, 804, p_y + 42, 138, 118, ["001", "006"], "001.006 (Ca6)", fill=TINT, outline=RULE)
    center_text(draw, 958, p_y + 88, "=", f_ser(24), INK)
    draw_token_tile(draw, 974, p_y + 42, 68, 118, ["001"], "001", fill="#FFFFFF", outline=RULE)
    draw_token_tile(draw, 1048, p_y + 42, 68, 118, ["006"], "006", fill="#FFFFFF", outline=RULE)
    draw_token_tile(draw, 1138, p_y + 42, 182, 118, ["064", "700", "071"], "064.700.071 (Ia1)", fill=TINT, outline=RULE)
    center_text(draw, 1062, p_y + 168, "91.8% identical attachment across parallel tablets (Cohen’s κ = 0.798).", f_ser(13, italic=True), MUTED)

    # 1C: ABAB Reduplication
    draw.rectangle((1368, p_y, W - 64, p_y + 198), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 1602, p_y + 10, "(c) Polynesian ABAB Reduplication (Ca1)", f_ser(16, bold=True), INK)
    for i, (c, tag) in enumerate([("002", "A (002)"), ("034", "B (034)"), ("002", "A (002)"), ("034", "B (034)")]):
        draw_token_tile(draw, 1392 + i * 106, p_y + 42, 96, 118, [c], tag, fill=TINT if i % 2 == 0 else "#FFFFFF", outline=RULE)
    center_text(draw, 1602, p_y + 168, "218 ABAB hits across 12 tablets (1.60% vs. Old Rapa Nui 1.32%).", f_ser(13, italic=True), MUTED)

    # ---------------- SECTION 2: Mamari Lunar Calendar ----------------
    s2_y = 458
    draw_section_rule(
        draw, W, s2_y,
        "2.  Confirmed External Anchor #1 — Verbatim Mamari Tablet (C) Synodic Lunar Calendar (Line Ca7, Blind Holdout)",
        "Six consecutive waxing/waning crescents (040) followed by the recurring lunar-phase delimiter (390.041 – 378 – 041 – 670) and full-moon/sun motif (059).",
    )
    ca7_seq = [
        (["040"], "040", True),
        (["040"], "040", True),
        (["040"], "040", True),
        (["040"], "040", True),
        (["040"], "040", True),
        (["040"], "040", True),
        (["390", "041"], "390.041", False),
        (["378"], "378", False),
        (["041"], "041", True),
        (["670"], "670", False),
        (["040"], "040", True),
        (["074", "040"], "074.040", False),
        (["059"], "059", False),
    ]
    cx = 64
    for codes, lbl, is_moon in ca7_seq:
        w_t = 148 if len(codes) == 2 else 118
        draw_token_tile(draw, cx, s2_y + 82, w_t, 126, codes, lbl, fill=TINT if is_moon else "#FFFFFF", outline=RULE)
        cx += w_t + 16

    # Clean bracketed captions under Ca7
    draw.rectangle((64, s2_y + 220, 852, s2_y + 260), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 458, s2_y + 230, "6× Consecutive Moon Crescents (040) — Nights of the Lunar Cycle", f_ser(14, bold=True), INK)
    draw.rectangle((868, s2_y + 220, 1418, s2_y + 260), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 1143, s2_y + 230, "Full-Moon / Phase Delimiter (recurs on Ca7 & Ca8)", f_ser(14, bold=True), INK)
    draw.rectangle((1434, s2_y + 220, W - 64, s2_y + 260), fill=TINT, outline=RULE, width=1)
    center_text(draw, 1635, s2_y + 230, "36.83× Global Enrichment (p = 3.60 × 10⁻²⁰)", f_ser(14, bold=True), RUBRIC)

    # ---------------- SECTION 3: Santiago Staff Triads ----------------
    s3_y = 754
    draw_section_rule(
        draw, W, s3_y,
        "3.  Confirmed Structural Anchor #2 — Santiago Staff (I) Periodic X¹ Y Z Triads (Verbatim Line Ia2, z = +25.85)",
        "Suffixal sign 076 (rubric red) marks every third token (56.2% exact step-3 intervals); Z_n ≠ X_{n+1} (2.5%) refutes linear ‘A begat B’ genealogy.",
    )
    triads = [
        ("Triad 1 (Line Ia2)", [("073.064.076", ["073", "064", "076"], "X¹ (ends .076)"), ("381", ["381"], "Y (slot 2)"), ("070", ["070"], "Z (slot 3)")]),
        ("Triad 2 (Line Ia2)", [("090.076", ["090", "076"], "X¹ (ends .076)"), ("070", ["070"], "Y (slot 2)"), ("499", ["499"], "Z (slot 3)")]),
        ("Triad 3 (Line Ia2)", [("090.076", ["090", "076"], "X¹ (ends .076)"), ("600", ["600"], "Y (slot 2)"), ("002", ["002"], "Z (slot 3)")]),
    ]
    for ti, (tname, slots) in enumerate(triads):
        tx = 64 + ti * 600
        draw.rectangle((tx, s3_y + 80, tx + 572, s3_y + 280), fill="#FFFFFF", outline=HAIR, width=1)
        center_text(draw, tx + 286, s3_y + 90, tname, f_ser(15, bold=True), INK)
        sx_t = tx + 18
        for si, (lbl, codes, role) in enumerate(slots):
            w_s = 198 if si == 0 else 156
            draw_token_tile(draw, sx_t, s3_y + 120, w_s, 118, codes, lbl, fill=TINT if si == 0 else "#FFFFFF", outline=RUBRIC if si == 0 else RULE, highlight_last=RUBRIC if si == 0 else None)
            center_text(draw, sx_t + w_s / 2, s3_y + 246, role, f_ser(14, bold=(si == 0), italic=(si > 0)), RUBRIC if si == 0 else MUTED)
            sx_t += w_s + 12

    # ---------------- SECTION 4: Parallel Tablets H vs P & Two-Condition Theorem ----------------
    s4_y = 1072
    draw_section_rule(
        draw, W, s4_y,
        "4.  Cross-Tablet Parallel Transmission (Great Santiago H vs. Great St. Petersburg P) & Two-Condition Theorem",
        "Independent wooden tablets preserve 76.1% exact glyph identity across 341 consecutive positions, establishing authentic written copying.",
    )
    draw.rectangle((64, s4_y + 80, 1290, s4_y + 350), fill="#FFFFFF", outline=HAIR, width=1)
    draw.text((84, s4_y + 142), "Tablet H\n(Line Hr1)", font=f_ser(15, bold=True), fill=INK)
    draw.text((84, s4_y + 260), "Tablet P\n(Line Pr1)", font=f_ser(15, bold=True), fill=INK)

    h_row = [(["755"], "755"), (["050", "010"], "050.010"), (["005"], "005"), (["001"], "001"), (["700"], "700"), (["280"], "280"), (["001"], "001"), (["007"], "007")]
    p_row = [(["755"], "755"), (["050", "010"], "050.010"), (["005", "037"], "005.037"), (["001"], "001"), (["700"], "700"), (["280"], "280"), (["001"], "001"), (["007"], "007")]
    px = 186
    for i in range(8):
        w_p = 148 if i in (1, 2) else 118
        same = (h_row[i][1] == p_row[i][1])
        draw_token_tile(draw, px, s4_y + 98, w_p, 102, h_row[i][0], h_row[i][1], fill="#FFFFFF" if same else TINT, outline=RULE if same else RUBRIC)
        draw_token_tile(draw, px, s4_y + 224, w_p, 102, p_row[i][0], p_row[i][1], fill="#FFFFFF" if same else TINT, outline=RULE if same else RUBRIC)
        center_text(draw, px + w_p / 2, s4_y + 202, "=" if same else "~", f_ser(18, bold=True), INK if same else RUBRIC)
        px += w_p + 12

    # Right box: Two-Condition Theorem
    draw.rectangle((1316, s4_y + 80, W - 64, s4_y + 350), fill=TINT, outline=RULE, width=1)
    draw.line((1316, s4_y + 116, W - 64, s4_y + 116), fill=HAIR, width=1)
    center_text(draw, 1576, s4_y + 90, "Why Still Undeciphered?  (exp03–exp06)", f_ser(16, bold=True), INK)
    lines_r = [
        "1.  0 / 7 published phonetic tables pass blind",
        "     holdout tests (calibrated at 100% TP / 0% FP).",
        "2.  Our CV solver recovers 100% (20/20) of pure",
        "     Old Rapa Nui CV syllables — yet collapses",
        "     between 25% and 50% logographic mixture.",
        "3.  Two-Condition Theorem (exp06): Even 10–20",
        "     true phonetic anchors yield 0% CV recovery",
        "     unless logograms are separated first.",
    ]
    for li, ln in enumerate(lines_r):
        draw.text((1336, s4_y + 130 + li * 26), ln, font=f_ser(15, bold=(li in (0, 2, 5))), fill=INK if li in (0, 2, 5) else MUTED)

    draw.line((64, H - 52, W - 64, H - 52), fill=RULE, width=1)
    center_text(draw, W / 2, H - 38, "Rongorongo Computational Decipherment Lab  ·  Reproducible via src/render_visual_guides.py  ·  Typography: MarkRongoRongo (SIL OFL 1.1) & Times New Roman", f_ser(14, italic=True), LIGHT)

    out = ASSETS / "rongorongo_script_primer_plates.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


# ===========================================================================
# PLATE II: Rongorongo Academic Glyph Atlas
# ===========================================================================
def build_atlas_plate() -> None:
    W, H = 1900, 1540
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.line((64, 34, W - 64, 34), fill=RULE, width=3)
    draw.line((64, 40, W - 64, 40), fill=RULE, width=1)
    center_text(draw, W / 2, 54, "PLATE II.  RONGORONGO CATALOGUE: CORE GLYPHS, EMPIRICAL ALLOGRAPHS & ANCHORS", f_ser(27, bold=True), INK)
    center_text(draw, W / 2, 92, "Frequent Barthel Signs, Automated Parallel Allograph Pairs (exp02), and Verified Structural Anchors (exp02–exp03)", f_ser(17, italic=True), MUTED)
    draw.line((64, 124, W - 64, 124), fill=RULE, width=1)

    def draw_cell(x: int, y: int, w: int, h: int, code: str, title: str, s1: str, s2: str, tag: str | None = None, tint: bool = False, rubric: bool = False):
        draw.rectangle((x, y, x + w, y + h), fill=TINT if tint else "#FFFFFF", outline=RUBRIC if rubric else RULE, width=1)
        if tag:
            draw.line((x, y + 26, x + w, y + 26), fill=HAIR, width=1)
            center_text(draw, x + w / 2, y + 5, tag, f_ser(12, bold=True), RUBRIC if rubric else MUTED)
            draw_rr_glyph(draw, x + w / 2, y + 73, code, 60, fill=RUBRIC if rubric else INK)
            ty = y + 114
        else:
            draw_rr_glyph(draw, x + w / 2, y + 56, code, 66, fill=INK)
            ty = y + 106
        center_text(draw, x + w / 2, ty, title, f_ser(16, bold=True), INK)
        center_text(draw, x + w / 2, ty + 23, s1, f_ser(14), MUTED)
        center_text(draw, x + w / 2, ty + 43, s2, f_ser(13, italic=True), LIGHT)

    # ---------------- BAND 1 ----------------
    b1_y = 144
    draw_section_rule(
        draw, W, b1_y,
        "1.  Top-8 Most Frequent Decomposed Glyphs Across All 26 Rongorongo Tablets (14,325 Glyphs Total)",
        "These eight core Barthel signs account for over 24% of the surviving corpus and anchor grammatical and parallel structure.",
    )
    top8 = [
        ("001", "001  (#1 · n = 787)", "Vertical staff", "Particle quadrant (5.9%)"),
        ("076", "076  (#2 · n = 668)", "Staff triad suffix", "Marks X¹ on Tablet I"),
        ("002", "002  (#3 · n = 447)", "Diamond-ring series", "Swaps w/ 021 (n = 13)"),
        ("003", "003  (#4 · n = 431)", "Chevron column", "Particle quadrant (3.6%)"),
        ("004", "004  (#5 · n = 423)", "Curved blade / hook", "Frequent ligature host"),
        ("600", "600  (#6 · n = 346)", "Frigate bird", "Swaps w/ 400 (n = 11)"),
        ("006", "006  (#7 · n = 340)", "Hand / arm", "Particle & ligature part"),
        ("022", "022  (#8 · n = 318)", "Double-lobed motif", "Pan-corpus core sign"),
    ]
    sw, sh, sgap, sx = 208, 184, 15, 64
    for i, (code, t, s1, s2) in enumerate(top8):
        draw_cell(sx + i * (sw + sgap), b1_y + 78, sw, sh, code, t, s1, s2)

    # ---------------- BAND 2 ----------------
    b2_y = 438
    draw_section_rule(
        draw, W, b2_y,
        "2.  Top-6 Empirical Scribal Allograph Pairs Discovered Automatically in 55 Parallel Passages  [exp02]",
        "Extracted from 326 flanked single-glyph substitutions on parallel tablets — confirms Pozdniakov’s 400 ↔ 600 avian pair while uncovering 91.7% additional variants.",
    )
    pairs6 = [
        ("002", "021", "002  ↔  021", "#1 Parallel Swap (n = 13)", "Ring / circle variants", False),
        ("400", "600", "400  ↔  600", "#2 Swap (n = 11) · CONFIRMED", "Pozdniakov avian pair", True),
        ("050", "132", "050  ↔  132", "#3 Parallel Swap (n = 7)", "Plume / flame variants", False),
        ("093", "095", "093  ↔  095", "Parallel Swap (n = 6)", "Symmetric paired forms", False),
        ("056", "084", "056  ↔  084", "Parallel Swap (n = 6)", "Forked crescent pair", False),
        ("045", "046", "045  ↔  046", "Parallel Swap (n = 6)", "Hourglass / bead pair", False),
    ]
    pw, ph, pgap = 282, 212, 16
    for i, (c1, c2, title, s1, s2, is_rub) in enumerate(pairs6):
        px = 64 + i * (pw + pgap)
        py = b2_y + 82
        draw.rectangle((px, py, px + pw, py + ph), fill=TINT if is_rub else "#FFFFFF", outline=RUBRIC if is_rub else RULE, width=1)
        draw.line((px, py + 26, px + pw, py + 26), fill=HAIR, width=1)
        center_text(draw, px + pw / 2, py + 5, "PARALLEL ALLOGRAPH PAIR", f_ser(12, bold=True), RUBRIC if is_rub else MUTED)
        draw_rr_glyph(draw, px + 76, py + 84, c1, 62, fill=RUBRIC if is_rub else INK)
        center_text(draw, px + pw / 2, py + 68, "↔", f_ser(24), RUBRIC if is_rub else MUTED)
        draw_rr_glyph(draw, px + pw - 76, py + 84, c2, 62, fill=RUBRIC if is_rub else INK)
        center_text(draw, px + pw / 2, py + 132, title, f_ser(16, bold=True), INK)
        center_text(draw, px + pw / 2, py + 156, s1, f_ser(14, bold=is_rub), RUBRIC if is_rub else MUTED)
        center_text(draw, px + pw / 2, py + 180, s2, f_ser(13, italic=True), LIGHT)

    # ---------------- BAND 3 ----------------
    b3_y = 766
    draw_section_rule(
        draw, W, b3_y,
        "3.  Unsupervised Preposed-Particle Quadrant & Verified Calendar / Funnel Anchors  [exp02–exp03]",
        "Calibrated on Old Rapa Nui CV (where our detector ranks particle ‘te’ #1), isolating high right-entropy prefixes and calendar/funnel signs.",
    )
    draw.text((64, b3_y + 74), "(a) Polynesian Preposed-Particle Quadrant (H_R >> H_L):", font=f_ser(15, bold=True), fill=INK)
    particles = [
        ("001", "001 (5.9% corpus)", "AA/exp = 0.61", "H_R − H_L = +0.19", "PARTICLE QUADRANT", False, False),
        ("003", "003 (3.6% corpus)", "AA/exp = 0.88", "H_R − H_L = +0.62", "PARTICLE QUADRANT", False, False),
        ("006", "006 (2.3% corpus)", "Hand / affix sign", "H_R − H_L = +0.36", "PARTICLE QUADRANT", False, False),
        ("064", "064 (prefix-like)", "AA/exp = 0.00", "H_R − H_L = +3.28", "STRONGEST PREFIX", True, False),
    ]
    for i, (code, t, s1, s2, tag, tint, rub) in enumerate(particles):
        draw_cell(64 + i * 214, b3_y + 102, 200, 194, code, t, s1, s2, tag=tag, tint=tint, rubric=rub)

    draw.text((974, b3_y + 74), "(b) Verified Calendar & Directional Funnel Anchors:", font=f_ser(15, bold=True), fill=INK)
    anchors = [
        ("040", "040 / 041 (Moon)", "45% of Ca7 glyphs", "p = 3.60 × 10⁻²⁰", "CALENDAR [VERIFIED]", True, True),
        ("280", "280 (Turtle?)", "Funnel 280 → 001", "Asymmetry 93 : 21", "DIRECTIONAL FUNNEL", False, False),
        ("009", "009 (Staff var.)", "Funnel 001 → 009", "Asymmetry 30 : 1", "DIRECTIONAL FUNNEL", False, False),
        ("700", "700 (Fish / ika?)", "n = 282 in corpus", "Iconic logogram?", "ICONIC MOTIF", False, False),
    ]
    for i, (code, t, s1, s2, tag, tint, rub) in enumerate(anchors):
        draw_cell(974 + i * 214, b3_y + 102, 200, 194, code, t, s1, s2, tag=tag, tint=tint, rubric=rub)

    # ---------------- Methodological Notes Footer (Black on White) ----------------
    b4_y = 1106
    draw.line((64, b4_y, W - 64, b4_y), fill=RULE, width=2)
    draw.text((64, b4_y + 14), "Methodological Notes on Barthel Nomenclature & Parallel Validation", font=f_ser(19, bold=True), fill=INK)
    cols = [
        ("Barthel (1958) Numerical Catalogue",
         "Thomas Barthel classified ~600 Rongorongo forms by visual class:\n001–099 geometric/objects, 200–399 human figures, 400–699 birds,\n700–799 marine life. Dots (e.g. 090.076) mark elementary signs\nfused into a single compound carved ligature."),
        ("Empirical Scribal Allography",
         "Multiple wooden tablets transmit identical chants carved by different\nscribes. When two scribes systematically substitute distinct glyphs\ninside identical flanking contexts (e.g. 002 ↔ 021, 400 ↔ 600),\nwe obtain objective, phonetics-free evidence of allography."),
        ("Blind Holdout & Polynesian Calibration",
         "All models are calibrated on 95 pre-1941 Old Rapa Nui chapters\n(68,186 open CV syllables) and tested blindly on 7 locked tablets\n(C, I, N, O, V, X, Y) with 0% false-positive gates and forward-\nover-reverse directional controls."),
    ]
    for i, (hdr, body) in enumerate(cols):
        lx = 64 + i * 600
        draw.text((lx, b4_y + 54), hdr, font=f_ser(16, bold=True), fill=INK)
        for li, ln in enumerate(body.splitlines()):
            draw.text((lx, b4_y + 84 + li * 26), ln, font=f_ser(15), fill=MUTED)

    draw.line((64, H - 56, W - 64, H - 56), fill=RULE, width=1)
    center_text(draw, W / 2, H - 40, "Rongorongo Computational Decipherment Lab  ·  Typography: ClueSurf MarkRongoRongo (SIL OFL 1.1) & Times New Roman  ·  src/render_visual_guides.py", f_ser(14, italic=True), LIGHT)

    out = ASSETS / "rongorongo_glyph_atlas_discoveries.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_primer_plate()
    build_atlas_plate()
