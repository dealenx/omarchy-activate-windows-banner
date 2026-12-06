import QtQuick
import QtQuick.Effects
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Commons as Commons

// The watermark. A service rather than an overlay because it is always on,
// like the background renderer: one window per screen, on the wallpaper's
// layer, so a window never covers it, with an empty input region so it never
// takes a click.
Item {
  id: root
  visible: false

  property var shell: null
  property var manifest: null

  // Selawik is Microsoft's metric-compatible stand-in for Segoe UI, the font
  // the real watermark draws in. Loaded from the plugin folder, so nothing is
  // installed system-wide.
  FontLoader { id: seguelike; source: "fonts/selawkl.ttf" }

  // A light theme's black text needs more opacity than a dark theme's white to
  // hold up over a bright wallpaper, and both get a halo in the opposite shade.
  readonly property bool lightTheme: (Commons.Color.background.r + Commons.Color.background.g + Commons.Color.background.b) / 3 > 0.5
  readonly property color ink: Util.alpha(Commons.Color.foreground, lightTheme ? 0.62 : 0.5)

  // The banner's own proportions, scaled with the desktop's text size.
  readonly property int titleSize: Math.round(Style.font.baseSize * 2.7)
  readonly property int subtitleSize: Math.round(Style.font.baseSize * 1.7)

  Variants {
    model: Quickshell.screens

    PanelWindow {
      required property var modelData

      screen: modelData
      visible: true
      color: "transparent"
      exclusionMode: ExclusionMode.Ignore
      WlrLayershell.namespace: "omarchy-activation"
      WlrLayershell.layer: WlrLayer.Bottom
      // Visual only: no keyboard focus, and an empty mask so clicks fall
      // through to the desktop under it.
      WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
      mask: Region {}

      anchors {
        bottom: true
        right: true
      }
      // qmllint disable unqualified unresolved-type
      margins {
        bottom: Style.space(80)
        right: Style.space(64)
      }
      // qmllint enable unqualified unresolved-type
      implicitWidth: column.implicitWidth
      implicitHeight: column.implicitHeight

      Column {
        id: column
        spacing: Math.round(Style.font.baseSize * 0.15)

        WatermarkText {
          text: "Activate Omarchy"
          size: root.titleSize
        }

        WatermarkText {
          text: "Go to Settings to activate Omarchy."
          size: root.subtitleSize
        }
      }

      component WatermarkText: Text {
        property int size: Style.font.body

        textFormat: Text.PlainText
        color: root.ink
        font.family: seguelike.name
        font.pixelSize: size
        layer.enabled: true
        layer.effect: MultiEffect {
          shadowEnabled: true
          shadowColor: root.lightTheme ? "#ffffff" : "#000000"
          shadowOpacity: 0.8
          shadowBlur: 0.35
          shadowVerticalOffset: 1
        }
      }
    }
  }
}
