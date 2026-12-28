import QtQuick 2.0
import QtMultimedia 5.0

Item {
    id: clip
    property int step: 0
    property int progressMs: media.position
    property int fault: media.error
    property string urlText: ""
    property int sourceMode: 0
    property string detail: "S"+media.status+" P"+media.playbackState+
        " A"+(typeof media.availability==="undefined"?"?":media.availability)+
        " U"+(String(media.source).length>0?1:0)+" T"+step
    MediaPlayer {
        id: media
        muted: true
        autoPlay: false
    }
    VideoOutput {
        anchors.fill: parent
        source: media
        fillMode: VideoOutput.PreserveAspectFit
    }
    function openClip(url,mode) {
        sourceMode=mode
        urlText=String(url)
        step=1
        settle.restart()
    }
    function endClip() {
        settle.stop()
        startPlayback.stop()
        media.stop()
    }
    Timer {
        id: settle
        interval: 120
        onTriggered: {
            if(sourceMode===2 && urlText.indexOf("file:///")===0)
                media.source=urlText.substring(7)
            else if(sourceMode===3)
                media.source="../wide.mp4"
            else
                media.source=urlText
            step=2
            startPlayback.restart()
        }
    }
    Timer {
        id: startPlayback
        interval: 200
        onTriggered: {
            step=3
            media.play()
        }
    }
}
