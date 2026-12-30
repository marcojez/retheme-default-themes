// The buttons on one side of the title bar, as chosen in System Settings.
import QtQuick
import org.kde.kwin.decoration

ButtonGroup {
    id: group

    required property var frame

    height: theme.title
    spacing: theme.buttonGap
    explicitSpacer: 8

    Look {
        id: theme
    }

    closeButton: Component {
        TitleButton {
            frame: group.frame
            picture: "close"
            wide: theme.closeWidth
            enabled: decoration.client.closeable
            onUsed: decoration.requestClose()
        }
    }
    minimizeButton: Component {
        TitleButton {
            frame: group.frame
            picture: "minimize"
            enabled: decoration.client.minimizeable
            onUsed: decoration.requestMinimize()
        }
    }
    maximizeButton: Component {
        TitleButton {
            frame: group.frame
            picture: group.frame.full ? "restore" : "maximize"
            enabled: decoration.client.maximizeable
            acceptedButtons: Qt.LeftButton | Qt.RightButton | Qt.MiddleButton
            onUsed: mouseButton => decoration.requestToggleMaximization(mouseButton)
        }
    }
    allDesktopsButton: Component {
        TitleButton {
            frame: group.frame
            picture: "alldesktops"
            on: decoration.client.onAllDesktops
            onUsed: decoration.requestToggleOnAllDesktops()
        }
    }
    keepAboveButton: Component {
        TitleButton {
            frame: group.frame
            picture: "keepabove"
            on: decoration.client.keepAbove
            onUsed: decoration.requestToggleKeepAbove()
        }
    }
    keepBelowButton: Component {
        TitleButton {
            frame: group.frame
            picture: "keepbelow"
            on: decoration.client.keepBelow
            onUsed: decoration.requestToggleKeepBelow()
        }
    }
    shadeButton: Component {
        TitleButton {
            frame: group.frame
            picture: "shade"
            on: decoration.client.shaded
            onUsed: decoration.requestToggleShade()
        }
    }
    helpButton: Component {
        TitleButton {
            frame: group.frame
            picture: "help"
            shown: decoration.client.providesContextHelp
            onUsed: decoration.requestContextHelp()
        }
    }
    appMenuButton: Component {
        TitleButton {
            id: menu
            frame: group.frame
            picture: "appmenu"
            shown: decoration.client.hasApplicationMenu
            onUsed: {
                const at = menu.mapToItem(null, 0, 0);
                decoration.requestShowApplicationMenu(Qt.rect(at.x, at.y, menu.width, menu.height), 0);
            }
        }
    }
    menuButton: theme.menuBox ? box : icon
    Component {
        id: box
        MenuBox {
            frame: group.frame
        }
    }
    Component {
        id: icon
        Rectangle {
            width: theme.menuWidth
            height: theme.title
            color: theme.lined ? theme.paper[group.frame.shade] : "transparent"
            MenuButton {
                anchors.centerIn: parent
                width: 16
                height: 16
            }
        }
    }
}
