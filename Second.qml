import QtQuick 2.0
Rectangle {
    width: 256; height: 156; color: "#081b2a"; radius: 9
    border.width: 3; border.color: "#64ead4"
    Image { x: 8; y: 8; width: 140; height: 140; source: "../step1.png" }
    Text { x: 164; y: 38; text: "B"; color: "#64ead4"; font.bold: true; font.pixelSize: 38 }
    Text { x: 164; y: 92; text: "TEST"; color: "white"; font.pixelSize: 21 }
}
