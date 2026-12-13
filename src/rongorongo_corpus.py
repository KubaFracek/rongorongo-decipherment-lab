"""Lossless Rongorongo corpus parser supporting CEIPP XML and rongorongo.top JSON.

Produces three parallel representations of every tablet/side/line (already oriented
in reverse-boustrophedon reading order per Barthel/CEIPP line numbering):
  1. `intact`: Intact graphic clusters (single glyphs or full ligatures as tokens).
  2. `decomposed`: Elementary Barthel base glyph codes (expanding all ligatures
     into constituent 3-digit Barthel codes, while preserving ligature boundary tags).
  3. `reduced`: Core ~55-sign inventory following Pozdniakov & Pozdniakov (2007)
     and Horley (2005/2007) graphic normalizations (stripping graphic modifiers,
     merging 200/300 anthropomorph frontal/profile and 400/600 avian series, and
     mapping documented graphic allographs onto core classes).
"""
from __future__ import annotations

import json
import pathlib
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
EXT_RR = PROJECT_ROOT / "data" / "external" / "rongorongo"

# Standard Barthel single-letter tablet names
TABLET_NAMES: Dict[str, str] = {
    "A": "Tahua",
    "B": "Aruku Kurenga",
    "C": "Mamari",
    "D": "Echancrée",
    "E": "Keiti",
    "F": "Chauvet Fragment",
    "G": "Small Santiago",
    "H": "Great Santiago",
    "I": "Santiago Staff",
    "J": "Large Reimiro",
    "K": "Small London",
    "L": "Small Reimiro",
    "M": "Great Vienna",
    "N": "Small Vienna",
    "O": "Berlin",
    "P": "Great St. Petersburg",
    "Q": "Small St. Petersburg",
    "R": "Small Washington",
    "S": "Great Washington",
    "T": "Fluted Honolulu",
    "U": "Honolulu B.3622",
    "V": "Honolulu B.3623",
    "W": "Honolulu Fragment",
    "X": "New York Birdman",
    "Y": "Paris Snuffbox",
    "Z": "Poike Palimpsest",
}

# Known parallel-text families (to prevent data leakage between exploration & blind holdout!)
# H, P, Q share the famous "Great Tradition" long parallel; A, B, C, E, G, K, N, R, S share
# shorter parallels; we record exact clusters here and also verify them computationally in exp02.
KNOWN_PARALLEL_GROUPS: Dict[str, str] = {
    "H": "HPQ_GreatTradition",
    "P": "HPQ_GreatTradition",
    "Q": "HPQ_GreatTradition",
    "G": "GK_SmallSantiago",
    "K": "GK_SmallSantiago",
}


# ---------------------------------------------------------------------------
# Graphic / Pozdniakov-style reduction map (transparent & fully auditable)
# ---------------------------------------------------------------------------
# Barthel's 600+ catalog codes consist of:
#   - 001–099: Geometric, botanical, anatomical, cosmological, implement signs
#   - 100–199: Geometric variants / staff-like / compound heads
#   - 200–299: Seated/standing anthropomorphs (frontal / standard)
#   - 300–399: Anthropomorphs in profile / variant posture (Pozdniakov 2007: 3XX -> 2XX!)
#   - 400–499: Birds in profile / frigatebird heads
#   - 500–599: Bird-headed anthropomorphs / compound avian-human
#   - 600–699: Birds frontal / spread wings (Pozdniakov 2007: 6XX -> 4XX or core bird class!)
#   - 700–799: Fish, marine, reptiles, double-headed, miscellaneous
#
# In Pozdniakov & Pozdniakov (2007) "Rapanui Writing and the Rapanui Language:
# Preliminary Results of a Statistical Analysis" (Forum for Anthropology and Culture 3),
# ~52 core signs account for ~99.7% of occurrences once ligatures are decomposed and
# Barthel's posture/orientation/hand-attribute series are normalized:
#   - Anthropomorphs 200..399 decompose structurally into body-posture (200 vs 201..299
#     where the last two digits encode held/attached elements or arm posture; e.g.,
#     300 = profile variant of 200, 306 = profile 206, 380 = profile 280, etc.).
#   - Birds 400..499 & 600..699: 600 = frontal/wing variant of 400, 620 ~ 420, etc.
# To keep our analysis strictly scientific (NEVER silently collapsing distinct signs!),
# we provide TWO explicit reduction levels:
#   1. `clean_base`: strips ONLY Barthel graphic suffixes (`f, s, t, v, b, c, h, x, y, !, ?`)
#      while keeping all distinct 3-digit Barthel codes (`001..799`).
#   2. `pozdniakov_core`: additionally maps `3XX -> 2XX` (human profile->frontal),
#      `6XX -> 4XX` (bird frontal->profile), and documented graphic allographs
#      (e.g., 001a/001b->001, 006/006b->006, 008/008b->008, 022/023->022,
#       034/035->034, 062/063->062, 067/068->067, 070/071->070, 076/077->076,
#       500s decomposed/mapped to core 400/200 series).
# Later in exp02, we derive a THIRD, 100% empirical reduction purely from cross-tablet
# parallel alignment substitutions (data-driven allography!).

