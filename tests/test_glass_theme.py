"""Packaging and native SVG regressions for both Liquid theme variants.

Run: python3 -m unittest discover -s tests -v
Qt rendering checks run when PyQt6 with QtSvg is installed.
"""

import configparser
import gzip
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
THEMES = (("WhiteSurLiquid", "WhiteSurLiquid"),
          ("WhiteSurLiquid-dark", "WhiteSurLiquidDark"))
POSITIONS = ("topleft", "top", "topright", "left", "center", "right",
             "bottomleft", "bottom", "bottomright")
BACKGROUNDS = ("widgets/panel-background.svgz", "dialogs/background.svgz",
               "widgets/background.svgz", "widgets/tooltip.svgz",
               "widgets/translucentbackground.svg")


def config(path):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    parser.read(path)
    return parser


def svg_bytes(path):
    data = path.read_bytes()
    return gzip.decompress(data) if path.suffix == ".svgz" else data


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stage = tempfile.TemporaryDirectory(prefix="whitesur-install-")
        cls.destination = Path(cls.stage.name)/"theme with spaces"
        cls.install = subprocess.run(
            ["bash", str(ROOT/"install.sh"), "--liquid", "--destdir", str(cls.destination)],
            cwd="/tmp", capture_output=True, text=True)

    @classmethod
    def tearDownClass(cls):
        cls.stage.cleanup()

    def test_staged_install_resolves_every_global_theme_component(self):
        self.assertEqual(self.install.returncode, 0, self.install.stderr)
        for name, qt_name in THEMES:
            with self.subTest(theme=name):
                share = self.destination/"share"
                look = share/"plasma/look-and-feel"/f"com.github.vinceliuice.{name}"
                cfg = config(look/"contents/defaults")
                style = cfg["plasmarc][Theme"]["name"]
                plasma = share/"plasma/desktoptheme"/style
                metadata = json.loads((plasma/"metadata.json").read_text())
                self.assertEqual(metadata["KPlugin"]["Id"], style)
                scheme = cfg["kdeglobals][General"]["ColorScheme"]
                self.assertTrue((share/"color-schemes"/(scheme+".colors")).is_file())
                decoration = cfg["kwinrc][org.kde.kdecoration2"]["theme"].removeprefix("__aurorae__svg__")
                self.assertTrue((share/"aurorae/themes"/decoration/"decoration.svg").is_file())
                for scale in ("", "_x1.25", "_x1.5", "_x1.75", "_x2.0"):
                    target = share/"aurorae/themes"/(decoration+scale)
                    self.assertTrue((target/(decoration+scale+"rc")).is_file())
                    self.assertTrue(json.loads((target/"metadata.json").read_text())["KPlugin"]["X-KDE-PluginInfo-blur"])
                qt = self.destination/"config/Kvantum"/qt_name
                self.assertTrue((qt/(qt_name+".svg")).is_file())
                self.assertTrue((qt/(qt_name+".kvconfig")).is_file())

    def test_help_has_no_installation_side_effects(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary)/"unused"
            result = subprocess.run(["bash", str(ROOT/"install.sh"), "--destdir", str(destination), "--help"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertFalse(destination.exists())

    def test_standard_window_options_also_install_liquid(self):
        with tempfile.TemporaryDirectory() as temporary:
            result = subprocess.run(["bash", str(ROOT/"install.sh"), "--destdir", temporary,
                                     "--color", "dark", "--window", "sharp", "opaque"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ("WhiteSur-dark-sharp", "WhiteSur-dark-opaque", "WhiteSurLiquid-dark"):
                self.assertTrue((Path(temporary)/"share/aurorae/themes"/name/"decoration.svg").is_file())

    def test_svg_ids_and_references(self):
        files = list((ROOT/"aurorae/main").glob("WhiteSurLiquid*/decoration.svg"))
        files += list((ROOT/"Kvantum/WhiteSur").glob("*Liquid*.svg"))
        for name, _ in THEMES:
            for background in BACKGROUNDS:
                for folder in ("", "solid", "opaque"):
                    files.append(ROOT/"plasma/desktoptheme"/name/folder/background)
            files.append(ROOT/"plasma/desktoptheme"/name/"widgets/button.svgz")
        for path in files:
            with self.subTest(file=path.relative_to(ROOT)):
                data = svg_bytes(path)
                svg = ET.fromstring(data)
                ids = [e.get("id") for e in svg.iter() if e.get("id")]
                self.assertEqual(len(ids), len(set(ids)), "Duplicate SVG IDs")
                refs = re.findall(rb'(?:href="#|url\(#)([^"\)]+)', data)
                self.assertFalse({ref.decode() for ref in refs} - set(ids), "Unresolved SVG reference")
                self.assertIsNone(re.search(rb'fill[=:]"?#[0-9a-fA-F]{8}(?![0-9a-fA-F])', data),
                                  "Use SVG 1.1 fill-opacity rather than RGBA hex")

    def test_backgrounds_include_matching_masks_and_shadows(self):
        for name, _ in THEMES:
            for relative in BACKGROUNDS:
                svg = ET.fromstring(svg_bytes(ROOT/"plasma/desktoptheme"/name/relative))
                ids = {e.get("id") for e in svg.iter()}
                for position in POSITIONS:
                    for prefix in ("", "mask-", "shadow-"):
                        self.assertIn(prefix+position, ids)

    def test_kvantum_has_complete_widget_mappings_and_blur(self):
        for _, name in THEMES:
            cfg = config(ROOT/"Kvantum/WhiteSur"/(name+".kvconfig"))
            for section in ("Hacks", "PanelButtonCommand", "LineEdit", "Menu", "MenuItem", "ToolTip", "Window", "Dialog"):
                self.assertIn(section, cfg)
            self.assertEqual(cfg["Window"]["interior.element"], "window")
            self.assertEqual(cfg["%General"]["translucent_windows"], "true")
            self.assertEqual(cfg["%General"]["blurring"], "true")
            self.assertEqual(cfg["Hacks"]["blur_translucent"], "true")
            for key in ("menu_blur_radius", "tooltip_blur_radius"):
                self.assertLessEqual(int(cfg["%General"][key]), 10)

    def test_color_scheme_normal_text_contrast(self):
        def luminance(value):
            values = [int(v)/255 for v in value.split(",")[:3]]
            return sum(weight*(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4)
                       for weight, v in zip((.2126, .7152, .0722), values))
        for _, name in THEMES:
            cfg = config(ROOT/"color-schemes"/(name+".colors"))
            for section in ("Window", "View", "Button", "Tooltip", "Selection", "Complementary"):
                colors = cfg[f"Colors:{section}"]
                values = sorted([luminance(colors["BackgroundNormal"]), luminance(colors["ForegroundNormal"])])
                self.assertGreaterEqual((values[1]+.05)/(values[0]+.05), 4.5, f"{name}: {section}")


try:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtSvg import QSvgRenderer
    from PyQt6.QtGui import QImage, QPainter
    from PyQt6.QtCore import QRectF, Qt
    HAVE_QT = True
except ImportError:
    HAVE_QT = False


@unittest.skipUnless(HAVE_QT, "PyQt6 with QtSvg is needed for native rendering checks")
class RenderingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_qt_renders_glass_and_opaque_fallbacks_with_exact_bounds(self):
        for name, _ in THEMES:
            for relative in BACKGROUNDS:
                for folder in ("", "solid", "opaque"):
                    path = ROOT/"plasma/desktoptheme"/name/folder/relative
                    with self.subTest(path=path.relative_to(ROOT)):
                        svg = QSvgRenderer(svg_bytes(path))
                        self.assertTrue(svg.isValid())
                        corner = svg.boundsOnElement("topleft")
                        self.assertAlmostEqual(corner.width(), svg.boundsOnElement("top").height())
                        self.assertAlmostEqual(corner.height(), svg.boundsOnElement("left").width())
                        for scale in (1, 2):
                            image = QImage(64*scale, 64*scale, QImage.Format.Format_ARGB32_Premultiplied)
                            image.fill(Qt.GlobalColor.transparent)
                            painter = QPainter(image)
                            svg.render(painter, "center", QRectF(0, 0, 64*scale, 64*scale))
                            painter.end()
                            alpha = image.pixelColor(32*scale, 32*scale).alpha()
                            if folder:
                                self.assertEqual(alpha, 255)
                            else:
                                self.assertTrue(160 < alpha < 230)
                        image.fill(Qt.GlobalColor.transparent)
                        painter = QPainter(image)
                        svg.render(painter, "mask-topleft", QRectF(0, 0, 64*scale, 64*scale))
                        painter.end()
                        self.assertEqual(image.pixelColor(0, 0).alpha(), 0, "Blur leaks outside the corner")
                        self.assertEqual(image.pixelColor(63*scale, 63*scale).alpha(), 255)
                        self.assertEqual(image.pixelColor(63*scale, 63*scale).red(), 0, "Blur masks must be black")


if __name__ == "__main__":
    unittest.main()
