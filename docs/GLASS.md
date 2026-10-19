# WhiteSur Liquid

The glass treatment uses KWin backdrop blur with translucent SVG surfaces,
one-pixel highlights, rounded masks and hollow shadows. It approximates the
macOS glass material using KDE's existing theme engines. Dynamic lens refraction
and geometry morphing would require a compositor effect beyond these assets.

## Install and apply

```sh
./install.sh --liquid
```

Use `./install.sh` to install the original WhiteSur variants as well. Installation
does not apply themes to the current session.

1. Install Kvantum for your distribution's Qt version.
2. Choose **WhiteSur Liquid** or **WhiteSur Liquid Dark** in Global Theme settings.
3. In Kvantum Manager, select **WhiteSurLiquid** or **WhiteSurLiquidDark**.
4. Enable **Blur** in Desktop Effects and reopen Qt applications.
5. For a glass dock/panel, enable floating mode and a translucent background in
   Plasma's panel settings. Adaptive or opaque panels intentionally use solid
   surfaces in the situations chosen by Plasma.

Plasma uses the ID `WhiteSurLiquid-dark`; the dark Qt style and color scheme use
`WhiteSurLiquidDark`. The global-theme defaults resolve those distinct names.
WhiteSur icons and cursors remain optional separate downloads; the global themes
refer to the existing WhiteSur pack names.

## Materials

| Role | Light | Dark | Geometry |
| --- | --- | --- | --- |
| Plasma glass | `#f4f6fb` at 76% | `#252b38` at 82% | 12 px panel / 16 px popover corners |
| Qt window/dialog | `#f4f6fb` at 86% | `#252b38` at 86% | Existing Kvantum frame geometry |
| Content | `#fbfcfe` | `#292f3c` | Opaque application content palettes |
| Text | `#202631` | `#f3f5fa` | Muted text uses `#596270` / `#b2bdcf` |
| Highlight | White at 86% | White at 32% | Inset one-pixel rim and a short top sheen |
| Shadow | Blue-black at 18% | Blue-black at 16% | Combined contact and ambient falloff |
| Fallback | Opaque light tint | Opaque dark tint | Matching corners, masks and shadows |

Popup corner radii in the Kvantum config describe the **blur mask**, not the blur
strength. KWin controls backdrop blur strength. SVG assets use separate
`fill-opacity` attributes; they do not depend on eight-digit SVG color parsing.
Aurorae's center is transparent so it does not add another tinted layer behind
the client window.

## Development and validation

`tools/build-glass.py` is the source for the 32 Plasma surface assets. It uses
Python's standard library and writes deterministic SVG/SVGZ files. Edit its
palettes, radii or frame helpers, then run:

```sh
python3 tools/build-glass.py
python3 -m unittest discover -s tests -v
bash -n install.sh
git diff --check
```

The test suite checks light/dark installation references, all ten decoration
scales, complete Kvantum mappings, SVG IDs/references, normal text contrast, and
solid fallbacks. With PyQt6 QtSvg installed it also renders the assets at 1×/2×
to verify alpha, slice bounds and rounded black blur masks.

Stage installation without writing to the active desktop:

```sh
./install.sh --liquid --destdir /tmp/whitesur-liquid
```

The destination contains `share/` and `config/`. This is a staging tree, not an
automatically activated theme location.

To recreate the preview, install the development dependencies PyQt6 (including
QtSvg) and Pillow, then run:

```sh
python3 tools/preview-glass.py preview-liquid.png
```

The preview assembles the actual SVG slices with Qt and simulates the blurred
wallpaper behind them. It is not a screenshot of a running Plasma session.
Live KWin blur and application-specific Kvantum behavior need a desktop session
with Kvantum installed. Qt Quick, GTK and applications that draw their own
decorations can use their own styling rather than the Kvantum assets.

## 10x Depth Report

**Project**: WhiteSur-kde

**Framework**: KDE Plasma / Qt | **Styling**: SVG, Aurorae and Kvantum INI

**Scope**: Both Liquid variants, ten decoration scales, installer and defaults

**Mode**: apply

Baseline findings and applied changes:

| # | Severity | File / location | Issue | Applied change / risk |
| --- | --- | --- | --- | --- |
| 1 | warn | `Kvantum/WhiteSur/WhiteSurLiquid.kvconfig:99` | Light config ended after colors, with no Window mapping | Restored the complete existing WhiteSur widget mappings; medium |
| 2 | warn | `Kvantum/WhiteSur/WhiteSurLiquid.svg`, `window-normal` | Opaque SVG window fill defeated the requested material | 86% tint with native blur and no additional opacity reduction; medium |
| 3 | warn | `plasma/desktoptheme/WhiteSurLiquid/colors:33` | Light surfaces had white normal text | Matched Plasma colors to the light/dark application schemes; medium |
| 4 | warn | `plasma/desktoptheme/WhiteSurLiquid-dark/metadata.json`, `KPlugin.Id` | Copied standard-theme IDs and dark defaults | IDs match installed directories; low |
| 5 | warn | `aurorae/main/WhiteSurLiquid/decoration.svg`, `decoration-center` | RGBA hex and a second tint behind application content | SVG 1.1 opacity, transparent client center, preserved frame geometry; medium |
| 6 | info | Liquid panel/dialog/tooltip assets | Uneven surface tint, shadows and fallback coverage | Shared native slice geometry, luminous rims, hollow shadows and opaque fallbacks; medium |

**Metrics**: 6 dominant findings; 5 background roles and button states across
2 palettes; 32 generated Plasma assets; 10 updated decoration scales.
**Estimated risk**: medium, because compositor behavior needs a live session.
**Tokens generated**: native SVG values from `PALETTES` and the role-specific
radii/depths in `tools/build-glass.py`; no competing CSS token system.

Reference contracts:

- [KDE Plasma theme structure, blur settings and cache versions](https://develop.kde.org/docs/plasma/theme/theme-details/)
- [KDE background SVG slices, masks and shadows](https://develop.kde.org/docs/plasma/theme/background-svg/)
- [Aurorae masks and transparent decoration centers](https://develop.kde.org/docs/plasma/aurorae/)
- [Kvantum configuration and blur-mask radius limits](https://github.com/tsujan/Kvantum/blob/master/Kvantum/doc/Theme-Config)
