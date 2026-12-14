# SPDX-License-Identifier: MIT
"""Replaces the Wikipedia marks in this fork's asset catalogs and app icons with WikiRung's.

WikiRung uses the OpenRung ladder and a monoline "WikiRung" wordmark, drawn here
as SVG. Run from the repository root: python3 scripts/wikirung_brand.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
GREEN = "#1D8A4F"
INK = "#000000"
PAPER = "#FFFFFF"

# One monoline path in a 119 x 32 box, the same as WikiRung for Android.
WORD = " ".join([
    "M2,4 L6.5,24 L11,10 L15.5,24 L20,4",                                  # W
    "M26,10 L26,24 M26,4.6 L26,4.7",                                       # i
    "M31,4 L31,24 M40,10 L31,18.5 M34.6,15.4 L40.5,24",                     # k
    "M45.5,10 L45.5,24 M45.5,4.6 L45.5,4.7",                               # i
    "M52,24 L52,4 L57.5,4 A6,6 0 0 1 57.5,16 L52,16 M57,16 L63.5,24",      # R
    "M69,10 L69,18 A6,6 0 0 0 81,18 M81,10 L81,24",                        # u
    "M87,24 L87,10 M87,16 A6,6 0 0 1 99,16 L99,24",                        # n
    "M117,16 A6,6 0 1 1 105,16 A6,6 0 1 1 117,16 M117,10 L117,25 A5.5,5.5 0 0 1 106,25",  # g
])


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'{body}\n</svg>\n')


def ladder(cx, cy, h, color, sw):
    """Two rails and three rungs, tilted 18 degrees like the OpenRung mark."""
    w = h * 0.36
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    rungs = " ".join(f"M{x0:.2f},{y0 + h * f:.2f} L{x1:.2f},{y0 + h * f:.2f}" for f in (0.2, 0.5, 0.8))
    d = f"M{x0:.2f},{y0:.2f} L{x0:.2f},{y1:.2f} M{x1:.2f},{y0:.2f} L{x1:.2f},{y1:.2f} {rungs}"
    return (f'<path transform="rotate(18 {cx:.2f} {cy:.2f})" d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')


def glyph(w, h, color=INK):
    s = min(w, h)
    return svg(w, h, ladder(w / 2, h / 2, s * 0.9, color, s * 0.11))


def badge(w, h):
    s = min(w, h)
    return svg(w, h, f'<circle cx="{w / 2:.2f}" cy="{h / 2:.2f}" r="{s * 0.46:.2f}" fill="{GREEN}"/>\n'
               + ladder(w / 2, h / 2, s * 0.46, PAPER, s * 0.055))


def wordmark(w, h, color=INK):
    k = min(w / 119, h / 32)
    dx, dy = (w - 119 * k) / 2, (h - 32 * k) / 2
    return svg(w, h, f'<path transform="translate({dx:.2f} {dy:.2f}) scale({k:.4f})" d="{WORD}" fill="none" '
               f'stroke="{color}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')


def icon_glyph(w, h):
    """The app's icon as a template: a rounded square with the ladder inside."""
    s = min(w, h)
    r = s * 0.22
    return svg(w, h, f'<rect x="{s * 0.04:.2f}" y="{s * 0.04:.2f}" width="{s * 0.92:.2f}" height="{s * 0.92:.2f}" '
               f'rx="{r:.2f}" fill="none" stroke="{INK}" stroke-width="{s * 0.05:.2f}"/>\n'
               + ladder(w / 2, h / 2, s * 0.55, INK, s * 0.07))


def plain(w, h, color):
    return svg(w, h, f'<rect width="{w}" height="{h}" fill="{color}"/>')


def imageset(path, light, dark=None, properties=None):
    """Replaces an image set's files with one SVG (and a dark one), keeping its rendering intent."""
    d = ROOT / path
    old = json.loads((d / "Contents.json").read_text())
    for f in d.iterdir():
        if f.name != "Contents.json":
            f.unlink()
    name = d.stem
    (d / f"{name}.svg").write_text(light)
    images = [{"filename": f"{name}.svg", "idiom": "universal"}]
    if dark:
        (d / f"{name}-dark.svg").write_text(dark)
        images.append({"appearances": [{"appearance": "luminosity", "value": "dark"}],
                       "filename": f"{name}-dark.svg", "idiom": "universal"})
    props = dict(old.get("properties", {}))
    props["preserves-vector-representation"] = True
    props.update(properties or {})
    (d / "Contents.json").write_text(json.dumps(
        {"images": images, "info": {"author": "xcode", "version": 1}, "properties": props}, indent=2) + "\n")


