#!/usr/bin/env python3
"""Draws three options for the LandinHaus mark next to the current one, with the BuildGuide, health and workflows marks that
would follow each, and one preview sheet. Writes options/<option>/ and options/preview.png; the marks in the
project folders stay as they are until an option is chosen, then the winner moves into generate.py and options/ goes.

Run in the dev container like generate.py: python3 options.py
"""
import pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "options"
BUILD = HERE / ".build" / "options"; BUILD.mkdir(parents=True, exist_ok=True)

# the house of generate.py, in its 100 x 100 square
SW = 9
L, R, EAVE, APEX, BASE = 13, 87, 47, 11, 89
CY = 61
HOUSE = f"M{L} {BASE}H{R}V{EAVE}L50 {APEX}L{L} {EAVE}Z"
def stroke(d, col, w=SW):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def door_house(col, w=SW):
    r = 10
    return stroke(f"M40 {BASE}V62A{r} {r} 0 0 1 60 62V{BASE}H{R}V{EAVE}L50 {APEX}L{L} {EAVE}V{BASE}Z", col, w)

# glyphs as stroke paths (d, width) and filled shapes, so each option can draw them as ink or cut them out
L_GLYPH = ("M41 45V77H61", 10)
def page():
    x0, x1, y0, y1, f = 35, 65, CY - 18, CY + 18, 10
    return [(f"M{x0} {y0}H{x1-f}L{x1} {y0+f}V{y1}H{x0}Z", 6), (f"M44 {CY+2}H56M44 {CY+10}H56", 5)], []
def flow():
    a, b = (37, CY - 8), (63, CY + 10)
    return [(f"M{a[0]+7} {a[1]}H{b[0]-7}Q{b[0]} {a[1]} {b[0]} {a[1]+7}V{b[1]-7}", 5.5)], \
           [f'<rect x="{x-7}" y="{y-7}" width="14" height="14" rx="3"/>' for x, y in (a, b)]
def pulse():
    return [("".join(f"M{x} {CY-h}V{CY+h}" for x, h in ((38, 6), (50, 14), (62, 9))), 8)], []
GLYPHS = {"buildguide": page, "health": pulse, "workflows": flow}

def ink(strokes, shapes, col):
    return "\n".join([stroke(d, col, w) for d, w in strokes] + shapes)

# option C: a filled house with the glyph cut out (a mask), so a 16 px favicon is a solid shape, not a thin line
def cut_house(strokes, shapes, mid):
    holes = "\n".join([stroke(d, "#000", w) for d, w in strokes] + [s.replace("<rect ", '<rect fill="#000" ') for s in shapes])
    return (f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">'
            f'<rect width="100" height="100" fill="#fff"/>\n{holes}\n</mask>\n'
            f'<path d="{HOUSE}" stroke="currentColor" stroke-width="{SW}" stroke-linejoin="round" mask="url(#{mid})"/>')

def mark(option, name, col):
    """option: now, a, b, c; name: landinhaus, buildguide, workflows"""
    if name == "landinhaus":
        if option in ("now", "b"): return door_house(col)
        if option == "a": return stroke(HOUSE, col) + "\n" + stroke(L_GLYPH[0], col, L_GLYPH[1])
        return cut_house([(L_GLYPH[0], 12)], [], f"m-{option}-{name}")
    strokes, shapes = GLYPHS[name]()
    if option == "c": return cut_house(strokes, shapes, f"m-{option}-{name}")
    return stroke(HOUSE, col) + "\n" + ink(strokes, shapes, col)

def icon(option, name, col):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="currentColor" color="{col}" role="img" aria-label="{name}">\n'
            f'{mark(option, name, "currentColor")}\n</svg>\n')

# wordmarks, outlined from Fira Sans as in generate.py
def text_path(text, weight, size, x, y, fonts={}):
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    if weight not in fonts:
        path = subprocess.run(["fc-match", "-f", "%{file}", f"Fira Sans:{weight}"], capture_output=True, text=True, check=True).stdout
        if "firasans" not in path.lower().replace(" ", ""): raise SystemExit(f"Fira Sans {weight} not installed: {path}")
        fonts[weight] = TTFont(path)
    f = fonts[weight]; gs = f.getGlyphSet(); cmap = f.getBestCmap(); hm = f["hmtx"]; sc = size / f["head"].unitsPerEm
    d, px = [], x
    for ch in text:
        g = cmap[ord(ch)]; pen = SVGPathPen(gs); gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, px, y))); d.append(pen.getCommands())
        px += hm[g][0] * sc
    return " ".join(d), px - x
def words(parts, x, y, size):
    out = []
    for i, w in enumerate(parts):
        d, adv = text_path(w, "regular" if i else "bold", size, x, y); out.append(f'<path d="{d}"/>'); x += adv
    return out, x
TITLE = {"buildguide": ("Build", "Guide"), "health": ("health",), "workflows": ("work", "flows")}
def lockup(option, name, variant):
    col = "#fff" if variant == "dark" else "#000"
    H = 120; paths = []
    if option == "b" and name == "landinhaus":
        # "Landin" set in type, the house drawn as "Haus": the picture finishes the name
        paths, x = words(("Landin",), 0, 84, 62)
        g = f'<g transform="translate({x + 4:.1f} 26.8) scale(0.68)">\n{door_house(col, 13)}\n</g>'
        W = x + 4 + 68
    else:
        g = f'<g transform="scale({H / 100})">\n{mark(option, name, col)}\n</g>'
        tx = H + 10
        if name == "landinhaus":
            paths, W = words(("Landin", "Haus"), tx, 82, 46)
        else:
            if option == "b":   # the org line repeats the B wordmark small: "Landin" and a small house
                p, x = words(("Landin",), tx, 52, 20); paths += p
                g += f'\n<g transform="translate({x + 2:.1f} 33.2) scale(0.22)">\n{door_house(col, 13)}\n</g>'
            else:
                p, _ = words(("Landin", "Haus"), tx, 52, 20); paths += p
            p, W = words(TITLE[name], tx, 100, 43); paths += p
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W + 6:.1f} {H}" fill="currentColor" color="{col}" role="img">\n'
            f'{g}\n{"".join(paths)}\n</svg>\n')

