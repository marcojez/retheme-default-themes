// The lamps of the film's computer: with each stage of Plasma's start more of them are on.
import QtQuick

Rectangle {
    id: root
    color: "#dcd6c8"

    property int stage // Plasma counts from 1 to 6
    readonly property real unit: Math.max(3, Math.round(Math.min(width, height) / 200))

    Column {
        anchors.centerIn: parent
        spacing: root.unit * 9

        Rectangle { // sheet metal around a black pane
            anchors.horizontalCenter: parent.horizontalCenter
            width: pane.width + root.unit * 12
            height: pane.height + root.unit * 12
            radius: root.unit * 4
            border.width: Math.max(1, root.unit / 3)
            border.color: "#3a3e41"
            gradient: Gradient {
                GradientStop { position: 0; color: "#868b8e" }
                GradientStop { position: 0.12; color: "#666c70" }
                GradientStop { position: 1; color: "#565b5f" }
            }

            Rectangle {
                id: pane
                anchors.centerIn: parent
                width: lamps.width + root.unit * 8
                height: lamps.height + root.unit * 8
                radius: root.unit
                color: "#121111"

                Grid {
                    id: lamps
                    anchors.centerIn: parent
                    columns: 24
                    spacing: root.unit

                    Repeater {
                        model: 24 * 7
                        Rectangle {
                            id: lamp
                            required property int index
                            readonly property int turn: (index * 37 + Math.floor(index / 24) * 11) % 100 // when it is this one's
                            readonly property bool on: turn < root.stage * 13
                            width: root.unit * 3
                            height: width
                            radius: width / 2
                            color: on ? (turn % 4 ? "#ff4030" : "#ffd23c") : "#4a4643"
                            antialiasing: true
                            Behavior on color {
                                ColorAnimation { duration: 160 }
                            }
                            Rectangle {
                                x: lamp.width * 0.2
                                y: x
                                width: lamp.width * 0.3
                                height: width
                                radius: width / 2
                                color: "#ffffff"
                                opacity: lamp.on ? 0.55 : 0.15
                            }
                        }
                    }
                }
            }
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.stage < 6 ? "LOGON" : "GREETINGS PROFESSOR FALKEN."
            textFormat: Text.PlainText
            color: "#4a4e51"
            font.family: "Retheme Beam"
            font.pixelSize: 16 * Math.max(1, Math.round(root.unit * 5 / 16))
        }
    }
}
