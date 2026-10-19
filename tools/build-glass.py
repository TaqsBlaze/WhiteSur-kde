#!/usr/bin/env python3
"""Build the Liquid Plasma FrameSvgs with Python's standard library.

Run from any directory. Colors use SVG 1.1 fill-opacity, not eight-digit hex.
Blur is supplied by KWin; these assets supply tint, rims, and hollow shadows.
"""

import gzip
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
POSITIONS = ("topleft", "top", "topright", "left", "center", "right",
             "bottomleft", "bottom", "bottomright")
PALETTES = {
    "WhiteSurLiquid": {"tint": "#f4f6fb", "opacity": .76, "rim": .86,
                       "edge": .16, "shadow": .18, "text": "#202631"},
    "WhiteSurLiquid-dark": {"tint": "#252b38", "opacity": .82, "rim": .32,
                            "edge": .42, "shadow": .16, "text": "#f3f5fa"},
}


def element(parent, tag, **attributes):
    return ET.SubElement(parent, f"{{{NS}}}{tag}",
                         {k.replace("_", "-"): str(v) for k, v in attributes.items()})


def document():
    root = ET.Element(f"{{{NS}}}svg", {"version": "1.1", "width": "640",
                                      "height": "640", "viewBox": "0 0 640 640"})
    element(root, "title").text = "WhiteSur Liquid — native Plasma glass surfaces"
    return root, element(root, "defs")


def hint(root, name, size=1):
    # Hints are measured by FrameSvg, never painted as part of a frame.
    element(root, "rect", id=name, x=600, y=600, width=size, height=size,
            fill="#ff00ff")


def surface(root, defs, prefix, radius, palette, opacity=None, solid=False):
    """Nine independent slices: constant tint, top sheen, and one-pixel rim.

    Adjacent slices have identical tint at their shared edges. No clipping or
    SVG filters are needed, so Qt's SVG Tiny renderer can render every slice.
    """
    r, c = radius, 32
    alpha = 1 if solid else (palette["opacity"] if opacity is None else opacity)
    key = prefix or "surface"
    sheen = element(defs, "linearGradient", id=f"{key}-sheen",
                    gradientUnits="userSpaceOnUse", x1=0, y1=0, x2=0, y2=r)
    element(sheen, "stop", offset=0, stop_color="#ffffff",
            stop_opacity=.12 if palette["rim"] > .5 else .07)
    element(sheen, "stop", offset=1, stop_color="#ffffff", stop_opacity=0)
    corners = {
        "topleft": f"M {r} 0 A {r} {r} 0 0 0 0 {r} H {r} Z",
        "topright": f"M 0 0 A {r} {r} 0 0 1 {r} {r} H 0 Z",
        "bottomleft": f"M 0 0 A {r} {r} 0 0 0 {r} {r} V 0 Z",
        "bottomright": f"M {r} 0 A {r} {r} 0 0 1 0 {r} V 0 Z",
    }
    arcs = {
        "topleft": f"M {r} 0 A {r} {r} 0 0 0 0 {r} H 1 A {r-1} {r-1} 0 0 1 {r} 1 Z",
        "topright": f"M 0 0 A {r} {r} 0 0 1 {r} {r} H {r-1} A {r-1} {r-1} 0 0 0 0 1 Z",
        "bottomleft": f"M 0 0 A {r} {r} 0 0 0 {r} {r} V {r-1} A {r-1} {r-1} 0 0 1 1 0 Z",
        "bottomright": f"M {r} 0 A {r} {r} 0 0 1 0 {r} V {r-1} A {r-1} {r-1} 0 0 0 {r-1} 0 Z",
    }
    for i, position in enumerate(POSITIONS):
        col, row = i % 3, i // 3
        x, y = (0, r, r+c)[col], (0, r, r+c)[row]
        w, h = (r, c, r)[col], (r, c, r)[row]
        group = element(root, "g", id=f"{prefix}-{position}" if prefix else position,
                        transform=f"translate({x} {y})")
        if position in corners:
            element(group, "path", d=corners[position], fill=palette["tint"],
                    fill_opacity=alpha)
            if row == 0 and palette["rim"]:
                element(group, "path", d=corners[position], fill=f"url(#{key}-sheen)")
            if palette["rim"]:
                element(group, "path", d=arcs[position], fill="#ffffff",
                        fill_opacity=palette["rim"] if row == 0 else palette["rim"]*.35)
        else:
            element(group, "rect", width=w, height=h, fill=palette["tint"],
                    fill_opacity=alpha)
            if position == "top" and palette["rim"]:
                element(group, "rect", width=w, height=h, fill=f"url(#{key}-sheen)")
                element(group, "rect", width=w, height=1, fill="#ffffff",
                        fill_opacity=palette["rim"])
            elif position == "bottom":
                element(group, "rect", y=h-1, width=w, height=1, fill="#0b1220",
                        fill_opacity=palette["edge"])
            elif position in ("left", "right"):
                edge_x = 0 if position == "left" else w-1
                element(group, "rect", x=edge_x, width=1, height=h, fill="#ffffff",
                        fill_opacity=palette["rim"]*.35)