def run(*a): subprocess.run(a, check=True)
PNG = ("magick", "-define", "png:exclude-chunk=date,tIME")
OPTIONS = {"now": "Now: open door", "a": "A: house with an L", "b": "B: Landin + house as wordmark", "c": "C: solid house, L cut out"}
NAMES = ("landinhaus", "buildguide", "health", "workflows")
for opt in OPTIONS:
    if opt == "now": continue   # the current files stay in landinhaus/, buildguide/, workflows/
    d = OUT / opt; d.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        (d / f"{name}-icon.svg").write_text(icon(opt, name, "#000"))
        for v in ("light", "dark"): (d / f"{name}-{v}.svg").write_text(lockup(opt, name, v))
    (BUILD / "i.svg").write_text(icon(opt, "landinhaus", "#fff"))
    run("rsvg-convert", "-w", "760", "-h", "760", "-o", str(BUILD / "i.png"), str(BUILD / "i.svg"))
    run(*PNG, str(BUILD / "i.png"), "-background", "black", "-gravity", "center", "-extent", "1024x1024", "-alpha", "remove", str(d / "landinhaus-icon-1024.png"))
    for v, bg in (("light", "white"), ("dark", "black")):
        run("rsvg-convert", "-w", "1040", "-o", str(BUILD / "w.png"), str(d / f"landinhaus-{v}.svg"))
        run(*PNG, str(BUILD / "w.png"), "-fuzz", "5%", "-trim", "+repage", "-background", bg, "-gravity", "center", "-extent", "1280x640", "-alpha", "remove", str(d / f"landinhaus-{v}-1280x640.png"))

# preview sheet: per option and scheme one row: the org icon at 16 (also shown 4x with its pixels), 32, 128 and the
# 1024 avatar (shown at 256), then BuildGuide, health and workflows at 32 and 128, then the org wordmark
FONT = ("-font", "Fira-Sans-Book", "-pointsize", "18")
def png(svg_text, px, path):
    (BUILD / "t.svg").write_text(svg_text); run("rsvg-convert", "-w", str(px), "-h", str(px), "-o", str(path), str(BUILD / "t.svg"))
rows = []
for opt, title in OPTIONS.items():
    for v, fg, bg in (("light", "#000", "white"), ("dark", "#fff", "#121416")):
        k = f"{opt}-{v}"; cells = []
        for px in (16, 32, 128):
            png(icon(opt, "landinhaus", fg), px, BUILD / f"{k}-{px}.png"); cells.append(BUILD / f"{k}-{px}.png")
        run(*PNG, str(BUILD / f"{k}-16.png"), "-filter", "point", "-resize", "400%", str(BUILD / f"{k}-16x4.png"))
        avatar = (HERE / "landinhaus" / "landinhaus-icon-1024.png") if opt == "now" else (OUT / opt / "landinhaus-icon-1024.png")
        run(*PNG, str(avatar), "-resize", "256x256", str(BUILD / f"{k}-avatar.png"))
        fam = []
        for name in NAMES[1:]:
            for px in (32, 128):
                png(icon(opt, name, fg), px, BUILD / f"{k}-{name}-{px}.png"); fam.append(BUILD / f"{k}-{name}-{px}.png")
        (BUILD / "w.svg").write_text(lockup(opt, "landinhaus", v)); run("rsvg-convert", "-h", "72", "-o", str(BUILD / f"{k}-word.png"), str(BUILD / "w.svg"))
        parts = [BUILD / f"{k}-16.png", BUILD / f"{k}-16x4.png", BUILD / f"{k}-32.png", BUILD / f"{k}-128.png", BUILD / f"{k}-avatar.png", *fam, BUILD / f"{k}-word.png"]
        row = BUILD / f"row-{k}.png"
        run(*PNG, "-background", bg, *map(str, parts), "-gravity", "west", "-splice", "28x0", "+append", "-gravity", "center",
            "-bordercolor", bg, "-border", "12", "-gravity", "west", "-extent", "2100x284", "-alpha", "remove", str(row))
        lab = BUILD / f"lab-{k}.png"
        run(*PNG, "-background", bg, "-fill", fg, *FONT, f"label:{title} ({v})", "-gravity", "west", "-extent", "2100x34", "-splice", "40x0", "-crop", "2100x34+0+0", str(lab))
        rows += [str(lab), str(row)]
head = BUILD / "head.png"
run(*PNG, "-background", "white", "-fill", "#444", *FONT, "label:org mark: 16 px, 16 px enlarged 4x, 32, 128, 1024 avatar shown at 256  |  BuildGuide, health, workflows 32, 128  |  wordmark",
    "-gravity", "west", "-extent", "2100x40", "-splice", "40x0", "-crop", "2100x40+0+0", str(head))
run(*PNG, str(head), *rows, "-append", str(OUT / "preview.png"))
print("ok: options/a, options/b, options/c and options/preview.png")
