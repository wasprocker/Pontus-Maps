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
click(645,40)
assert not root.property('confirm') and not asked
layout(4)
assert root.property('choice')==2
snapshot('start')
click(160,111)
click(645,40)
assert root.property('confirm') and not asked
snapshot('confirm')
click(190,505)
assert not root.property('confirm') and not asked
click(645,40)
click(540,505)
assert asked==[1] and not root.property('confirm')
p('activeTest',1)
p('resultA',1)
assert 'Inväntar' in root.property('reportA')
p('granted',1)
p('accepted',1)
p('frame',20)
click(530,111)
assert root.property('choice')==1
snapshot('artwork')
p('accepted',2)
p('frame',46)
click(645,40)
assert asked==[1,'stop']
p('cleanup',1)
p('resultA',3)
p('activeTest',0)
click(640,633)
assert root.property('seen')==4
click(645,40)
click(540,505)
assert root.property('seen')==0 and asked[-1]==1
p('resultA',2)
click(640,633)
click(530,111)
assert root.property('choice')==2
click(645,40)
click(530,505)
assert asked==[1,'stop',1,2]
p('activeTest',2)
p('pixelW',0)
p('frame',45)
p('resultB',1)
QTest.qWait(120)
snapshot('measuring')
layout(2)
assert asked[-1]=='stop'
p('activeTest',0)
p('resultB',3)
layout(4)
assert root.property('seen')==4 and '2/2' in root.property('reportA')
p('pixelW',640)
p('pixelH',480)
p('resultB',2)
assert '640 × 480' in root.property('reportB')
QTest.qWait(100)
snapshot('results')
p('resultB',-8)
p('pixelW',0)
p('pixelH',0)
assert '640' not in root.property('reportB')
p('resultA',-3)
p('cleanup',-1)
p('accepted',1)
layout(3)
snapshot('compact')
click(460,219)
assert asked[-1]=='full'
click(645,219)
assert root.property('confirm')
layout(4)
assert not root.property('confirm')
assert not warnings,warnings
print('Qt Quick tests OK',asked)