GRAPHIC_ALLOGRAPH_MAP: Dict[str, str] = {
    # Geometric / object graphic variants documented by Barthel, Horley & Pozdniakov
    "001": "001", "002": "002", "003": "003", "004": "004", "005": "005",
    "006": "006", "007": "007", "008": "008", "009": "009", "010": "010",
    "011": "010",  # single/double bent arm variant
    "012": "012", "013": "012",
    "014": "014", "015": "015",
    "016": "016", "017": "016",
    "018": "018", "019": "019",
    "020": "020", "021": "021",
    "022": "022", "023": "022",  # notched/plain crescent variant
    "024": "024", "025": "025", "026": "026", "027": "027", "028": "028",
    "029": "029", "030": "030", "031": "031", "032": "032", "033": "033",
    "034": "034", "035": "034",
    "036": "036", "037": "037", "038": "038", "039": "039", "040": "040",
    "041": "041", "042": "041",  # open/closed diamond
    "043": "043", "044": "044", "045": "045", "046": "046", "047": "047",
    "048": "048", "049": "049", "050": "050", "051": "051", "052": "052",
    "053": "053", "054": "054", "055": "055", "056": "056", "057": "057",
    "058": "058", "059": "059", "060": "060", "061": "061",
    "062": "062", "063": "062",  # hand/wing variants
    "064": "064", "065": "065", "066": "066",
    "067": "067", "068": "067",
    "069": "069",
    "070": "070", "071": "070",  # fish variants
    "072": "072", "073": "073", "074": "074", "075": "075",
    "076": "076", "077": "076",  # phallus / upright pole variants
    "078": "078", "079": "079", "080": "080", "081": "081", "082": "082",
    "083": "083", "084": "084", "085": "085", "086": "086", "087": "087",
    "088": "088", "089": "089", "090": "090", "091": "091", "092": "092",
    "093": "093", "094": "094", "095": "095", "096": "096", "097": "097",
    "098": "098", "099": "099",
}


def extract_base_barthel(code: str) -> Optional[str]:
    """Extract canonical 3-digit Barthel code from raw CEIPP/Barthel token string.

    Returns None for empty/lacuna/damaged-unknown codes (`000`, `999`, `""`, `?`).
    """
    if not code:
        return None
    s = code.strip()
    m = re.match(r"^(\d{1,3})", s)
    if not m:
        return None
    num = int(m.group(1))
    if num == 0 or num >= 900:
        return None
    return f"{num:03d}"


def is_damaged_code(code: str) -> bool:
    if not code:
        return True
    s = code.strip()
    if any(ch in s for ch in ("?", "!", "000", "999", "X", "x")):
        # Note: trailing 'x' in Barthel can mean reversed/damaged; '?' and '!' mean uncertain/damaged
        if "?" in s or "!" in s or s.startswith("000") or s.startswith("999"):
            return True
    return False


