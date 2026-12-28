"""Exercise the actual QML offscreen with synthetic events. Nothing talks to a vehicle."""
import os, json
os.environ['QT_QPA_PLATFORM']='offscreen'
os.environ['QT_QUICK_BACKEND']='software'
from pathlib import Path
from PyQt5.QtCore import QUrl, Qt, QPoint, QPointF, QMetaObject, QObject, qInstallMessageHandler
from PyQt5.QtGui import QGuiApplication
from PyQt5.QtQuick import QQuickView
from PyQt5.QtTest import QTest

app=QGuiApplication([])
warnings=[]
def record(kind,context,message):
    print(message)
    if '.qml:' in message or 'ReferenceError' in message or 'TypeError' in message:
        warnings.append(message)
qInstallMessageHandler(record)
w=QQuickView()
w.setSource(QUrl.fromLocalFile(str(Path('build/pkg/qml/main.qml').resolve())))
root=w.rootObject()
assert root is not None, w.errors()
p=root.setProperty
# A deterministic progress source for UI tests. The packaged clip is independently decoded in video_test.py.
fixture=Path('build/Fixture.qml').resolve()
fixture.write_text('import QtQuick 2.0\nRectangle { color: "#123345"; property int fault: 0; property string detail: "S3 P1 V1 D1"; property int progressMs: 0; function openClip(url,mode) { if (url.toString().indexOf(".mp4")>=0) progressMs=5700 } }')
p('videoSource',QUrl.fromLocalFile(str(fixture)).toString())
def layout(state):
    p('safeX',8)
    p('safeWidth',748)
    p('safeY',320 if state==3 else 80)
    p('safeHeight',576 if state==3 else 856)
    p('touchY',499 if state==3 else 80)
    p('layoutState',state)
    QTest.qWait(60)
    assert root.property('above')==(179 if state==3 else 0)
asked=[]
root.testAsked.connect(lambda mode:asked.append(mode))
root.cancelAsked.connect(lambda:asked.append('stop'))
root.fullScreenAsked.connect(lambda:asked.append('full'))
p('installedMedia',15)
p('nativeReady',1)
w.show()
QTest.qWait(120)
def click(x,y):
    QTest.mouseClick(w,Qt.LeftButton,Qt.NoModifier,QPoint(x+root.property('safeX'),y+root.property('safeY')))
    QTest.qWait(60)
def snapshot(name):
    grab=root.grabToImage()
    assert grab is not None
    for _ in range(100):
        QTest.qWait(20)
        if not grab.image().isNull(): break
    image=grab.image()
    assert not image.isNull()
    image=image.copy(8,root.property('safeY'),748,root.property('safeHeight'))
    assert image.pixelColor(10,189 if name=="compact" else 10).alpha() == 255

    assert image.save('build/'+name+'.png')
def get(k):
    return root.property(k)
def begin(x,y,mode):
    click(x,y)
    assert get('confirm')==mode,(get('confirm'),mode)
    click(516,540)
    assert not get('confirm')
def finish(mode,state):
    p('activeTest',mode)
    p('resultA' if mode in (1,6,10) else 'resultB',state)
    p('activeTest',0)
    QTest.qWait(430)
