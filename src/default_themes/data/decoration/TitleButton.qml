// One button of the title bar: a picture for each of its states. KWin's own DecorationButton
// also acts if the pointer has left it by the time the mouse button is released; this one
// does not.
import QtQuick
import org.kde.ksvg 1.0 as KSvg

Item {
    id: button

    required property var frame
    required property string picture
    property bool shown: true
    property bool on: false
    property int wide: theme.buttonWidth
    property alias acceptedButtons: mouse.acceptedButtons

    readonly property string look: !enabled ? "deactivated"
                                   : mouse.pressed || on ? "pressed"
                                   : mouse.containsMouse ? "hover" : ""

    signal used(int mouseButton)
    signal usedTwice

    visible: shown
    width: shown ? wide : 0
    height: theme.title

    Look {
        id: theme
    }
    KSvg.FrameSvgItem {
        y: theme.buttonTop
        width: parent.width
        height: theme.buttonHeight
        smooth: false
        imagePath: button.frame.picture(button.picture)
        prefix: decoration.client.active ? button.look || "active"
                                         : button.look ? button.look + "-inactive" : "inactive"
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        onClicked: event => {
            if (event.x >= 0 && event.x < width && event.y >= 0 && event.y < height)
                button.used(event.button);
        }
        onDoubleClicked: button.usedTwice()
    }
}
