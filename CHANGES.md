# WhiteSur Liquid 6.3.0

- Added coordinated light and dark glass panels, popovers, widget backgrounds,
  tooltips and controls, with bright rims and hollow ambient/contact shadows.
- Added rounded blur masks and solid/opaque fallbacks to every glass background.
- Restored the complete light Kvantum configuration and matched both variants'
  SVG translucency, palettes, popup blur masks and content backgrounds.
- Updated all ten Aurorae scale variants to SVG 1.1 opacity attributes. Kept the
  client area transparent to avoid doubling the application's glass tint.
- Fixed Plasma IDs, dark global-theme references, missing cursor/icon references,
  and an inherited broken SVG reference. Bumped theme versions to refresh caches.
- Installed discoverable Kvantum theme directories. Added `--liquid` and
  `--destdir` installation options and fixed installation with sharp/opaque
  WhiteSur decorations alongside Liquid.
- Added native Qt rendering checks, staged installation tests, reproducible
  Plasma asset generation and a light/dark preview.
