#!/usr/bin/env python3
"""Builds the LandinHaus, BuildGuide, ownpulse and workflows marks.

Needs python3 with fontTools, the Fira Sans font (fontconfig), rsvg-convert and ImageMagick 7: the dev container in .devcontainer/ pins them.
Usage: python3 generate.py      writes landinhaus/, buildguide/, ownpulse/, workflows/ and preview.png
"""
import pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent
BUILD = HERE / ".build"; BUILD.mkdir(exist_ok=True)
NAMES = ("landinhaus", "buildguide", "ownpulse", "workflows")

# Every mark is drawn in a 100 x 100 square: a solid house with one glyph cut out of it. A solid shape keeps its
# area at 16 px (favicon) and in small avatars, where a stroked outline thins to a pixel.
SW = 9                                         # the house is filled and stroked at this width, which rounds its corners
L, R, EAVE, APEX, BASE = 13, 87, 47, 11, 89    # house walls, eave height, roof apex, floor
def stroke(d, col, w=SW):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def house(col, glyph, mid):
    """the house in col with glyph (drawn in black) cut out through a mask; mid keeps mask ids unique per mark"""
    return (f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">\n'
            f'<rect width="100" height="100" fill="#fff"/>\n{glyph("#000")}\n</mask>\n'
            f'<path d="M{L} {BASE}H{R}V{EAVE}L50 {APEX}L{L} {EAVE}Z" fill="{col}" stroke="{col}" stroke-width="{SW}" stroke-linejoin="round" mask="url(#{mid})"/>')
CY = 61                                        # glyph centre: the middle of the room, roof space included
def initial(col):
    # the L of Landin (the family mark)
    return stroke("M41 45V77H61", col, 12)
def page(col):
    # a page with a folded corner and two text lines (the guide)
    x0, x1, y0, y1, f = 35, 65, CY - 18, CY + 18, 10
    return (stroke(f"M{x0} {y0}H{x1-f}L{x1} {y0+f}V{y1}H{x0}Z", col, 6) + "\n"
            + stroke(f"M44 {CY+2}H56M44 {CY+10}H56", col, 5))
def pulse(col):
    # three bars of a beat, centred on one line: a rhythm, not a medical sign (no cross, no ECG trace)
    return stroke("".join(f"M{x} {CY-h}V{CY+h}" for x, h in ((38, 6), (50, 14), (62, 9))), col, 8)
def flow(col):
    # two jobs joined by an edge: a step of a workflow graph
    a, b = (37, CY - 8), (63, CY + 10)
    boxes = "\n".join(f'<rect x="{x-7}" y="{y-7}" width="14" height="14" rx="3" fill="{col}"/>' for x, y in (a, b))
    return stroke(f"M{a[0]+7} {a[1]}H{b[0]-7}Q{b[0]} {a[1]} {b[0]} {a[1]+7}V{b[1]-7}", col, 5.5) + "\n" + boxes
def mark(name, col):
    glyph = {"landinhaus": initial, "buildguide": page, "ownpulse": pulse, "workflows": flow}[name]
    return house(col, glyph, f"cut-{name}")
def icon(name, col="#000"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="currentColor" color="{col}" role="img" aria-label="{label(name)}">\n'
            f'{mark(name, "currentColor")}\n</svg>\n')

# wordmarks: lettering outlined from a font at build time, first word bold, second regular
FONT = "Fira Sans"
def load_font(weight):
    from fontTools.ttLib import TTFont
    path = subprocess.run(["fc-match", "-f", "%{file}", f"{FONT}:{weight}"], capture_output=True, text=True, check=True).stdout
    if FONT.lower().replace(" ", "") not in path.lower().replace(" ", ""): raise SystemExit(f"{FONT} {weight} not installed, fontconfig gave {path}")
    return TTFont(path)
FONTS = {}
def text_path(text, weight, size, x, y):
    """outlined text at baseline (x, y); returns (path d, advance)"""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    f = FONTS.setdefault(weight, load_font(weight)); gs = f.getGlyphSet(); cmap = f.getBestCmap(); hm = f["hmtx"]
    sc = size / f["head"].unitsPerEm; d, px = [], x
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs); gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, px, y))); d.append(pen.getCommands())
        px += hm[g][0] * sc
    return " ".join(d), px - x
