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
    property int graphics: -2
    property int frame: 0
    property int choice: 1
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
        return ["","Timerfel","Mediegränssnitt saknas","Nekat","Bild saknas"][-code] || "Fel"
    }
    property string reportA: "A    "+phaseText(resultA)+(resultA!==0?"    ·    "+accepted+"/2 godkända":"")+
                             (cleanup<0?"    ·    Rensning misslyckades":"")
    property string reportB: "B    "+phaseText(resultB)+(graphics===-2?"":graphics===-1?"    ·    Grafikbibliotek saknas":"    ·    Grafikmask "+graphics+"/63")
    Rectangle {
        id: panel
        x: safeX; y: safeY+above
        width: safeWidth>0?safeWidth:unit.width
        height: safeHeight>0?safeHeight-above:unit.height
        color: "#09141f"; clip: true
        property bool small: height<580
        Image { x: 20; y: 12; width: 55; height: 55; source: "../icon.png" }
        Text { x: 88; y: 11; text: "Pontus Maps"; color: ink; font.bold: true; font.pixelSize: 26 }
        Text { x: 88; y: 44; text: "IHU 3.0    /    0.1.0    /    PARKERAT TEST"; color: muted; font.pixelSize: 15 }
        Rectangle {
            visible: layoutState===3; x: panel.width-335; y: 12; width: 138; height: 56; radius: 9; color: "#1d384b"
            Text { anchors.centerIn: parent; text: "Helskärm"; font.pixelSize: 19; color: ink }
            MouseArea { anchors.fill: parent; onClicked: unit.fullScreenAsked() }
        }
        Rectangle {
            x: panel.width-186; y: 12; width: 166; height: 56; radius: 9
            color: running?amber:ready?accent:muted
            Text { anchors.centerIn: parent; font.pixelSize: 21; font.bold: true; color: "#071820"
                text: running?"Stoppa  "+(8-Math.floor(frame/10))+" s":ready?(choice===1?"Kör A":"Kör B"):"Väntar" }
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
                    Text { anchors.centerIn: parent; text: index?"B    Kartvy":"A    Albumomslag"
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
                width: stage.height*4/3; height: stage.height; clip: true
                visible: choice===2
                Image { anchors.fill: parent; source: "../map.png"; smooth: true }
                Rectangle {
                    property real p: activeTest===2?frame/20:0
                    x: (p<1?180:p<2?180+150*(p-1):p<3?330:330+166*(p-3))*scene.width/640-width/2
                    y: (p<1?433-138*p:p<2?295:p<3?295-182*(p-2):113)*scene.height/480-height/2
                    width: scene.height/12; height: width; radius: width/2; color: "#2786f5"
                    border.color: "white"; border.width: 3
                }
                Rectangle {
                    x: 9; y: 9; width: 105; height: 29; color: "#081521"; radius: 5
                    Text { anchors.centerIn: parent; color: amber; font.pixelSize: 15; font.bold: true; text: "SIMULERING" }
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
                Text { color: accent; font.pixelSize: 16; font.bold: true; text: choice===1?"FÖRARDISPLAY":"MITTSKÄRM" }
                Text { color: ink; font.pixelSize: panel.small?21:24; font.bold: true; text: choice===1?"Nu spelas":"640 × 480" }
                Text { width: parent.width; color: ink; font.pixelSize: panel.small?17:19; wrapMode: Text.Wrap
                    text: choice===1?"Titta mellan mätarna. Visas först blå 1 och sedan orange 2? Kontrollera även texten A1 och A2.":"Testar grafikstöd och visar en fiktiv rutt här. Ingen bild skickas till förardisplayen." }
                Text { visible: !panel.small; width: parent.width; color: muted; font.pixelSize: 17; wrapMode: Text.Wrap
                    text: choice===1?"Sensus kan godkänna båda bilderna utan att visa dem. Ljudkällan kan påverka resultatet.":"Grafikmask 63 anger att alla sex funktionerna finns. Det bekräftar inte bildstöd." }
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
                    text: choice===1?"Två testbilder skickas till Nu spelas under åtta sekunder. De kan ersätta låtinformationen tillfälligt. Ingen rörelsekontroll.":"Karttestet pågår i åtta sekunder på mittskärmen. Det kontrollerar grafikfunktioner utan att skriva i instrumentpanelens bildminne." }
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
