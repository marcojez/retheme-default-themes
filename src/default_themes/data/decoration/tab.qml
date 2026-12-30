// A window whose title is in a tab at its top left, as wide as the text and the buttons; the desktop shows
// beside it. Takes the place of main.qml. Look.qml has the theme's sizes and colours. Written by retheme (MIT licence).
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

    alpha: true
    Component.onCompleted: {
        borders.left = borders.right = theme.side;
        borders.bottom = theme.bottom;
        borders.top = maximizedBorders.top = theme.top;
        extendedBorders.left = extendedBorders.right = extendedBorders.bottom = 3;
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

    KSvg.FrameSvgItem {
        x: root.full ? -theme.side : 0
        width: root.width - 2 * x
        height: Math.max(root.height + (root.full ? theme.bottom : 0), theme.top + theme.bottom)
        smooth: false
        imagePath: root.picture("decoration")
        prefix: root.shade ? "decoration-inactive" : "decoration"
    }

    Item {
        id: tab
        readonly property int most: root.width - 2 * theme.tabSide - left.width - right.width - 2 * theme.textGap
        width: 2 * theme.tabSide + left.width + label.width + right.width
        height: theme.tabHeight
        Component.onCompleted: decoration.installTitleItem(tab)

        KSvg.FrameSvgItem {
            anchors.fill: parent
            smooth: false
            imagePath: root.picture("tab")
            prefix: root.shade ? "inactive" : "active"
        }
        Item {
            x: theme.tabSide
            y: theme.above
            width: parent.width - 2 * theme.tabSide
            height: theme.title

            TitleButtons {
                id: left
                frame: root
                buttons: options.titleButtonsLeft
            }
            Item {
                id: label
                x: left.width
                width: caption.width + 2 * theme.textGap
                height: parent.height

                Text {
                    id: caption
                    x: theme.textGap
                    width: Math.max(Math.min(Math.ceil(implicitWidth), tab.most), 0)
                    y: letters.above(caption, parent.height)
                    text: decoration.client.caption
                    textFormat: Text.PlainText
                    font: options.titleFont
                    color: theme.text[root.shade]
                    elide: Text.ElideRight
                    renderType: Text.NativeRendering
                }
            }
            TitleButtons {
                id: right
                frame: root
                x: label.x + label.width
                buttons: options.titleButtonsRight
            }
        }
    }
}