def to_pozdniakov_core(base_code: str) -> str:
    """Map a 3-digit elementary Barthel code to a Pozdniakov/Horley core graphic class.

    Rules (explicit & reversible):
      - 3XX -> 2XX (anthropomorph profile -> frontal equivalent)
      - 6XX -> 4XX (bird frontal -> profile equivalent)
      - 5XX -> 4XX (bird-headed figure mapped to core avian head class; body/arm
        posture kept via last two digits where applicable: 500->400, 520->420, etc.)
      - 2XX where XX in {00..99}: preserve major anthropomorph sub-classes
        (200, 201..209, 210..299 -> cluster minor arm/head variants into core posture classes)
      - 001..099: apply GRAPHIC_ALLOGRAPH_MAP.
    """
    n = int(base_code)
    if n < 100:
        return GRAPHIC_ALLOGRAPH_MAP.get(base_code, base_code)
    if 100 <= n < 200:
        return base_code
    if 300 <= n < 400:
        # Collapse 3XX -> 2XX (Pozdniakov 2007)
        base_code = f"{n - 100:03d}"
        n = int(base_code)
    if 600 <= n < 700:
        # Collapse 6XX -> 4XX (Pozdniakov 2007)
        base_code = f"{n - 200:03d}"
        n = int(base_code)
    if 500 <= n < 600:
        # Collapse 5XX -> 4XX (bird-headed series)
        base_code = f"{n - 100:03d}"
        n = int(base_code)
    # Within 200-299 and 400-499, Barthel encodes held objects in the last two digits:
    # e.g. 200 (plain man), 206 (man holding 006), 240 (man holding 040), 280 (seated/open),
    # 400 (plain bird), 430 (bird with 030), etc.
    # For the conservative Pozdniakov reduction, keep distinct 2XX and 4XX codes after
    # 3XX->2XX and 5XX/6XX->4XX, plus collapse 700s graphic pairs.
    if base_code in ("701", "702"):
        return "700"
    return base_code


def to_pozdniakov_52(base_code: str) -> List[str]:
    """Aggressive Pozdniakov (2007) graphic decomposition of 2XX/3XX/4XX/5XX/6XX series.

    In Barthel's catalog, many 2XX/3XX/4XX/5XX/6XX codes are ALREADY visual compounds
    (e.g. `206` = anthropomorph `200` + hand `006`, `430` = bird `400` + `030`,
     `240` = `200` + `040`). This function optionally decomposes compound Barthel
    hundreds-codes into `[core_figure, modifier_sign]` when the trailing two digits
    correspond to a frequent elementary sign (`001..099`) — allowing us to test
    BOTH non-decomposed (`to_pozdniakov_core`) and fully decomposed (`to_pozdniakov_52`)
    ~52-sign inventories!
    """
    c = to_pozdniakov_core(base_code)
    n = int(c)
    if 200 <= n < 300:
        tail = n - 200
        if tail == 0:
            return ["200"]
        if tail in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 15, 22, 25, 28, 30, 40, 41, 44, 50, 52, 60, 62, 64, 67, 70, 76, 80, 90, 95, 99):
            # Frequent standing-alone Barthel 2XX series: keep high-frequency posture signs
            # (200, 206, 240, 280) distinct or decompose modifier
            if tail in (80,):
                return ["280"]
            return ["200", GRAPHIC_ALLOGRAPH_MAP.get(f"{tail:03d}", f"{tail:03d}")]
        return ["200"]
    if 400 <= n < 500:
        tail = n - 400
        if tail == 0:
            return ["400"]
        if tail in (30,):
            return ["430"]
        if tail in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 15, 20, 22, 25, 40, 50, 60, 62, 64, 67, 70, 76, 80):
            return ["400", GRAPHIC_ALLOGRAPH_MAP.get(f"{tail:03d}", f"{tail:03d}")]
        return ["400"]
    return [c]


@dataclass
class GlyphEvent:
    tablet: str
    side: str
    line: str
    pos: int
    raw_code: str
    base_code: Optional[str]
    link_after: str  # '-', '.', ':', ';', '*', or ''
    damaged: bool
    in_ligature: bool
    ligature_id: Optional[str] = None


@dataclass
class TabletLine:
    tablet: str
    side: str
    line_id: str  # e.g., 'Aa1', 'Ca6', 'Ir1'
    line_num: int
    events: List[GlyphEvent] = field(default_factory=list)
    intact_tokens: List[str] = field(default_factory=list)      # ligatures joined with '.'
    intact_clean_mask: List[bool] = field(default_factory=list)
    decomposed_glyphs: List[str] = field(default_factory=list)  # elementary 3-digit codes
    reduced_core: List[str] = field(default_factory=list)       # 3XX->2XX, 5/6XX->4XX
    reduced_p52: List[str] = field(default_factory=list)        # Pozdniakov ~52-sign decomposition


