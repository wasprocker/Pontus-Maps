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
    property bool benchPage: false
    property int runState: 0
    property int runMode: 0
    property int runStep: 0
    property int runSec: 0
    property int runBits: 0
    property int runClean: 0
    property int runRelease: 0
    property int runStop: 0
    property int runFocus: -1
    property int runGap: 0
    property int runDelay: 0
    property int runFirst: -1
    property int runCount: 0
    property int runGood: 0
    property int runChanges: 0
    property int runHits: 0
    property int runBest: 0
    property int runApi: -1
    property int runW: 0
    property int runH: 0
    property int runQt: -1
    property int runSurface: 0
    property int runFiles: 0
    property int runGPS: 0
    property int runMedia: 0
    property int runEngine: 0
    property int runGPX: 0
    property int runSeen: 0
    property int runNo: 0
    property int previousRun: 0
    property var past: []
    property bool testing: activeTest>=16 && activeTest<=18
    property bool showFrame: testing && runMedia===1 && runStep>0
    property string runArt: runStep<=2?"":runStep<=9?"nav"+[0,1,2,4,3,2,2][runStep-3]:runStep<=17?"step"+(runStep-9):"dist"+(runStep-17)
    property string frameTitle: runStep<=2?"Text   T"+runStep:runStep<=9?"Pil   P"+(runStep-2):runStep<=17?"Karta   M"+(runStep-9):"Avstånd   D"+(runStep-17)
    function hitsIn(start,len) {
        var n=0
        for(var i=0;i<len;i++) if(runBits & (1<<(start+i))) n++
        return n
    }
    function answer(r) { return r<0?"Fel":r===2?"Övertaget":r===1?"OK":"–" }
    function gpsStatus() {
        if(runGPS===-33) return "API saknas"
        if(runGPS===-34) return "Start nekad"
        if(runGPS===-35) return "Tyst"
        if(runGPS===-37) return "Bara nollor"
        if(runGPS===-38) return "Avbrott"
        if(runGPS===1 && !testing) return "Avbrutet"
        return runGPS===2?"Svar":runGPS===1?"Mäter":"–"
    }
    function rowsNow() {
        var noDisplay=runMode===18, noGPS=runMode===17
        var route=runGPX===1?"Läst":runGPX===-30?"Ingen fil":runGPX===-31?"Läsfel":runGPX===-32?"Ogiltig":"–"
        var focusText=runFocus>=0?runFocus+" ms":runMedia===-2?"API saknas":runMedia===-5?"Nekat":runMedia===-6?"Tidsgräns":"–"
        return [
            runEngine+"/10   ·   "+(noDisplay?"Endast GPS":runFiles+"/18 bildsteg"),
            noDisplay?"–":(runSurface===2?runW+" × "+runH:"Kod "+runSurface)+"   ·   Qt "+(runQt<0?"?":runQt)+"   ·   API "+(runApi<0?"–":hitsInMask(runApi)+"/4"),
            noDisplay?"–":focusText+"   ·   "+(runMedia===-11?"Förlorat":"Försening "+runDelay+" ms"),
            noDisplay?"–":"T "+hitsIn(0,2)+"/2    P "+hitsIn(2,7)+"/7    M "+hitsIn(9,8)+"/8    D "+hitsIn(17,3)+"/3",
            noGPS?"–":gpsStatus()+"   ·   "+runCount+" svar   ·   "+runGood+" med värden",
            noGPS || runFirst<0?"–":runFirst+" ms   ·   "+runGap+" ms   ·   "+runChanges+" ändr.",
            noGPS?"–":route+(runGPX===1?"   ·   "+runHits+" träffar   ·   "+runBest+" i följd":"   ·   Fil är valfri"),
            "Bild "+answer(runClean)+"   ·   Ljud "+answer(runRelease)+"   ·   GPS "+answer(runStop)
        ]
    }
    function hitsInMask(x) { return (x&1)+((x>>1)&1)+((x>>2)&1)+((x>>3)&1) }
    function guidance() {
        if(runStop<0 || runClean<0 || runRelease<0) return "Stäng appen och kontrollera ljudkällan."
        if(runState===3) return "Avbrutet. Delresultaten visas nedan."
        if(runState<0) return runState===-11?"Ljudkällan byttes. Testet avbröts.":"Avbrutet med kod "+runState
        if(runEngine<10) return "Ruttkontroll misslyckades. Använd inte spåret."
        if(runMedia<0) return "Prova Bara bild med CarPlay frånkopplat."
        if(runMedia===4) return "Minst ett bildanrop misslyckades."
        if(runGPS<0) return "GPS-testet gav kod "+runGPS+". Se raden GPS."
        if(runGPX===1 && runBest<2) return "För få GPS-träffar i följd på spåret."
        return runMode===18?"GPS-svar bekräftar inte en giltig position.":"Markera nedan vad som faktiskt syntes."
    }
    function currentRun() {
        return {num:runNo,rows:rowsNow(),mode:runMode,observed:runSeen,sec:runSec,
                caption:guidance(),state:runState,alert:runState!==2 || runStop<0 || runClean<0 || runRelease<0 || runGPS<0 || runMedia<0 || runMedia===4 || runEngine<10}
    }
    property var summary: previousRun>0 && past.length>=previousRun?past[previousRun-1]:currentRun()
    function prepareRun(which) {
        previousRun=0
        if(runNo>0) past=[currentRun()].concat(past.slice(0,2))
        runNo++; runMode=which; runSeen=0
    }
    function cycleReports() { previousRun=previousRun>=past.length?0:previousRun+1 }
    property bool navPage: true
    property bool cpPage: false
    property bool home: true
    property bool liveMenu: false
    property bool liveRun: activeTest===20 && rxLast===5
    property int rxEnabled: 1
    property bool canResume: !rxEnabled || rxAudio<0
    function liveAction() {
        if(!ready || busy || confirm) return
        rxLast=5; liveMenu=false; rxSeconds=90; rxPicture=0
        testAsked(75)
    }
    function mapState() {
        if(!rxEnabled) return "Dold"
        if(rxAudio===-4) return "Väntar på ny karta"
        if(rxAudio===-2) return "Ljudkälla ändrad"
        if(rxAudio<0) return "Ej tillgänglig"
        if(rxAudio===2) return "Karta skickad"
        return rxMaps?"Begär mediarutan":"Väntar på karta"
    }
    function homeTitle() {
        if(liveRun) return rxPhase===6?"CarPlay ansluten":rxStatus()
        if(rxLast!==5) return "Apple CarPlay"
        if(rxPhase===22 || rxPhase===20) return "CarPlay avslutad"
        if(rxPhase===21) return "Ingen bild från iPhone"
        return rxStatus()
    }
    function homeHelp() {
        if(rxClean<0) return "Tillfälliga bilder kan finnas kvar i Sensus. Kontrollera efter omstart."
        if(liveRun && rxPhase===6) return "Välj en rutt i Apple Kartor. Kartan visas i mediarutan mellan mätarna."
        if(liveRun) return "Anslut din iPhone med USB. Godkänn CarPlay på telefonen om den frågar."
        if(rxLast===5 && rxPhase!==22) return "Koppla ur din iPhone innan du startar igen. Öppna Testlägen för att felsöka."
        return "Välj Visa nuvarande media i bilen. Anslut din iPhone med USB efter start och välj en rutt i Apple Kartor."
    }
    property int rxChoice: 0
    property int rxLast: -1
    property int wideRoute: 0
    property int wideQt: 0
    property int wideW: 0
    property int wideH: 0
    property int wideFrame: 0
    property bool wideRun: cpPage && activeTest===20 && (rxLast===3 || rxLast===4)
    function wideReport() {
        if(wideRoute===1) return wideRun?"Separat fönster öppet":"Separat fönster öppnades"
        if(wideRoute===0) return "Väntar på kartbild"
        if(wideRoute===-2) return "Ingen separat Qt-skärm"
        if(wideRoute===-5) return "Skärmen bytte mål"
        if(wideRoute===-6) return "Kartyta ej bekräftad"
        return "Fönsterfel "+wideRoute
    }
    function wideTitle(index) {return index===4?"Testram":"Hel kartvy"}
    property int rxId: 0
    property int rxPhase: 0
    property int rxPicture: 0
    property int rxClean: 1
    property int rxPosted: 0
    property int rxAudio: 0
    property int rxSeconds: 60
    property int rxPhone: 0
    property int rxAsked: 0
    property int rxJoined: 0
    property int rxPaired: 0
    property int rxVerified: 0
    property int rxOffer: 0
    property int rxMain: 0
    property int rxCluster: 0
    property int rxFrames: 0
    property int rxMaps: 0
    property int rxErrors: 0
    property int rxChip: 0
    property bool projecting: ready && activeTest===20 && (cpPage || (home && liveRun && !liveMenu)) && rxPicture>0
    property string rxLabel: ["Båda","Mittskärm","Bara karta"][rxChoice]
    function rxStatus() {
        if(rxPhase<0) return ["","Mottagaren saknas","Fel i tillfällig mapp","Starten misslyckades","Mottagaren avslutades","Ogiltigt svar"][-rxPhase]
        if(rxPhase>=11 && rxPhase<=16) return ["Nätverk eller Bonjour saknas","Parkoppling kunde inte starta","Hittar inte CarPlay-tjänsten","Telefonen kunde inte nås","Inga lediga portar","Annonsering misslyckades"][rxPhase-11]
        if(rxPhase>=20) return ["Anslutningen stängdes","Tiden är slut","Avbrutet","Skärmen ändrades","Kartan stannade","Mottagaren svarar inte"][rxPhase-20]
        if(rxPaired===2 || rxVerified===2 || rxChip>=65536) return "Parkopplingen nekades"
        return ["Anslut med kabel efter start","Startar Pontus RX","Anslut din iPhone med kabel","Väntar på anslutning","Parkopplar","Telefonen är verifierad","CarPlay-session igång","Testram utan telefon"][rxPhase] || "Väntar"
    }
    property bool mapPage: false
    property int mapRead: 0
    property int mapKind: -1
    property int mapView: -1
    property int mapLevel: -1
    property int mapNav: -1
    property var priorMap: []
    property var stableMap: []
    property var viewSamples: [-1,-1,-1]
    property int mapVisit: -1
    property int mapSelection: -1
    property int mapCount: 0
    property bool currentMap: mapRead===2 && mapVisit===leaves
    onMapReadChanged: {
        mapSelection=-1
        if(mapRead===2) {
            priorMap=stableMap
            stableMap=[mapKind,mapLevel,mapView,mapNav]
            mapVisit=leaves
            mapCount++
        }
    }
    function labelView(n) {
        if(!currentMap || mapView<0 || busy) return
        var sample=viewSamples.slice(0)
        if(mapSelection===n) { sample[n]=-1; mapSelection=-1 }
        else {
            if(mapSelection>=0) sample[mapSelection]=-1
            sample[n]=mapView
            mapSelection=n
        }
        viewSamples=sample
    }
    function rawMap(i) {
        if(mapRead!==2) return "–"
        var v=stableMap[i]
        if(v===-2) return "Varierar"
        if(v<0) return "Okänt"
        return (priorMap[i]>=0 && v!==priorMap[i]?priorMap[i]+" → ":"")+v
    }
    property string mapResult: viewSamples[0]<0 || viewSamples[1]<0?
        "Märk två avläsningar med Tom och Media för att jämföra dem.":
        viewSamples[0]===viewSamples[1]?"Tom och Media gav samma kod. Vyn kan inte identifieras.":
        "Tom och Media gav olika koder. Det bekräftar bara ett byte av bakgrund."
    property int albumChoice: 0
    property bool useAlbum: albumChoice!==2
    property int allowMap: 0
    property int navPaused: 0
    property int navSeconds: 0
    property bool replaying: guiding && (activeTest===12 || activeTest===13)
    function clockText(seconds) {
        return Math.floor(seconds/60)+":"+(seconds%60<10?"0":"")+seconds%60
    }
    property int albumStatus: 0
    property int albumClean: 1
    property int albumFrame: -1
    property int albumSession: 0
    property int albumSent: 0
    property int navMode: 0
    property int navState: 0
    property int navSent: 0
    property int navCleanup: 0
    property int navRelease: 0
    property int navGPSStop: 0
    property int navCount: 0
    property int navGood: 0
    property int navTotal: 0
    property int navIcon: -1
    property int navDistance: 0
    property int navLeft: 0
    property int navPercent: 0
    property bool guiding: activeTest>=12 && navIcon>=0
    property string navLabel: navMode>=12?["DEMO","GPX   /   UPPSPELNING","GPX   /   GPS-TEST","BILENS GPS"][navMode-12]:"MELLAN MÄTARNA"
    function distance(m) { return m<1000?m+" m":(m/1000).toFixed(1).replace(".",",")+" km" }
    function report(n) {
        if(n===0) return "Välj Visa nuvarande media i förardisplayen."
        if(n===1) return navMode>=14?"Väntar på bilens GPS":"Väntar på mediarutan"
        if(n===2) return navMode===15?"GPS-data mottagna":"Uppspelningen är klar"
        if(n===3) return "Avbrutet"
        if(n===4) return "Startar visning"
        if(n===5) return navMode===14?"GPS-testet är slut":"Tidsgränsen är nådd"
        if(n===-30) return "Hittar inte Pontus.gpx"
        if(n===-31) return "Läsfel eller för stor fil"
        if(n===-32) return "Kontrollera GPX-formatet"
        if(n===-33) return "GPS-gränssnitt saknas"
        if(n===-34) return "GPS kunde inte starta"
        if(n===-35) return "Inga aktuella GPS-data"
        if(n===-36) return "Ingen säker ruttmatchning"
        if(n===-11) return "En annan ljudkälla tog över"
        if(n===-3) return "Visningen nekades"
        if(n===-4) return "Pilbilder saknas"
        return "Kunde inte starta ("+n+")"
    }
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
    property int changingView: 0
    property int qtCount: -1
    property int reader: -1
    property int dimView: -1
    property int dimKind: -1
    property int previousView: -1
    property bool readAsked: false
    property int installedMedia: -1
    property int toneBlock: 0
    property string reference: "–"
    property string dimInfo: !readAsked?"":("Typ "+(dimKind<0?"?":dimKind)+"   ·   Vy "+(previousView<0?"":previousView+" → ")+(dimView<0?"?":dimView))
    property string mediaInfo: "Filer "+(installedMedia<0?"?":countFrames(installedMedia&7))+"/3    ·    PNG "+reference
    property int toneState: 0
    property int toneRate: 0
    property int toneError: 0
    property int toneReturn: 0
    property bool area: false
    property bool movie: false
    property string videoResult: "Ej körd"
    property string videoSource: "Clip.qml"
    property int progressMs: 0
    property int videoTicks: 0
    property int videoTouches: 0
    property int videoX: -1
    property int videoY: -1
    property int part: 0
    property int atlasFrame: 0
    property string v1: "-"
    property string v2: "-"
    property string v3: "-"
    property string details: ""
    property bool loadingClip: false
    property int sourceW: [748,748,576,748][part]
    property int sourceH: [840,840,648,480][part]
    property var movieFit: Viewport.fit(safeWidth,safeHeight,sourceW,sourceH)
    function startMovie() {
        reference="–"; videoResult="Referens"; videoTouches=0; atlasFrame=0
        v1="-"; v2="-"; v3="-"; details=""
        part=0; videoTicks=0; progressMs=0
        videoX=-1; videoY=-1; movie=true
        monitor.restart()
    }
    function unloadClip() {
        if(player.item && player.item.endClip) player.item.endClip()
        loadingClip=false
    }
    function closeMovie(label) {
        monitor.stop()
        gap.stop()
        unloadClip()
        videoResult=label
        movie=false
        if(batch===1 && ready) beginTouch(0)
    }
    function recordClip(label) {
        if(part===1) v1=label
        if(part===2) v2=label
        if(part===3) v3=label
        monitor.stop()
        unloadClip()
        if(part===3) closeMovie("Tre försök")
        else gap.restart()
    }
    Timer {
        id: gap; interval: 300
        onTriggered: {
            if(!movie || !ready) return
            part++; progressMs=0; videoTicks=0; videoX=-1; videoY=-1; details=""
            loadingClip=installedMedia<0 || (installedMedia & (1<<(part-1)))!==0
            monitor.restart()
        }
    }
    Timer {
        id: monitor; interval: 200; repeat: true
        onTriggered: {
            if(!movie) return
            videoTicks++
            if(part===0) {
                atlasFrame=Math.min(15,videoTicks)
                if(videoTicks>=16) {
                    reference=atlas.status===Image.Ready?"OK":"fel"
                    recordClip("")
                }
                return
            }
            if(installedMedia>=0 && !(installedMedia & (1<<(part-1)))) { recordClip("Fil saknas"); return }
            if(player.status===Loader.Error) { recordClip("Qt saknas"); return }
            if(player.item) {
                details=player.item.detail || ""
                if(player.item.fault) { recordClip("Fel "+player.item.fault); return }
                progressMs=Math.max(progressMs,player.item.progressMs)
            }
            if(progressMs>=(part===1?5500:2500)) recordClip(progressMs+" ms")
            else if((!progressMs && videoTicks>=20) || videoTicks>=45)
                recordClip(progressMs?progressMs+" ms":player.item?"0 "+details:"Ej laddad")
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
    property bool ready: changingView===0 && nativeReady===1 && layoutState===4 && safeWidth>=660 && safeHeight>=735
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
            if((busy || confirm)) halt("Avbrutet vid vybyte. Starta om önskat test.")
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
                mini=false; area=true
                unit.testAsked(10)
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
        if(mode>=70) { rxLast=mode-70; rxSeconds=60; testAsked(mode) }
        else if(mode===19) testAsked(mode)
        else if(mode>=16) { prepareRun(mode); testAsked(mode) }
        else if(mode===4) {
            videoResult="Ej körd"; reference="–"; videoTouches=0; mini=false; area=true; v1="-"; v2="-"; v3="-"
            seen=0; r0="–"; r1="–"; r2="–"
            resultA=0; accepted=0; granted=0; cleanup=0; returned=0
            batch=2; testAsked(2)
        } else if(mode===3) {
            r0="–"; r1="–"; r2="–"; batch=3; beginTouch(0)
        } else {
            if(mode===11) {
                if(dimView>=0) previousView=dimView
                readAsked=true
            }
            if(mode===7) { startMovie(); return }
            if(mode===1 || mode===6 || mode===10) { area=mode===10; mini=mode===6; seen=0 }
            testAsked(useAlbum && mode>=12 && mode<=14?mode+10*(albumChoice+1):mode)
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
    property string reportB: (resultB===2?"Öppnad":phase(resultB))+(dims?"   "+dims:"")+(displayAPI>=0?"   ·   "+countFrames(displayAPI)+"/4 funktioner":"")
    function countFrames(v) {
        var n=0
        for(var i=0;i<8;i++) if(v & (1<<i)) n++
        return n
    }
    property string reportA: ((activeTest===1 || activeTest===6 || activeTest===10) && !granted?"Väntar på ljud":phase(resultA))+
        (granted?"   ·   "+waitMs+" ms   ·   "+(area?countFrames(accepted)+"/3 skickade":mini?countFrames(accepted)+"/8 skickade":((accepted&1)?"T":"–")+" "+((accepted&2)?"1":"–")+" "+((accepted&4)?"2":"–")):"")
    property string diagnostics: (qtCount<0?"Qt ?":"Qt "+qtCount+" skärm"+(qtCount===1?"":"ar"))+"   ·   "+(reader===1?"Läs-API finns":reader===0?"Läs-API saknas":"Läs-API ?")
    property string adviceB: resultB===3?"B avbrutet.":
        windowCode<0 && resultB===-13?diagnostics+"   ·   "+["","Qt-funktion saknas","Inget separat fönster","Annan skärmstorlek","Fönster kunde inte skapas","Skärmval misslyckades","Visningsfunktion saknas"][-windowCode]:
        windowCode===1 && activeTest===5?"Titta mellan mätarna efter B och TEST.":
        windowCode===2 && resultB===2 && activeTest===0?diagnostics+"   ·   B stängt. Syntes det?":
        resultB===0?"Öppnar ytan, läser storleken två gånger och stänger den.":
        resultB===-8?"Ytan nekades. Prova B med CarPlay frånkopplat.":
        resultB===-12?"Måtten varierade. Ingen visning startas.":
        resultB===-10?"Avvikelse i grafikbiblioteket. Avsluta appen.":
        resultB===-9?"Annan storlek än 640 × 480. Fotografera måtten.":
        resultB===2 && readAsked?diagnostics+"   ·   "+dimInfo:
        resultB===2?diagnostics+(windowCode<0?"   ·   Senaste Visa B "+windowCode:""):"Kontrollerar åtkomst utan att visa något mellan mätarna."
    property string toneReport: toneState<=-21?["","API saknas","Ingen kanal","Öppning nekad","Buffertfel","Skrivfel","Stängfel","Fokus förlorat","Timeout"][-toneState-20]+(toneError?" "+toneError:"")+(toneBlock?" B"+toneBlock+" @"+toneRate:""):
        toneState===0?"Kort ton via musikkanalen":toneState===1?"Väntar på ljudfokus":toneState===4?"Spelar ton":toneState===2?"Klar "+toneRate+" Hz"+(toneBlock?" (omtag)":""):phase(toneState)
    property string adviceA: activeTest===10?(granted?["","Blå 1 med text","Gul 2 med kort text","Grön 3 utan text"][stageA]:"Väntar på ljudfokus."):
        activeTest===6?(granted?"Titta mellan mätarna. M"+stageA+" / "+(stageA<=4?"2 s":"1 s"):"Väntar på ljudfokus."):
        (cleanup!==0 || returned!==0)?"Rensning "+(cleanup<0?"nekad":cleanup===1?"OK":"–")+"    ·    Ljud "+(returned===1?"släppt (begäran OK)":returned===2?"övertaget":returned===-2?"stopp ej bekräftat":returned===-1?"återlämning nekad":"–"):
        activeTest===1?(granted?["","Titta efter A0, enbart text","Titta efter A1 och blå etta","Titta efter A2 och orange tvåa"][stageA]:"Väntar upp till tre sekunder."):
        resultA===-5 || resultA===-6?"Pausa musiken och prova A med CarPlay frånkopplat.":
        resultA===-11?"En annan källa tog ljudet. Testet avbröts.":
        granted && fileBits!==3?"Bildfil saknas. Prova att installera om appen.":
        area?"Blev bilden större med mindre text?":"Markera vad du såg mellan mätarna."
    Rectangle {
        id: panel
        x: safeX; y: safeY+above
        width: safeWidth>0?safeWidth:unit.width
        height: safeHeight>0?safeHeight-above:unit.height
        color: movie && part>0?"transparent":"#09141f"; clip: true
        Item {
            anchors.fill: parent; visible: !movie && !(ready && home)
        Image { x: 18; y: 12; width: 58; height: 58; source: "../icon.png" }
        Text { x: 90; y: 11; text: cpPage?"‹   CarPlay":mapPage?"‹   Kartläge":benchPage?"‹   Biltest":navPage?"‹   Start":"‹   Till navigation"; color: ink; font.bold: true; font.pixelSize: 26 }
        Text { x: 90; y: 44; text: "IHU 3.0  /  0.12.0  /  TEST"; color: muted; font.pixelSize: 14 }
        MouseArea { x: 0; y: 0; width: 276; height: 80; enabled: ready && !busy && navPage && !mapPage && !benchPage && !cpPage; onClicked: home=true }
        MouseArea { x: 0; y: 0; width: 335; height: 80; enabled: ready && !busy && (!navPage || benchPage || mapPage || cpPage); onClicked: { cpPage=false; mapPage=false; navPage=true; benchPage=false } }
        Rectangle {
            visible: ready && navPage && !benchPage && !mapPage && !cpPage && !busy
            x: panel.width-3*width-36; y: 12; width: Math.min(140,(panel.width-309)/3); height: 58; radius: 9; color: accent
            Text { anchors.centerIn: parent; text: "Testlägen"; color: "#071820"; font.pixelSize: 19; font.bold: true }
            MouseArea { anchors.fill: parent; onClicked: {
                rxLast=-1;rxPhase=0;cpPage=true
            } }
        }
        Rectangle {
            visible: ready && navPage && !benchPage && !mapPage && !cpPage && !busy
            x: panel.width-2*width-27; y: 12; width: Math.min(140,(panel.width-309)/3); height: 58; radius: 9; color: "#23485c"
            Text { anchors.centerIn: parent; text: "Biltest"; color: ink; font.pixelSize: 21; font.bold: true }
            MouseArea { anchors.fill: parent; onClicked: benchPage=true }
        }
        Rectangle {
            x: panel.width-width-18; y: 12; width: ready && navPage && !benchPage && !mapPage && !cpPage && !busy?Math.min(140,(panel.width-309)/3):204; height: 58; radius: 9
            color: busy?amber:navPage && !benchPage?"#23485c":accent
            Text { anchors.centerIn: parent; font.pixelSize: 21; font.bold: true; color: navPage && !busy && !benchPage?ink:"#071820"
                text: busy?"Stoppa":layoutState===3?"Öppna appen":ready?(mapPage || cpPage?"Tillbaka":benchPage?(past.length?(previousRun===past.length?"Senaste":"Visa #"+(runNo-previousRun-1)):"Tillbaka"):navPage?"Tester":"Kör serien"):"Väntar" }
            MouseArea { anchors.fill: parent
                onClicked: {
                    if(busy) unit.halt("Avbrutet. Kör om valfritt test.")
                    else if(layoutState===3) unit.fullScreenAsked()
                    else if(ready && cpPage) {cpPage=false;home=true}
                    else if(ready && mapPage) mapPage=false
                    else if(ready && benchPage) { if(past.length) cycleReports(); else benchPage=false }
                    else if(ready && navPage) navPage=false
                    else if(ready) confirm=4
                }
            }
        }
        Column {
            visible: !ready; x: 24; y: 104; spacing: 18
            Text { text: "Öppna Pontus Maps för att testa"; font.pixelSize: 23; color: accent }
            Text { text: "B     "+reportB; color: ink; font.pixelSize: 19 }
            Text { text: "A     "+reportA; color: ink; font.pixelSize: 19 }
            Text { text: "C     "+r0+"     /     "+r1+"     /     "+r2; color: ink; font.pixelSize: 17 }
        }
        Column {
            x: 18; y: 88; visible: ready && !navPage; spacing: 10
            Repeater {
                model: 3
                Rectangle {
                    width: panel.width-36; height: index===0?122:index===1?184:181; radius: 12
                    property int mode: [2,1,3][index]
                    color: activeTest===mode?"#163c44":"#122433"
                    Text { x: 17; y: 12; text: ["B    Förardisplay","A    Kartformat","C    Lokal video och pektest"][index]; font.bold: true; font.pixelSize: 21; color: accent }
                    Text { x: 17; y: 45; font.pixelSize: 18; color: ink; width: parent.width-295
                        text: index===0?reportB:index===1?reportA:mediaInfo+"   ·   "+videoTouches+" tryck" }
                    Text { x: 17; y: 81; width: parent.width-32; wrapMode: Text.Wrap
                        font.pixelSize: 17; color: index===1 && (returned<0 || cleanup<0)?amber:muted
                        text: index===0?adviceB:index===1?adviceA:"" }
                    Rectangle {
                        x: parent.width-273; y: 12; width: 124; height: 58; radius: 8
                        color: busy?"#1a3041":"#226052"
                        Text { anchors.centerIn: parent; font.pixelSize: 18; font.bold: true; color: busy?muted:ink
                            text: [qtCount===2?"Visa B":"Mät B","Minikarta","Video"][index] }
                        MouseArea { anchors.fill: parent; enabled: !busy; onClicked: confirm=(index===0 && qtCount!==2)?2:5+index }
                    }
                    Rectangle {
                        x: parent.width-140; y: 12; width: 124; height: 58; radius: 8
                        color: busy?"#1a3041":"#23485c"
                        Text { anchors.centerIn: parent; font.pixelSize: 20; color: busy?muted:ink
                            text: parent.parent.mode===activeTest && granted && activeTest===1?(9-Math.floor(frame/10))+" s":["Läs B","Format","Pektest"][index] }
                        MouseArea { anchors.fill: parent; enabled: !busy
                            onClicked: confirm=[11,10,3][index] }
                    }
                    Row {
                        x: 16; y: 116; spacing: 7; visible: index===1
                        Repeater {
                            model: 4
                            Rectangle {
                                width: (panel.width-89)/4; height: 54; radius: 8
                                color: seen===index+1?"#1b585a":"#203a4e"
                                Text { anchors.centerIn: parent; color: seen===index+1?accent:ink; font.pixelSize: 17
                                    text: area?["Inget","Lika stora","2 större","3 större"][index]:mini?["Inget","Bara text","Några bilder","Alla åtta"][index]:["Inget","Bara text","En bild","Båda bilderna"][index] }
                                MouseArea { anchors.fill: parent; enabled: !busy && (resultA===2 || resultA===4)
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
                                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 6; color: muted; font.pixelSize: 16
                                    text: ["748 × 840","576 × 648","748 × 480"][index] }
                                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 30; color: ink; font.pixelSize: 16
                                    text: [v1,v2,v3][index] }
                                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 55; color: accent; font.pixelSize: 14
                                    text: ["Pek app","Pek 840","Pek 480"][index]+"  "+[r0,r1,r2][index] }
                            }
                        }
                    }
                }
            }
            Rectangle {
                width: panel.width-36; height: 84; radius: 12; color:"#122433"
                Text { x: 17; y: 10; font.bold: true; color: accent; font.pixelSize: 20; text: "D    Ljudtest" }
                Text { x: 17; y: 43; color: toneReturn<0 || toneState<0?amber:ink; font.pixelSize: 17
                    text: toneReport+(toneReturn<0?"  ·  Kontrollera ljud":toneReturn===1?"  ·  Släppt":toneReturn===2?"  ·  Övertaget":"") }
                Repeater {
                    model: 2
                    Rectangle {
                        x: parent.width-273+index*133; y: 12; width:124; height:58; radius:8
                        color: busy?"#1a3041":index?"#23485c":"#226052"
                        Text { anchors.centerIn: parent; font.pixelSize: 18; color: busy?muted:ink; text: index?"Text + bild":"Testton" }
                        MouseArea { anchors.fill: parent; enabled: !busy; onClicked: confirm=index?1:8 }
                    }
                }
            }
            Text { color: amber; font.pixelSize: 16; width: panel.width-36; wrapMode: Text.Wrap
                text: note || "Läs B och Testton körs separat. Filmerna är ljudlösa." }
            Text { visible: panel.height>775; color: muted; font.pixelSize: 16; width: panel.width-36; wrapMode: Text.Wrap
                text: "Markera vad du såg under A. Ta ett foto innan du stänger appen.\n"+safeWidth+" × "+safeHeight+"   ·   Vybyten "+leaves+" ut, "+returns+" tillbaka" }
        }
        Item {
            x: 18; y: 88; width: panel.width-36; visible: ready && navPage && !benchPage && !mapPage && !cpPage
            Rectangle {
                width: parent.width; height: 224; radius: 16; color: "#0d2b40"
                Rectangle {
                    visible: !busy; x: 16; y: 146; width: 164; height: 62; radius: 10; color: "#23516a"
                    Text { anchors.centerIn: parent; text: "Kartläge   ›"; font.bold: true; color: ink; font.pixelSize: 20 }
                    MouseArea { anchors.fill: parent; onClicked: mapPage=true }
                }
                Repeater {
                    model: 3
                    Rectangle {
                        visible: !busy
                        width: (parent.width-232)/3; height: 55; y: 14; x: 201+index*(width+8); radius: 9
                        property bool selected: albumChoice===index
                        color: selected?accent:"#1a3e55"
                        Text { anchors.centerIn: parent; text: ["Nära","Översikt","Pilar"][index]; font.bold: true; color: parent.selected?"#071820":ink; font.pixelSize: 19 }
                        MouseArea { anchors.fill: parent; enabled: !busy; onClicked: albumChoice=index }
                    }
                }
                Image { x: busy?12:37; y: busy?19:12; width: busy?170:122; height: width
                    cache: false
                    source: guiding && albumFrame>=0?(navMode===12?"../route"+albumFrame+".png":"file:///Temp/PMB8_"+albumSession+"_"+albumFrame+".png"):
                            guiding?"../nav"+navIcon+".png":albumChoice===1?"../route28.png":useAlbum?"../route0.png":"../nav2.png"
                    opacity: guiding?1:0.76 }
                Text { visible: busy; x: 202; y: 22; text: navLabel+(navPaused?"     /     PAUS":""); font.pixelSize: 18; color: accent; font.bold: true }
                Text { x: 201; y: busy?59:82; width: parent.width-215; height: busy?78:60; wrapMode: Text.Wrap
                    text: guiding?distance(navDistance):navState===0?"Mellan mätarna":report(navState)
                    color: navState<0?amber:ink; font.pixelSize: guiding?52:navState===0?32:26; font.bold: true }
                Text { x: 202; y: busy?139:146; width: parent.width-215; wrapMode: Text.Wrap
                    text: guiding?["Följ spåret","Vänster","Höger","Mål","Vändning"][navIcon]+"    ·    "+distance(navLeft)+" kvar":
                          navState===0?report(0):albumStatus<0?"Reservläge med pilar":albumSent>0?albumSent+" kartbilder godkända av Sensus":navMode>=14?"GPS-svar "+navCount+"    ·    Med värden "+navGood:navSent+" uppdateringar godkända"
                    color: guiding?ink:muted; font.pixelSize: guiding?24:19 }
                Rectangle { visible: guiding; x: 20; y: 199; width: parent.width-40; height: 7; radius: 3; color: "#24485e"
                    Rectangle { width: parent.width*navPercent/100; height: 7; radius: 3; color: accent } }
            }
            Repeater {
                model: 4
                Rectangle {
                    visible: !guiding
                    property int action: [12,15,13,14][index]
                    y: 239+index*81; width: parent.width; height: 72; radius: 10
                    color: activeTest===action?"#16473f":"#132a3c"
                    Text { x: 18; y: 9; color: ink; font.pixelSize: 21; font.bold: true
                        text: ["Demo mellan mätarna","Kontrollera bilens GPS","Spela upp egen rutt","Matcha GPS mot rutt"][index] }
                    Text { x: 18; y: 39; color: muted; font.pixelSize: 17
                        text: ["30 s   /   Höger, vänster och mål","15 s   /   Ingen rutt behövs","63 s   /   Pontus.gpx på USB","Upp till 2 min   /   Kräver Pontus.gpx"][index] }
                    Rectangle { x: parent.width-158; y: 9; width: 148; height: 54; radius: 9
                        color: busy?"#1c3446":index?"#265069":accent
                        Text { anchors.centerIn: parent; text: activeTest===parent.parent.action?"Pågår":["Visa demo","Läs GPS","Spela upp","Matcha"][index]
                            font.pixelSize: 19; font.bold: true; color: busy?muted:index?ink:"#06212a" } }
                    MouseArea { anchors.fill: parent; enabled: !busy; onClicked: confirm=parent.action }
                }
            }
            Item {
                visible: guiding; width: parent.width; y: 239; height: 318
                Text { color: accent; font.pixelSize: 17; font.bold: true; text: "MELLAN MÄTARNA" }
                Text { anchors.right: parent.right; color: muted; font.pixelSize: 17
                    text: albumStatus<0?"Reservläge med pilar":navSent+" uppdateringar" }
                Repeater {
                    model: 3
                    Rectangle {
                        y: 34; x: index*(width+10); width: (parent.width-20)/3; height: 70; radius: 10
                        property bool chosen: (albumStatus<0?2:albumChoice)===index
                        property bool usable: allowMap!==0 || index===2
                        color: chosen?accent:usable?"#23516a":"#152a3a"
                        Text { anchors.centerIn: parent; font.pixelSize: 21; font.bold: true
                            color: parent.chosen?"#071820":parent.usable?ink:muted
                            text: ["Nära","Översikt","Pilar"][index] }
                        MouseArea { anchors.fill: parent; enabled: guiding && parent.usable && !parent.chosen
                            onClicked: { albumChoice=index; unit.testAsked(40+index) } }
                    }
                }
                Text { y: 126; color: ink; font.pixelSize: 20; font.bold: true
                    text: replaying?clockText(navSeconds)+"   /   "+clockText(navMode===12?27:60):"GPS-svar   "+navCount }
                Text { y: 126; anchors.right: parent.right; color: muted; font.pixelSize: 19
                    text: navPercent+" %    ·    "+distance(navTotal)+" totalt" }
                Repeater {
                    model: 3
                    Rectangle {
                        visible: replaying; y: 168; height: 72; width: (parent.width-20)/3; x: index*(width+10); radius: 10
                        color: index===1?"#226052":"#1c3c53"
                        Text { anchors.centerIn: parent; color: ink; font.bold: true; font.pixelSize: 22
                            text: ["−10 s",navPaused?"Fortsätt":"Pausa","+10 s"][index] }
                        MouseArea { anchors.fill: parent; enabled: replaying; onClicked: unit.testAsked(43+index) }
                    }
                }
                Text { y: replaying?258:176; width: parent.width; color: muted; font.pixelSize: 18; wrapMode: Text.Wrap
                    text: !allowMap?"Du startade utan tillfälliga bilder. Stoppa och välj en kartvy för att visa spåret.":
                          albumChoice===1?"Norr är uppåt. Den blå punkten följer spåret. Den orange ringen visar målet.":
                          albumChoice===0?"Färdriktningen är uppåt. Grönt visar vägen framåt. Orange markerar nästa sväng eller mål.":
                          "Pilen visar nästa riktningsändring på spåret." }
            }
            Text { y: 572; width: parent.width; wrapMode: Text.Wrap; font.pixelSize: 18
                color: albumClean<0 || albumStatus<0 || navRelease<0 || navGPSStop<0 || navCleanup<0?amber:accent
                text: navGPSStop<0?"GPS-stopp ej bekräftat. Stäng appen.":navRelease<0 || navCleanup<0?"Kontrollera mediarutan och välj ljudkälla igen.":
                      albumClean<0?"En tillfällig bild kunde inte raderas. Avsluta appen.":
                      albumStatus===-1?"Kunde inte skapa kartbild. Visar pilar i stället.":
                      albumStatus===-2?"Sensus nekade kartbilden. Provar pilar i stället.":
                      navMode===0?["Nära följer färdriktningen. Du kan byta vy under demot.","Översikt visar hela spåret med norr uppåt.","Pilar visar nästa riktningsändring utan tillfälliga bilder."][albumChoice]:
                      replaying?"Paus och spolning ingår i tidsgränsen på två minuter.":
                      (navTotal?distance(navTotal)+"   ·   "+navSent+" skickade   ·   ":"")+(navMode>=14?"GPS-svar "+navCount+"   ·   Med värden "+navGood:navRelease===1?"Ljudkälla släppt":"Uppspelning utan GPS") }
            Text { y: 608; width: parent.width; wrapMode: Text.Wrap; color: muted; font.pixelSize: 17
                text: "Endast parkerat. Musik kan pausas. Tryck på Start för att återgå till CarPlay." }
        }
        Item {
            visible: ready && cpPage
            x: 18; y: 88; width: panel.width-36
            Rectangle {
                width: parent.width; height: 128; radius: 14; color: "#103049"
                Text { x: 18; y: 14; text: "PONTUS RX     /     USB"; font.pixelSize: 17; color: accent; font.bold: true }
                Text { anchors.right: parent.right; anchors.rightMargin: 18; y: 14; color: muted; font.pixelSize: 17
                    text: busy?rxSeconds+" s":rxLast<0?"60 s   ·   Parkerat":"Senast   /   "+(rxLast>=3?wideTitle(rxLast):["Båda","Mittskärm","Bara karta"][rxLast]) }
                Text { x: 18; y: 44; text: rxStatus(); color: rxPhase<0?amber:ink; font.pixelSize: 25; font.bold: true }
                Text { x: 18; y: 89; font.pixelSize: 17; color: muted
                    text: "Telefon "+rxPhone+"   /   Svar "+rxAsked+"   /   Anslutningar "+rxJoined+"   /   Verifierad "+rxVerified }
            }
            Repeater {
                model: 3
                Rectangle {
                    y: 144; width: (parent.width-20)/3; height: 66; x: index*(width+10); radius: 10
                    color: index===rxChoice?accent:"#1a4059"
                    Text { anchors.centerIn: parent; text: ["Båda","Mittskärm","Bara karta"][index]; font.bold: true; font.pixelSize: 20; color: index===rxChoice?"#071820":ink }
                    MouseArea { anchors.fill: parent; enabled: !busy; onClicked: rxChoice=index }
                }
            }
            Rectangle {
                y: 226; width: parent.width; height: 162; radius: 12; color: "#102739"
                Repeater {
                    model: 3
                    Item {
                        width: parent.width; height: 54; y: 54*index
                        Text { x: 16; y: 15; text: rxLast>=3?["Bildyta","Kartbild","Förardisplay"][index]:["Mittskärm","Kartbild","Mediaruta"][index]; color: ink; font.pixelSize: 19; font.bold: true }
                        Text { x: 182; y: 15; color: muted; font.pixelSize: 18
                            text: rxLast>=3?[wideW+" × "+wideH+"   /   Qt-skärmar "+wideQt,rxLast===4?"Lokal testram":rxCluster+" inkomna   /   "+rxMaps+" kartbilder",wideReport()][index]:[rxMain+" inkomna   /   "+(rxLast===2?"visning avstängd":rxFrames+" visningsbilder"),rxCluster+" inkomna   /   "+(rxLast===1?"visning avstängd":rxMaps+" kartbilder"),rxLast===1?"Avstängd i detta test":rxAudio===-4?"Kartan slutade uppdateras":rxAudio<0?"Ljud eller bild nekades":rxPosted?"Bild "+rxPosted+" godkänd":rxAudio===1?"Begär ljudfokus":"Väntar på kartbild"][index] }
                    }
                }
            }
            Text { y: 400; color: rxClean<0?amber:muted; font.pixelSize: 16
                text: rxClean<0?"Tillfälliga bilder kan finnas kvar.":"Parkoppling "+rxPaired+"    ·    Chip "+rxChip+"    ·    Skärmval "+rxOffer+"    ·    Bildfel "+rxErrors }
            Rectangle {
                y: 441; width: parent.width; height: 67; color: busy?"#20415a":accent; radius: 10
                Text { anchors.centerIn: parent; font.pixelSize: 21; font.bold: true; color: busy?muted:"#071820"
                    text: busy?"Pågår   /   "+rxLabel:"Starta mottagare   /   "+rxLabel }
                MouseArea { anchors.fill: parent; enabled: !busy; onClicked: confirm=70+rxChoice }
            }
            Repeater {
                model: 2
                Rectangle {
                    y: 522; width: (parent.width-12)/2; x: index*(width+12); height: 62; radius: 10
                    color: busy?"#20415a":"#1c4963"
                    Text { anchors.centerIn: parent; text: index?"Hel kartvy   /   iPhone":"Testram   /   10 s"
                        font.bold: true; color: busy?muted:accent; font.pixelSize: 19 }
                    MouseArea { anchors.fill: parent; enabled: !busy; onClicked: confirm=index?73:74 }
                }
            }
            Text { y: 598; width: parent.width; wrapMode: Text.Wrap; font.pixelSize: 16; color: muted
                text: rxLast>=3 && wideRoute<0?"Endast förhandsvisning på mittskärmen. Välj Bara karta ovan för mediarutan.":"Testa ramen först. Hel kartvy kräver en separat skärm. För mediarutan, välj Visa nuvarande media i bilen." }
        }
        Rectangle {
            visible: ready && wideRun; anchors.fill: parent; color: "#081723"
            MouseArea { anchors.fill: parent }
            Text { x: 20; y: 20; color: ink; font.pixelSize: 26; font.bold: true; text: wideTitle(rxLast)+"    /    "+rxSeconds+" s" }
            Rectangle {
                anchors.right: parent.right; anchors.rightMargin: 16; y: 10; width: 160; height: 57; radius: 9; color: amber
                Text { anchors.centerIn: parent; text: "Stoppa"; color: "#071820"; font.pixelSize: 21; font.bold: true }
                MouseArea { anchors.fill: parent; onClicked: unit.halt("Stopp") }
            }
            Text { x: 20; y: 80; text: rxStatus(); font.pixelSize: 21; color: accent; font.bold: true }
            Text { x: 20; y: 115; text: wideReport()+"    /    Qt "+wideQt+"    /    "+wideW+" × "+wideH; color: wideRoute<0?amber:muted; font.pixelSize: 18 }
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter; y: 151; width: 640; height: 480; color: "#102739"
                Second {
                    visible: wideFrame!==0
                    wideSeq: unit.wideFrame; wideId: unit.rxId
                }
                Text { visible: wideFrame===0; anchors.centerIn: parent; color: muted; font.pixelSize: 22
                    horizontalAlignment: Text.AlignHCenter; text: "Kartbild från iPhone\n"+rxCluster+" inkomna   /   "+rxMaps+" avkodade" }
            }
            Text { x: 20; y: 650; color: accent; font.pixelSize: 18; font.bold: true
                text: wideRoute<0?"Endast förhandsvisning på mittskärmen":"Förhandsvisning   /   Kontrollera mellan mätarna" }
            Text { x: 20; y: 685; width: parent.width-40; wrapMode: Text.Wrap; color: muted; font.pixelSize: 16
                text: rxLast===4?"Syns hörnen 1–4 mellan mätarna?":"Verifierad "+rxVerified+"    /    Skärmval "+rxOffer+"    /    Kartbilder "+rxMaps+"    /    Bildfel "+rxErrors }

        }
        Item {
            visible: ready && mapPage
            x: 18; y: 88; width: panel.width-36
            Rectangle {
                width: parent.width; height: 118; radius: 14; color: "#0d2b40"
                Text { x: 18; y: 14; text: "FÖRARDISPLAY    /    LÄSLÄGE"; font.bold: true; font.pixelSize: 16; color: accent }
                Text { x: 18; y: 48; color: ink; font.pixelSize: 23; font.bold: true
                    text: mapRead===0?"Ingen avläsning":mapRead===1?"Läser två gånger…":mapRead===3?"Avbrutet":mapRead<0?"Kunde inte starta":(currentMap?"Avläsning ":"Tidigare avläsning ")+mapCount }
                Text { x: 18; y: 84; font.pixelSize: 16; color: muted; text: "Kartläget kan inte aktiveras här." }
                Rectangle { x: parent.width-213; y: 25; width: 195; height: 68; radius: 10; color: busy?"#23485c":accent
                    Text { anchors.centerIn: parent; text: busy?"Läser…":mapCount?"Läs igen":"Läs från bilen"; font.bold: true; color: busy?ink:"#071820"; font.pixelSize: 21 }
                    MouseArea { anchors.fill: parent; enabled: !busy; onClicked: confirm=19 }
                }
            }
            Text { y: 133; text: "LOKALA RÅVÄRDEN"; color: muted; font.pixelSize: 16; font.bold: true }
            Repeater {
                model: 4
                Rectangle {
                    x: (index%2)*(width+10); y: 163+Math.floor(index/2)*67
                    width: (parent.width-10)/2; height: 59; radius: 9; color: "#153649"
                    Text { x: 13; anchors.verticalCenter: parent.verticalCenter; text: ["Instrument","IHU-nivå","Bakgrund","Navigation*"][index]; color: ink; font.pixelSize: 18 }
                    Text { anchors.right: parent.right; anchors.rightMargin: 13; anchors.verticalCenter: parent.verticalCenter
                        text: unit.rawMap(index); font.bold: true; font.pixelSize: 19; color: currentMap && stableMap[index]>=0?accent:muted }
                }
            }
            Text { y: 299; width: parent.width; wrapMode: Text.Wrap; color: muted; font.pixelSize: 17
                text: "* Experimentellt värde. Ingen kod bekräftar att kartan är aktiverad. Okänt betyder att läsning saknas. Varierar betyder att svaren skilde sig." }
            Rectangle {
                y: 365; width: parent.width; height: 210; radius: 14; color: "#0d2b40"
                Text { x: 16; y: 12; color: ink; font.pixelSize: 21; font.bold: true; text: "Vilken bakgrund är vald i Sensus?" }
                Text { x: 16; y: 44; color: muted; font.pixelSize: 16; text: "Märk avläsningen här. Knapparna ändrar inget i bilen." }
                Repeater {
                    model: 3
                    Rectangle {
                        width: (parent.width-52)/3; height: 60; y: 79; x: 16+index*(width+10); radius: 9
                        property bool usable: currentMap && mapView>=0 && !busy
                        color: usable && mapSelection===index?accent:usable?"#23516a":"#193849"
                        Text { anchors.centerIn: parent; font.pixelSize: 19; font.bold: true; color: !parent.usable?muted:mapSelection===index?"#071820":ink
                            text: ["Tom","Media","Karta"][index]+(viewSamples[index]<0?"":"   ·   "+viewSamples[index]) }
                        MouseArea { anchors.fill: parent; enabled: parent.usable; onClicked: unit.labelView(index) }
                    }
                }
                Text { x: 16; y: 151; width: parent.width-32; wrapMode: Text.Wrap; color: accent; font.pixelSize: 17; text: mapResult }
            }
            Text { y: 588; width: parent.width; wrapMode: Text.Wrap; color: muted; font.pixelSize: 16
                text: "Byt bakgrund i Sensus och välj Läs igen när du kommer tillbaka. Värdena försvinner när appen avslutas." }
        }
        Item {
            visible: ready && benchPage; x: 18; y: 87; width: panel.width-36
            property int lineH: panel.height>=800?43:37
            id: bench
            Row {
                spacing: 9
                Repeater {
                    model: 3
                    Rectangle {
                        width: (bench.width-18)/3; height: 58; radius: 9
                        color: busy?"#1a3041":index?"#23485c":accent
                        Text { anchors.centerIn: parent; text: ["Kör hela testet","Bara bild","GPS + GPX"][index]
                            color: busy?muted:index?ink:"#071820"; font.pixelSize: 20; font.bold: true }
                        MouseArea { anchors.fill: parent; enabled: !busy; onClicked: confirm=16+index }
                    }
                }
            }
            Rectangle {
                y: 69; width: parent.width; height: 103; color: "#123049"; radius: 12
                Image { x: 8; y: 8; width: 87; height: 87; visible: showFrame && runArt!==""; source: visible?"../"+runArt+".png":"" }
                Text { x: 18; y: 32; visible: !showFrame || runArt===""; font.pixelSize: 27; font.bold: true; color: accent
                    text: !runNo?"01":testing?runSec+" s":"#"+summary.num }
                Text { x: 110; y: 13; font.pixelSize: 22; font.bold: true; color: ink
                    text: !runNo?"Biltest   /   ca 35 sekunder":testing?(showFrame?frameTitle+"    ·    "+runStep+"/20":runGPS===1?"Mäter GPS":"Förbereder"):
                            (summary.mode===16?"Hela testet":summary.mode===17?"Bild":"GPS")+"   ·   "+summary.sec+" s"+(previousRun?"   ·   Historik":"   ·   Senaste") }
                Text { x: 110; y: 49; width: parent.width-126; wrapMode: Text.Wrap; font.pixelSize: 18
                    color: testing || !runNo?muted:summary.alert?amber:accent
                    text: !runNo?"Ingen USB behövs. Välj Visa nuvarande media i förardisplayen.":testing?(showFrame?"Jämför med rutan mellan mätarna.":"Positioner och rutter sparas inte."):summary.caption }
            }
            Repeater {
                model: ["Självtest","Bildyta","Ljudfokus","Godkända anrop","GPS","Första / längsta paus","GPX / GPS","Avslut"]
                Rectangle {
                    y: 182+index*bench.lineH; width: bench.width; height: bench.lineH-2; radius: 5
                    color: index%2?"#102131":"#142838"
                    Text { x: 13; anchors.verticalCenter: parent.verticalCenter; text: modelData; color: muted; font.pixelSize: 17 }
                    Text { x: 210; width: parent.width-220; anchors.verticalCenter: parent.verticalCenter
                        text: runNo?summary.rows[index]:["Spår, svängar och GPS-format","Storlek och grafikstöd","Svarstid och försenade bilder","Text, pilar, karta och avstånd","Svar under 20 sekunder","Svarstider och ändrade värden","Valfri Pontus.gpx från USB","Bild, ljud och GPS"][index]
                        color: ink; font.pixelSize: 18; elide: Text.ElideRight }
                }
            }
            Item {
                y: 190+8*bench.lineH; width: parent.width
                Text { color: accent; font.pixelSize: 18; text: "Vad syntes mellan mätarna?" }
                Row {
                    y: 30; spacing: 7
                    Repeater {
                        model: ["Inget","Text","Pilar","Karta","Avstånd"]
                        Rectangle {
                            width: (bench.width-28)/5; height: 52; radius: 8
                            property bool selected: (summary.observed & (1<<index))!==0
                            color: selected?accent:"#213c51"
                            Text { anchors.centerIn: parent; text: modelData; font.pixelSize: 18; color: parent.selected?"#071820":ink }
                            MouseArea { anchors.fill: parent; enabled: !busy && runNo>0 && !previousRun && runMode!==18
                                onClicked: runSeen=index===0?(runSeen===1?0:1):((runSeen&30)^(1<<index)) }
                        }
                    }
                }
                Text { y: 94; width: parent.width; color: muted; font.pixelSize: 16; wrapMode: Text.Wrap
                    text: "T = text   ·   P = pilar   ·   M = karta   ·   D = avstånd. Anrop bekräftar inte visning. De fyra senaste körningarna finns kvar tills appen stängs." }
            }
        }
        }
        Rectangle {
            anchors.fill: parent; visible: ready && home; color: "#081522"
            MouseArea { anchors.fill: parent }
            Image { x: 24; y: 20; width: 58; height: 58; source: "../icon.png" }
            Text { x: 99; y: 30; font.pixelSize: 28; font.bold: true; color: ink; text: "Pontus Maps" }
            Text { anchors.right: parent.right; anchors.rightMargin: 26; y: 39; font.pixelSize: 16; color: muted; text: "IHU 3.0     /     0.12.0" }
            Rectangle {
                id: card
                x: 24; y: 104; width: parent.width-48; height: Math.min(290,panel.height-521)
                color: "#102e43"; radius: 18; clip: true
                Item {
                    width: 264; height: 280; anchors.verticalCenter: parent.verticalCenter; anchors.right: parent.right
                    opacity: liveRun?0.35:0.9
                    Repeater {
                        model: 6
                        Rectangle { x: 40; y: index*44+32; width: 285; height: 2; rotation: -24; color: "#255069" }
                    }
                    Repeater {
                        model: 5
                        Rectangle { x: 65+index*51; y: -30; height: 350; width: 2; rotation: -24; color: "#255069" }
                    }
                    Rectangle { x: 66; y: 152; height: 84; width: 9; color: accent; radius: 5 }
                    Rectangle { x: 66; y: 149; height: 9; width: 98; color: accent; radius: 5 }
                    Rectangle { x: 155; y: 69; height: 89; width: 9; color: accent; radius: 5 }
                    Rectangle { x: 155; y: 69; height: 9; width: 55; color: accent; radius: 5 }
                    Rectangle { x: 190; y: 57; width: 33; height: 33; radius: 17; color: amber; border.width: 6; border.color: "#103148" }
                    Rectangle { x: 49; y: 210; width: 43; height: 43; radius: 22; color: "#2399ed"; border.width: 5; border.color: "white" }
                }
                Rectangle { anchors.fill: parent; radius: 18; color: "#102e43"; opacity: liveRun || rxLast===5?0.65:0.1 }
                Text { x: 24; y: 22; font.pixelSize: 16; font.bold: true; color: accent
                    text: liveRun?(rxVerified===1?"IPHONE ANSLUTEN":"ANSLUTER VIA USB"):"MITTSKÄRM OCH FÖRARDISPLAY" }
                Text { x: 23; y: 53; color: ink; font.bold: true; font.pixelSize: homeTitle().length>23?26:34; text: homeTitle() }
                Text { x: 24; y: 109; width: parent.width-228; wrapMode: Text.Wrap; color: "#d5e7ee"; font.pixelSize: 19; text: homeHelp() }
            }
            Column {
                x: 24; y: card.y+card.height+18; width: parent.width-48; spacing: 14
                Rectangle {
                    width: parent.width; height: 112; radius: 13; color: "#102637"
                    Repeater {
                        model: 2
                        Item {
                            y: index*54; width: parent.width; height: 56
                            Rectangle { visible: index===1; x: 20; width: parent.width-40; height: 1; color: "#244256" }
                            Text { x: 20; anchors.verticalCenter: parent.verticalCenter; color: ink; font.pixelSize: 19; font.bold: true
                                text: index?"Mellan mätarna":"Mittskärm" }
                            Text { anchors.right: parent.right; anchors.rightMargin: 20; anchors.verticalCenter: parent.verticalCenter; color: liveRun?accent:muted; font.pixelSize: 19
                                text: !liveRun?(index?"Karta i mediarutan":"CarPlay via USB"):index?mapState():rxPicture?"Bild mottagen":"Väntar på bild" }
                        }
                    }
                }
                Rectangle {
                    width: parent.width; height: 78; radius: 14; color: liveRun?(rxPicture?accent:"#294a60"):accent
                    Text { anchors.centerIn: parent; color: liveRun && !rxPicture?ink:"#05222a"; font.bold: true; font.pixelSize: 25
                        text: liveRun?(rxPicture?"Visa CarPlay":"Väntar på CarPlay"):rxLast===5?"Starta CarPlay igen":"Starta CarPlay" }
                    MouseArea { anchors.fill: parent; enabled: !busy || (liveRun && rxPicture>0); onClicked: { if(liveRun) liveMenu=false; else unit.liveAction() } }
                }
                Item {
                    width: parent.width; height: 68
                    Repeater {
                        model: 2
                        Rectangle {
                            width: (parent.width-14)/2; height: 68; x: index*(width+14); radius: 12; color: liveRun && index?"#583135":"#183a50"
                            Text { anchors.centerIn: parent; font.pixelSize: 20; font.bold: true; color: liveRun && index?"#ffdcc9":ink
                                text: liveRun?(index?"Avsluta CarPlay":canResume?"Visa kartan igen":"Dölj kartan"):(index?"Testlägen":"GPX och verktyg") }
                            MouseArea { anchors.fill: parent
                                onClicked: {
                                    if(liveRun) {
                                        if(index) unit.halt("Avslutat")
                                        else unit.testAsked(canResume?77:76)
                                    } else if(!busy) {
                                        home=false;navPage=true;mapPage=false;benchPage=false;cpPage=index===1
                                        if(cpPage) {rxLast=-1;rxPhase=0}
                                    }
                                }
                            }
                        }
                    }
                }
                Text {
                    width: parent.width; wrapMode: Text.Wrap; color: rxClean<0?amber:muted; font.pixelSize: 16
                    text: liveRun?"Meny öppnar den här vyn. Hemknappen avslutar CarPlay. Ljud och Siri saknas.":"Starta när bilen står parkerad. Ljud och Siri saknas. Musik kan pausas. Tillfälliga bilder kan bli kvar vid fel."
                }
            }
        }
        Rectangle {
            anchors.fill: parent; visible: projecting; color: "#071820"
            Image { id: rxDisplay; anchors.fill: parent; cache: false; asynchronous: false
                fillMode: Image.PreserveAspectFit
                source: projecting?"file:///Temp/PMX"+rxId+"/screen"+(liveRun?1+(rxPicture-1)%8:rxPicture)+".bmp":""
            }
            MouseArea { anchors.fill: parent
                onClicked: {
                    var w=rxDisplay.paintedWidth, h=rxDisplay.paintedHeight
                    if(rxDisplay.status!==Image.Ready || !w || !h) return
                    var x=Math.floor((mouse.x-(width-w)/2)*748/w)
                    var y=Math.floor((mouse.y-(height-h)/2)*856/h)
                    if(x>=0 && x<748 && y>=0 && y<856) unit.testAsked(16777216+x+1024*y)
                }
            }
            Rectangle { anchors.right: parent.right; anchors.top: parent.top; width: 126; height: 55; radius: 9; color: amber
                Text { anchors.centerIn: parent; color: "#071820"; font.pixelSize: 19; font.bold: true; text: liveRun?"Meny":"Stopp "+rxSeconds }
                MouseArea { anchors.fill: parent; onClicked: {if(liveRun) liveMenu=true;else unit.halt("Stopp")} }
            }
        }
        Rectangle {
            anchors.fill: parent; visible: confirm!==0; color: "#0c1e2b"
            MouseArea { anchors.fill: parent }
            Column {
                x: 44; y: panel.height/2-166; width: panel.width-88; spacing: 19
                Text { text: "Står bilen parkerad?"; color: ink; font.pixelSize: 30; font.bold: true }
                Text { text: confirm>=73?wideTitle(confirm-70)+"   /   640 × 480":confirm>=70?"CarPlay   /   "+rxLabel:["","A    Egen mediakälla","B    Förardisplay","C    Pektest","B   Mätning   /   A   Format   /   C   Video och tryck","B    Separat testbild","A    Åtta kartbilder","C    Lokal H.264-video","D    Testton","","A    Tre bildformat","B    Läs instrumenttyp och vy","Demo    /    30 sekunder","GPX    /    Uppspelning","GPX    /    Bilens GPS","Bilens GPS    /    15 sekunder","Biltest    /    ca 35 sekunder","Bildserien    /    ca 35 sekunder","GPS och rutt    /    20 sekunder","Kartläge    /    Endast läsning"][confirm]
                    color: accent; font.pixelSize: 20; font.bold: true }
                Text { width: parent.width; height: 133; color: muted; font.pixelSize: 20; wrapMode: Text.Wrap
                    text: confirm===74?"Testram i tio sekunder på mittskärmen och en separat 640 × 480-skärm om den finns. Ingen telefon behövs. Stoppa direkt om instrumenten påverkas. Ingen rörelsekontroll.":
                        confirm===73?"Anslut efter start och välj en rutt i Apple Kartor. Provet pågår i 60 s utan ljud. Kartbilder sparas tillfälligt och kan bli kvar vid fel. Avsluta före körning. Ingen rörelsekontroll.":
                        confirm>=70?"Koppla ur telefonen och stäng andra CarPlay-appar. Skärmbilder och kartor lagras tillfälligt och kan bli kvar vid fel. Musik kan pausas. Endast parkerat, utan ljud. Avsluta före körning.":
                        (useAlbum && (confirm===13 || confirm===14)?"Tillfälliga bilder kan visa hela spåret och bli kvar vid fel. ":"")+
                        (confirm===19?"Läser lokala värden två gånger. Inga inställningar ändras. Ingen GPS eller ljudkälla används. ":"")+
                        (confirm===16 || confirm===17?"20 teststeg i mediarutan. Musik kan pausas. Titta mellan mätarna. ":"")+
                        (confirm===16 || confirm===18?"GPS och eventuell Pontus.gpx läses lokalt. ":"")+
                        (confirm===12?"Fiktiv rutt utan GPS. ":confirm===13?"Spelar upp Pontus.gpx från USB utan GPS. ":confirm===14?"Bilens GPS och Pontus.gpx i högst två minuter. ":confirm===15?"Räknar GPS-svar lokalt utan att spara positionen. ":"")+
                        (confirm>=12 && confirm<=14?"Musiken kan pausas. Avsluta före körning. ":"")+
                        (confirm===2 || confirm===4?"B öppnar och mäter den andra bildytan. ":"")+
                        (confirm===1?"A kan pausa ljudet. Titta mellan mätarna efter text och två omslag. ":"")+
                        (confirm===11?"Experiment för IHU 3.0. Läser två värden för instrumenttyp och vald bakgrund. Ändrar inga inställningar. ":"")+
                        (confirm===5?"Appen försöker visa en testbild på en separat skärm i 2,5 sekunder. Stoppa om instrumenten påverkas. ":"")+
                        (confirm===6?"Musik kan pausas. Titta efter M1–M8 mellan mätarna. ":"")+
                        (confirm===8?"Kontrollera att volymen är låg. En kort ton spelas på musikkanalen. Musiken kan pausas. Appen ändrar inte volymen. ":"")+
                        (confirm===10 || confirm===4?"Musik kan pausas. Jämför storleken på 1, 2 och 3 mellan mätarna. ":"")+
                        (confirm===7 || confirm===4?"Bildserie, sedan tre tysta filmer. ":"")+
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
            visible: movie; anchors.fill: parent; color: part===0?"#040a11":"transparent"
            Item {
                visible: movie && part===0
                clip: true
                x: movieFit?movieFit.x:0; y: movieFit?movieFit.y:0
                width: movieFit?movieFit.w:0; height: movieFit?movieFit.h:0
                Image {
                    id: atlas
                    source: movie && part===0?"../frames.png":""
                    width: parent.width*4; height: parent.height*4
                    x: -(atlasFrame%4)*parent.width
                    y: -Math.floor(atlasFrame/4)*parent.height
                }
            }
            Loader {
                id: player
                x: movieFit?movieFit.x:0; y: movieFit?movieFit.y:0
                width: movieFit?movieFit.w:0; height: movieFit?movieFit.h:0
                source: loadingClip?unit.videoSource:""
                onLoaded: if(item && loadingClip && item.openClip)
                    item.openClip(Qt.resolvedUrl("../"+["","screen.mp4","small.mp4","wide.mp4"][part]),part)
            }
            MouseArea {
                anchors.fill: parent
                onClicked: {
                    var q=Viewport.inverse(movieFit,mouse.x,mouse.y)
                    if(q) { videoX=Math.floor(q.x); videoY=Math.floor(q.y); videoTouches++ }
                }
            }
            Rectangle {
                x: 16; y: 34; width: 445; height: 79; radius: 9; color: "#09141f"
                Text { x: 16; y: 10; font.pixelSize: 20; font.bold: true; color: accent; text: part===0?"BILDSERIE   /   REFERENS":"H.264   "+part+" / 3    ·    "+sourceW+" × "+sourceH }
                Text { x: 16; y: 43; font.pixelSize: 18; color: ink
                    text: part===0?(atlas.status===Image.Ready?(atlasFrame+1)+" / 16    ·    Syns en rörlig karta?":"Laddar referensbilder"):progressMs+" ms   "+details+"   "+(videoX<0?"":videoX+", "+videoY+" px") }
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
