<img src="https://github.com/vinceliuice/Sierra-gtk-theme/blob/imgs/logo.png" alt="Logo" align="right" /> WhiteSur KDE Theme
======

WhiteSur is a macOS-inspired theme for KDE Plasma. The **WhiteSur Liquid** variants add frosted glass panels, popovers, controls and window decorations in light and dark modes.

In this repository you'll find:

- Aurorae Theme
- Kvantum Theme
- Wallpaper Theme
- Plasma Color Scheme
- Plasma Desktop Theme
- Plasma Global Theme

## Installation

```sh
./install.sh
```

To install only the glass variants:

```sh
./install.sh --liquid
```

Choose **WhiteSur Liquid** or **WhiteSur Liquid Dark** in System Settings → Colors & Themes → Global Theme. In Kvantum Manager, select **WhiteSurLiquid** or **WhiteSurLiquidDark**, then reopen Qt applications. Enable **Blur** in Desktop Effects. For floating glass panels, choose a floating panel with a translucent background in Plasma's panel settings.

The installer copies the theme files; it does not switch your running desktop or select your Kvantum theme. [Glass design, compatibility and development notes](docs/GLASS.md).

install sharp aurorae windows manager theme:

```sh
./install.sh --window sharp
```

install opaque theme version:

```sh
./install.sh --window opaque
```

## Recommendations

- For better looking please use this pack with [Kvantum engine](https://github.com/tsujan/Kvantum/blob/master/Kvantum/INSTALL.md#distributions).

  Run `kvantummanager` to choose and apply **WhiteSur** (or any other WhiteSur) theme.

- Install [WhiteSur icon theme](https://github.com/vinceliuice/WhiteSur-icon-theme) for a more consistent and beautiful experience.

- Install [WhiteSur cursors theme](https://github.com/vinceliuice/WhiteSur-cursors) for a more consistent and beautiful experience.

## Donate

If you like my project, you can donate at:

<span class="paypal"><a href="https://www.paypal.me/vinceliuice" title="Donate to this project using Paypal"><img src="https://www.paypalobjects.com/webstatic/mktg/Logo/pp-logo-100px.png" alt="PayPal donate button" /></a></span>

## License

GNU GPL v3

## preview

Liquid light and dark (Qt-rendered assets with simulated backdrop blur):

![Liquid light and dark](preview-liquid.png)

Original WhiteSur:

![light](preview.png)
![dark](preview-dark.png)