@dataclass
class TabletData:
    code: str
    name: str
    source: str
    lines: List[TabletLine] = field(default_factory=list)


def load_ceipp_xml(xml_path: Optional[pathlib.Path] = None) -> Dict[str, TabletData]:
    """Parse official CEIPP / Kohau Motu XML corpus (`kohaumotu_corpus.xml`).

    Preserves exact CEIPP ligature linkers:
      - `-` = separate glyph boundary (next token)
      - `.`, `:`, `;`, `+`, `*` = ligature / vertical / fused compound boundary!
    """
    if xml_path is None:
        xml_path = EXT_RR / "kohaumotu_corpus.xml"
    tree = ET.parse(xml_path)
    root = tree.getroot()
    tablets: Dict[str, TabletData] = {}

    for t_el in root.findall("tablet"):
        t_code = (t_el.findtext("tablet-code") or "").strip()
        t_name = (t_el.findtext("tablet-name") or TABLET_NAMES.get(t_code, t_code)).strip()
        tdata = TabletData(code=t_code, name=t_name, source="CEIPP_XML")

        for s_el in t_el.findall("side"):
            s_code = (s_el.findtext("side-code") or "").strip()
            for l_el in s_el.findall("line"):
                l_code = (l_el.findtext("line-code") or "").strip()
                l_num_str = (l_el.findtext("line-num") or "0").strip()
                try:
                    l_num = int(l_num_str)
                except ValueError:
                    l_num = 0
                line_id = f"{t_code}{s_code}{l_num if l_num else l_code}"
                tline = TabletLine(tablet=t_code, side=s_code, line_id=line_id, line_num=l_num)

                # Collect raw glyph events
                raw_events: List[Tuple[str, Optional[str], str, bool]] = []
                for g_el in l_el.findall("glyph"):
                    c_el = g_el.find("code")
                    ceipp = ""
                    if c_el is not None:
                        ceipp = (c_el.findtext("ceipp") or "").strip()
                    link = (g_el.findtext("link") or "").strip()
                    if not ceipp and not link:
                        continue
                    base = extract_base_barthel(ceipp)
                    dmg = is_damaged_code(ceipp) or (base is None)
                    raw_events.append((ceipp, base, link, dmg))

                # Group into intact tokens using linkers ('.', ':', ';', '+') vs separators ('-', '', '*')
                cur_cluster: List[str] = []
                cur_dmg = False
                pos = 0
                LIG_LINKS = {".", ":", ";", "+"}
                for idx, (ceipp, base, link, dmg) in enumerate(raw_events):
                    prev_linked = idx > 0 and raw_events[idx - 1][2] in LIG_LINKS
                    next_linked = link in LIG_LINKS
                    in_lig = prev_linked or next_linked
                    tline.events.append(
                        GlyphEvent(
                            tablet=t_code,
                            side=s_code,
                            line=line_id,
                            pos=pos,
                            raw_code=ceipp,
                            base_code=base,
                            link_after=link,
                            damaged=dmg,
                            in_ligature=in_lig,
                        )
                    )
                    pos += 1
                    if base is not None:
                        tline.decomposed_glyphs.append(base)
                        tline.reduced_core.append(to_pozdniakov_core(base))
                        tline.reduced_p52.extend(to_pozdniakov_52(base))
                        cur_cluster.append(base)
                        cur_dmg = cur_dmg or dmg
                    else:
                        # Damaged/missing glyph breaks current ligature cleanly
                        if cur_cluster:
                            tline.intact_tokens.append(".".join(cur_cluster))
                            tline.intact_clean_mask.append(not cur_dmg)
                            cur_cluster = []
                            cur_dmg = False
                        continue

                    if link not in LIG_LINKS:
                        if cur_cluster:
                            tline.intact_tokens.append(".".join(cur_cluster))
                            tline.intact_clean_mask.append(not cur_dmg)
                            cur_cluster = []
                            cur_dmg = False

                if cur_cluster:
                    tline.intact_tokens.append(".".join(cur_cluster))
                    tline.intact_clean_mask.append(not cur_dmg)

                tdata.lines.append(tline)
        tablets[t_code] = tdata
    return tablets


