// A window frame whose title lies on a box of its own, with the title bar's pattern on both sides.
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

    alpha: false
    Component.onCompleted: {
        borders.left = borders.right = theme.side;
        borders.bottom = theme.bottom;
        borders.top = theme.top;
        maximizedBorders.top = theme.title + theme.below;
    }

    Look {
        id: theme
    }
    DecorationOptions {
        id: options
        deco: decoration
    }

    // Pictures are not smoothed: those of open windows are only enlarged if the scale changes.
    // Of a maximised window's frame only the title bar is on the screen.
    KSvg.FrameSvgItem {
        x: root.full ? -theme.side : 0
        y: root.full ? -theme.above : 0
        width: root.width - 2 * x
        height: Math.max(root.height - y + (root.full ? theme.bottom : 0), theme.top + theme.bottom)
        smooth: false
        imagePath: root.picture("decoration")
        prefix: root.shade ? "decoration-inactive" : "decoration"
    }

    Item {
        id: handle
        width: root.width
        height: root.full ? root.maximizedBorders.top : root.borders.top
        Component.onCompleted: decoration.installTitleItem(handle)
    }

    Item {
        id: bar
        x: root.full ? 0 : theme.inset
        y: root.full ? 0 : theme.above
        width: root.width - 2 * x
        height: theme.title

        readonly property int edge: root.full ? Math.max(theme.buttonSide, 0)
                                              : theme.side + theme.buttonSide - theme.inset

        Rectangle { // over the frame's own pale lines
            anchors.fill: parent
            color: theme.paper[root.shade]
        }
        KSvg.FrameSvgItem {
            anchors.fill: parent
            smooth: false
            imagePath: root.picture("lines")
            prefix: root.shade ? "inactive" : "active"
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
            color: theme.paper[root.shade]

            Text {
                id: caption
                x: theme.textGap
                width: Math.max(parent.width - 2 * theme.textGap, 0)
                height: parent.height
                text: decoration.client.caption
                textFormat: Text.PlainText
                font: options.titleFont
                color: theme.text[root.shade]
                elide: Text.ElideRight
                verticalAlignment: Text.AlignVCenter
                renderType: Text.NativeRendering
            }
        }
    }
}
