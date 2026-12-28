import QtQuick 2.0

Item {
    id: unit
    width: 768; height: 1024
    property int safeX: 0
    property int safeY: 0
    property int safeWidth: 0
    property int safeHeight: 0
    property int touchY: 0
    property int layoutState: 0
    property int nativeReady: 0
    property int activeTest: 0
    property int resultA: 0
    property int resultB: 0
    property int accepted: 0
    property int cleanup: 0
    property int pixelW: 0
    property int pixelH: 0
    property int granted: 0
    property int returned: 0
    property int frame: 0
    property int choice: 2
    property int seen: 0
    property bool confirm: false
    property bool running: activeTest!==0
    property bool ready: nativeReady===1 && (layoutState===3 || layoutState===4)
    property color ink: "#f0f7fc"
    property color muted: "#a9c2d4"
    property color accent: "#73ebcc"
    property color amber: "#ffc06d"
    property int above: layoutState===3 && touchY>safeY && touchY<safeY+safeHeight-100 ? touchY-safeY : 0
    signal fullScreenAsked()
    signal testAsked(int mode)
    signal cancelAsked()
    onLayoutStateChanged: {
        confirm=false
        if(layoutState!==3 && layoutState!==4 && activeTest!==0) cancelAsked()
    }
    function run() {
        if(!confirm || !ready || running) return
        confirm=false
        if(choice===1) seen=0
        testAsked(choice)
    }
    function phaseText(code) {
        if(code===0) return "Ej kört"
        if(code===1) return "Pågår"
        if(code===2) return "Klart"
        if(code===3) return "Avbrutet"
        return ["","Timerfel","Medie-API saknas","Bilddata nekad","Bild saknas","Ljudkälla nekad",
                "Inget ljudbesked","Grafik-API saknas","Ytan nekad","Annan storlek","Avvikande API","Ljudkälla förlorad"][-code] || "Fel"
    }
    property string reportA: "A    "+(activeTest===1 && !granted?"Inväntar ljudkälla":phaseText(resultA))+
                             (granted?"   ·   Ljud beviljat   ·   "+accepted+"/2 skickade":"")+
                             (returned<0?"   ·   Kontrollera ljud":cleanup<0?"   ·   Rensa media":"")
    property string dims: pixelW>0 && pixelH>0?pixelW+" × "+pixelH:""
    property string reportB: "B    "+(resultB===2?"Ytan öppnades":phaseText(resultB))+(dims?"   ·   "+dims:"")
    Rectangle {
        id: panel
        x: safeX; y: safeY+above
        width: safeWidth>0?safeWidth:unit.width
        height: safeHeight>0?safeHeight-above:unit.height
        color: "#09141f"; clip: true
        property bool small: height<580
        Image { x: 20; y: 12; width: 55; height: 55; source: "../icon.png" }
        Text { x: 88; y: 11; text: "Pontus Maps"; color: ink; font.bold: true; font.pixelSize: 26 }
        Text { x: 88; y: 44; text: "IHU 3.0    /    0.1.1    /    PARKERAT TEST"; color: muted; font.pixelSize: 15 }
        Rectangle {
            visible: layoutState===3; x: panel.width-335; y: 12; width: 138; height: 56; radius: 9; color: "#1d384b"
            Text { anchors.centerIn: parent; text: "Helskärm"; font.pixelSize: 19; color: ink }
            MouseArea { anchors.fill: parent; onClicked: unit.fullScreenAsked() }
        }
        Rectangle {
            x: panel.width-186; y: 12; width: 166; height: 56; radius: 9
            color: running?amber:ready?accent:muted
            Text { anchors.centerIn: parent; font.pixelSize: 21; font.bold: true; color: "#071820"
                text: running?(activeTest===1 && granted?"Stoppa  "+(8-Math.floor(frame/10))+" s":"Stoppa"):ready?(choice===1?"Kör A":"Kör B"):"Väntar" }
            MouseArea { anchors.fill: parent; enabled: ready || running
                onClicked: { if(running) unit.cancelAsked(); else confirm=true } }
        }
        Row {
            x: 20; y: 84; spacing: 10
            Repeater {
                model: 2
                Rectangle {
                    width: (panel.width-50)/2; height: 56; radius: 8
                    color: choice===index+1?"#1b4750":"#142635"
                    Text { anchors.centerIn: parent; text: index?"B    Andra bildytan":"A    Egen mediakälla"
                        color: choice===index+1?accent:muted; font.pixelSize: 21; font.bold: true }
                    MouseArea { anchors.fill: parent; enabled: !running; onClicked: choice=index+1 }
                }
            }
        }
        Rectangle {
            id: stage
            x: 20; y: 154; width: panel.width-40; height: panel.small?145:Math.min(338,panel.height-485)
            color: "#122433"; radius: 12
            Item {
                id: scene
                width: stage.height; height: stage.height
                visible: choice===2
                Rectangle {
                    anchors.centerIn: parent; width: stage.height-26; height: width*0.75
                    radius: 8; color: "#09141f"
                    border.color: resultB<0?amber:accent; border.width: 2
                    Text { anchors.centerIn: parent; color: parent.border.color; font.bold: true
                        font.pixelSize: panel.small?15:31
                        text: dims || (resultB<0?"Ingen storlek":activeTest===2?"Läser…":"– × –") }
                    Text { visible: !panel.small; anchors.horizontalCenter: parent.horizontalCenter
                        y: parent.height-45; color: muted; font.pixelSize: 16; text: "BILDYTA 2   /   PIXLAR" }
                }
            }
            Item {
                id: art
                visible: choice===1; height: stage.height; width: height
                Image { anchors.centerIn: parent; width: Math.min(256,stage.height-20); height: width
                    source: accepted===2 && activeTest===1?"../orange.png":"../blue.png"; smooth: true }
            }
            Column {
                x: (choice===1?art.width:scene.width)+12; y: panel.small?12:25
                width: parent.width-x-12; spacing: panel.small?6:15
                Text { color: accent; font.pixelSize: 16; font.bold: true; text: choice===1?"NU SPELAS":"BILDYTA 2" }
                Text { color: ink; font.pixelSize: panel.small?21:24; font.bold: true; text: choice===1?"Nu spelas":"640 × 480" }
                Text { width: parent.width; color: ink; font.pixelSize: panel.small?17:19; wrapMode: Text.Wrap
                    text: choice===1?"När ljudet beviljats, titta mellan mätarna efter A1 och A2, blå 1 och orange 2.":"Testet öppnar den andra bildytan, läser storleken och stänger den. Ingen karta visas." }
                Text { visible: !panel.small; width: parent.width; color: muted; font.pixelSize: 17; wrapMode: Text.Wrap
                    text: choice===1?"Ljudet kan pausas. Välj din vanliga källa igen efteråt. Att en bild skickats betyder inte att den syntes.":"640 × 480 är den förväntade storleken. Även om den stämmer kan bilen välja att dölja ytan utan Navigation+." }
            }
        }
        Column {
            x: 20; y: stage.y+stage.height+12; spacing: panel.small?5:12
            Text { color: ink; font.pixelSize: panel.small?17:20; text: unit.reportA }
            Text { color: ink; font.pixelSize: panel.small?17:20; text: unit.reportB }
            Text { visible: !panel.small; color: muted; font.pixelSize: 18; text: "Vad syntes mellan mätarna under A?" }
            Row {
                visible: !panel.small; spacing: 8
                Repeater {
                    model: 4
                    Rectangle {
                        width: (panel.width-64)/4; height: 55; radius: 8; color: seen===index+1?"#1e5154":"#1c3244"
                        Text { anchors.centerIn: parent; text: ["Inget","Bara text","En bild","Båda bilderna"][index]
                            color: seen===index+1?accent:muted; font.pixelSize: 18 }
                        MouseArea { anchors.fill: parent; enabled: !running && resultA!==0; onClicked: seen=index+1 }
                    }
                }
            }
            Text { visible: !panel.small; width: panel.width-40; color: muted; font.pixelSize: 17; wrapMode: Text.Wrap
                text: "Testdata, ingen vägledning. Valet sparas bara medan appen är öppen. Ta ett foto av båda resultaten efter testen." }
        }
        Rectangle {
            anchors.fill: parent; visible: confirm; color: "#0c1e2b"
            MouseArea { anchors.fill: parent }
            Column {
                width: parent.width-84; anchors.centerIn: parent; spacing: 20
                Text { font.pixelSize: 30; font.bold: true; color: ink; text: "Står bilen parkerad?" }
                Text { width: parent.width; font.pixelSize: 21; color: muted; wrapMode: Text.Wrap
                    text: choice===1?"Appen ber om ljudkällan och skickar testdata i åtta sekunder om den beviljas. Musiken kan pausas. Ingen rörelsekontroll.":"Appen försöker öppna och mäta den andra bildytan. Ingen bild ritas. Kör bara stillastående. Avbryt vid oväntad visning." }
                Row {
                    spacing: 16
                    Repeater {
                        model: 2
                        Rectangle {
                            width: (panel.width-100)/2; height: 66; radius: 9; color: index?accent:"#20384b"
                            Text { anchors.centerIn: parent; font.pixelSize: 20; color: index?"#081923":ink; text: index?"Parkerad, kör test":"Avbryt" }
                            MouseArea { anchors.fill: parent; onClicked: { if(index) unit.run(); else confirm=false } }
                        }
                    }
                }
            }
        }
    }
}