def app_icon(path):
    """An Icon Composer bundle: the white ladder on OpenRung green."""
    d = ROOT / path
    for f in (d / "Assets").iterdir():
        f.unlink()
    (d / "Assets" / "ladder.svg").write_text(svg(1024, 1024, ladder(512, 512, 560, PAPER, 64)))
    (d / "icon.json").write_text(json.dumps({
        "fill": {"solid": "srgb:0.11373,0.54118,0.30980,1.00000"},
        "groups": [{
            "layers": [{
                "fill-specializations": [
                    {"value": {"solid": "srgb:1.00000,1.00000,1.00000,1.00000"}},
                    {"appearance": "tinted", "value": {"solid": "srgb:0.44706,0.46667,0.49020,1.00000"}},
                ],
                "glass": False,
                "image-name": "ladder.svg",
                "name": "ladder",
            }],
            "shadow": {"kind": "neutral", "opacity": 0.5},
            "translucency": {"enabled": True, "value": 0.5},
        }],
        "supported-platforms": {"circles": ["watchOS"], "squares": "shared"},
    }, indent=2) + "\n")


APP = "Wikipedia/Images.xcassets"
WIDGETS = "Widgets/Extension/Assets.xcassets"
COMPONENTS = "WMFComponents/Sources/WMFComponents/Assets.xcassets"

for icon in ("wikipedia-app-icon", "wikipedia-app-icon-experimental", "contributor-app-icon"):
    app_icon(f"Wikipedia/{icon}.icon")

for catalog in (APP, COMPONENTS):
    imageset(f"{catalog}/wikipedia.imageset", wordmark(125.333, 24))
for catalog in (APP, WIDGETS, COMPONENTS):
    imageset(f"{catalog}/W.imageset", glyph(27, 18))

imageset(f"{APP}/splashscreen-wordmark.imageset", wordmark(240, 59, INK), wordmark(240, 59, PAPER))
imageset(f"{APP}/splashscreen-background.imageset", plain(415, 736, "#F8F9FA"), plain(415, 736, "#000000"))
imageset(f"{APP}/AppIcon_Small.imageset", icon_glyph(60, 60))
imageset(f"{APP}/AppIconContributor_Small.imageset", icon_glyph(60, 60))
imageset(f"{APP}/compass-w.imageset", glyph(72, 72, "#72777D"))
imageset(f"{APP}/places-w-medium.imageset", badge(30, 30))
imageset(f"{APP}/places-w-large.imageset", badge(65, 65))
imageset(f"{APP}/ftux-background-globe.imageset", badge(23, 23))
imageset(f"{APP}/ftux-puzzle-globe.imageset", badge(150, 137))
imageset(f"{APP}/wikipedia-globe.imageset", badge(187, 170))
imageset(f"{WIDGETS}/wikipedia-globe.imageset", badge(240, 219))
imageset(f"{COMPONENTS}/W-share-logo.imageset", glyph(53, 40))
imageset(f"{COMPONENTS}/puzzle_duo.imageset", badge(535, 625))
imageset(f"{COMPONENTS}/tiltedpuzzlepiece.imageset", badge(143, 143))
imageset(f"{COMPONENTS}/globe_yir.imageset", badge(180, 164))
for name in ("musicGlobe1", "musicGlobe2", "phoneGlobe", "spaceGlobe"):
    imageset(f"{COMPONENTS}/randomizerWidget/{name}.imageset", badge(300, 300))

# Onboarding artwork: the ladder on a green field.
HERO_W, HERO_H = 390, 259
imageset(f"{COMPONENTS}/onboarding_intro.imageset", svg(HERO_W, HERO_H,
    f'<rect width="{HERO_W}" height="{HERO_H}" fill="{GREEN}"/>\n'
    f'<path d="M0,215 C100,195 290,238 390,210 L390,259 L0,259 Z" fill="#15693C"/>\n'
    + ladder(HERO_W / 2, 126, 160, PAPER, 13)))

# Puzzle-piece mascots with the Wikipedia W, bundled as GIFs: the ladder badge instead.
import subprocess
for name in ("onboarding_puzzle", "puzzle_2", "onboarding_data"):
    subprocess.run(["swift", str(ROOT / "scripts" / "wikirung_gif.swift"),
                    str(ROOT / "WMFComponents/Sources/WMFComponents/Resources" / f"{name}.gif"), "480"], check=True)