def points(h):
    for x,y in [(54,54),(694,54),(694,h-54),(54,h-54),(374,h//2)]:
        click(x,y+(856-h)//2)
click(630,40)
assert not get('confirm') and not asked
layout(3)
click(630,219)
assert asked==['full']
snapshot('compact')
layout(4)
snapshot('start')
assert get('home')
click(360,575)
assert asked.pop()==75 and get('rxLast')==5
p('activeTest',20);p('rxPhase',2)
snapshot('connecting')
p('rxPhase',6);p('rxVerified',1);p('rxAudio',2)
# Prevent a missing-file load in the offscreen fixture, then render the menu.
p('liveMenu',True);p('rxPicture',282)
snapshot('live')
click(180,655);assert asked.pop()==76
p('rxEnabled',0);p('rxAudio',0)
click(180,655);assert asked.pop()==77
p('rxEnabled',1);p('rxPicture',0)
click(540,655);assert asked.pop()=='stop'
p('activeTest',0);p('rxPhase',22);p('rxVerified',0);p('liveMenu',False)
click(530,655)
assert get('cpPage') and not get('home')
click(620,40);assert get('home')
click(168,655);assert not get('home') and get('navPage')
click(130,38);assert get('home')
click(168,655)
snapshot('tools')
click(360,40)
assert get('cpPage') and asked==['full']
snapshot('carplay')
for i in [1,2,0]:
    click(135+i*240,265)
    assert get('rxChoice')==i
    begin(362,560,70+i)
    assert asked.pop()==70+i
p('activeTest',20);p('rxPhase',6);p('rxMain',38);p('rxCluster',10)
p('rxPhone',1);p('rxAsked',200);p('rxJoined',1);p('rxPaired',1);p('rxVerified',1);p('rxOffer',1)
p('rxFrames',6);p('rxMaps',2);p('rxPosted',2)
snapshot('receiver')
p('changingView',1);p('changingView',0)
assert asked.pop()=='stop'
p('activeTest',0)
begin(180,640,74)
assert asked.pop()==74
p('wideRoute',-2);p('wideQt',1);p('wideW',640);p('wideH',480)
p('rxPhase',7);p('wideFrame',-1);p('rxSeconds',10);p('activeTest',20)
assert get('wideRun')
snapshot('wide-test')
click(660,40)
assert asked.pop()=='stop'
p('activeTest',0);p('wideFrame',0)
begin(520,640,73)
assert asked.pop()==73
p('rxPhase',2);p('rxMaps',0);p('rxCluster',0);p('rxVerified',0);p('rxOffer',0);p('activeTest',20)
assert get('wideRun')
p('changingView',1);p('changingView',0)
assert asked.pop()=='stop'
p('activeTest',0);p('rxPhase',22);p('rxPhone',0);p('rxAsked',0);p('rxJoined',0);p('rxPaired',0)
snapshot('wide-result')
click(630,40); assert not get('cpPage') and get('home')
click(180,655)
assert get('navPage') and not get('home')
click(115,262)
assert get('mapPage')
def read_settings(view,nav):
    begin(615,140,19)
    assert asked.pop()==19
    p('activeTest',19); p('mapRead',1)
    assert not get('currentMap')
    p('mapKind',2); p('mapLevel',3); p('mapView',view); p('mapNav',nav)
    p('mapRead',2); p('activeTest',0)
    assert get('currentMap') and get('mapSelection')==-1
read_settings(0,-1)
click(120,563)
assert get('mapSelection')==0
layout(3); layout(4)
assert not get('currentMap')
click(360,563)
assert get('mapSelection')==0
read_settings(7,-1)
click(360,563)
assert 'olika koder' in get('mapResult')
snapshot('map-status')
read_settings(-2,4)
click(360,563)
assert get('mapSelection')==-1
read_settings(0,4)
click(360,563)
assert 'samma kod' in get('mapResult')
click(630,40)
assert get('navPage') and not get('mapPage') and asked==['full']
click(450,40)
assert get('benchPage')
snapshot('bench')
def bench_begin(action):
    begin([120,365,605][action-16],111,action)
    assert asked.pop()==action
    p('activeTest',action); p('runState',1); p('runStep',0)
    assert get('busy')
bench_begin(16)
p('runEngine',10); p('runFiles',18); p('runMedia',1); p('runGPS',1)
p('runQt',1); p('runSurface',2); p('runW',640); p('runH',480); p('runApi',15)
p('runGPX',-30); p('runFocus',130)
for i in range(1,21):
    p('runStep',i); p('runBits',(1<<i)-1)
    QTest.qWait(26)
    assert get('showFrame')
    if i==12: snapshot('maps')
    if i==18: snapshot('distance')
click(365,111)
assert not get('confirm')
p('runGPS',2); p('runGood',16); p('runCount',16); p('runFirst',130)
p('runGap',1100); p('runMedia',2); p('runSec',33)
p('runStop',1); p('runClean',1); p('runRelease',1); p('runState',2); p('activeTest',0)
click(85,670)
assert get('runSeen')==1,get('runSeen')
for x in [220,380,510,660]: click(x,670)
assert get('runSeen')==30,get('runSeen')
snapshot('bench-result')
bench_begin(18)
p('runMedia',0); p('runGPS',-33); p('runState',2); p('activeTest',0)
click(630,40)
assert get('previousRun')==1 and get('runSeen')==0
summary=get('summary')
assert (summary.toVariant() if hasattr(summary,'toVariant') else summary)['observed']==30
click(630,40)
assert get('previousRun')==0
for action in [17,16,18]:
    bench_begin(action)
    if action==16:
        p('changingView',1); p('changingView',0)
    else: click(630,40)
    assert asked.pop()=='stop'
    p('runState',3); p('activeTest',0)
for i in [1,2,3,0]:
    click(630,40)
    assert get('previousRun')==i
click(150,33)
assert get('navPage') and not get('benchPage')
assert get('useAlbum')
click(670,119)
assert not get('useAlbum')
begin(620,360,12)
assert asked.pop()==12
click(470,119)
assert get('useAlbum') and get('albumChoice')==1
begin(620,360,12)
assert asked.pop()==32
click(300,119)
assert get('albumChoice')==0
for y,action in [(360,12),(440,15),(520,13),(600,14)]:
    begin(620,y,action)
    assert asked.pop()==(action+10 if action!=15 else 15)
    p('activeTest',action); p('navMode',action)
    if action==12:
        p('navIcon',2); p('navDistance',120); p('navLeft',500); p('navPercent',8)
        p('albumStatus',1); p('albumFrame',2); p('albumSent',3)
        p('allowMap',1); p('navSeconds',2); p('navTotal',540)
        QTest.qWait(120); snapshot('nav')
        click(360,390); assert asked.pop()==41
        p('albumFrame',30)
        click(365,528); assert asked.pop()==44
        p('navPaused',1)
        click(125,528); assert asked.pop()==43
        click(615,528); assert asked.pop()==45
        snapshot('overview')
        click(610,390); assert asked.pop()==42
        click(125,390); assert asked.pop()==40
        p('navPaused',0)
        p('albumFrame',-1); p('albumStatus',-1)
        QTest.qWait(60); snapshot('album-fallback')
        p('albumStatus',0); p('albumSent',0)
    if action==14:
        p('navIcon',1); p('allowMap',0)
        click(365,528); click(360,390)
        assert asked==['full']
    click(630,40)
    assert asked.pop()=='stop'
    p('activeTest',0); p('navIcon',-1)
click(630,40)
assert not get('navPage')
click(160,34)
assert get('navPage')
click(630,40)
click(630,40)
assert get('confirm')==4
snapshot('confirm')
click(202,540)
assert not get('confirm') and asked==['full']
begin(630,40,4)
assert asked[-1]==2 and get('batch')==2
p('pixelW',640); p('pixelH',480); p('displayAPI',15); p('reader',1); p('qtCount',1)
finish(2,2)
assert asked==['full',2,10],asked
p('activeTest',10); p('resultA',1); p('granted',1)
p('frame',40); p('fileBits',3); p('stageA',2); p('accepted',3); p('waitMs',112)
click(630,122)
assert not get('confirm')
snapshot('artwork')
assert get('readAsked')==False
p('accepted',7); p('returned',1); p('cleanup',1)
finish(10,2)
assert get('movie')
QTest.qWait(550)
snapshot('reference')
QTest.qWait(4500)
assert [get(k) for k in ('v1','v2','v3')]==['5700 ms']*3, [get(k) for k in ('v1','v2','v3')]
assert get('profile')==0 and get('ready')
snapshot('touch')
click(600,280)
assert get('misses')==1 and get('hits')==0
points(856)
assert get('profile')==1
click(55,4)
assert get('hits')==0
snapshot('portrait')
points(840)
assert get('profile')==2
snapshot('landscape')
points(480)
assert not get('busy') and all('5/5' in get(k) for k in ['r0','r1','r2'])
click(279,363)
assert get('seen')==2
layout(3); layout(4)
assert get('returns')==2 and get('seen')==2
snapshot('results')
begin(520,121,2)
assert asked[-1]==2 and get('batch')==0
p('pixelW',0); p('pixelH',0); p('displayAPI',13)
finish(2,-8)
assert '640' not in get('reportB') and get('seen')==2
begin(630,642,1)
assert asked[-1]==1 and get('seen')==0
p('granted',0); p('accepted',0)
finish(1,-6)
snapshot('denied')
begin(630,449,3)
click(374,805)
assert not get('busy') and '0/5' in get('r0')
begin(630,449,3)
p('safeHeight',840)
assert not get('busy')
layout(4)
begin(630,40,4)
finish(2,-8)
assert asked[-1]==10
finish(10,-5)
QTest.qWait(5100)
assert get('profile')==0
layout(2)
assert not get('busy')
layout(4)
begin(630,40,4)
p('activeTest',2)
layout(3)
assert asked[-1]=='stop' and not get('batch')
p('activeTest',0)
layout(4)
QTest.qWait(420)
assert asked[-1]=='stop'
begin(630,40,4)
finish(2,-10)
assert not get('busy') and asked[-1]==2
begin(630,40,4)
click(630,40)
QTest.qWait(410)
assert not get('busy') and asked[-1]==2
begin(630,40,4)
finish(2,2)
p('returned',-1)
finish(10,2)
assert not get('busy')
click(630,40)
layout(2)
assert not get('confirm')
layout(4)
begin(630,124,11)
assert asked[-1]==11
p('dimKind',2); p('dimView',1)
finish(11,2)
assert 'Vy 1' in get('adviceB'),get('adviceB')
begin(630,124,11)
p('dimView',0)
finish(11,2)
assert '1 → 0' in get('adviceB')
p('qtCount',2)
begin(520,124,5)
assert asked[-1]==5
p('windowCode',-2)
finish(5,-13)
assert 'Qt' in get('adviceB')
begin(520,260,6)
assert asked[-1]==6 and get('mini') and not get('area')
p('returned',1); p('cleanup',-1)
finish(6,2)
assert 'Rensning nekad' in get('adviceA')
p('cleanup',1); p('returned',-1)
assert 'återlämning nekad' in get('adviceA')
begin(520,450,7)
assert get('movie')
click(374,428)
assert abs(get('videoX')-374)<=1 and abs(get('videoY')-420)<=1
QTest.qWait(300)
click(630,69)
assert not get('busy')
begin(520,645,8)
assert asked[-1]==8
p('toneState',-24); p('toneBlock',4); p('toneError',11); p('toneRate',44100)
assert 'B4' in get('toneReport') and '44100' in get('toneReport')
p('toneBlock',0); p('toneError',0)
p('toneState',2); p('toneRate',48000); p('toneReturn',1)
assert '48000' in get('toneReport') and get('returned')==-1
begin(630,260,10)
assert asked[-1]==10 and get('area')
p('cleanup',1); p('returned',1)
finish(10,2)
bad=Path('build/Blocked.qml').resolve()
bad.write_text('import QtQuick 2.0\nItem {property int progressMs: 0; property int fault: 5; property string detail: ""}')
p('videoSource',QUrl.fromLocalFile(str(bad)).toString())
begin(520,450,7)
QTest.qWait(5100)
assert all(get(k)=='Fel 5' for k in ('v1','v2','v3')) and not get('busy')
stuck=Path('build/Stuck.qml').resolve()
stuck.write_text('import QtQuick 2.0\nItem {property int progressMs: 0; property int fault: 0; property string detail: "S2 P0 V0 D0"}')
p('videoSource',QUrl.fromLocalFile(str(stuck)).toString())
begin(520,450,7)
p('videoTicks',15)
for i in [1,2,3]:
    for j in range(50):
        if get('part')==i and get('loadingClip'): break
        QTest.qWait(40)
    assert get('part')==i
    p('videoTicks',19)
    QTest.qWait(240)
assert not get('busy')
assert all(get(k)=='0 S2 P0 V0 D0' for k in ('v1','v2','v3'))
snapshot('timeout')
p('installedMedia',8)
begin(520,450,7)
p('videoTicks',15)
QTest.qWait(2130)
assert all(get(k)=='Fil saknas' for k in ('v1','v2','v3'))
p('installedMedia',15)
begin(520,450,7)
p('changingView',1)
assert not get('busy')
p('changingView',0)
begin(520,450,7)
layout(2)
assert not get('busy')
other=QQuickView()
other.setSource(QUrl.fromLocalFile(str(Path('build/pkg/qml/Second.qml').resolve())))
assert other.rootObject() is not None
other.show()
QTest.qWait(160)
preview=other.rootObject().grabToImage()
QTest.qWait(290)
assert preview.image().save('build/secondary.png')
other.rootObject().setProperty('wideSeq',-1)
other.resize(640,480)
QTest.qWait(120)
preview=other.rootObject().grabToImage()
QTest.qWait(290)
im=preview.image()
assert (im.width(),im.height())==(640,480)
assert im.pixelColor(320,1).name()=='#63efcc'
assert im.pixelColor(320,41).name()=='#ffbf66'
assert im.pixelColor(320,422).name()=='#ffbf66'
assert im.save('build/wide-frame.png')
other.hide()
assert not warnings,warnings
print('Qt Quick tests OK',asked)
