"""Run the packaged ARM binary on simulated IHU 3.0.
Qt and DIM calls are simulated. No firmware, audio or vehicle is used.
"""
import ctypes
import io
from PIL import Image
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
        if name=='coredll.dll': return 104
        if name=='\\windows\\appsettinglib.dll': return 105
        if name=='\\windows\\qt5gui.dll': return 103
        if name=='\\windows\\graphicslib.dll': return 0 if mode=='missing' else 102
        return original(p,t)
    ctor,dtor,opening,width,height,_,_,_,resource,register,ask,release=["??0NPrimarySurface@@QAA@XZ","??1NPrimarySurface@@UAA@XZ","?Open@NPrimarySurface@@QAAHHH@Z","?GetWidth@NSurface@@QAAHXZ","?GetHeight@NSurface@@QAAHXZ","?GetInstance@QVICIFBuiltInDIM@@SAPAV1@XZ","?Initialize@QVICIFBuiltInDIM@@QAAXXZ","?RequestSetNowPlayingInfo@QVICIFBuiltInDIM@@QBA_NUQVICIF_Common_String@@0000@Z","?GetInstance@QVICIFResourceStat@@SAPAV1@XZ","?SetOnEventCallback@QVICIFResourceStat@@QAA_NPAVAbstractQVICIFResourceStatCallBack@@@Z","?RequestAudioOutputEntertainment@QVICIFResourceStat@@QBA_NXZ","?ReportStoppedOutEntertainment@QVICIFResourceStat@@QBA_NXZ"]
    stopped=release
    release='?ReleaseAudioOutputEntertainment@QVICIFResourceStat@@QBA_NXZ'
    events=[]
    listener=0
    graphics=('?Show@NPrimarySurface@@QAAXH@Z','?Hide@NPrimarySurface@@QAAXH@Z',
              '?Flip@NPrimarySurface@@QAAXHH@Z','?WaitForFlipDone@NPrimarySurface@@QAAXXZ')
    media='?GetInstance@QVICIFMedia@@SAPAV1@XZ'
    waveid='?GetWaveDeviceId@QVICIFMedia@@QBA_NW4QVICIF_SOUND_WAVE_DEVICE_TYPE@1@PAK@Z'
    def device(p,t):
        assert p.arg(0)==0x70222000 and p.arg(1)==4
        p.w32(p.arg(2),7)
        return int(mode!='no_channel')
    def wave(name):
        def fn(p,t):
            events.append(name)
            if name=='waveOutOpen':
                assert p.arg(1)==7
                hz=p.u32(p.arg(2)+4)
                assert hz in (48000,44100)
                if mode=='bad_open' or (mode=='fallback' and hz==48000): return 32
                p.w32(p.arg(0),1002)
                return 0
            assert p.arg(0)==1002
            if name=='waveOutWrite':
                buf=p.arg(1)
                assert p.arg(2)==32
                n=p.u32(buf+4)
                assert n==1920
                if events.count(name)==1: assert p.u32(p.u32(buf))==0
                assert p.u32(p.u32(buf)+4*200)!=0
                if mode=='third_write' and events.count(name)==3: return 8
                if mode=='bad_write': return 6
                if mode not in ('timeout_tone','abort_tone','lost_tone','swipe_tone'): p.w32(buf+16,1)
            if name=='waveOutPrepareHeader':
                assert p.arg(2)==32 and p.u32(p.arg(1)+4)==1920
                if mode=='bad_prepare': return 7
                if mode=='eleven_twice': return 11
                if mode=='eleven' and events.count(name)==4: return 11
            return 0
        return fn
    wave_names=['waveOut'+x for x in ('Open','PrepareHeader','Write','Reset','UnprepareHeader','Close')]
    arm.CALLS.update({media:lambda p,t:0x70222000,waveid:device})
    arm.CALLS.update({n:wave(n) for n in wave_names})
    bg='?GetDriverDisplayBackGroundSettings@APS_UserDataSetting@@QAAEXZ'
    kind='?GetCombinedInstrument@APS_SharedMemoryCarConfigGetter@@QAAEXZ'
    sm,sd,um,ud=['??'+a+'APS_'+b+'Setting@@'+c+'@XZ' for b in ['System','UserData'] for a,c in [('0','QAA'),('1','UAA')]]
    level='?GetIHULevel@APS_SharedMemoryCarConfigGetter@@QAAEXZ'
    navopt='?GetNavigationSystemAndInternetMap@APS_SharedMemoryCarConfigGetter@@QAAEXZ'
    settings=[sm,sd,um,ud,bg,kind,level,navopt]
    def make_setting(p,t):
        events.append('make_setting')
        return p.arg(0)
    gps=['?GetInstance@QVICIFLocation@@SAPAV1@XZ','?Initialize@QVICIFLocation@@QAAXXZ',
         '?SetOnEventCallback@QVICIFLocation@@QAA_NPAVAbstractQVICIFLocationCallback@@@Z',
         '?RequestGNSSData@QVICIFLocation@@QBA_N_N@Z']
    client=0
    def subscribe(p,t):
        nonlocal client
        client=p.arg(1)
        return 1
    def toggle(p,t):
        events.append('gps_on' if p.arg(1) else 'gps_off')
        return int(mode!='stop_failure' or p.arg(1))
    arm.CALLS.update({gps[0]:lambda p,t:0x70223000,gps[1]:lambda p,t:0,gps[2]:subscribe,gps[3]:toggle})
    usb=r'\UH0\Pontus.gpx'
    trail=b'<gpx><rte><rtept lat="60" lon="15"/><rtept lat="60.001" lon="15"/><rtept lat="60.001" lon="15.002"/></rte></gpx>'
    long_usb=r'\UH12\Pontus.gpx'
    def mount(p,t):
        assert p.wstr(p.arg(0))==r'\UH*'
        if mode!='long_usb': return arm.INVALID
        addr=p.arg(1)
        p.w32(addr,16)
        p.uc.mem_write(addr+40,'UH12\0'.encode('utf-16le'))
        return 80
    def read_gpx(p,t):
        assert p.arg(2)==len(trail)
        p.uc.mem_write(p.arg(1),b'?'*len(trail) if mode=='bad_gpx' else trail)
        p.w32(p.arg(3),len(trail))
        return 1
    covers={}
    rendered=[]
    opened=''
    def write_cover(p,t):
        assert p.arg(0)==82 and opened and 25000<p.arg(2)<27000
        png=bytes(p.uc.mem_read(p.arg(1),p.arg(2)))
        with Image.open(io.BytesIO(png)) as im:
            assert im.size==(160,160)
            im.verify()
        with Image.open(io.BytesIO(png)) as im:
            rendered.append(im.convert('RGB').tobytes())
        covers[opened]=png
        p.w32(p.arg(3),len(png)-int(mode=='short_album'))
        return 1
    def remove_cover(p,t):
        path=p.wstr(p.arg(0))
        assert path in covers,path
        if mode=='busy_album': return 0
        del covers[path]
        return 1
    def open_gpx(p,t):
        nonlocal opened
        if p.wstr(p.arg(0)).startswith('\\Temp\\PMB8_'):
            assert p.arg(1)==0x40000000 and p.arg(4)==1
            if mode=='no_temp': return arm.INVALID
            opened=p.wstr(p.arg(0))
            assert opened not in covers and len(covers)<3
            covers[opened]=b''
            return 82
        assert p.wstr(p.arg(0)) in (usb,long_usb) and p.arg(1)==0x80000000 and p.arg(4)==3
        return 81
    def resolve(p,t):
        name=p.wstr(p.arg(1))
        if p.arg(0)==101:
            if name in gps: return 0 if mode=="missing_gps" else p.stub(name)
            assert name in (DIM,INIT,SET,resource,register,ask,release,stopped,media,waveid)
            if mode=='no_audio' and name==release: return 0
            return 0 if mode=='missing' else p.stub(name)
        if p.arg(0)==105:
            assert name in settings,name
            if mode=='absent_nav' and name==navopt: return 0
            if mode=='no_settings': return 0
            if (mode=='no_reader' and name==bg) or (mode=='no_user_drop' and name==ud): return 0
            return p.stub(name)
        if p.arg(0)==104:
            assert name in wave_names
            return 0 if mode=='no_wave' else p.stub(name)
        if p.arg(0)==103:
            if mode=='unsupported': return 0
            return p.stub('second_'+name.split('@')[0][1:])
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
        stopped:record('stopped',1),
        release:record('release',lambda:int(mode!='release_fails'))})
    arm.CALLS.update({sm:make_setting,um:make_setting,sd:record('drop_setting',0),ud:record('drop_setting',0),
        bg:record('view',lambda:0 if mode=='blank_view' else 7),kind:record('kind',2),
        level:record('level',3),navopt:record('navopt',lambda:events.count('navopt') if mode=='unstable_nav' else 4)})
    def submit(p,t):
        assert p.arg(0)==0x70220000
        fields=[]
        for i in range(1,6):
            ptr=p.arg(i)
            val=p.cstr(p.u32(ptr))
            assert p.u32(ptr+4)==(len(val)+1 if val else 0)
            fields.append(val)
        if fields[2]=='Parked only':
            i=len(calls)
            paths=['','']+['nav%d.png'%j for j in (0,1,2,4,3,2,2)]+['step%d.png'%j for j in range(1,9)]+['dist%d.png'%j for j in range(1,4)]
            assert fields[4]==(APP+paths[i] if paths[i] else ''),(fields,i)
            assert fields[3][0]==('T' if i<2 else 'P' if i<9 else 'M' if i<17 else 'D')
            calls.append(fields[3])
            return int(mode!='partial_bench' or i!=4)
        if fields[1] in ('DEMO','GPX / REPLAY','GPS / TEST'):
            assert fields[0]=='Pontus Maps' and fields[2].startswith('Kvar ')
            if fields[4].startswith(APP+'route') or fields[4] in covers:
                if fields[4] in covers: assert covers[fields[4]]
                else: assert 0<=int(fields[4][len(APP+'route'):-4])<=55
                calls.append(fields[4])
                return int(mode!='reject_album')
            assert fields[4].startswith(APP+'nav') and fields[4].endswith('.png')
            calls.append(int(fields[4][-5]))
            return int(mode!='reject_nav')
        if 'area' in fields[4]:
            n=int(fields[4][-5])
            assert fields[4]==APP+'area%d.png'%n
            assert fields[3]==['1 / 200','2 / 640',''][n-1]
            if n==3: assert not any(fields[:4])
            calls.append(n)
            return int(mode!='reject_blank' or n!=3)
        if fields[1]=='MAP TEST':
            i=int(fields[3][1])
            assert fields[4]==APP+'step%d.png'%i and 1<=i<=8
            calls.append(i)
            return int(mode!='partial_map' or i!=4)
        if any(fields):
            assert fields[:3]==['Pontus Maps','DISPLAY TEST','Not navigation']
            assert fields[3:] in (['A0 / TEXT',''],['A1 / BLUE',APP+'blue.png'],['A2 / ORANGE',APP+'orange.png'])
        calls.append(fields[3])
        return int(mode!='refused' and not (mode=='reject_text' and fields[3]=='A0 / TEXT') and not (mode=='reject_second' and fields[3]=='A2 / ORANGE') and not (mode=='clear_error' and not any(fields)))
    def attributes(p,t):
        if p.wstr(p.arg(0)).startswith(APP+'route'): return 0x80 if mode!='absent_demo' else arm.INVALID
        if p.wstr(p.arg(0)).startswith(APP+'nav'): return 0x80
        if p.wstr(p.arg(0)).startswith(APP+'dist'): return arm.INVALID if missing_blue else 0x80
        if p.wstr(p.arg(0))==long_usb and mode=='long_usb': return 0x80
        if p.wstr(p.arg(0))==usb and mode in ('replay','live','full','bad_gpx','oversize','late_fix','track_album','gps_album','short_album','no_temp','busy_album','swipe_album','lost_album','overview_track','overview_live','private_arrows','arrival_hold'): return 0x80
        if p.wstr(p.arg(0)) in (APP+'screen.mp4',APP+'small.mp4',APP+'wide.mp4',APP+'frames.png'):
            return arm.INVALID if missing_blue and p.wstr(p.arg(0))==APP+'wide.mp4' else 0x80
        if p.wstr(p.arg(0))==APP+'qml\\Second.qml': return 0x80
        if p.wstr(p.arg(0)).startswith(APP+'area'): return arm.INVALID if missing_blue else 0x80
        if p.wstr(p.arg(0)).startswith(APP+'step'): return arm.INVALID if missing_blue else 0x80
        if mode=='no_blue' and p.wstr(p.arg(0))==APP+'blue.png': return arm.INVALID
        return 0x80 if p.wstr(p.arg(0)) in (APP+'qml\\main.qml',APP+'blue.png',APP+'orange.png') else arm.INVALID
    arm.CALLS.update(LoadLibraryW=load,GetProcAddressW=resolve,GetFileAttributesW=attributes,
                     GetTickCount=lambda p,t: (unit.ticks()+shift)&0xffffffff)
    arm.CALLS.update({DIM:lambda p,t:0x70220000,INIT:lambda p,t:0,SET:submit})
    mode='no_blue' if missing_blue else 'normal'
    proc=unit.start(APP+EXE,str(exe),'0x000000B8 0x00000004 "" ""')
    thread=proc.threads[0]
    table=proc.alloc(32)
    def screens(p,t):
        count=1 if mode in ('one_screen','removed') else 2
        p.w32(table,2,2,0,count,*([0x52000000,0x51000000] if mode=='reverse' else [0x51000000,0x52000000]))
        p.w32(p.arg(0),table)
        return p.arg(0)
    def bounds(p,t):
        assert p.arg(0)==0x52000000
        p.w32(p.arg(1),0,0,799 if mode=='wrong_size' else 639,479)
        return p.arg(1)
    def select(p,t):
        assert p.arg(1)==0x52000000
        return 0
    def locate(p,t):
        expected=[0,0,640,480] if val('activeTest')==20 else [192,162,256,156]
        assert [p.arg(i) for i in range(1,5)]==expected
        return 0
    arm.CALLS.update(second_screens=screens,second_primaryScreen=lambda p,t:0x51000000,
        second_geometry=bounds,second_screen=lambda p,t:0x51000000 if mode=='wrong_route' else 0x52000000,
        second_setScreen=select,second_setGeometry=locate)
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
    assert val('installedMedia')==(11 if missing_blue else 15)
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
        no_request=expected==-2
        assert events==([] if no_request else ['request'] if mode in ('denied','ask_fails') else
                         ['request','stopped' if mode=='lost' else 'release']),events
        assert val('returned')==(0 if no_request or mode in ('denied','ask_fails') else 2 if mode=='lost' else -1 if mode=='release_fails' else 1)
        assert not val('activeTest') and val('resultA')==expected,(mode,prop)
        results['A_'+mode]=[expected,val('granted'),val('accepted'),val('cleanup'),val('returned')]
        proc.check_all()
    for mode in (['no_file'] if missing_blue else ['animation','partial_map','lost_map','stalled']):
        calls.clear()
        events.clear()
        start(6)
        if missing_blue:
            assert val('resultA')==-4 and not events
        else:
            audio(4,1)
            advance(150)
            assert calls==[1]
            if mode=='lost_map':
                audio(6,0)
                advance(250)
                assert val('resultA')==-11 and events==['request','stopped'] and calls==[1]
            elif mode=='stalled':
                advance(12300)
                assert val('resultA')==4 and calls==[1,'']
            else:
                for i in range(4): advance(1800)
                for i in range(10): advance(350)
                advance(1200)
                assert calls==list(range(1,9))+[''],(calls,prop)
                assert val('accepted')==(247 if mode=='partial_map' else 255)
                assert events==['request','release'] and val('cleanup')==1
        assert not val('activeTest')
        results['map_'+mode]=[val('resultA'),val('accepted')]
        proc.check_all()
    for case,code in ([] if missing_blue else [('unsupported',-1),('one_screen',-2),('reverse',2),('no_reader',2),('wrong_size',-3),
                      ('wrong_route',-5),('no_hide',-6),('normal',2),('detached',-5),('abort',1)]):
        mode=case
        before=len(qt['told'])
        start(5)
        advance(200)
        assert val('qtCount')==(-1 if case=='unsupported' else 1 if case=='one_screen' else 2)
        assert val('reader')==int(case!='no_reader')
        if case in ('normal','detached','abort','reverse','no_reader'):
            assert val('windowCode')==1 and qt['told'][before:]==['show'],(case,prop,qt['told'][before:])
            if case in ('normal','reverse','no_reader'): advance(2600)
            elif case=='abort': emit('cancelAsked')
            else:
                mode='removed'
                advance(300)
            assert qt['told'][before:]==['show','hide']
        else: assert len(qt['told'])==before
        assert val('windowCode')==code and not val('activeTest'),(case,prop)
        results['window_'+case]=[val('resultB'),code]
        proc.check_all()
    for mode in (['missing_area'] if missing_blue else ['area','reject_blank']):
        calls.clear()
        events.clear()
        start(10)
        if missing_blue:
            assert val('resultA')==-4 and not events
        else:
            audio(4,1)
            advance(150)
            for i in range(3): advance(3000)
            assert calls==[1,2,3,''] and events==['request','release'],(calls,events)
            assert val('accepted')==(7 if mode=='area' else 3)
        results['sizes_'+mode]=[val('resultA'),val('accepted')]
    for mode in ([] if missing_blue else ['raw_view','blank_view','no_reader','no_user_drop','denied']):
        events.clear()
        start(11)
        advance(450)
        assert not val('activeTest') and val('dimKind')==(-1 if mode=='denied' else 2),(mode,prop)
        assert val('dimView')==(7 if mode=='raw_view' else 0 if mode=='blank_view' else -1)
        assert events.count('make_setting')==events.count('drop_setting')==(0 if mode=='denied' else 2 if mode in ('raw_view','blank_view') else 1)
        results['read_'+mode]=[val('dimKind'),val('dimView')]
        proc.check_all()
    prior=(val('accepted'),val('resultA'),val('returned'))
    for mode,expected in ([] if missing_blue else [('no_wave',-21),('no_channel',-22),('bad_open',-23),
              ('eleven',2),('eleven_twice',-24),('third_write',-25),('bad_prepare',-24),('bad_write',-25),('timeout_tone',-28),('lost_tone',-11),('abort_tone',3),
              ('swipe_tone',3),('fallback',2),('tone',2),('denied',-5)]):
        calls.clear()
        events.clear()
        start(8)
        audio(4,int(mode!='denied'))
        advance(200)
        if mode=='lost_tone': audio(6,0)
        if mode=='abort_tone': emit('cancelAsked')
        if mode=='swipe_tone':
            emit('notifyWillSetWidgetState')
            assert val('changingView')==1 and not val('activeTest')
            layout(4)
            assert not val('changingView')
        advance(2400)
        assert not calls and not val('activeTest') and val('toneState')==expected,(mode,prop,events)
        assert (val('accepted'),val('resultA'),val('returned'))==prior
        assert events[0]=='request' and events[-1]==('request' if mode=='denied' else 'stopped' if mode=='lost_tone' else 'release'),events
        if 'waveOutWrite' in events:
            assert events[-3:-1]==['waveOutUnprepareHeader','waveOutClose'],events
            assert ('waveOutReset' in events)==(mode in ('timeout_tone','abort_tone','lost_tone','swipe_tone','third_write')),events
        if expected==2:
            assert events.count('waveOutWrite')==6
            assert val('toneRate')==(44100 if mode in ('eleven','fallback') else 48000)
            assert events.count('waveOutUnprepareHeader')==(9 if mode=='eleven' else 6)
        if mode=='eleven':
            assert val('toneBlock')==4 and events.count('waveOutClose')==2
        if mode=='eleven_twice':
            assert val('toneBlock')==1 and val('toneError')==11 and events.count('waveOutClose')==2
            assert 'waveOutWrite' not in events
        results['audio_'+mode]=[val('toneState'),val('toneRate'),val('toneReturn')]
        proc.check_all()
    if not missing_blue:
        arm.CALLS.update(CreateFileW=open_gpx,WriteFile=write_cover,DeleteFileW=remove_cover,GetFileSize=lambda p,t:600000 if mode=='oversize' else len(trail),
                         ReadFile=read_gpx,CloseHandle=lambda p,t:1,FindFirstFileW=mount,FindClose=lambda p,t:1,FindNextFileW=lambda p,t:0)
        def fix(a=600000000,b=150000000):
            unit.call(proc,thread,proc.u32(proc.u32(client)+4),client,a,b,0)
            unit.run(2,until=lambda:thread.inside=='exec')
        for mode,action,want in [('missing_gps',15,-33),('no_file',14,-30),('gps',15,2),('silent',15,-35),
                                 ('demo',12,2),('reject_nav',12,-3),('replay',13,3),('live',14,-35),('lost_nav',12,-11)]:
            calls.clear(); events.clear()
            start(action)
            advance(180)
            if mode in ('gps','silent'):
                if mode=='gps': fix(); advance(350)
                advance(16000)
                assert events==['gps_on','gps_off'] and not calls
            if mode=='live':
                fix(); advance(500)
                assert events==['gps_on'] and not calls
                fix(); advance(500)
            if mode in ('demo','reject_nav','replay','live','lost_nav'):
                assert events[-1]=='request' and not calls,(mode,events,prop)
                audio(4,1); advance(250)
                assert calls==[2],(mode,calls,prop)
                if mode=='demo':
                    advance(9200); advance(8000); advance(15000)
                    assert calls==[2,1,3,''],calls
                if mode=='replay': emit('cancelAsked')
                if mode=='live':
                    advance(4000)
                    assert 'gps_off' in events and calls[-1]==''
                if mode=='lost_nav':
                    audio(6,0); advance(200)
                    assert calls==[2] and events[-1]=='stopped'
                else: assert events[-1]=='release'
            assert val('navState')==want and val('navIcon')==-1 and not val('activeTest'),(mode,events,prop)
            results['nav_'+mode]=[want,val('navSent')]
            proc.check_all()
        for mode,action,status in [('demo_album',22,1),('reject_album',22,-2),('absent_demo',22,-1),
                                    ('track_album',23,1),('no_temp',23,-1),('short_album',23,-1),
                                    ('gps_album',24,1),('swipe_album',23,1),('lost_album',23,1),('busy_album',23,1)]:
            events.clear(); calls.clear(); rendered.clear()
            assert not covers
            start(action); advance(180)
            if action==24:
                fix(); advance(500); assert not calls and not covers
                fix(); advance(500)
            assert events[-1]=='request' and not calls,(mode,prop,events)
            audio(4,1); advance(250)
            assert val('albumStatus')==status and val('navSent')==1,(mode,prop,calls)
            if status<0: assert calls[-1]==2 and val('albumFrame')==-1
            if mode=='demo_album':
                assert calls==[APP+'route0.png'] and not covers
                advance(8200)
                assert calls[-1]==APP+'route8.png' and val('navIcon')==1,(calls,prop)
                advance(22200)
                assert val('navState')==2
            elif mode=='track_album':
                for i in range(5): advance(3000)
                assert len(covers)==3 and len(set(rendered))>=5 and val('albumSent')>=5,(calls,prop)
                emit('cancelAsked')
            elif mode=='gps_album':
                advance(1200)
                assert len(rendered)==1 and len(covers)==1
                advance(4000)
                assert val('navState')==-35 and 'gps_off' in events
            elif mode=='swipe_album':
                layout(2); layout(4)
            elif mode=='lost_album':
                audio(6,0); advance(200)
                assert val('navState')==-11 and events[-1]=='stopped' and len(calls)==1
            else: emit('cancelAsked')
            assert not val('activeTest') and val('albumFrame')==-1
            if mode!='lost_album': assert calls[-1]=='' and events[-1]=='release'
            assert val('albumClean')==(-1 if mode=='busy_album' else 1)
            assert len(covers)==(1 if mode=='busy_album' else 0)
            results['cover_'+mode]=[status,val('albumSent'),val('albumClean')]
            proc.check_all()
        mode='retry_cleanup'
        start(15); emit('cancelAsked')
        assert not covers and val('albumClean')==1
        for mode,action in [('overview_demo',32),('change_view',22),('pause_limit',22),
                            ('pause_focus',12),('pause_home',22),('overview_track',33),
                            ('overview_live',34),('private_arrows',13),('arrival_hold',23)]:
            events.clear(); calls.clear(); rendered.clear()
            assert not covers
            start(action); advance(180)
            if action==34:
                fix(); advance(500); fix(); advance(500)
            assert events[-1]=='request' and not calls,(mode,prop,events)
            audio(4,1); advance(250)
            assert val('navSent')==1,(mode,prop,calls)
            if mode=='overview_demo':
                assert calls==[APP+'route28.png']
                start(44); advance(1600)
                assert val('navPaused')==1 and val('navSeconds')==0
                before=len(calls); advance(8000)
                assert len(calls)==before
                start(45); advance(1250)
                assert calls[-1]==APP+'route38.png' and val('navDistance')==100
                start(43); start(43); advance(1250)
                assert calls[-1]==APP+'route28.png'
                start(45); start(45); start(45); advance(1250)
                assert calls[-1]==APP+'route55.png' and val('navLeft')==0
                start(44); advance(3400)
                assert val('navState')==2
            elif mode=='change_view':
                start(41); advance(1200)
                assert val('albumFrame')>=28
                start(42); advance(1200)
                assert calls[-1]==2 and val('albumFrame')==-1
                start(40); advance(1200)
                assert 0<=val('albumFrame')<28 and val('albumSent')==val('navSent')-1
            elif mode.startswith('pause_'):
                start(44); advance(1200)
                if mode=='pause_limit':
                    advance(121000); assert val('navState')==5
                elif mode=='pause_focus':
                    audio(6,0); advance(200)
                    assert val('navState')==-11 and events[-1]=='stopped'
                else:
                    layout(2); layout(4)
                    assert val('navState')==3
            elif mode=='overview_track':
                assert covers and len(rendered)==1
                start(44); start(40); advance(1300)
                assert val('navPaused')==1 and len(set(rendered))==2
            elif mode=='overview_live':
                start(44); start(45); start(40); advance(1200)
                assert not val('navPaused') and len(set(rendered))==2 and val('navPercent')==0
                advance(4000)
                assert val('navState')==-35
            elif mode=='private_arrows':
                start(41); advance(1500)
                assert not val('allowMap') and not covers and not rendered and calls[-1]==2
            elif mode=='arrival_hold':
                advance(61100)
                assert val('navPercent')==100 and val('albumStatus')==1 and calls[-1] in covers
                advance(3000)
                assert val('navState')==2
            if val('activeTest'): emit('cancelAsked')
            assert events.count('request')==1 and not val('navPaused') and not covers
            if mode!='pause_focus': assert events.count('release')==1 and calls[-1]==''
            results['cover_'+mode]=[val('navState'),val('navSent'),val('albumSent')]
            proc.check_all()
        for mode,action,want in [('full',16,2),('partial_bench',17,2),('long_usb',18,2),('bad_gpx',18,2),
                                  ('oversize',18,2),('no_gps_data',18,2),('zero',18,2),('drop',18,2),
                                  ('ask_fails',16,2),('timeout',16,2),('lost_bench',16,-11),
                                  ('cancel',16,3),('swipe',16,3),('blocked',17,-6),('stop_failure',18,-39)]:
            calls.clear(); events.clear()
            start(action)
            assert val('runEngine')==10,(mode,prop)
            if action!=18:
                assert val('runW')==640 and val('runSurface')==2 and val('runFiles')==18
                if mode not in ('timeout','ask_fails'): audio(4,1)
            else: assert 'request' not in events
            advance(180)
            if mode in ('full','partial_bench'):
                for i in range(20):
                    assert len(calls)==i+1,(mode,i,calls,prop)
                    if mode=='full' and val('runGPS')==1: fix(600000000+i*10)
                    advance(1000 if 9<=i<=16 else 2000)
                assert val('runBits')==((1<<20)-1)-(16 if mode=='partial_bench' else 0)
                assert val('runMedia')==(4 if mode=='partial_bench' else 2)
                assert val('runStep')==20 and calls[-1]=='' and val('runRelease')==1 and val('runClean')==1
                if mode=='full':
                    assert val('runGPS')==2 and val('runBest')>=2 and val('runChanges')>=1,prop
                else: assert 'gps_on' not in events
            elif mode=='swipe':
                layout(2); layout(4)
            elif mode=='cancel': emit('cancelAsked')
            elif mode=='lost_bench':
                audio(6,0); advance(200)
                assert events[-1]=='stopped' and len(calls)==1
            elif mode=='blocked':
                advance(48000)
                assert len(calls)==2 and calls[-1]==''
            else:
                if mode=='zero': fix(0,0)
                if mode=='drop': fix()
                advance(20100)
                if mode in ('timeout','ask_fails'):
                    assert val('runMedia')==(-6 if mode=='timeout' else -5)
                if mode=='stop_failure': assert val('runStop')==-1
                if mode=='long_usb': assert val('runGPX')==1
                if mode=='bad_gpx': assert val('runGPX')==-32
                if mode=='oversize': assert val('runGPX')==-31
                if mode in ('zero','drop','no_gps_data'):
                    assert val('runGPS')=={'zero':-37,'drop':-38,'no_gps_data':-35}[mode],prop
            assert val('runState')==want and not val('activeTest'),(mode,events,prop)
            if action!=17: assert events.count('gps_off')==events.count('gps_on')==1
            results['bench_'+mode]=[want,val('runMedia'),val('runGPS'),val('runGPX'),val('runBits')]
            proc.check_all()
        mode='late_fix'
        events.clear(); calls.clear()
        start(14); fix(); advance(500); fix(); advance(500); audio(4,1); advance(300)
        assert calls==[2]
        fix(); advance(4100)
        assert val('navState')==-35 and calls==[2,''] and not val('activeTest'),(events,prop)
        results['nav_late_fix']=[val('navState')]
        for mode,expected in [('ok',[2,3,7,4]),('blank_view',[2,3,0,4]),('absent_nav',[2,3,7,-1]),
                              ('no_reader',[2,3,-1,4]),('unstable_nav',[2,3,7,-2]),('no_settings',[-1]*4),
                              ('cancel',None),('hide',None)]:
            events.clear(); calls.clear()
            start(19); advance(180)
            assert val('mapRead')==1 and val('activeTest')==19,(mode,prop)
            if mode=='cancel': emit('cancelAsked')
            elif mode=='hide': layout(2); layout(4)
            advance(1000)
            actual=[val(k) for k in ('mapKind','mapLevel','mapView','mapNav')]
            assert actual==(expected or [-1]*4),(mode,actual,events)
            assert val('mapRead')==(2 if expected else 3) and not val('activeTest')
            assert not calls and not set(events).difference({'make_setting','drop_setting','kind','view','level','navopt'}),events
            assert events.count('make_setting')==events.count('drop_setting')
            assert events.count('kind')==(0 if mode=='no_settings' else 2 if expected else 1)
            results['settings_'+mode]=[val('mapRead')]+actual
            proc.check_all()
    # Synthetic file/receiver boundary: exercise the native controller, never
    # a real phone, certificate, network, speaker or HMI.
    if not missing_blue:
        log=[]; launched=[]; status=[1,6,1,200,1,1,1,1,42,18,4,2,0,1]
        def spawn(p,t):
            assert p.wstr(p.arg(0))==APP+'PontusRX.exe'
            launched.append(p.wstr(p.arg(1)))
            p.w32(p.arg(9),90,91,5,6)
            return int(mode!='rx_failed')
        def rxfile(p,t):
            f=p.wstr(p.arg(0))
            assert f.startswith('\\Temp\\PMX'),f
            log.append(f.split('\\')[-1])
            return 88
        def rxread(p,t):
            if mode.startswith('live_rx'):
                assert p.arg(2)==60
                if mode=='live_rx_silent': return 0
                packet=status.copy()
                packet[0]=2
                p.w32(p.arg(1),*packet,(unit.ticks()+shift)&0xffffffff)
                p.w32(p.arg(3),60)
                return 1
            assert p.arg(2)==56
            p.w32(p.arg(1),*status);p.w32(p.arg(3),56)
            return 1
        def rxwrite(p,t):
            assert p.arg(2)==4
            if mode=='rx_busy' and log[-1]=='pulse' and log.count('pulse')==2: return 0
            if log[-1]=='tap': assert p.u32(p.arg(1))==374+428*1024
            p.w32(p.arg(3),4)
            return 1
        def display(p,t):
            f=p.cstr(p.u32(p.arg(5)))
            assert not f or f.endswith('\\map2.png') or (mode.startswith('live_rx') and f.endswith('\\map3.png')),f
            calls.append(f)
            return 1
        arm.CALLS.update(CreateProcessW=spawn,CreateDirectoryW=lambda p,t:1,RemoveDirectoryW=lambda p,t:1,
            GetFileAttributesW=lambda p,t:0x80 if mode!='rx_missing' and p.wstr(p.arg(0)).endswith(('PontusRX.exe','map2.png','map3.png','Second.qml','wide2.bmp','wide3.bmp')) else arm.INVALID,
            CreateFileW=rxfile,ReadFile=rxread,WriteFile=rxwrite,DeleteFileW=lambda p,t:1,
            WaitForSingleObject=lambda p,t:258,CloseHandle=lambda p,t:1)
        arm.CALLS[SET]=display
        for mode,action,want in [('rx_missing',70,-1),('rx_failed',70,-3),('rx_centre',71,22),
            ('rx_map',72,22),('rx_pair',70,22),('rx_busy',70,22),('rx_timeout',70,21),('rx_revoke',70,22),('rx_invalid',70,-5)]:
            log.clear();events.clear();calls.clear();launched.clear()
            status[10]=246 if mode=='rx_invalid' else 4
            start(action);advance(300)
            if want>=0:
                assert len(launched)==1 and launched[0].endswith(','+str(action-70))
                assert val('rxPicture')==(0 if action==72 else 4),(mode,prop)
                if action!=71:
                    assert events==['request'],events
                    audio(4,1);advance(280)
                    assert val('rxPosted')==2 and len(calls)==1
                else: assert not calls and not events
                start(0x1000000+374+428*1024)
                assert ('tap' in log)==(action!=72)
                if mode=='rx_busy':
                    advance(600);assert val('activeTest')==20 and log.count('pulse')>=3
                if mode=='rx_revoke':
                    audio(6,0);advance(200)
                    assert events[-1]=='stopped' and val('rxAudio')==-2 and len(calls)==1
                if mode=='rx_timeout': advance(61000)
                else: layout(2);layout(4)
            assert val('rxPhase')==want and not val('activeTest') and not val('rxPicture'),(mode,prop)
            results[mode]=[want,val('rxPosted')]
            proc.check_all()
        # The wide view is independent of audio focus and never uses an album.
        # A correct GraphicsLib size alone must not count as a separate desktop.
        status[10]=0
        for case,action,route,end in [('one_screen',74,-2,21),('other',74,-6,21),
                ('wrong_size',74,-3,21),('wrong_route',74,-5,21),('reverse',74,1,21),
                ('normal',74,1,22),('normal',73,1,22),('lost',73,1,23),
                ('stale',73,1,24),('unverified',73,0,22),('one_screen',73,-2,22)]:
            mode=case
            log.clear();events.clear();calls.clear();launched.clear()
            before=len(qt['told'])
            status[6]=0 if case=='unverified' else 1
            status[11]=2
            start(action);advance(250)
            assert val('wideRoute')==route and val('activeTest')==20,(case,prop)
            if action==74:
                assert not launched and not log and val('wideFrame')==-1
            else:
                assert len(launched)==1 and launched[0].endswith(',3')
                assert val('wideFrame')==(0 if case=='unverified' else 2)
                if case=='normal':
                    status[11]=3;advance(260);assert val('wideFrame')==3
            if end==21: advance(10100)
            elif end==23:
                mode='removed';advance(350)
            elif end==24: advance(2900)
            else: emit('cancelAsked')
            assert qt['told'][before:]==(['show','hide'] if route==1 else []),(case,qt['told'][before:])
            assert not calls and 'request' not in events and not val('activeTest') and not val('wideFrame')
            assert val('rxPhase')==end,(case,prop)
            results['wide_'+str(action)+'_'+case]=[route,end]
            proc.check_all()
        for mode in ('live_rx_long','live_rx_hide','live_rx_gap','live_rx_revoke','live_rx_shutdown','live_rx_silent','live_rx_wait','live_rx_regress'):
            log.clear();events.clear();calls.clear();launched.clear()
            status[:]=[1,6,1,200,1,1,1,1,720,244,258,74,0,1]
            if mode=='live_rx_wait': status[1:]=[2]+[0]*12
            start(75);advance(300)
            assert launched[0].endswith(',5'),(mode,launched)
            end=22
            if mode=='live_rx_silent':
                advance(8200);end=25
            elif mode=='live_rx_wait':
                for _ in range(19): advance(4900)
                end=21
            else:
                assert events==['request'],(mode,events,prop)
                audio(4,1);advance(260)
                assert val('rxPicture')==258 and val('rxPosted')==74 and calls[-1].endswith('map2.png')
                if mode=='live_rx_long':
                    for _ in range(24):
                        status[10]+=8;status[11]+=8
                        advance(2900)
                    assert val('activeTest')==20 and val('rxPosted')==266 and val('rxPicture')==450
                    start(0x1000000+374+428*1024);assert 'tap' in log
                    layout(2);layout(4)
                elif mode=='live_rx_shutdown':
                    status[6]=0;advance(260);end=20
                elif mode=='live_rx_regress':
                    status[10]=2;advance(260);end=-5
                else:
                    if mode=='live_rx_hide':
                        start(76);advance(250)
                        assert not val('rxEnabled') and events.count('release')==1
                    elif mode=='live_rx_revoke':
                        audio(6,0);advance(260)
                        assert val('rxAudio')==-2 and events[-1]=='stopped'
                    else:
                        advance(4500);assert val('rxAudio')==-4 and not val('rxPicture')
                    status[11]+=1;advance(300)
                    if mode!='live_rx_gap':
                        assert events.count('request')==1
                        start(77);advance(260)
                    assert val('rxEnabled') and events.count('request')==2,(mode,prop,events)
                    audio(4,1);advance(250)
                    assert val('rxPosted')==75 and calls[-1].endswith('map3.png')
                    emit('cancelAsked')
            assert val('rxPhase')==end and not val('activeTest') and not val('rxPicture'),(mode,prop)
            results[mode]=[end,val('rxPosted')]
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
        assert z.read('PontusRX.exe')[:2]==b'MZ' and 'RX/SOURCE.txt' in z.namelist()
        for i in range(56): assert z.read('route%d.png'%i)==(BUILD/'pkg'/('route%d.png'%i)).read_bytes()
        for i in range(1,4): assert z.read('dist%d.png'%i)==(BUILD/'pkg'/('dist%d.png'%i)).read_bytes()
        for i in range(5): assert z.read('nav%d.png'%i)==(BUILD/'pkg'/('nav%d.png'%i)).read_bytes()
        for f in (EXE,'blue.png','orange.png','map.png','qml/main.qml','qml/Viewport.js','ManifestFile.ini'):
            assert z.read(f)==(BUILD/'pkg'/f).read_bytes()
        for f in ['qml/Second.qml','qml/Clip.qml','screen.mp4','small.mp4','wide.mp4','frames.png','area1.png','area2.png','area3.png']+['step%d.png'%i for i in range(1,9)]:
            assert z.read(f)==(BUILD/'pkg'/f).read_bytes()
        exe=Path(tmp)/EXE
        exe.write_bytes(z.read(EXE))
        saved=arm.CALLS.copy()
        results=test(tmp,exe)
        arm.CALLS.update(saved)
        results.update(test(tmp,exe,True))
    data={'video':json.loads((BUILD/'dual.json').read_text()),'scope':'Packaged ARM binary on simulated IHU 3.0. Simulated Qt, clock and display interfaces. No vehicle.',
          'version':app['version'],'package_sha256':app['sha256'],'cases':results}
    (BUILD/'simulation.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