ORG = "landinhaus"
WORDS = {ORG: ("Landin", "Haus"), "buildguide": ("Build", "Guide"), "ownpulse": ("own", "pulse"), "workflows": ("work", "flows")}
def lines(name):  # (words, size, baseline) per text line; project marks carry the org name small above
    return [(WORDS[name], 46, 82)] if name == ORG else [(WORDS[ORG], 20, 52), (WORDS[name], 43, 100)]
def label(name): return " ".join("".join(w) for w, *_ in lines(name))
def lockup(name, variant):
    col = "#fff" if variant == "dark" else "#000"
    H = 120; sc = H / 100
    g = f'<g transform="scale({sc})">\n{mark(name, col)}\n</g>'
    tx = H + 10; paths = []; W = 0
    for words, size, y in lines(name):
        x = tx
        for i, w in enumerate(words):
            d, adv = text_path(w, "regular" if i else "bold", size, x, y); paths.append(f'<path d="{d}"/>'); x += adv
        W = max(W, x)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W+6:.1f} {H}" fill="currentColor" color="{col}" role="img" aria-label="{label(name)}">\n'
            f'{g}\n{"".join(paths)}\n</svg>\n')

def run(*a): subprocess.run(a, check=True)
PNG = ("magick", "-define", "png:exclude-chunk=date,tIME")
for name in NAMES:
    out = HERE / name; out.mkdir(exist_ok=True)
    (out / f"{name}-icon.svg").write_text(icon(name))
    (out / f"{name}-light.svg").write_text(lockup(name, "light"))
    (out / f"{name}-dark.svg").write_text(lockup(name, "dark"))
    # avatar (1024) and favicon (32): white mark on a black square, so it shows on light and dark tabs alike
    (BUILD / "i.svg").write_text(icon(name, "#fff"))
    for side, mark_px, file in ((1024, 760, f"{name}-icon-1024.png"), (32, 24, f"{name}-favicon-32.png")):
        run("rsvg-convert", "-w", str(mark_px), "-h", str(mark_px), "-o", str(BUILD / "i.png"), str(BUILD / "i.svg"))
        run(*PNG, str(BUILD / "i.png"), "-background", "black", "-gravity", "center", "-extent", f"{side}x{side}", "-alpha", "remove", str(out / file))
    for variant, bg in (("light", "white"), ("dark", "black")):   # wordmark on a background, 1280 x 640; the dark one is the GitHub social preview
        run("rsvg-convert", "-w", "1040", "-o", str(BUILD / "w.png"), str(out / f"{name}-{variant}.svg"))
        run(*PNG, str(BUILD / "w.png"), "-fuzz", "5%", "-trim", "+repage", "-background", bg, "-gravity", "center", "-extent", "1280x640", "-alpha", "remove", str(out / f"{name}-{variant}-1280x640.png"))

# preview sheet: each icon at 16, 32, 64 and 128 px on light and dark, then the light and dark wordmarks
rows = []
for name in NAMES:
    for variant, fg, bg in (("light", "#000", "white"), ("dark", "#fff", "#121416")):
        (BUILD / "p.svg").write_text(icon(name, fg)); cells = []
        for px in (16, 32, 64, 128):
            run("rsvg-convert", "-w", str(px), "-h", str(px), "-o", str(BUILD / f"p{px}.png"), str(BUILD / "p.svg"))
            cells.append(str(BUILD / f"p{px}.png"))
        run("rsvg-convert", "-h", "96", "-o", str(BUILD / "pw.png"), str(HERE / name / f"{name}-{variant}.svg"))
        row = BUILD / f"row-{name}-{variant}.png"
        run(*PNG, "-background", bg, *cells, str(BUILD / "pw.png"), "-gravity", "west", "-splice", "24x0", "+append", "-gravity", "center", "-bordercolor", bg, "-border", "16", "-extent", "900x160", "-alpha", "remove", str(row))
        rows.append(str(row))
run(*PNG, *rows, "-append", str(HERE / "preview.png"))
print("ok:", ", ".join(NAMES), "and preview.png")
