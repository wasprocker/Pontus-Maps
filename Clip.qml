import QtQuick 2.0
import QtMultimedia 5.0

Video {
    source: "../screen.mp4"
    muted: true
    autoPlay: true
    fillMode: VideoOutput.PreserveAspectFit
    property int progressMs: position
    property bool fault: error!==0
}
