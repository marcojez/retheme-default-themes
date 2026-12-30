// The box at the left end of the title bar that had the window's menu before there were icons in its place. Two clicks
// close the window; so the menu waits until a second one can no longer follow.
import QtQuick

TitleButton {
    id: box

    picture: "menu"
    acceptedButtons: Qt.LeftButton | Qt.RightButton
    onUsed: mouseButton => {
        if (mouseButton === Qt.RightButton)
            decoration.requestShowWindowMenu();
        else
            wait.start();
    }
    onUsedTwice: {
        wait.stop();
        decoration.requestClose();
    }

    Timer {
        id: wait
        interval: Math.min(Application.styleHints.mouseDoubleClickInterval, 400)
        onTriggered: decoration.requestShowWindowMenu()
    }
}
