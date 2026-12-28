"""Run the packaged ARM binary on simulated IHU 3.0.
Qt and DIM calls are simulated. No firmware, audio or vehicle is used.
"""
import ctypes
import hashlib
import json
from pathlib import Path
import random
import struct
import sys
import tempfile
from unittest.mock import patch, MagicMock
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
BUILD = ROOT/'build'
STORE = BUILD/'repository'
sys.path.insert(0,str(ROOT/'vendor/tests'))
# The pinned SPAppstore simulator sets Win32 function signatures at import.
# This test supplies an in-memory disk and does not call any host Win32 API.
with patch.object(ctypes,'WinDLL',create=True,return_value=MagicMock()):
    import arm_unit as arm
arm.k32 = None


APP='\\HDD3\\Qt\\0x000000B8\\app\\'
EXE='PontusMaps.exe'
DIM='?GetInstance@QVICIFBuiltInDIM@@SAPAV1@XZ'
INIT='?Initialize@QVICIFBuiltInDIM@@QAAXXZ'
SET='?RequestSetNowPlayingInfo@QVICIFBuiltInDIM@@QBA_NUQVICIF_Common_String@@0000@Z'
def test(tmp,exe):
    unit=arm.Unit('3.0',tmp,quiet=True)
    shift=0
    calls=[]
    mode='normal'
    original=arm.CALLS['LoadLibraryW']
    def load(p,t):
        name=p.wstr(p.arg(0)).lower()
        if name=='\\windows\\qtvictoriaif.dll': return 101
        if name=='\\windows\\graphicslib.dll': return 0 if mode=='missing' else 102
        return original(p,t)
    def resolve(p,t):
        name=p.wstr(p.arg(1))
        if p.arg(0)==101:
            assert name in (DIM,INIT,SET)
            return 0 if mode=='missing' else p.stub(name)
        if p.arg(0)==102:
            assert name.startswith(('?Open@','?GetWidth@','?GetHeight@','?Show@','?Flip@','?WaitForFlipDone@'))
            if mode=='partial' and name.startswith('?Show@'): return 0
            return p.stub('must_not_call_graphics')
        return arm.late_function(p,t)
    def submit(p,t):
        assert p.arg(0)==0x70220000
        fields=[]
        for i in range(1,6):
            ptr=p.arg(i)
            val=p.cstr(p.u32(ptr))
            assert p.u32(ptr+4)==(len(val)+1 if val else 0)
            fields.append(val)
        if any(fields):
            assert fields[:3]==['Pontus Maps','DISPLAY TEST','Not navigation']
            assert fields[3:] in (['A1 / BLUE',APP+'blue.png'],['A2 / ORANGE',APP+'orange.png'])
        calls.append(fields[-1])
        return int(mode!='refused' and not (mode=='reject_second' and fields[3]=='A2 / ORANGE') and not (mode=='clear_error' and not any(fields)))
    def attributes(p,t):
        return 0x80 if p.wstr(p.arg(0)) in (APP+'qml\\main.qml',APP+'blue.png',APP+'orange.png') else arm.INVALID
    arm.CALLS.update(LoadLibraryW=load,GetProcAddressW=resolve,GetFileAttributesW=attributes,
                     GetTickCount=lambda p,t: (unit.ticks()+shift)&0xffffffff)
    arm.CALLS.update({DIM:lambda p,t:0x70220000,INIT:lambda p,t:0,SET:submit})
    proc=unit.start(APP+EXE,str(exe),'0x000000B8 0x00000004 "" ""')
    thread=proc.threads[0]
    unit.run(10,until=lambda:thread.inside=='exec')
    qt=proc.qt
    prop=qt['props']
    def val(k): return ctypes.c_int32(prop.get(k,0)).value
    def emit(n): unit.emit(proc,n+'()')
    def layout(n):
        emit('notifyWillSetWidgetState')
        unit.layout={2:(0,0,0,0,0,0,2),3:(8,320,748,576,8,499,3),4:(8,80,748,856,8,80,4)}[n]
        emit('notifyDidSetWidgetState')
        assert prop['layoutState']==n
    def start(which):
        receiver,slot=qt['links']['testAsked(int)']
        assert slot=='onGesture(int)'
        argv=proc.alloc(16)
        proc.w32(argv,0,argv+8,which,0)
        unit.call(proc,thread,proc.u32(proc.u32(receiver)+8),receiver,0,4,argv)
        unit.run(2,until=lambda:thread.inside=='exec')
    def advance(ms):
        nonlocal shift
        shift+=ms
        unit.run(0.23)
    emit('frameSwapped')
    layout(2)
    assert qt['tile']==('Pontus Maps',APP+'tile_icon.png'),qt['tile']
    layout(3)
    emit('fullScreenAsked')
    layout(4)
    assert not calls and val('nativeReady')==1 and prop['safeHeight']==856
    start(0); start(9)
    assert not calls and not val('activeTest')
    results={}
    for mode in ('missing','refused','normal','reject_second','clear_error','stop','hide'):
        calls.clear()
        start(1)
        if mode in ('missing','refused'):
            assert val('resultA')==(-2 if mode=='missing' else -3)
            assert len(calls)==int(mode=='refused')
        else:
            assert val('accepted')==1 and val('activeTest')==1
            start(2)
            assert val('activeTest')==1 and len(calls)==1
            if mode=='stop': emit('cancelAsked')
            elif mode=='hide': layout(2)
            else:
                advance(4100)
                assert val('accepted')==(1 if mode=='reject_second' else 2)
                advance(4100)
            assert val('resultA')==(-3 if mode=='reject_second' else 3 if mode in ('stop','hide') else 2)
            assert calls==[APP+'blue.png']+([] if mode in ('stop','hide') else [APP+'orange.png'])+[''],calls
            assert val('cleanup')==(-1 if mode=='clear_error' else 1)
            if mode=='hide': layout(4)
        assert not val('activeTest')
        results['A_'+mode]=[val('resultA'),val('accepted'),val('cleanup')]
        proc.check_all()
    # A successfully loaded DLL stays resident for this process. Exercise
    # the missing DLL before a successful load, then vary its exports.
    for mode,mask in [('missing',-1),('normal',63),('partial',55),('stop',63),('hide',63)]:
        calls.clear()
        start(2)
        assert val('activeTest')==2 and val('graphics')==mask,(mode,val('activeTest'),val('graphics'))
        advance(1600)
        assert 0<val('frame')<80
        if mode=='stop': emit('cancelAsked')
        elif mode=='hide': layout(2)
        else: advance(6600)
        assert not val('activeTest') and not calls
        assert val('resultB')==(3 if mode in ('stop','hide') else 2)
        results['B_'+mode]=[val('resultB'),mask]
        proc.check_all()
    return results

if __name__=='__main__':
    random.seed(3017)
    index=json.loads((STORE/'spappstore.json').read_text())
    assert index['discoverable'] is False
    app=index['apps'][0]
    assert app['id'].lower()=='0x000000b8' and app['ihu']==['3.0']
    archive=STORE/app['url']
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==app['sha256']
    with tempfile.TemporaryDirectory() as tmp, ZipFile(archive) as z:
        assert z.testzip() is None
        for f in (EXE,'blue.png','orange.png','map.png','qml/main.qml','ManifestFile.ini'):
            assert z.read(f)==(BUILD/'pkg'/f).read_bytes()
        exe=Path(tmp)/EXE
        exe.write_bytes(z.read(EXE))
        results=test(tmp,exe)
    data={'scope':'Packaged ARM binary on simulated IHU 3.0. Simulated Qt, clock and display interfaces. No vehicle.',
          'version':app['version'],'package_sha256':app['sha256'],'cases':results}
    (BUILD/'simulation.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
