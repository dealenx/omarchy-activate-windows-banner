#!/usr/bin/env python3
"""Windows' "Activate Windows" watermark, but it says Omarchy.

A click-through layer-shell overlay in the bottom-right corner, on the
wallpaper's layer so it never covers a window, barely there, in the colour
the current theme calls for. Start it at login from hypr/autostart.lua:

    o.exec_on_start(os.getenv("HOME") .. "/.local/bin/activate-omarchy")

Needs python-gobject, gtk4, gtk4-layer-shell, python-cairo.
"""
import ctypes
import os
import re
import sys

import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Gtk4LayerShell as LayerShell

# libwayland must come after gtk4-layer-shell, which the Python bindings
# don't control, so re-exec with it preloaded once.
PRELOAD = "/usr/lib/libgtk4-layer-shell.so.0"
if "libgtk4-layer-shell" not in os.environ.get("LD_PRELOAD", ""):
    if os.path.isfile(PRELOAD):
        os.environ["LD_PRELOAD"] = PRELOAD
        os.execv(sys.executable, [sys.executable, __file__, *sys.argv[1:]])
    sys.exit("gtk4-layer-shell is not installed")

# Selawik is Microsoft's metric-compatible stand-in for Segoe UI, the font in
# the real watermark. Register the copies next to this script for this process
# only, so the desktop's font config stays untouched.
FONTS = os.path.join(os.path.dirname(os.path.realpath(__file__)), "fonts")
if os.path.isdir(FONTS):
    _fc = ctypes.CDLL("libfontconfig.so.1")
    _fc.FcConfigGetCurrent.restype = ctypes.c_void_p
    _fc.FcConfigAppFontAddDir(ctypes.c_void_p(_fc.FcConfigGetCurrent()),
                              FONTS.encode())

STATE_DIR = os.path.expanduser("~/.local/state/omarchy/current")
THEME_DIR = os.path.join(STATE_DIR, "theme")
COLORS = os.path.join(THEME_DIR, "colors.toml")


def colors():
    """The theme's background and foreground, falling back to dark."""
    try:
        with open(COLORS, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        text = ""

    # Theme files quote colors, leave them bare, or end them with a comment.
    def get(key, default):
        m = re.search(rf'^{key}\s*=\s*"?(#?[0-9a-fA-F]{{3,8}})', text, re.M)
        return m.group(1).lstrip("#") if m else default

    def parts(h):
        h = "".join(c * 2 for c in h) if len(h) == 3 else h
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    return parts(get("background", "000000")), parts(get("foreground", "ffffff"))


def rgba(h, alpha):
    return f"rgba({h[0]}, {h[1]}, {h[2]}, {alpha})"


def css():
    background, foreground = colors()
    # Ink in the theme's own foreground, with a halo in the opposite shade so
    # it reads over any wallpaper: a light theme's black over a bright photo
    # needs the white outline to hold its shape.
    light = sum(background) / 3 > 127
    ink, halo = (0.62, (255, 255, 255)) if light else (0.5, (0, 0, 0))
    return f"""
        window {{ background-color: transparent; }}
        label {{ color: {rgba(foreground, ink)};
                 font-family: "Selawik", "Segoe UI", "Noto Sans", sans-serif;
                 text-shadow: 0 1px 3px {rgba(halo, 0.85)}; }}
        #title {{ font-size: 32px; }}
        #subtitle {{ font-size: 20px; }}
    """


class Banner(Gtk.Window):
    def __init__(self, app, monitor):
        super().__init__(application=app)
        LayerShell.init_for_window(self)
        LayerShell.set_monitor(self, monitor)
        LayerShell.set_layer(self, LayerShell.Layer.BOTTOM)
        for edge, margin in ((LayerShell.Edge.BOTTOM, 80),
                             (LayerShell.Edge.RIGHT, 64)):
            LayerShell.set_anchor(self, edge, True)
            LayerShell.set_margin(self, edge, margin)
        LayerShell.set_exclusive_zone(self, 0)
        LayerShell.set_keyboard_mode(self, LayerShell.KeyboardMode.NONE)
        LayerShell.set_namespace(self, "omarchy-activation")

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        for name, text in (("title", "Activate Omarchy"),
                           ("subtitle", "Go to Settings to activate Omarchy.")):
            label = Gtk.Label(label=text, xalign=0)
            label.set_name(name)
            box.append(label)
        self.set_child(box)

        self.provider = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), self.provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.provider.load_from_string(css())

        self.connect("realize", self._click_through)

    def _click_through(self, _window):
        self.get_surface().set_input_region(cairo.Region())

    def reload(self):
        self.provider.load_from_string(css())


def main():
    app = Gtk.Application(application_id="dev.omarchy.ActivateOmarchy")
    banners = []

    def sync_monitors():
        # Hyprland adds and removes monitors at run time, and a banner is
        # bound to one monitor, so rebuild the set whenever it changes.
        for banner in banners:
            banner.destroy()
        banners.clear()
        monitors = Gdk.Display.get_default().get_monitors()
        for i in range(monitors.get_n_items()):
            banners.append(Banner(app, monitors.get_item(i)))
            banners[-1].present()

    def activate(_app):
        sync_monitors()
        Gdk.Display.get_default().get_monitors().connect(
            "items-changed", lambda *_: sync_monitors())

        # A theme switch replaces files inside the theme directory. The monitor
        # must stay referenced, or the watch is dropped with the local.
        app.watcher = Gio.File.new_for_path(STATE_DIR).monitor_directory(
            Gio.FileMonitorFlags.NONE, None)
        app.watcher.connect("changed", lambda *_: GLib.timeout_add(
            300, lambda: [b.reload() for b in banners] and False))

    app.connect("activate", activate)
    return app.run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
