# Activate Omarchy

A parody of Windows' "Activate Windows" watermark for [Omarchy](https://omarchy.org).

It sits in the bottom-right corner of the wallpaper layer — above the
background, below every window — and follows the current Omarchy theme live.
Click-through: it never takes focus or a click.

![Activate Omarchy](screenshot.png)

## Requirements

- `python-gobject`, `gtk4`, `gtk4-layer-shell`, `python-cairo`
- A Wayland compositor with `wlr-layer-shell` (Hyprland on Omarchy)

## Install

```sh
ln -sf "$PWD/activate-omarchy.py" ~/.local/bin/activate-omarchy
```

Then add to `~/.config/hypr/autostart.lua`:

```lua
o.exec_on_start(os.getenv("HOME") .. "/.local/bin/activate-omarchy")
```

Or run it by hand:

```sh
~/.local/bin/activate-omarchy
```

## Notes

- Text is drawn in [Selawik](https://github.com/microsoft/Selawik), Microsoft's
  metric-compatible stand-in for Segoe UI. The copies in `fonts/` are
  registered for this process only (via `FcConfigAppFontAddDir`), so your
  system font config is untouched.
- Colours come from `~/.local/state/omarchy/current/theme/colors.toml`:
  foreground for the ink, background for the halo. A theme switch is picked up
  without a restart.
- No window frame, no input region, no exclusive zone.