def load_rongorongo_top_json(json_path: Optional[pathlib.Path] = None) -> Dict[str, TabletData]:
    """Parse `rongorongo.top` API v1 corpus JSON (26 tablets A-Z, explicit ligature_glyphs)."""
    if json_path is None:
        json_path = EXT_RR / "rongorongo_top_corpus.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))
    tablets: Dict[str, TabletData] = {}

    for t_obj in data.get("tablets", []):
        t_code = t_obj.get("code") or t_obj.get("tablet") or ""
        t_name = t_obj.get("name") or TABLET_NAMES.get(t_code, t_code)
        tdata = TabletData(code=t_code, name=t_name, source="rongorongo.top_API_v1")

        for l_obj in t_obj.get("lines", []):
            side = str(l_obj.get("side", ""))
            l_num = int(l_obj.get("line", 0) or 0)
            line_id = f"{t_code}{side}{l_num}"
            tline = TabletLine(tablet=t_code, side=side, line_id=line_id, line_num=l_num)
            pos = 0
            for occ in l_obj.get("occurrences", []):
                otype = occ.get("type", "glyph")
                mods = occ.get("modifiers") or []
                dmg = any(m in ("damaged", "uncertain", "?") for m in mods)
                if otype == "ligature":
                    lg = occ.get("ligature_glyphs") or []
                    bases = [extract_base_barthel(str(x)) for x in lg]
                    bases = [b for b in bases if b is not None]
                    lig_id = str(occ.get("ligature") or ".".join(bases))
                    if bases:
                        tline.intact_tokens.append(".".join(bases))
                        tline.intact_clean_mask.append(not dmg)
                        for b in bases:
                            tline.decomposed_glyphs.append(b)
                            tline.reduced_core.append(to_pozdniakov_core(b))
                            tline.reduced_p52.extend(to_pozdniakov_52(b))
                            tline.events.append(
                                GlyphEvent(
                                    tablet=t_code,
                                    side=side,
                                    line=line_id,
                                    pos=pos,
                                    raw_code=b,
                                    base_code=b,
                                    link_after=".",
                                    damaged=dmg,
                                    in_ligature=True,
                                    ligature_id=lig_id,
                                )
                            )
                            pos += 1
                else:
                    raw = str(occ.get("glyph") or "")
                    b = extract_base_barthel(raw)
                    if b is not None:
                        tline.intact_tokens.append(b)
                        tline.intact_clean_mask.append(not dmg)
                        tline.decomposed_glyphs.append(b)
                        tline.reduced_core.append(to_pozdniakov_core(b))
                        tline.reduced_p52.extend(to_pozdniakov_52(b))
                        tline.events.append(
                            GlyphEvent(
                                tablet=t_code,
                                side=side,
                                line=line_id,
                                pos=pos,
                                raw_code=raw,
                                base_code=b,
                                link_after="-",
                                damaged=dmg,
                                in_ligature=False,
                            )
                        )
                        pos += 1
            tdata.lines.append(tline)
        tablets[t_code] = tdata
    return tablets


def load_unified_corpus() -> Dict[str, TabletData]:
    """Load the primary CEIPP XML corpus (25 tablets) supplemented with any extra tablets
    (e.g. Z = Poike Palimpsest) from `rongorongo.top` JSON."""
    ceipp = load_ceipp_xml()
    rtop = load_rongorongo_top_json()
    for code, tdata in rtop.items():
        if code not in ceipp:
            ceipp[code] = tdata
    return dict(sorted(ceipp.items()))


def get_tablet_sequence(
    tablet: TabletData,
    mode: str = "decomposed",
    line_separator: Optional[str] = None,
) -> List[str]:
    """Flatten a tablet's lines into a token sequence for a chosen representation.

    mode ∈ {'intact', 'decomposed', 'reduced_core', 'reduced_p52'}.
    """
    out: List[str] = []
    for ln in tablet.lines:
        if mode == "intact":
            seq = ln.intact_tokens
        elif mode == "decomposed":
            seq = ln.decomposed_glyphs
        elif mode == "reduced_core":
            seq = ln.reduced_core
        elif mode == "reduced_p52":
            seq = ln.reduced_p52
        else:
            raise ValueError(f"Unknown mode: {mode}")
        if seq:
            out.extend(seq)
            if line_separator is not None:
                out.append(line_separator)
    return out
