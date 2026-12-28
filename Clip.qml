import QtQuick 2.0
import QtMultimedia 5.0

Video {
    muted: true
    autoPlay: false
    fillMode: VideoOutput.PreserveAspectFit
    function openClip(url) {
        source=url
        play()
    }
    function endClip() { stop() }
    property int progressMs: position
    property int fault: error
    property string detail: "S"+status+" P"+playbackState+" V"+(hasVideo?1:0)+" D"+(duration>0?1:0)
}
