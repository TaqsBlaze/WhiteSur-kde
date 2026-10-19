#!/usr/bin/env python3
"""Render the real theme slices with Qt; composite a blurred preview backdrop.

Requires PyQt6 (QtSvg) and Pillow. This is an asset preview, not a screenshot
of KWin. Run with QT_QPA_PLATFORM=offscreen on a headless machine.
"""

import argparse
import gzip
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image, ImageFilter
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QImage, QPainter, QPen
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]


def renderer(path):
    path = Path(path)
    data = path.read_bytes()
    result = QSvgRenderer(gzip.decompress(data) if path.suffix == ".svgz" else data)
    if not result.isValid():
        raise ValueError(f"Invalid SVG: {path}")
    return result


def frame(svg, width, height, prefix="", scale=1):
    """Assemble the nine slices using their native edge sizes, as FrameSvg does."""
    def key(position):
        return f"{prefix}-{position}" if prefix else position

    left = svg.boundsOnElement(key("left")).width()
    right = svg.boundsOnElement(key("right")).width()
    top = svg.boundsOnElement(key("top")).height()
    bottom = svg.boundsOnElement(key("bottom")).height()
    if width < left+right or height < top+bottom:
        raise ValueError("Frame is smaller than its native borders")
    image = QImage(round(width*scale), round(height*scale), QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(scale, scale)
    xs, ys = (0, left, width-right), (0, top, height-bottom)
    widths, heights = (left, width-left-right, right), (top, height-top-bottom, bottom)
    for row, positions in enumerate((("topleft", "top", "topright"),
                                     ("left", "center", "right"),
                                     ("bottomleft", "bottom", "bottomright"))):
        for col, position in enumerate(positions):
            name = key(position)
            if not svg.elementExists(name):
                raise ValueError(f"Missing slice {name}")
            svg.render(painter, name, QRectF(xs[col], ys[row], widths[col], heights[row]))
    painter.end()
    return image


def to_qimage(pil):
    data = pil.convert("RGBA").tobytes()
    return QImage(data, pil.width, pil.height, QImage.Format.Format_RGBA8888).copy()


def glass(canvas, wallpaper, path, rect, depth):
    x, y, width, height = rect
    svg = renderer(path)
    painter = QPainter(canvas)
    painter.drawImage(x-depth, y-depth, frame(svg, width+2*depth, height+2*depth, "shadow"))
    # The native mask constrains the simulated backdrop blur at every corner.
    blur = to_qimage(wallpaper.crop((x, y, x+width, y+height)).filter(ImageFilter.GaussianBlur(20)))
    mask_painter = QPainter(blur)
    mask_painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
    mask_painter.drawImage(0, 0, frame(svg, width, height, "mask"))
    mask_painter.end()
    painter.drawImage(x, y, blur)
    painter.drawImage(x, y, frame(svg, width, height))
    painter.end()


def label(painter, x, y, text, size=12, color="#202631", bold=False):
    font = QFont("Inter", size)
    font.setBold(bold)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(x, y, text)


def preview(output):
    app = QApplication.instance() or QApplication([])
    canvas = QImage(1600, 1000, QImage.Format.Format_ARGB32_Premultiplied)
    canvas.fill(QColor("#111620"))
    painter = QPainter(canvas)
    label(painter, 48, 62, "WhiteSur Liquid", 28, "#f3f5fa", True)
    label(painter, 48, 96, "Frosted surfaces. Luminous edges. Native Plasma assets.", 13, "#aeb9cc")
    painter.end()
    for dark, offset in ((False, 32), (True, 816)):
        name = "WhiteSurLiquid-dark" if dark else "WhiteSurLiquid"
        root = ROOT / "plasma/desktoptheme" / name
        color = "#f3f5fa" if dark else "#202631"
        muted = "#b2bdcf" if dark else "#596270"
        wallpaper = Image.open(ROOT / "wallpaper" / ("WhiteSur-dark" if dark else "WhiteSur-light") /
                               "contents/images/3840x2160.jpg").convert("RGBA")
        wallpaper = wallpaper.resize((1312, 738)).crop((280, 0, 1032, 738))
        tile = to_qimage(wallpaper)
        glass(tile, wallpaper, root/"widgets/panel-background.svgz", (24, 24, 704, 36), 14)
        glass(tile, wallpaper, root/"dialogs/background.svgz", (64, 114, 624, 440), 20)
        glass(tile, wallpaper, root/"widgets/tooltip.svgz", (216, 604, 320, 56), 12)
        painter = QPainter(tile)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        label(painter, 42, 48, "Finder", 11, color, True)
        label(painter, 111, 48, "File    Edit    View    Go    Window", 10, color)
        label(painter, 586, 48, "Mon  9:41", 10, color)
        label(painter, 96, 164, "Liquid Glass", 22, color, True)
        label(painter, 96, 195, "A softer layer above your desktop.", 12, muted)
        painter.setPen(QPen(QColor("#45ffffff" if dark else "#22203858"), 1))
        painter.drawLine(96, 220, 656, 220)
        label(painter, 96, 260, "Frosted panels & popovers", 14, color, True)
        label(painter, 96, 290, "Rounded blur masks follow each corner.", 12, muted)
        label(painter, 96, 340, "Controls", 11, muted, True)
        buttons = renderer(root/"widgets/button.svgz")
        for x, state, title in ((96, "normal", "Default"), (284, "hover", "Hover"), (472, "focus", "Focused")):
            painter.drawImage(x, 362, frame(buttons, 164, 42, state))
            label(painter, x+44, 389, title, 11, color)
        label(painter, 96, 459, "Soft shadows, bright edges", 14, color, True)
        label(painter, 96, 489, "Balanced tints keep text clear in both modes.", 12, muted)
        label(painter, 244, 638, "Glass tooltips with a solid fallback", 11, color)
        painter.end()
        painter = QPainter(canvas)
        painter.drawImage(offset, 160, tile)
        label(painter, offset+16, 141, "DARK  /  WhiteSurLiquid-dark" if dark else "LIGHT  /  WhiteSurLiquid", 11, "#c3cddd", True)
        painter.end()
    painter = QPainter(canvas)
    label(painter, 48, 948, "Qt-rendered theme slices • backdrop blur simulated for this asset preview", 11, "#9caac0")
    painter.end()
    if not canvas.save(str(output)):
        raise OSError(f"Could not save {output}")
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=ROOT/"preview-liquid.png")
    preview(parser.parse_args().output)
