"""
Render publication-grade, layperson-accessible visual plates for Rongorongo
(Rapa Nui / Easter Island) using authentic Barthel (1958) glyph forms from
ClueSurf MarkRongoRongo-Regular.otf (SIL OFL 1.1).

Outputs:
  1. assets/rongorongo_script_primer_plates.png
     - Plain-English guide to how Rongorongo looks: iconic glyphs, compound
       ligatures (45.3% of text, 91.8% parallel stability), ABAB reduplication,
       verbatim Mamari Ca7 Lunar Calendar (p = 3.60e-20), verbatim Santiago
       Staff Ia2 X^1 Y Z triads (z = +25.85), verbatim Great Santiago H vs.
       Great St. Petersburg P parallel line opening, and the Two-Condition Theorem.
  2. assets/rongorongo_glyph_atlas_discoveries.png
     - Visual Glyph Atlas of Top-8 corpus signs, Top-6 empirically discovered
       parallel allograph pairs (002<->021, 400<->600, 050<->132, 093<->095,
       056<->084, 045<->046), unsupervised particle-quadrant signs, and
       calendar/iconic anchors.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_RR = ASSETS / "fonts" / "MarkRongoRongo-Regular.otf"
MAPPING_JSON = ASSETS / "fonts" / "mapping.json"

FONT_SANS = Path(r"C:\Windows\Fonts\segoeui.ttf")
FONT_SANS_B = Path(r"C:\Windows\Fonts\segoeuib.ttf")

_RAW_MAP = json.loads(MAPPING_JSON.read_text(encoding="utf-8"))
SIGN: dict[str, str] = {
    entry["key"]: chr(int(entry["codepoint"][2:], 16))
    for entry in _RAW_MAP
}


def f_rr(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_RR), size)


def f_sans(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_SANS_B if bold else FONT_SANS), size)


def rounded_box(draw: ImageDraw.ImageDraw, xy, fill, outline=None, radius=14, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def center_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill="#111827"):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)


def draw_rr_glyph(draw: ImageDraw.ImageDraw, cx: float, cy: float, code: str, size: int, fill="#0F172A"):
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
    bg="#FFFFFF",
    border="#0284C7",
    glyph_col="#0F172A",
    highlight_last: str | None = None,
):
    rounded_box(draw, (x, y, x + w, y + h), fill=bg, outline=border, radius=10, width=2)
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
    center_text(draw, x + w / 2, y + h - 22, label, f_sans(12, True), fill="#334155")


# ===========================================================================
# PLATE 1: Layperson Visual Primer — How Rongorongo Works & Real Tablet Lines
# ===========================================================================
def build_primer_plate() -> None:
    W, H = 1900, 1520
    img = Image.new("RGB", (W, H), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    # Top banner
    draw.rectangle((0, 0, W, 118), fill="#0F172A")
    center_text(draw, W / 2, 18, "HOW RONGORONGO (EASTER ISLAND) LOOKS & WORKS — A VISUAL PRIMER", f_sans(32, True), fill="#FFFFFF")
    center_text(
        draw, W / 2, 68,
        "Rapa Nui (~1200–1860 CE)  •  26 Surviving Wooden Tablets (14,325 Glyphs)  •  Authentic Barthel (1958) Glyphs (MarkRongoRongo OFL)",
        f_sans(18), fill="#CBD5E1",
    )

    # ---------------- SECTION 1: Iconic Glyphs, Ligatures & ABAB Reduplication ----------------
    s1_y = 140
    rounded_box(draw, (36, s1_y, W - 36, s1_y + 306), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s1_y, 50, s1_y + 306), fill="#0284C7")
    draw.text((70, s1_y + 16), "1. SCRIPT ARCHITECTURE: Pictorial Signs, Compound Ligatures (45.3% of Text!) & Polynesian ABAB Reduplication", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s1_y + 46), "Carved onto wood in reverse boustrophedon (flip the tablet 180° after every line!); exp01–02 prove ligatures are linguistic units (2.47× higher internal MI):", font=f_sans(15), fill="#475569")

    p_y = s1_y + 80
    # 1A: 5 Iconic Motifs
    rounded_box(draw, (70, p_y, 760, p_y + 200), fill="#F0F9FF", outline="#7DD3FC", radius=14, width=2)
    center_text(draw, 415, p_y + 10, "A. Recognizable Pictorial Motifs (Barthel Catalog Codes)", f_sans(16, True), fill="#0369A1")
    icons = [
        ("200", "200 · Human"),
        ("600", "600 · Bird"),
        ("700", "700 · Fish"),
        ("280", "280 · Turtle"),
        ("041", "041 · Moon"),
    ]
    for i, (c, lbl) in enumerate(icons):
        draw_token_tile(draw, 92 + i * 132, p_y + 42, 118, 120, [c], lbl, bg="#FFFFFF", border="#0284C7")
    center_text(draw, 415, p_y + 170, "Mixed logosyllabic typology (Heaps β = 0.47–0.53): combines pictograms + phonetic syllables.", f_sans(12, True), fill="#0369A1")

    # 1B: Compound Ligatures (001.006 and 064.700.071)
    rounded_box(draw, (786, p_y, 1346, p_y + 200), fill="#F0FDF4", outline="#86EFAC", radius=14, width=2)
    center_text(draw, 1066, p_y + 10, "B. Compound Ligatures (45.3% of All Glyphs!)", f_sans(16, True), fill="#15803D")
    draw_token_tile(draw, 812, p_y + 42, 136, 120, ["001", "006"], "001.006 (Ca6)", bg="#DCFCE7", border="#16A34A")
    center_text(draw, 964, p_y + 88, "=", f_sans(24, True), fill="#15803D")
    draw_token_tile(draw, 980, p_y + 42, 68, 120, ["001"], "001", bg="#FFFFFF", border="#86EFAC")
    draw_token_tile(draw, 1054, p_y + 42, 68, 120, ["006"], "006", bg="#FFFFFF", border="#86EFAC")
    draw_token_tile(draw, 1142, p_y + 42, 180, 120, ["064", "700", "071"], "064.700.071 (Ia1)", bg="#DCFCE7", border="#16A34A")
    center_text(draw, 1066, p_y + 170, "91.8% identical attachment across parallel tablets (Cohen κ = 0.798)!", f_sans(12, True), fill="#15803D")

    # 1C: Polynesian ABAB Reduplication (Mamari Ca1: 002 034 002 034)
    rounded_box(draw, (1372, p_y, W - 64, p_y + 200), fill="#FFF7ED", outline="#FDBA74", radius=14, width=2)
    center_text(draw, 1604, p_y + 10, "C. Polynesian ABAB Reduplication (Ca1)", f_sans(16, True), fill="#C2410C")
    for i, (c, tag) in enumerate([("002", "A (002)"), ("034", "B (034)"), ("002", "A (002)"), ("034", "B (034)")]):
        draw_token_tile(draw, 1396 + i * 106, p_y + 42, 96, 120, [c], tag, bg="#FFEDD5" if i % 2 == 0 else "#FEF3C7", border="#EA580C")
    center_text(draw, 1604, p_y + 170, "218 ABAB hits across 12 tablets (1.60% vs Old Rapa Nui 1.32%).", f_sans(12, True), fill="#9A3412")

    # ---------------- SECTION 2: Confirmed Anchor #1 — Mamari Lunar Calendar (Ca7) ----------------
    s2_y = 468
    rounded_box(draw, (36, s2_y, W - 36, s2_y + 294), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s2_y, 50, s2_y + 294), fill="#0D9488")
    draw.text((70, s2_y + 16), "2. CONFIRMED EXTERNAL ANCHOR #1 — Verbatim Mamari Tablet (C) Synodic Lunar Calendar (Line Ca7, Blind Holdout)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s2_y + 46), "Actual carved sequence on Mamari Ca7: six waxing/waning moon crescents (040) followed by the lunar-phase delimiter (390.041 - 378 - 041 - 670):", font=f_sans(15), fill="#475569")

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
    cx = 74
    for codes, lbl, is_moon in ca7_seq:
        w_t = 148 if len(codes) == 2 else 118
        bg = "#CCFBF1" if is_moon else "#FEF9C3"
        bdr = "#0D9488" if is_moon else "#CA8A04"
        draw_token_tile(draw, cx, s2_y + 84, w_t, 128, codes, lbl, bg=bg, border=bdr)
        cx += w_t + 14

    # Under-brackets explaining the calendar structure
    rounded_box(draw, (74, s2_y + 226, 852, s2_y + 272), fill="#F0FDFA", outline="#0D9488", radius=10, width=2)
    center_text(draw, 463, s2_y + 240, "6× Consecutive Moon Crescents (040) — Nights of the Lunar Cycle", f_sans(14, True), fill="#0F766E")
    rounded_box(draw, (868, s2_y + 226, 1412, s2_y + 272), fill="#FEFCE8", outline="#CA8A04", radius=10, width=2)
    center_text(draw, 1140, s2_y + 240, "Full-Moon / Phase Delimiter (repeats on Ca7 & Ca8!)", f_sans(14, True), fill="#854D0E")
    rounded_box(draw, (1428, s2_y + 226, W - 64, s2_y + 272), fill="#ECFDF5", outline="#059669", radius=10, width=2)
    center_text(draw, 1632, s2_y + 240, "36.83× Global Enrichment (p = 3.60 × 10^-20)", f_sans(14, True), fill="#065F46")

    # ---------------- SECTION 3: Confirmed Anchor #2 — Santiago Staff (I) X¹ Y Z Triads (Ia2) ----------------
    s3_y = 784
    rounded_box(draw, (36, s3_y, W - 36, s3_y + 306), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s3_y, 50, s3_y + 306), fill="#7C3AED")
    draw.text((70, s3_y + 16), "3. CONFIRMED STRUCTURAL ANCHOR #2 — Santiago Staff (I) Periodic X¹ Y Z Triads (Verbatim Line Ia2, z = +25.85)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s3_y + 46), "Every 3rd token ends in suffixal sign 076 (red) marking slot X¹ (56.2% exact step-3 spacing); Z_n ≠ X_{n+1} (2.5%) refutes linear 'A begat B' genealogy:", font=f_sans(15), fill="#475569")

    triads = [
        ("TRIAD 1 (Ia2)", [("073.064.076", ["073", "064", "076"], "X¹ (ends .076)"), ("381", ["381"], "Y (slot 2)"), ("070", ["070"], "Z (slot 3)")]),
        ("TRIAD 2 (Ia2)", [("090.076", ["090", "076"], "X¹ (ends .076)"), ("070", ["070"], "Y (slot 2)"), ("499", ["499"], "Z (slot 3)")]),
        ("TRIAD 3 (Ia2)", [("090.076", ["090", "076"], "X¹ (ends .076)"), ("600", ["600"], "Y (slot 2)"), ("002", ["002"], "Z (slot 3)")]),
    ]
    for ti, (tname, slots) in enumerate(triads):
        tx = 70 + ti * 598
        rounded_box(draw, (tx, s3_y + 82, tx + 572, s3_y + 282), fill="#FAF5FF", outline="#A78BFA", radius=14, width=2)
        center_text(draw, tx + 286, s3_y + 92, tname, f_sans(15, True), fill="#6D28D9")
        sx_t = tx + 18
        for si, (lbl, codes, role) in enumerate(slots):
            w_s = 198 if si == 0 else 156
            bg = "#FEE2E2" if si == 0 else ("#FFFFFF" if si == 1 else "#EDE9FE")
            bdr = "#DC2626" if si == 0 else "#7C3AED"
            draw_token_tile(draw, sx_t, s3_y + 122, w_s, 118, codes, lbl, bg=bg, border=bdr, highlight_last="#DC2626" if si == 0 else None)
            center_text(draw, sx_t + w_s / 2, s3_y + 248, role, f_sans(13, True), fill="#991B1B" if si == 0 else "#5B21B6")
            sx_t += w_s + 12

    # ---------------- SECTION 4: Real Parallel Tablets (H vs P) & The Two-Condition Theorem ----------------
    s4_y = 1112
    rounded_box(draw, (36, s4_y, W - 36, s4_y + 372), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s4_y, 50, s4_y + 372), fill="#D97706")
    draw.text((70, s4_y + 16), "4. REAL CROSS-TABLET PARALLEL TEXT (Great Santiago H vs. Great St. Petersburg P) & TWO-CONDITION THEOREM", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s4_y + 46), "Two separate wooden tablets copy the exact same opening text (76.1% exact glyph match across 341 positions!), proving genuine written transmission:", font=f_sans(15), fill="#475569")

    # Left: Aligned H vs P opening (8 tokens)
    rounded_box(draw, (70, s4_y + 82, 1292, s4_y + 346), fill="#FFFBEB", outline="#FCD34D", radius=14, width=2)
    draw.text((92, s4_y + 144), "Tablet H\n(Line Hr1)", font=f_sans(15, True), fill="#92400E")
    draw.text((92, s4_y + 258), "Tablet P\n(Line Pr1)", font=f_sans(15, True), fill="#92400E")

    h_row = [(["755"], "755"), (["050", "010"], "050.010"), (["005"], "005"), (["001"], "001"), (["700"], "700"), (["280"], "280"), (["001"], "001"), (["007"], "007")]
    p_row = [(["755"], "755"), (["050", "010"], "050.010"), (["005", "037"], "005.037"), (["001"], "001"), (["700"], "700"), (["280"], "280"), (["001"], "001"), (["007"], "007")]
    px = 194
    for i in range(8):
        w_p = 148 if i in (1, 2) else 118
        same = (h_row[i][1] == p_row[i][1])
        bg = "#DCFCE7" if same else "#FEF3C7"
        bdr = "#16A34A" if same else "#D97706"
        draw_token_tile(draw, px, s4_y + 100, w_p, 102, h_row[i][0], h_row[i][1], bg=bg, border=bdr)
        draw_token_tile(draw, px, s4_y + 224, w_p, 102, p_row[i][0], p_row[i][1], bg=bg, border=bdr)
        center_text(draw, px + w_p / 2, s4_y + 202, "=" if same else "~", f_sans(18, True), fill="#15803D" if same else "#B45309")
        px += w_p + 12

    # Right: Plain-English Verdict Box (Why 0/7 prior keys pass + Two-Condition Theorem)
    rounded_box(draw, (1318, s4_y + 82, W - 64, s4_y + 346), fill="#FEF2F2", outline="#DC2626", radius=14, width=2)
    center_text(draw, 1577, s4_y + 98, "WHY STILL UNDECIPHERED? (exp03–06)", f_sans(17, True), fill="#991B1B")
    lines_r = [
        "• 0 / 7 published phonetic tables pass blind",
        "  holdout tests (calibrated at 100% TP / 0% FP).",
        "• Our CV solver cracks 100% (20/20) of pure",
        "  Old Rapa Nui CV syllables — yet collapses",
        "  once >25–50% logograms mix into the text.",
        "• TWO-CONDITION THEOREM (exp06): Even",
        "  10–20 true phonetic anchors yield 0% CV",
        "  recovery until logograms are separated first!",
    ]
    for li, ln in enumerate(lines_r):
        draw.text((1340, s4_y + 134 + li * 25), ln, font=f_sans(14, bold=(li in (0, 5))), fill="#1E293B")

    out = ASSETS / "rongorongo_script_primer_plates.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


# ===========================================================================
# PLATE 2: Visual Glyph Atlas of Key Rongorongo Discoveries (exp01-exp06)
# ===========================================================================
def build_atlas_plate() -> None:
    W, H = 1900, 1540
    img = Image.new("RGB", (W, H), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, W, 114), fill="#0F172A")
    center_text(draw, W / 2, 18, "VISUAL GLYPH ATLAS OF RONGORONGO CORE SIGNS, ALLOGRAPHS & ANCHORS", f_sans(31, True), fill="#FFFFFF")
    center_text(
        draw, W / 2, 68,
        "Every Key Barthel Sign & Empirical Scribal Variant Pair Discovered in exp01–exp06 Rendered in Authentic Typography",
        f_sans(18), fill="#CBD5E1",
    )

    def draw_glyph_card(x: int, y: int, w: int, h: int, code: str, title: str, sub1: str, sub2: str, bg="#FFFFFF", border="#CBD5E1", title_col="#0F172A", badge=None, badge_col="#0284C7"):
        rounded_box(draw, (x, y, x + w, y + h), fill=bg, outline=border, radius=12, width=2)
        if badge:
            rounded_box(draw, (x + 8, y + 8, x + w - 8, y + 30), fill=badge_col, outline=None, radius=6, width=0)
            center_text(draw, x + w / 2, y + 11, badge, f_sans(12, True), fill="#FFFFFF")
            draw_rr_glyph(draw, x + w / 2, y + 73, code, 60, fill="#0F172A")
            ty = y + 114
        else:
            draw_rr_glyph(draw, x + w / 2, y + 58, code, 68, fill="#0F172A")
            ty = y + 106
        center_text(draw, x + w / 2, ty, title, f_sans(16, True), fill=title_col)
        center_text(draw, x + w / 2, ty + 23, sub1, f_sans(13), fill="#334155")
        center_text(draw, x + w / 2, ty + 43, sub2, f_sans(12), fill="#475569")

    # ---------------- BAND 1: Top-8 Most Frequent Decomposed Glyphs (14,325 total) ----------------
    b1_y = 136
    rounded_box(draw, (36, b1_y, W - 36, b1_y + 294), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b1_y, 50, b1_y + 294), fill="#0284C7")
    draw.text((70, b1_y + 14), "BAND 1 (EXP00–EXP02): Top-8 Most Frequent Decomposed Glyphs Across All 26 Rongorongo Tablets (14,325 Glyphs)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b1_y + 44), "These 8 core Barthel signs account for over 24% of the entire surviving corpus and anchor the grammatical & parallel structure:", font=f_sans(15), fill="#475569")

    top8 = [
        ("001", "001  (#1 · n=787)", "Vertical staff", "Particle quadrant (5.9%)"),
        ("076", "076  (#2 · n=668)", "Staff triad suffix", "Marks X¹ on Tablet I"),
        ("002", "002  (#3 · n=447)", "Diamond-ring series", "Swaps w/ 021 (n=13)"),
        ("003", "003  (#4 · n=431)", "Chevron column", "Particle quadrant (3.6%)"),
        ("004", "004  (#5 · n=423)", "Curved blade / hook", "Frequent ligature host"),
        ("600", "600  (#6 · n=346)", "Frigate bird", "Swaps w/ 400 (n=11)"),
        ("006", "006  (#7 · n=340)", "Hand / arm", "Particle & ligature part"),
        ("022", "022  (#8 · n=318)", "Double-lobed motif", "Pan-corpus core sign"),
    ]
    sw, sh, sgap, sx = 204, 186, 20, 70
    for i, (code, t, s1, s2) in enumerate(top8):
        draw_glyph_card(sx + i * (sw + sgap), b1_y + 82, sw, sh, code, t, s1, s2, bg="#F0F9FF", border="#38BDF8", title_col="#0369A1")

    # ---------------- BAND 2: Top-6 Empirically Discovered Scribal Allograph Pairs (exp02) ----------------
    b2_y = 452
    rounded_box(draw, (36, b2_y, W - 36, b2_y + 332), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b2_y, 50, b2_y + 332), fill="#7C3AED")
    draw.text((70, b2_y + 14), "BAND 2 (EXP02): Top-6 Empirical Scribal Allograph Pairs Discovered Automatically in 55 Parallel Passages", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b2_y + 44), "Extracted from 326 flanked single-glyph substitutions on parallel tablets — confirms Pozdniakov's 400↔600 bird swap AND reveals 91.7% additional real pairs:", font=f_sans(15), fill="#475569")

    pairs6 = [
        ("002", "021", "002  ↔  021", "#1 Parallel Swap (n = 13)", "Ring / circle variants", "#7C3AED"),
        ("400", "600", "400  ↔  600", "#2 Swap (n = 11) · CONFIRMED", "Pozdniakov avian pair", "#059669"),
        ("050", "132", "050  ↔  132", "#3 Parallel Swap (n = 7)", "Plume / flame variants", "#7C3AED"),
        ("093", "095", "093  ↔  095", "Parallel Swap (n = 6)", "Symmetric paired forms", "#7C3AED"),
        ("056", "084", "056  ↔  084", "Parallel Swap (n = 6)", "Forked crescent pair", "#7C3AED"),
        ("045", "046", "045  ↔  046", "Parallel Swap (n = 6)", "Hourglass / bead pair", "#7C3AED"),
    ]
    pw, ph, pgap = 280, 214, 16
    for i, (c1, c2, title, s1, s2, col) in enumerate(pairs6):
        px = 70 + i * (pw + pgap)
        py = b2_y + 90
        bg = "#ECFDF5" if col == "#059669" else "#F5F3FF"
        rounded_box(draw, (px, py, px + pw, py + ph), fill=bg, outline=col, radius=12, width=2)
        rounded_box(draw, (px + 8, py + 8, px + pw - 8, py + 30), fill=col, outline=None, radius=6, width=0)
        center_text(draw, px + pw / 2, py + 11, "PARALLEL ALLOGRAPH PAIR", f_sans(12, True), fill="#FFFFFF")
        draw_rr_glyph(draw, px + 76, py + 84, c1, 64, fill="#0F172A")
        center_text(draw, px + pw / 2, py + 68, "↔", f_sans(28, True), fill=col)
        draw_rr_glyph(draw, px + pw - 76, py + 84, c2, 64, fill="#0F172A")
        center_text(draw, px + pw / 2, py + 132, title, f_sans(16, True), fill="#0F172A")
        center_text(draw, px + pw / 2, py + 158, s1, f_sans(13, True), fill=col)
        center_text(draw, px + pw / 2, py + 182, s2, f_sans(12), fill="#475569")

    # ---------------- BAND 3: Unsupervised Particle Quadrant & Iconic/Calendar Anchors ----------------
    b3_y = 806
    rounded_box(draw, (36, b3_y, W - 36, b3_y + 336), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b3_y, 50, b3_y + 336), fill="#0D9488")
    draw.text((70, b3_y + 14), "BAND 3 (EXP02–EXP03): Unsupervised Preposed-Particle Quadrant & Verified Calendar / Funnel Anchor Signs", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b3_y + 44), "Calibrated on Old Rapa Nui CV (where our detector ranks particle 'te' #1), these signs exhibit high right-entropy (H_R >> H_L) or verified calendar/funnel roles:", font=f_sans(15), fill="#475569")

    draw.text((70, b3_y + 78), "POLYNESIAN PREPOSED-PARTICLE QUADRANT (H_R >> H_L):", font=f_sans(14, True), fill="#0F766E")
    particles = [
        ("001", "001 (5.9% corpus)", "AA/exp = 0.61", "H_R - H_L = +0.19", "PARTICLE QUADRANT", "#0F766E"),
        ("003", "003 (3.6% corpus)", "AA/exp = 0.88", "H_R - H_L = +0.62", "PARTICLE QUADRANT", "#0F766E"),
        ("006", "006 (2.3% corpus)", "Hand / affix sign", "H_R - H_L = +0.36", "PARTICLE QUADRANT", "#0F766E"),
        ("064", "064 (prefix-like)", "AA/exp = 0.00", "H_R - H_L = +3.28!", "STRONGEST PREFIX", "#0F766E"),
    ]
    for i, (code, t, s1, s2, bdg, col) in enumerate(particles):
        draw_glyph_card(70 + i * 212, b3_y + 106, 198, 196, code, t, s1, s2, bg="#F0FDFA", border=col, title_col=col, badge=bdg, badge_col=col)

    draw.text((986, b3_y + 78), "VERIFIED CALENDAR & DIRECTIONAL FUNNEL ANCHORS:", font=f_sans(14, True), fill="#B45309")
    anchors = [
        ("040", "040 / 041 (Moon)", "45% of Ca7 glyphs", "p = 3.60 × 10^-20", "CALENDAR [VERIFIED]", "#059669"),
        ("280", "280 (Turtle?)", "Funnel 280→001", "Asymmetry 93 : 21", "DIRECTIONAL FUNNEL", "#D97706"),
        ("009", "009 (Staff var.)", "Funnel 001→009", "Asymmetry 30 : 1", "DIRECTIONAL FUNNEL", "#D97706"),
        ("700", "700 (Fish / ika?)", "n = 282 corpus", "Key iconic logogram?", "ICONIC MOTIF", "#D97706"),
    ]
    for i, (code, t, s1, s2, bdg, col) in enumerate(anchors):
        draw_glyph_card(986 + i * 212, b3_y + 106, 198, 196, code, t, s1, s2, bg="#FFFBEB" if col != "#059669" else "#ECFDF5", border=col, title_col="#0F172A", badge=bdg, badge_col=col)

    # ---------------- BAND 4: Plain-English Key Footer ----------------
    b4_y = 1166
    rounded_box(draw, (36, b4_y, W - 36, H - 36), fill="#0F172A", outline="#1E293B", radius=16, width=2)
    center_text(draw, W / 2, b4_y + 22, "HOW TO READ THIS ATLAS — QUICK GUIDE FOR GENERAL READERS", f_sans(19, True), fill="#38BDF8")
    cols = [
        ("What Are Barthel Codes (001, 600...)?",
         "Thomas Barthel (1958) cataloged ~600 Rongorongo\nshapes by visual family: 001–099 geometric/objects,\n200–399 human figures, 400–699 birds, 700–799\nfish/marine life. A dot (e.g. 090.076) denotes\nglyphs fused together into a single carved ligature."),
        ("Why Parallel Tablets Matter So Much",
         "Several wooden tablets preserve identical chants\ncarved by different scribes. When two scribes write\ndifferent signs in the exact same flanking context\n(like 002↔021 or 400↔600), we prove objectively\nthat those signs are interchangeable variants."),
        ("Strict Anti-Hallucination Standards",
         "Every model is tested against 95 pre-1941 Old Rapa\nNui chapters and locked on 7 unseen blind tablets\n(C, I, N, O, V, X, Y). Only structures surviving\npermutation controls and forward>reverse checks\nare accepted as verified discoveries."),
    ]
    for i, (hdr, body) in enumerate(cols):
        lx = 76 + i * 596
        draw.text((lx, b4_y + 68), hdr, font=f_sans(17, True), fill="#F8FAFC")
        for li, ln in enumerate(body.splitlines()):
            draw.text((lx, b4_y + 102 + li * 26), ln, font=f_sans(14), fill="#CBD5E1")

    center_text(
        draw, W / 2, H - 64,
        "Rongorongo Computational Decipherment Lab  •  Typography: ClueSurf MarkRongoRongo-Regular.otf (SIL OFL 1.1)  •  Reproducible via src/render_visual_guides.py",
        f_sans(14), fill="#94A3B8",
    )

    out = ASSETS / "rongorongo_glyph_atlas_discoveries.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_primer_plate()
    build_atlas_plate()
