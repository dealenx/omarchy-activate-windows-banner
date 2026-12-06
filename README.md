# Activate Omarchy

I've decided to help Windows users transition to Omarchy more comfortably —
so that everything feels familiar!

A parody of Windows' "Activate Windows" watermark: the same faint text in the
bottom-right corner of the wallpaper, that never covers a window and never
takes a click. It says **Activate Omarchy**, follows the current Omarchy theme
live, and is drawn in Selawik, Microsoft's metric-compatible stand-in for
Segoe UI.

![Activate Omarchy](screenshot.png)

## Install

```sh
omarchy plugin add https://github.com/dealenx/omarchy-activate-windows-banner.git --enable
```

Or copy the folder into `~/.config/omarchy/plugins/` yourself and enable it:

```sh
omarchy plugin enable io.github.dealenx.activate-omarchy
```

## Remove

```sh
omarchy plugin remove io.github.dealenx.activate-omarchy
```

## How it works

A `service` plugin: one click-through layer-shell surface per monitor on the
`Bottom` layer, so it sits above the wallpaper and below every window, with an
empty input region. The ink is the theme's `foreground` (at 0.62 opacity on a
light theme, 0.5 on a dark one) and the halo is the opposite shade, so the
watermark keeps its shape over a photo wallpaper. A theme switch re-renders it
without a restart.

- Font: Selawik Light (`fonts/selawkl.ttf`), SIL OFL, bundled since Omarchy
  does not ship Segoe UI.
- Text scale follows `[font] base-size`, so `omarchy display text size` moves
  the watermark with the rest of the desktop.

The [original announcement](https://x.com/dealenxdev/status/2129511727054106791).

Made for the [Omarchy](https://omarchy.org) shell.
