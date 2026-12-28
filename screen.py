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
    p('resultA' if mode==1 else 'resultB',state)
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
click(630,40)
assert get('confirm')==4
snapshot('confirm')
click(202,540)
assert not get('confirm') and asked==['full']
begin(630,40,4)
assert asked[-1]==2 and get('batch')==2
p('pixelW',640); p('pixelH',480); p('displayAPI',15)
finish(2,2)
assert asked==['full',2,1],asked
p('activeTest',1); p('resultA',1); p('granted',1)
p('frame',40); p('fileBits',3); p('stageA',2); p('accepted',3); p('waitMs',112)
click(630,122)
assert not get('confirm')
snapshot('artwork')
p('accepted',7); p('returned',1); p('cleanup',1)
finish(1,2)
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
assert get('returns')==1 and get('seen')==2
snapshot('results')
begin(630,121,2)
assert asked[-1]==2 and get('batch')==0
p('pixelW',0); p('pixelH',0); p('displayAPI',13)
finish(2,-8)
assert '640' not in get('reportB') and get('seen')==2
begin(630,257,1)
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
assert asked[-1]==1
finish(1,-5)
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
finish(1,2)
assert not get('busy')
click(630,40)
layout(2)
assert not get('confirm')
assert not warnings,warnings
print('Qt Quick tests OK',asked)
