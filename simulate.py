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
def test(tmp,exe,missing_blue=False):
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
    ctor,dtor,opening,width,height,_,_,_,resource,register,ask,release=["??0NPrimarySurface@@QAA@XZ","??1NPrimarySurface@@UAA@XZ","?Open@NPrimarySurface@@QAAHHH@Z","?GetWidth@NSurface@@QAAHXZ","?GetHeight@NSurface@@QAAHXZ","?GetInstance@QVICIFBuiltInDIM@@SAPAV1@XZ","?Initialize@QVICIFBuiltInDIM@@QAAXXZ","?RequestSetNowPlayingInfo@QVICIFBuiltInDIM@@QBA_NUQVICIF_Common_String@@0000@Z","?GetInstance@QVICIFResourceStat@@SAPAV1@XZ","?SetOnEventCallback@QVICIFResourceStat@@QAA_NPAVAbstractQVICIFResourceStatCallBack@@@Z","?RequestAudioOutputEntertainment@QVICIFResourceStat@@QBA_NXZ","?ReportStoppedOutEntertainment@QVICIFResourceStat@@QBA_NXZ"]
    events=[]
    listener=0
    graphics=('?Show@NPrimarySurface@@QAAXH@Z','?Hide@NPrimarySurface@@QAAXH@Z',
              '?Flip@NPrimarySurface@@QAAXHH@Z','?WaitForFlipDone@NPrimarySurface@@QAAXXZ')
    def resolve(p,t):
        name=p.wstr(p.arg(1))
        if p.arg(0)==101:
            assert name in (DIM,INIT,SET,resource,register,ask,release)
            if mode=='no_audio' and name==release: return 0
            return 0 if mode=='missing' else p.stub(name)
        if p.arg(0)==102:
            if name in graphics:
                if mode=='no_hide' and name==graphics[1]: return 0
                return p.stub('never_call_graphics')
            assert name in (ctor,dtor,opening,width,height),name
            if mode=='partial' and name==dtor: return 0
            return p.stub(name)
        return arm.late_function(p,t)
    def listen(p,t):
        nonlocal listener
        listener=p.arg(1)
        assert p.arg(0)==0x70221000
        return int(mode!='no_listener')
    def record(name,value):
        def fn(p,t):
            events.append(name)
            if name in ('request','release'): assert p.arg(0)==0x70221000
            if name=='open': assert (p.arg(1),p.arg(2))==(1,1)
            return value() if callable(value) else value
        return fn
    arm.CALLS.update({ctor:record('make',0), dtor:record('end',0),
        opening:record('open',lambda:int(mode!='denied')),
        width:record('width',lambda:800 if mode=='other' or (mode=='unstable' and events.count('width')==2) else 0 if mode=='invalid' else 640),height:record('height',480),
        resource:lambda p,t:0x70221000,register:listen,
        ask:record('request',lambda:int(mode!='ask_fails')),
        release:record('release',lambda:int(mode!='release_fails'))})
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
            assert fields[3:] in (['A0 / TEXT',''],['A1 / BLUE',APP+'blue.png'],['A2 / ORANGE',APP+'orange.png'])
        calls.append(fields[3])
        return int(mode!='refused' and not (mode=='reject_text' and fields[3]=='A0 / TEXT') and not (mode=='reject_second' and fields[3]=='A2 / ORANGE') and not (mode=='clear_error' and not any(fields)))
    def attributes(p,t):
        if mode=='no_blue' and p.wstr(p.arg(0))==APP+'blue.png': return arm.INVALID
        return 0x80 if p.wstr(p.arg(0)) in (APP+'qml\\main.qml',APP+'blue.png',APP+'orange.png') else arm.INVALID
    arm.CALLS.update(LoadLibraryW=load,GetProcAddressW=resolve,GetFileAttributesW=attributes,
                     GetTickCount=lambda p,t: (unit.ticks()+shift)&0xffffffff)
    arm.CALLS.update({DIM:lambda p,t:0x70220000,INIT:lambda p,t:0,SET:submit})
    mode='no_blue' if missing_blue else 'normal'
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
    def audio(slot,yes):
        assert listener
        addr=proc.u32(proc.u32(listener)+4*slot)
        unit.call(proc,thread,addr,listener,yes)
        unit.run(2,until=lambda:thread.inside=='exec')
    for mode,expected in [] if missing_blue else [('missing',-7),('partial',-7),('denied',-8),('other',-9),('unstable',-12),('invalid',-12),('no_hide',2),('normal',2),('stop',3),('hide',3)]:
        events.clear()
        start(2)
        if mode=='stop': emit('cancelAsked')
        elif mode=='hide': layout(2)
        else: advance(500)
        assert not val('activeTest') and not calls
        dims=[val('pixelW'),val('pixelH')]
        assert val('resultB')==expected,(mode,val('resultB'),events)
        assert dims==([640,480] if expected==2 else [800,480] if expected==-9 else [0,0]),dims
        assert events==(['make','open','width','height','width','height','end'] if expected in (2,-9,-12) else
                        ['make','open','end'] if expected==-8 else []),events
        api=val('displayAPI')
        assert api==(-1 if mode in ('missing','stop','hide') else 13 if mode=='no_hide' else 15), (mode,api)
        results['B_'+mode]=[expected,*dims,api]
        if mode=='hide': layout(4)
        proc.check_all()
    for mode,expected in [('no_blue',4)] if missing_blue else [('missing',-2),('no_audio',-2),('no_listener',-2),('ask_fails',-5),
                          ('timeout',-6),('denied',-5),('early_stop',3),('refused',-3),
                          ('normal',2),('slow',2),('reject_second',4),('reject_text',4),('clear_error',2),('stop',3),
                          ('hide',3),('lost',-11),('release_fails',2)]:
        events.clear()
        calls.clear()
        start(1)
        assert not calls and not val('granted'),mode
        if expected!=-2 and mode!='ask_fails':
            assert events==['request']
            start(2)
            assert val('activeTest')==1 and not calls
            if mode=='timeout': advance(3200)
            elif mode=='early_stop': emit('cancelAsked')
            elif mode=='denied':
                audio(4,0)
                advance(250)
            else:
                if mode=='slow': advance(1600)
                audio(4,1)
                advance(200)
                assert val('granted')==1 and calls==['A0 / TEXT'],(mode,prop,calls)
                if mode=='slow': assert val('waitMs')>1500
                if mode=='stop': emit('cancelAsked')
                elif mode=='hide': layout(2)
                elif mode=='lost':
                    audio(6,0)
                    advance(500)
                else:
                    advance(3000)
                    assert val('stageA')==2
                    advance(3000)
                    assert val('stageA')==3
                    advance(3000)
                mask={'reject_second':3,'reject_text':6,'refused':0,'stop':1,'hide':1,'lost':1,'no_blue':5}.get(mode,7)
                assert val('accepted')==mask,(mode,prop,calls)
                want=['A0 / TEXT']
                if mode not in ('stop','hide','lost'):
                    if mode!='no_blue': want.append('A1 / BLUE')
                    want.append('A2 / ORANGE')
                if mode not in ('refused','lost'):
                    want.append('')
                    assert val('cleanup')==(-1 if mode=='clear_error' else 1)
                assert calls==want,(mode,calls,want)
                if mode=='hide': layout(4)
        if expected in (-2,-5,-6) or mode=='early_stop': assert not calls
        assert events==([] if expected==-2 else ['request','release']),events
        assert val('returned')==(0 if expected==-2 else -1 if mode=='release_fails' else 1)
        assert not val('activeTest') and val('resultA')==expected,(mode,prop)
        results['A_'+mode]=[expected,val('granted'),val('accepted'),val('cleanup'),val('returned')]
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
        for f in (EXE,'blue.png','orange.png','map.png','qml/main.qml','qml/Viewport.js','ManifestFile.ini'):
            assert z.read(f)==(BUILD/'pkg'/f).read_bytes()
        exe=Path(tmp)/EXE
        exe.write_bytes(z.read(EXE))
        saved=arm.CALLS.copy()
        results=test(tmp,exe)
        arm.CALLS.update(saved)
        results.update(test(tmp,exe,True))
    data={'scope':'Packaged ARM binary on simulated IHU 3.0. Simulated Qt, clock and display interfaces. No vehicle.',
          'version':app['version'],'package_sha256':app['sha256'],'cases':results}
    (BUILD/'simulation.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