def shadow(root, defs, radius, depth, alpha):
    """A hollow ambient + contact shadow, avoiding a dark layer under glass."""
    r, d, c = radius, depth, 32
    outer = r+d
    radial = element(defs, "radialGradient", id="shadow-corner", cx=outer,
                     cy=outer, r=outer, gradientUnits="userSpaceOnUse")
    # Approximate the sum of a wide ambient and short contact shadow.
    for offset, opacity in [(0, 0), (r/outer-.001, 0), (r/outer, alpha),
                            ((r+d*.24)/outer, alpha*.55),
                            ((r+d*.55)/outer, alpha*.18), (1, 0)]:
        element(radial, "stop", offset=offset, stop_color="#0b1220", stop_opacity=opacity)
    linear = element(defs, "linearGradient", id="shadow-edge", x1=0, y1=0,
                     x2=0, y2=d, gradientUnits="userSpaceOnUse")
    for offset, opacity in [(0, 0), (.45, alpha*.18), (.76, alpha*.55), (1, alpha)]:
        element(linear, "stop", offset=offset, stop_color="#0b1220", stop_opacity=opacity)
    for i, position in enumerate(POSITIONS):
        col, row = i % 3, i // 3
        w, h = (outer, c, outer)[col], (outer, c, outer)[row]
        group = element(root, "g", id=f"shadow-{position}")
        element(group, "rect", width=w, height=h, fill="#000000", fill_opacity=0)
        if position == "center":
            continue
        if position in ("topleft", "topright", "bottomleft", "bottomright"):
            transform = {"topleft": "", "topright": f"translate({outer} 0) scale(-1 1)",
                         "bottomleft": f"translate(0 {outer}) scale(1 -1)",
                         "bottomright": f"translate({outer} {outer}) scale(-1 -1)"}[position]
            element(group, "rect", width=outer, height=outer,
                    fill="url(#shadow-corner)", transform=transform)
        else:
            transform = {"top": "", "bottom": f"translate(0 {outer}) scale(1 -1)",
                         "left": "matrix(0 1 1 0 0 0)",
                         "right": f"matrix(0 1 -1 0 {outer} 0)"}[position]
            element(group, "rect", width=c, height=d, fill="url(#shadow-edge)",
                    transform=transform)
    for direction in ("top", "bottom", "left", "right"):
        hint(root, f"shadow-hint-{direction}-margin", d)
        hint(root, f"shadow-hint-{direction}-inset", d)


def background(palette, radius, depth, panel=False, solid=False):
    root, defs = document()
    surface(root, defs, "", radius, palette, solid=solid)
    if panel:
        # Opaque/adaptive panels and all four panel orientations are explicit.
        for prefix in ("north", "south", "east", "west", "thick", "opaque"):
            surface(root, defs, prefix, radius, palette,
                    solid=solid or prefix in ("thick", "opaque"))
    surface(root, defs, "mask", radius, dict(palette, tint="#000000", rim=0, edge=0), solid=True)
    shadow(root, defs, radius, depth, palette["shadow"])
    for direction in ("top", "bottom", "left", "right"):
        hint(root, f"hint-{direction}-margin", 10 if panel else 12)
        hint(root, f"hint-{direction}-inset", 1)
    hint(root, "hint-stretch-borders")
    return root


def buttons(palette):
    root, defs = document()
    for prefix, alpha in (("normal", .72), ("hover", .86), ("focus", .82),
                          ("pressed", .92), ("toolbutton-normal", 0),
                          ("toolbutton-hover", .4), ("toolbutton-focus", .5),
                          ("toolbutton-pressed", .65)):
        state = palette
        if prefix in ("focus", "pressed", "toolbutton-focus", "toolbutton-pressed"):
            # A pale blue tint keeps the theme's normal button text readable.
            state = dict(palette, tint="#c5dcff" if palette["rim"] > .5 else "#38577e")
        surface(root, defs, prefix, 7, state, opacity=alpha)
    surface(root, defs, "mask-normal", 7, dict(palette, tint="#000000", rim=0, edge=0), solid=True)
    shadow(root, defs, 7, 4, .10)
    for direction in ("top", "bottom", "left", "right"):
        hint(root, f"hint-{direction}-margin", 6)
    hint(root, "hint-stretch-borders")
    return root


def write(path, root):
    ET.indent(root, space="  ")
    data = ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(data, mtime=0) if path.suffix == ".svgz" else data)


def main():
    for name, palette in PALETTES.items():
        base = ROOT / "plasma/desktoptheme" / name
        for relative, radius, depth, panel in (
            ("widgets/panel-background.svgz", 12, 14, True),
            ("dialogs/background.svgz", 16, 20, False),
            ("widgets/background.svgz", 16, 16, False),
            ("widgets/tooltip.svgz", 10, 12, False),
            ("widgets/translucentbackground.svg", 16, 16, False),
        ):
            write(base / relative, background(palette, radius, depth, panel))
            # Solid panels and the no-compositor fallback keep text legible.
            for fallback in ("solid", "opaque"):
                write(base / fallback / relative,
                      background(palette, radius, depth, panel, solid=True))
        write(base / "widgets/button.svgz", buttons(palette))


if __name__ == "__main__":
    main()
