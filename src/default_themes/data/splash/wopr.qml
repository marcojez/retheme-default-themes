// Noughts and crosses against oneself, one move for each stage of Plasma's start: a draw, as always.
import QtQuick

Rectangle {
    id: root
    color: "#05070f"

    property int stage // Plasma counts from 1 to 6
    readonly property var game: [4, 0, 2, 6, 3, 5, 1, 7, 8] // crosses begin
    readonly property int moves: Math.min(9, Math.round(stage * 1.5))
    readonly property real unit: Math.max(4, Math.round(Math.min(width, height) / 160))

    Column {
        anchors.centerIn: parent
        spacing: root.unit * 8

        Item {
            id: board
            anchors.horizontalCenter: parent.horizontalCenter
            width: root.unit * 66
            height: width

            Repeater { // a glow, and the lines on it
                model: 12
                Rectangle {
                    required property int index
                    readonly property bool upright: index % 2 == 0
                    readonly property int ring: Math.floor(index / 4)
                    readonly property real at: board.width / 3 * (1 + Math.floor(index / 2) % 2)
                    readonly property real thick: root.unit * [5, 2.4, 0.8][ring]
                    x: upright ? at - thick / 2 : 0
                    y: upright ? 0 : at - thick / 2
                    width: upright ? thick : board.width
                    height: upright ? board.height : thick
                    radius: thick / 2
                    color: ring < 2 ? "#2f66c4" : "#d9d9ed"
                    opacity: [0.18, 0.35, 1][ring]
                }
            }
            Repeater {
                model: 9
                Item {
                    id: move
                    required property int index
                    readonly property bool cross: index % 2 == 0
                    readonly property int place: root.game[index]
                    x: board.width / 3 * (place % 3)
                    y: board.height / 3 * Math.floor(place / 3)
                    width: board.width / 3
                    height: width
                    opacity: index < root.moves ? 1 : 0
                    Behavior on opacity {
                        NumberAnimation { duration: 180 }
                    }
                    Repeater {
                        model: move.cross ? 4 : 0
                        Rectangle {
                            required property int index
                            anchors.centerIn: parent
                            width: root.unit * 17
                            height: root.unit * (index < 2 ? 3 : 1)
                            radius: height / 2
                            rotation: index % 2 ? 45 : -45
                            color: "#fadb70"
                            opacity: index < 2 ? 0.25 : 1
                            antialiasing: true
                        }
                    }
                    Repeater {
                        model: move.cross ? 0 : 2
                        Rectangle {
                            required property int index
                            anchors.centerIn: parent
                            width: root.unit * (index ? 13 : 15)
                            height: width
                            radius: width / 2
                            color: "transparent"
                            border.width: root.unit * (index ? 1 : 3)
                            border.color: "#4ad2fe"
                            opacity: index ? 1 : 0.25
                            antialiasing: true
                        }
                    }
                }
            }
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.stage < 6 ? "NUMBER OF PLAYERS: ZERO" : "WINNER: NONE"
            textFormat: Text.PlainText
            color: root.stage < 6 ? "#8da3d6" : "#f6eaa8"
            font.family: "Retheme Beam"
            font.pixelSize: 16 * Math.max(1, Math.round(root.unit * 5 / 16))
        }
    }
}
