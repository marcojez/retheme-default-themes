// A window frame. Its title can lie on a box of its own, with a pattern on both sides.
// Look.qml has the theme's sizes and colours. Written by retheme (MIT licence).
import QtQuick
import org.kde.ksvg 1.0 as KSvg
import org.kde.kwin.decoration

Decoration {
    id: root

    readonly property bool full: decoration.client.maximized
    // which of two colours
    readonly property int shade: decoration.client.active ? 0 : 1

    function picture(name) {
        const url = Qt.resolvedUrl("../pictures/" + name + ".svg").toString();
        return decodeURIComponent(url.replace("file://", ""));
    }

    alpha: theme.clear // the desktop shows at round corners, or through a shadow
    Component.onCompleted: {
        borders.left = borders.right = theme.side;
        borders.bottom = theme.bottom;
        borders.top = theme.top;
        maximizedBorders.top = theme.title + theme.below;
        padding.left = padding.right = padding.top = padding.bottom = theme.pad;
    }

    Look {
        id: theme
    }
    Letters {
        id: letters
        font: options.titleFont
    }
    DecorationOptions {
        id: options
        deco: decoration
    }

    // Pictures are not smoothed: those of open windows are only enlarged if the scale changes.
    // Of a maximised window's frame only the title bar is on the screen.
    KSvg.FrameSvgItem {
        visible: !(root.full && theme.clear)
        x: root.full ? -theme.side : 0
        y: root.full ? -theme.above : 0
        width: root.width - 2 * x
        height: Math.max(root.height - y + (root.full ? theme.bottom : 0), theme.top + theme.bottom + 2 * theme.pad)
        smooth: false
        imagePath: root.picture("decoration")
        prefix: root.shade ? "decoration-inactive" : "decoration"
    }
    KSvg.FrameSvgItem { // one without corners and shadow
        visible: root.full && theme.clear
        width: root.width
        height: root.maximizedBorders.top
        smooth: false
        imagePath: root.picture("decoration")
        prefix: root.shade ? "decoration-maximized-inactive" : "decoration-maximized"
    }

    Item {
        id: handle
        x: root.full ? 0 : theme.pad
        y: x
        width: root.width - 2 * x
        height: root.full ? root.maximizedBorders.top : root.borders.top
        Component.onCompleted: decoration.installTitleItem(handle)
    }

    Item {
        id: bar
        x: root.full ? 0 : theme.pad + theme.inset
        y: root.full ? 0 : theme.pad + theme.above
        width: root.width - 2 * x
        height: theme.title

        readonly property int edge: root.full ? Math.max(theme.buttonSide, 0)
                                              : theme.side + theme.buttonSide - theme.inset

        Loader {
            anchors.fill: parent
            active: theme.lined
            sourceComponent: Rectangle { // over the frame's own pale lines
                color: theme.paper[root.shade]
                KSvg.FrameSvgItem {
                    anchors.fill: parent
                    smooth: false
                    imagePath: root.picture("lines")
                    prefix: root.shade ? "inactive" : "active"
                }
            }
        }

        TitleButtons {
            id: left
            frame: root
            x: bar.edge
            buttons: options.titleButtonsLeft
        }
        TitleButtons {
            id: right
            frame: root
            x: bar.width - bar.edge - width
            buttons: options.titleButtonsRight
        }

        Rectangle {
            readonly property int from: left.x + left.width
            readonly property int to: Math.max(right.x, from)
            readonly property int middle: Math.round((bar.width - width) / 2)

            x: theme.centred ? Math.max(from, Math.min(middle, to - width)) : from
            width: Math.min(Math.ceil(caption.implicitWidth) + 2 * theme.textGap, to - from)
            height: bar.height
            visible: decoration.client.caption !== ""
            color: theme.boxed ? theme.paper[root.shade] : "transparent"

            Text {
                id: caption
                x: theme.textGap
                width: Math.max(parent.width - 2 * theme.textGap, 0)
                y: letters.above(caption, parent.height)
                text: decoration.client.caption
                textFormat: Text.PlainText
                font: options.titleFont
                color: theme.text[root.shade]
                elide: Text.ElideRight
                renderType: Text.NativeRendering
            }
        }
    }
}
