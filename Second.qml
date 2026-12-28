import QtQuick 2.0
Rectangle {
    id: view
    property int wideId: 0
    property int wideSeq: 0
    property bool wide: wideSeq!==0
    width: wide?640:256; height: wide?480:156
    color: "#081b2a"; radius: wide?0:9
    border.width: wide?0:3; border.color: "#64ead4"
    Item {
        visible: !view.wide
        Image { x: 8; y: 8; width: 140; height: 140; source: "../step1.png" }
        Text { x: 164; y: 38; text: "B"; color: "#64ead4"; font.bold: true; font.pixelSize: 38 }
        Text { x: 164; y: 92; text: "TEST"; color: "white"; font.pixelSize: 21 }
    }
    Rectangle {
        anchors.fill: parent; visible: wideSeq<0; color: "#091e30"
        border.width: 4; border.color: "#63efcc"
        Rectangle {
            x: 0; y: 40; width: 640; height: 384; color: "#123750"
            border.width: 4; border.color: "#ffbf66"
            Rectangle { x: 88; y: 8; width: 464; height: 368; color: "transparent"; border.width: 2; border.color: "#9bc5de" }
            Repeater {
                model: 4
                Text { x: index%2?573:20; y: index<2?20:316; color: "#ffbf66"; font.pixelSize: 37; font.bold: true; text: index+1 }
            }
            Text { anchors.centerIn: parent; horizontalAlignment: Text.AlignHCenter; color: "white"; font.pixelSize: 33; font.bold: true; text: "PONTUS MAPS\nTEST    640 × 384" }
        }
        Text { y: 437; anchors.horizontalCenter: parent.horizontalCenter; font.pixelSize: 21; color: "#63efcc"; text: "640 × 480" }
    }
    Image {
        x: 0; y: 40; width: 640; height: 384; cache: false; asynchronous: false
        source: wideSeq>0?"file:///Temp/PMX"+wideId+"/wide"+wideSeq+".bmp":""
    }
}