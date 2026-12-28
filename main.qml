import QtQuick 2.0
import "Viewport.js" as Viewport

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
    property int stageA: 0
    property int fileBits: 0
    property int displayAPI: -1
    property int waitMs: 0
    property int seen: 0
    property int windowCode: 0
    property bool mini: false
    property bool movie: false
    property string videoResult: "Video ej körd"
    property string videoSource: "Clip.qml"
    property int progressMs: 0
    property int videoTicks: 0
    property int videoTouches: 0
    property int videoX: -1
    property int videoY: -1
    property var movieFit: Viewport.fit(safeWidth,safeHeight,748,840)
    function startMovie() {
        videoResult="Startar video"; progressMs=0; videoTicks=0; videoTouches=0
        videoX=-1; videoY=-1; movie=true
        monitor.restart()
    }
    function closeMovie(label) {
        monitor.stop()
        videoResult=label
        movie=false
        if(batch===1 && ready) beginTouch(0)
    }
    Timer {
        id: monitor; interval: 200; repeat: true
        onTriggered: {
            if(!movie) return
            videoTicks++
            if(player.status===Loader.Error || (player.item && player.item.fault)) {
                closeMovie("Video saknar stöd"); return
            }
            if(player.item) progressMs=Math.max(progressMs,player.item.progressMs)
            if(progressMs>=5500) closeMovie("Video ≥ 5,5 s")
            else if(videoTicks>=45) closeMovie("Stopp vid "+progressMs+" ms")
        }
    }
    property int confirm: 0
    property int batch: 0
    property int profile: -1
    property int hits: 0
    property int misses: 0
    property int deviation: 0
    property string r0: "–"
    property string r1: "–"
    property string r2: "–"
    property int testW: 0
    property int testH: 0
    property int leaves: 0
    property int returns: 0
    property bool entered: false
    property string note: ""
    property bool busy: movie || activeTest!==0 || batch!==0 || profile>=0
    property bool ready: nativeReady===1 && layoutState===4 && safeWidth>=660 && safeHeight>=735
    property int above: layoutState===3 && touchY>safeY && touchY<safeY+safeHeight-100 ? touchY-safeY : 0
    property color ink: "#f0f7fc"
    property color muted: "#afc8da"
    property color accent: "#73ebcc"
    property color amber: "#ffc06d"
    signal fullScreenAsked()
    signal testAsked(int mode)
    signal cancelAsked()
    function halt(why) {
        next.stop()
        deadline.stop()
        batch=0
        if(movie) closeMovie("Video avbruten")
        confirm=0
        if(profile>=0) saveTouch(true)
        profile=-1
        note=why
        if(activeTest!==0) cancelAsked()
    }
    onLayoutStateChanged: {
        if(layoutState!==4) {
            if(entered) { leaves++; entered=false }
            if(busy || confirm) halt("Avbrutet vid vybyte. Starta om önskat test.")
        } else if(!entered) {
            entered=true
            if(leaves>returns) returns++
        }
    }
    onReadyChanged: if(!ready && (busy || confirm)) halt("Vyn ändrades. Starta om testet.")
    onSafeWidthChanged: if(profile>=0 || movie) halt("Bredden ändrades. Kör C igen.")
    onSafeHeightChanged: if(profile>=0 || movie) halt("Höjden ändrades. Kör C igen.")
    onActiveTestChanged: if(activeTest===0 && batch!==0) next.restart()
    Timer {
        id: next; interval: 350
        onTriggered: {
            if(!unit.ready || activeTest!==0 || !batch) return
            if(batch===2) {
                if(resultB===3 || resultB===-10) { halt("Serien stoppades efter B."); return }
                batch=1
                seen=0
                mini=true
                unit.testAsked(6)
            } else if (batch===1) {
                if(resultA===3 || returned<0 || cleanup<0 || resultA===-11) {
                    halt("Kontrollera ljudkällan. Kör sedan C separat."); return
                }
                startMovie()
            }
        }
    }
    function begin() {
        if(!confirm || !ready || busy) return
        var mode=confirm
        confirm=0; note=""
        if(mode===4) {
            videoResult="Video ej körd"; videoTouches=0; mini=true
            seen=0; r0="–"; r1="–"; r2="–"
            resultA=0; accepted=0; granted=0; cleanup=0; returned=0
            batch=2; testAsked(2)
        } else if(mode===3) {
            r0="–"; r1="–"; r2="–"; batch=3; beginTouch(0)
        } else {
            if(mode===7) { startMovie(); return }
            if(mode===1 || mode===6) { mini=mode===6; seen=0 }
            testAsked(mode)
        }
    }
    function beginTouch(i) {
        batch=3
        hits=0; misses=0; deviation=0
        testW=safeWidth; testH=safeHeight
        profile=i
        deadline.restart()
    }
    function saveTouch(aborted) {
        var label=aborted?"Avbr. "+hits+"/5":Viewport.report(hits,misses,deviation)
        if(profile===0) r0=label
        if(profile===1) r1=label
        if(profile===2) r2=label
    }
    Timer { id: deadline; interval: 30000; onTriggered: unit.halt("Pektestet tog för lång tid. Kör C igen.") }
    property var fit: Viewport.fit(safeWidth,safeHeight,profile===0?safeWidth:748,profile===0?safeHeight:profile===1?840:480)
    function tap(x,y) {
        if(!ready || !fit || profile<0) return
        var src=Viewport.inverse(fit,x,y), goal=Viewport.point(fit,hits)
        if(!src) { misses++; return }
        var dx=src.x-goal.x,dy=src.y-goal.y
        var d=Math.round(fit.scale*Math.sqrt(dx*dx+dy*dy))
        if(d>45) { misses++; return }
        deviation=Math.max(deviation,d)
        hits++
        if(hits===5) {
            saveTouch(false)
            if(profile<2) beginTouch(profile+1)
            else {
                deadline.stop()
                batch=0; profile=-1
                note="Pektest klart. Största avstånd till mitten visas i pixlar."
            }
        }
    }
    function phase(code) {
        if(code>=0) return ["Ej kört","Pågår","Klart","Avbrutet","Delvis"][code] || "Okänt"
        return ["","Timerfel","Medie-API saknas","Nekat","Bild saknas","Ljudkälla nekad",
            "Inget ljudbesked","Grafik-API saknas","Ytan nekad","Annan storlek","Avvikande API",
            "Ljudkälla förlorad","Instabil storlek","Inget fönster"][-code] || "Fel"
    }
    property string dims: pixelW>0 && pixelH>0?pixelW+" × "+pixelH:""
    property string reportB: (resultB===2?"Öppnad":phase(resultB))+(dims?"   "+dims:"")+(displayAPI>=0?"   ·   API "+displayAPI+"/15":"")
    function countFrames(v) {
        var n=0
        for(var i=0;i<8;i++) if(v & (1<<i)) n++
        return n
    }
    property string reportA: ((activeTest===1 || activeTest===6) && !granted?"Väntar på ljud":phase(resultA))+
        (granted?"   ·   "+waitMs+" ms   ·   "+(mini?countFrames(accepted)+"/8 skickade":((accepted&1)?"T":"–")+" "+((accepted&2)?"1":"–")+" "+((accepted&4)?"2":"–")):"")
    property string adviceB: resultB===3?"B avbrutet.":
        windowCode<0?["","Qt-funktion saknas","Ingen separat Qt-skärm hittades","Annan skärmstorlek","Fönster kunde inte skapas","Skärmval misslyckades","Visningsfunktion saknas"][-windowCode]:
        windowCode===1?"Titta mellan mätarna efter B och TEST.":
        windowCode===2?"Fönstret stängt. Anteckna om B syntes mellan mätarna.":
        resultB===0?"Öppnar ytan, läser storleken två gånger och stänger den.":
        resultB===-8?"Ytan nekades. Prova B med CarPlay frånkopplat.":
        resultB===-12?"Måtten varierade. Ingen visning startas.":
        resultB===-10?"Avvikelse i grafikbiblioteket. Avsluta appen.":
        resultB===-9?"Annan storlek än 640 × 480. Fotografera måtten.":
        resultB===2?(displayAPI===15?"Fyra visningsfunktioner finns. Ingen karta skickades.":"Ofullständigt grafikstöd. Ingen karta skickades."):"Kontrollerar åtkomst utan att visa något mellan mätarna."
    property string adviceA: activeTest===6?(granted?"Titta mellan mätarna. M"+stageA+" / "+(stageA<=4?"2 s":"1 s"):"Väntar på ljudfokus."):
        (cleanup!==0 || returned!==0)?"Rensning "+(cleanup<0?"nekad":cleanup===1?"OK":"–")+"    ·    Ljud "+(returned===1?"släppt (begäran OK)":returned===2?"övertaget":returned===-2?"stopp ej bekräftat":returned===-1?"återlämning nekad":"–"):
        activeTest===1?(granted?["","Titta efter A0, enbart text","Titta efter A1 och blå etta","Titta efter A2 och orange tvåa"][stageA]:"Väntar upp till tre sekunder."):
        resultA===-5 || resultA===-6?"Pausa musiken och prova A med CarPlay frånkopplat.":
        resultA===-11?"En annan källa tog ljudet. Testet avbröts.":
        granted && fileBits!==3?"Bildfil saknas. Prova att installera om appen.":
        "T = enbart text. 1 och 2 = omslag. Markera vad du såg."
    Rectangle {
        id: panel
        x: safeX; y: safeY+above
        width: safeWidth>0?safeWidth:unit.width
        height: safeHeight>0?safeHeight-above:unit.height
        color: "#09141f"; clip: true
        Image { x: 18; y: 12; width: 58; height: 58; source: "../icon.png" }
        Text { x: 90; y: 11; text: "Pontus Maps"; color: ink; font.bold: true; font.pixelSize: 26 }
        Text { x: 90; y: 44; text: "IHU 3.0    /    0.3.0    /    PARKERAT TEST"; color: muted; font.pixelSize: 15 }
        Rectangle {
            x: panel.width-222; y: 12; width: 204; height: 58; radius: 9
            color: busy?amber:accent
            Text { anchors.centerIn: parent; font.pixelSize: 21; font.bold: true; color: "#071820"
                text: busy?"Stoppa":layoutState===3?"Helskärm":ready?"Kör serien":"Väntar" }
            MouseArea { anchors.fill: parent
                onClicked: {
                    if(busy) unit.halt("Avbrutet. Kör om valfritt test.")
                    else if(layoutState===3) unit.fullScreenAsked()
                    else if(ready) confirm=4
                }
            }
        }
        Column {
            visible: !ready; x: 24; y: 104; spacing: 18
            Text { text: "Öppna helskärm för att testa"; font.pixelSize: 23; color: accent }
            Text { text: "B     "+reportB; color: ink; font.pixelSize: 19 }
            Text { text: "A     "+reportA; color: ink; font.pixelSize: 19 }
            Text { text: "C     "+r0+"     /     "+r1+"     /     "+r2; color: ink; font.pixelSize: 17 }
        }
        Column {
            x: 18; y: 88; visible: ready; spacing: 10
            Repeater {
                model: 3
                Rectangle {
                    width: panel.width-36; height: index===0?122:index===1?184:181; radius: 12
                    property int mode: [2,1,3][index]
                    color: activeTest===mode?"#163c44":"#122433"
                    Text { x: 17; y: 12; text: ["B    Förardisplay","A    Minikarta och ljud","C    Helskärm för CarPlay"][index]; font.bold: true; font.pixelSize: 21; color: accent }
                    Text { x: 17; y: 45; font.pixelSize: 18; color: ink; width: parent.width-295
                        text: index===0?reportB:index===1?reportA:videoResult+"   ·   "+videoTouches+" tryck" }
                    Text { x: 17; y: 81; width: parent.width-32; wrapMode: Text.Wrap
                        font.pixelSize: 17; color: index===1 && (returned<0 || cleanup<0)?amber:muted
                        text: index===0?adviceB:index===1?adviceA:"" }
                    Rectangle {
                        x: parent.width-273; y: 12; width: 124; height: 58; radius: 8
                        color: busy?"#1a3041":"#226052"
                        Text { anchors.centerIn: parent; font.pixelSize: 18; font.bold: true; color: busy?muted:ink
                            text: ["Visa B","Minikarta","Video"][index] }
                        MouseArea { anchors.fill: parent; enabled: !busy; onClicked: confirm=5+index }
                    }
                    Rectangle {
                        x: parent.width-140; y: 12; width: 124; height: 58; radius: 8
                        color: busy?"#1a3041":"#23485c"
                        Text { anchors.centerIn: parent; font.pixelSize: 20; color: busy?muted:ink
                            text: parent.parent.mode===activeTest && granted && activeTest===1?(9-Math.floor(frame/10))+" s":["Mät B","Text + bild","Pektest"][index] }
                        MouseArea { anchors.fill: parent; enabled: !busy
                            onClicked: confirm=[2,1,3][index] }
                    }
                    Row {
                        x: 16; y: 116; spacing: 7; visible: index===1
                        Repeater {
                            model: 4
                            Rectangle {
                                width: (panel.width-89)/4; height: 54; radius: 8
                                color: seen===index+1?"#1b585a":"#203a4e"
                                Text { anchors.centerIn: parent; color: seen===index+1?accent:ink; font.pixelSize: 17
                                    text: mini?["Inget","Bara text","Några bilder","Alla åtta"][index]:["Inget","Bara text","En bild","Båda bilderna"][index] }
                                MouseArea { anchors.fill: parent; enabled: !busy && resultA!==0
                                    onClicked: seen=index+1 }
                            }
                        }
                    }
                    Row {
                        visible: index===2; x: 16; y: 82; spacing: 8
                        Repeater {
                            model: 3
                            Rectangle {
                                width: (panel.width-84)/3; height: 82; radius: 7; color: "#091c2a"
                                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 12; color: muted; font.pixelSize: 16
                                    text: index===0?"App "+(testW || safeWidth)+" × "+(testH || safeHeight):index===1?"748 × 840":"748 × 480" }
                                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 44; color: ink; font.pixelSize: 16
                                    text: [r0,r1,r2][index] }
                            }
                        }
                    }
                }
            }
            Text { color: accent; font.pixelSize: 18; text: "Vybyten     "+leaves+" ut    /    "+returns+" tillbaka       ·       "+safeWidth+" × "+safeHeight+" nu" }
            Text { color: amber; font.pixelSize: 17; width: panel.width-36; wrapMode: Text.Wrap
                text: note || "Visa B körs separat. Video är ett lokalt test utan iPhone." }
            Text { visible: panel.height>790; color: muted; font.pixelSize: 17; width: panel.width-36; wrapMode: Text.Wrap
                text: "Markera vad du såg under A. Välj din vanliga ljudkälla igen vid behov. Ta ett foto innan du stänger appen." }
        }
        Rectangle {
            anchors.fill: parent; visible: confirm!==0; color: "#0c1e2b"
            MouseArea { anchors.fill: parent }
            Column {
                x: 44; y: panel.height/2-166; width: panel.width-88; spacing: 19
                Text { text: "Står bilen parkerad?"; color: ink; font.pixelSize: 30; font.bold: true }
                Text { text: ["","A    Egen mediakälla","B    Förardisplay","C    Pektest","B   Mätning   /   A   Minikarta   /   C   Video och tryck","B    Separat testbild","A    Åtta kartbilder","C    Lokal H.264-video"][confirm]
                    color: accent; font.pixelSize: 20; font.bold: true }
                Text { width: parent.width; height: 133; color: muted; font.pixelSize: 20; wrapMode: Text.Wrap
                    text: (confirm===2 || confirm===4?"B öppnar och mäter den andra bildytan. ":"")+
                        (confirm===1?"A kan pausa ljudet. Titta mellan mätarna efter text och två omslag. ":"")+
                        (confirm===5?"Appen försöker visa en testbild på en separat skärm i 2,5 sekunder. Stoppa om instrumenten påverkas. ":"")+
                        (confirm===6 || confirm===4?"Musik kan pausas. Titta efter M1–M8 mellan mätarna. ":"")+
                        (confirm===7 || confirm===4?"Lokal video utan iPhone. ":"")+
                        (confirm===3 || confirm===4?"15 pekmål på mittskärmen. ":"")+"Ingen rörelsekontroll." }
                Row {
                    spacing: 16
                    Repeater {
                        model: 2
                        Rectangle {
                            width: (panel.width-104)/2; height: 66; radius: 9; color: index?accent:"#20384b"
                            Text { anchors.centerIn: parent; font.pixelSize: 20; color: index?"#081923":ink; text: index?"Parkerad, kör":"Avbryt" }
                            MouseArea { anchors.fill: parent; onClicked: { if(index) unit.begin(); else confirm=0 } }
                        }
                    }
                }
            }
        }
        Rectangle {
            visible: movie; anchors.fill: parent; color: "#040a11"
            Loader {
                id: player
                x: movieFit?movieFit.x:0; y: movieFit?movieFit.y:0
                width: movieFit?movieFit.w:0; height: movieFit?movieFit.h:0
                source: movie?unit.videoSource:""
            }
            MouseArea {
                anchors.fill: parent
                onClicked: {
                    var q=Viewport.inverse(movieFit,mouse.x,mouse.y)
                    if(q) { videoX=Math.floor(q.x); videoY=Math.floor(q.y); videoTouches++ }
                }
            }
            Rectangle {
                x: 16; y: 34; width: 390; height: 79; radius: 9; color: "#09141f"
                Text { x: 16; y: 10; font.pixelSize: 20; font.bold: true; color: accent; text: "LOKALT TEST   /   H.264   /   748 × 840" }
                Text { x: 16; y: 43; font.pixelSize: 18; color: ink
                    text: progressMs+" ms    ·    "+(videoX<0?"Tryck på kartan":videoX+", "+videoY+" px") }
            }
            Rectangle {
                x: parent.width-174; y: 34; width: 158; height: 70; radius: 8; color: "#09141f"
                Text { anchors.centerIn: parent; color: ink; font.pixelSize: 21; text: "Avbryt" }
                MouseArea { anchors.fill: parent; onClicked: unit.halt("Video avbruten.") }
            }
        }
        Rectangle {
            anchors.fill: parent; visible: profile>=0; color: "#03090f"
            Rectangle {
                id: viewport
                x: fit?fit.x:0; y: fit?fit.y:0; width: fit?fit.w:0; height: fit?fit.h:0
                color: "#102537"; border.color: accent; border.width: 2
                Repeater {
                    model: 5
                    Rectangle {
                        property var goal: fit?Viewport.point(fit,index):null
                        x: goal?goal.x*fit.scale-45:0; y: goal?goal.y*fit.scale-45:0
                        width: 90; height: 90; radius: 45
                        color: hits===index?accent:hits>index?"#245355":"#163248"
                        Text { anchors.centerIn: parent; font.pixelSize: 30; font.bold: true; color: hits===index?"#0c2230":muted; text: index+1 }
                    }
                }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: parent.height/2-127
                    text: "PEKTEST   "+(profile+1)+" / 3      ·      "+(fit?fit.sw+" × "+fit.sh:""); color: accent; font.pixelSize: 20 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: parent.height/2-89
                    text: "Tryck mitt på den gröna cirkeln"; color: ink; font.pixelSize: 22 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: parent.height/2+68
                    text: hits+" av 5    ·    "+misses+" missar    ·    Max "+deviation+" px"; color: muted; font.pixelSize: 18 }
            }
            MouseArea { anchors.fill: parent; onClicked: unit.tap(mouse.x,mouse.y) }
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter; y: viewport.y+viewport.height-81
                width: 178; height: 60; radius: 8; color: "#294458"
                Text { anchors.centerIn: parent; font.pixelSize: 20; color: ink; text: "Avbryt" }
                MouseArea { anchors.fill: parent; onClicked: unit.halt("Pektest avbrutet.") }
            }
        }
    }
}
