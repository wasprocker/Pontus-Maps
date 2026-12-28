"""Build the separate, GPLv3 PontusRX command-line receiver. No vendor binaries."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,subprocess,shutil,sys,re
from PIL import Image
SC='e9e8c5f6351948a73a8d050e7a2f2966ccda2b5b'
AA='93e9860196d650f248c2351cb865b2ebbd9f1fd3'
def run(*a): subprocess.check_call([str(x) for x in a])
def checkout(d,name,sha):
    if not (d/'.git').exists():
        run('git','init','-q',d)
        run('git','-C',d,'fetch','-q','--depth=1','https://github.com/'+name+'.git',sha)
        run('git','-C',d,'checkout','--detach','-q',sha)
    assert subprocess.check_output(['git','-C',d,'rev-parse','HEAD'],text=True).strip()==sha

def adapt(sc,aa,tmp):
    # Keep upstream standard authentication, pairing, RTSP, HID and timing.
    # No factory receiver inspection, no firewall changes, no radio hooks.
    src=sc/'src'
    for f in 'crypto.h crypto.c chip.h pairing.h status.h sock.h h264.h flow.h copy.h queue.h shared.h plist.h'.split():
        shutil.copy(src/f,tmp/f)
    read=lambda n:(src/n).read_text()
    s=read('finder.h')
    s=s[:s.index('// The receivers the phone')]+s[s.index('static bool load()'):]
    s=s[:s.index('// The phone says yes')]+ '}\n'
    s=s.replace('ref[0],0,0,session::Name','ref[0],0,card,session::Name')
    s=s.replace('if(stage>=5 && phone.b[8]==0xfe) return;', 'if(a[8]!=0xfe || (a[9]&0xc0)!=0x80 || stage>=5) return;')
    s=s.replace('if(!(flags&2))','if(stage && at!=card) return; if((flags&2) && stage) return; if(!(flags&2))')
    assert 'wall::' not in s and 'factory[' not in s and 'if(a[8]!=0xfe' in s
    (tmp/'finder.h').write_text(s)
    s=read('session.h').replace('Name[]="SensusCarPlay"','Name[]="PontusMaps"')
    s=s.replace('"maxFPS",30u','"maxFPS",map?5u:15u')
    # Additional instrument-only profile. The 384 lines start at y=40 in a 480-line view.
    s=s.replace('high=map?MapHeight:Height','high=map?(wideMode()?384u:MapHeight):Height')
    s=s.replace('map?83u:148u','map?(wideMode()?66u:83u):148u')
    s=s.replace('map ? area(88,42,464,370)', 'map ? (wideMode()?area(88,8,464,368):area(88,42,464,370))')
    assert s.count('wideMode()')==3
    s=s.replace('static projection::Flow<(4u<<20)> flow;', '')
    s=s.replace('static void onTime()','static bool allowed(const sock::Address &);\nstatic void onTime()')
    s=s.replace('if(n<32) return;\n    heard=', 'if(n<32 || !allowed(from)) return;\n    heard=')
    s=s.replace('if(s==None) continue;\n        sock::direct(s);','if(s==None) continue;\n        if(!allowed(from)) { sock::close(s); continue; }\n        sock::direct(s);')
    assert 'if(!allowed(from))' in s
    # Deliver only verified pictures; keep the two FFmpeg contexts separate.
    s=s.replace('static u8 unit[MostSettings+MostPicture];','static u8 unit[MostSettings+MostPicture+64];')
    i=s.index('        if(!map) { if(shared::put')
    j=s.index('\n    }',i)
    s=s[:i]+'''        if(status->verified!=1 || !projection::startCodes(unit,front+k,front+k)) return;
        memset(unit+front+k,0,64);
        lost=!outputVideo(map,unit,front+k);
        if(lost) { if(map) wantMap=1; else shared::area->wantMain=1; }
        else fresh=false;'''+s[j:]
    (tmp/'session.h').write_text(s)
    # The FFmpeg port normally has one decoder. Pin all mutable allocations
    # to one of two slots. Only the single session thread calls the decoder.
    s=(aa/'ihu/h264/h264.c').read_text()
    s=s.replace('static block *blocks;', 'static unsigned pick;\nvoid rx_select(unsigned i){ pick=i&1; }\nstatic block *blocks;')
    for v in ['blocks','spares','spare_size','shown','ctx','packet','dead']:
        s,n=re.subn(r'^static ([^\n]*[ *])'+v+r';',lambda m:'static '+m[1]+v+'_slots[2];\n#define '+v+' '+v+'_slots[pick]',s,count=1,flags=re.M)
        assert n==1,v
    s=s.replace('unsigned h264_used, h264_most;', 'unsigned h264_used, h264_most;\nstatic unsigned used_slots[2];\n#define h264_used used_slots[pick]')
    s=s.replace('#include "h264.h"','#include "h264_port.h"')
    shutil.copy(aa/'ihu/h264/h264.h',tmp/'h264_port.h')
    (tmp/'decode.c').write_text(s)
    # Provide the full modified sources for these three adaptations.
    return ['finder.h','session.h','decode.c']

def dual_test(work,tmp,port,ff,files):
    # Decode interleaved I/P pictures using the same two-slot source, portable C
    # instead of ARM assembly. Compare every visible Y, U and V sample against
    # a separate ffmpeg process. Both streams must survive a new key frame.
    encoder=shutil.which("ffmpeg")
    if not encoder:
        from imageio_ffmpeg import get_ffmpeg_exe
        encoder=get_ffmpeg_exe()
    import struct
    test=tmp/'dual.c'
    test.write_text(r'''
#include <stdlib.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include "h264_port.h"
void *ihu_alloc(size_t n) { return calloc(1,n); }
void ihu_free(void *p) { free(p); }
void rx_select(unsigned);
static unsigned char in[1048576+64];
int main(int argc,char **argv){
    assert(argc==2); int height=atoi(argv[1]);
    for(int k=0;k<12;k++) for(unsigned i=0;i<2;i++) {
        unsigned n=0;
        assert(fread(&n,4,1,stdin)==1 && n>0 && n<=1048576);
        assert(fread(in,1,n,stdin)==n); memset(in+n,0,64);
        rx_select(i);
        if(k==0) assert(h264_open());
        h264_picture a={0};
        assert(h264_decode(in,n,&a)==1);
        assert(a.w==(i?640:748) && a.h==(i?height:856));
        for(int p=0;p<3;p++){
            const unsigned char *ptr=p==0?a.y:p==1?a.u:a.v;
            int w=p?a.w/2:a.w, h=p?a.h/2:a.h, stride=p?a.uv_row:a.y_row;
            assert(ptr && stride>=w);
            for(int j=0;j<h;j++) assert(fwrite(ptr+j*stride,1,w,stdout)==(size_t)w);
        }
        if(k==11) h264_close();
    }
    return 0;
}
''')
    # glibc provides C99 math. The WinCE configuration supplies its own instead.
    host=work/'portable'
    host.mkdir(exist_ok=True)
    config=(port/'config.h').read_text()
    for symbol in 'CBRT CBRTF COPYSIGN ERF HYPOT RINT LRINT LRINTF ROUND ROUNDF TRUNC TRUNCF'.split():
        config=config.replace('#define HAVE_'+symbol+' 0','#define HAVE_'+symbol+' 1')
    (host/'config.h').write_text(config)
    run('gcc','-O1','-w','-std=gnu11','-DHAVE_AV_CONFIG_H','-I',host,'-I',port,'-I',ff,
        test,*files,'-lm','-o',work/'dual')
    streams=[]
    for w,h in [(748,856),(640,480),(640,384)]:
        data=subprocess.check_output([encoder,'-v','error','-f','lavfi','-i',f'testsrc2=size={w}x{h}:rate=12',
            '-frames:v','12','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-bf','0','-g','6',
            '-x264-params','aud=1:repeat-headers=1','-f','h264','-'])
        raw=subprocess.check_output([encoder,'-v','error','-f','h264','-i','-','-vsync','0','-pix_fmt','yuv420p','-f','rawvideo','-'],input=data)
        samples=[]
        for nal in re.split(b'\x00\x00(?:\x00)?\x01',data):
            if not nal: continue
            if (nal[0]&31)==9: samples.append(bytearray())
            assert samples
            samples[-1].extend(b'\x00\x00\x00\x01'+nal)
        size=w*h*3//2
        assert len(samples)==12 and len(raw)==size*12,(w,h,len(samples),len(raw),size*12)
        streams.append([(bytes(sample),raw[i*size:(i+1)*size]) for i,sample in enumerate(samples)])
    counts=[]
    for height,cluster in zip([480,384],streams[1:]):
        pairs=[p for both in zip(streams[0],cluster) for p in both]
        source=b''.join(struct.pack('<I',len(p))+p for p,_ in pairs)
        actual=subprocess.check_output([work/'dual',str(height)],input=source)
        assert actual==b''.join(frame for _,frame in pairs),'Dual H.264 output mismatch'
        counts.append(len(actual))
    return dict(centre=24,cluster=12,wide=12,matched_bytes=sum(counts),backend='host C')

def build_rx(root,work,pkg):
    run('g++','-std=c++17','-Wall','-O2','rxcheck.cpp','-o',work/'rxcheck')
    run(work/'rxcheck')
    for ext,wh in [('png',(160,160)),('bmp',(374,428))]:
        with Image.open(work/('rx.'+ext)) as f:
            im=f.convert('RGB')
            assert im.size==wh and min(im.getpixel((1,1)))>230 and max(im.getpixel((1,wh[1]-1)))<10
    with Image.open(work/'cluster.bmp') as im:
        assert im.size==(640,384) and min(im.getpixel((1,1)))>230 and max(im.getpixel((639,383)))<10
    sc=work/'CarPlay'; aa=work/'Auto'; tmp=work/'rxsrc'; out=work/'rxout'
    tmp.mkdir(exist_ok=True);out.mkdir(exist_ok=True)
    checkout(sc,'klusekP/SensusCarPlay-Source',SC)
    checkout(aa,'aaayd/SensusAndroidAutoPlus',AA)
    changed=adapt(sc,aa,tmp)
    sys.path.insert(0,str(sc/'ihu'))
    # Independent process, built with the MIT OpenIHU runtime used by SensusCarPlay.
    import importlib.util
    spec=importlib.util.spec_from_file_location('rxtools',sc/'ihu/toolchain.py')
    tcmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(tcmod)
    tc=tcmod.Ihu(str(sc/'ihu/openihu'),str(out))
    tc.imports('coredll',[sc/'ihu/openihu/spec/coredll.spec'])
    br=sc/'third_party/bearssl'
    flags=['-I',str(br/'inc'),'-I',str(br/'src'),'-I',str(sc/'ihu/libc'),'-w','-DBR_USE_WIN32_RAND=0','-DBR_USE_WIN32_TIME=0','-DBR_USE_UNIX_TIME=0','-DBR_USE_URANDOM=0','-DBR_USE_GETENTROPY=0','-DBR_LE_UNALIGNED=0','-DBR_BE_UNALIGNED=0']
    src=[f for d in ('int','hash','kdf','mac','codec','symcipher','ec','rand') for f in sorted((br/'src'/d).glob('*.c'))]+[tmp/'crypto.c']
    jobs=[(tc.cc+tc.cflags+flags,f) for f in src]
    ff=aa/'third_party/ffmpeg'; port=aa/'ihu/h264'
    ffargs=tc.cc+tc.cflags+'-w -std=c11 -fno-math-errno -fbuiltin -ffunction-sections -fdata-sections -DHAVE_AV_CONFIG_H -mfpu=neon'.split()+['-I',str(port),'-I',str(port/'libc'),'-I',str(ff)]
    lib=ff/'libavcodec'
    codecs='cabac golomb h2645_parse h2645_vui h2645data h264_cabac h264_cavlc h264_direct h264_loopfilter h264_mb h264_parse h264_picture h264_ps h264_refs h264_slice h264chroma h264data h264dec h264dsp h264idct h264pred h264qpel mathtables refstruct startcode vlc videodsp'
    neon='h264chroma_init_arm.c h264cmc_neon.S h264dsp_init_arm.c h264dsp_neon.S h264idct_neon.S h264pred_init_arm.c h264pred_neon.S h264qpel_init_arm.c h264qpel_neon.S hpeldsp_neon.S videodsp_armv5te.S videodsp_init_arm.c videodsp_init_armv5te.c'
    portable=[lib/(c+'.c') for c in codecs.split()]+[ff/'libavutil/log2_tab.c',ff/'libavutil/reverse.c',tmp/'decode.c']
    import json
    check=dual_test(work,tmp,port,ff,portable)
    (work/'dual.json').write_text(json.dumps(check))
    jobs.extend((ffargs,f) for f in portable+[port/'arm.S']+[lib/'arm'/c for c in neon.split()])
    jobs.insert(0,(tc.cxx+tc.cflags+tc.cxxflags+['-I',str(tmp),'-Wall'],root/'pontusrx.cpp'))
    def compile_one(arg):
        i,(args,f)=arg
        obj=str(out/('rx%d.o'%i))
        run(*args,'-c',f,'-o',obj)
        return obj
    with ThreadPoolExecutor(5) as pool:
        objs=list(pool.map(compile_one,enumerate(jobs)))
    exe=tc.link('PontusRX.exe',objs,['coredll'])
    shutil.copyfile(exe,pkg/'PontusRX.exe')
    folder=pkg/'RX'
    folder.mkdir(exist_ok=True)
    shutil.copyfile(sc/'LICENSE',folder/'LICENSE.txt')
    for name in ['NOTICE.txt','LICENSE-sdk.txt','LICENSE-host.txt']:
        shutil.copyfile(sc/name,folder/name)
    shutil.copyfile(br/'LICENSE.txt',folder/'BearSSL.txt')
    shutil.copyfile(ff/'COPYING.LGPLv2.1',folder/'FFmpeg.txt')
    for f in ['pontusrx.cpp','rxbuild.py','raster.h','rxcheck.cpp']:
        shutil.copy(root/f,folder/f)
    for f in changed: shutil.copy(tmp/f,folder/f)
    (folder/'SOURCE.txt').write_text('PontusRX, modified December 2026. GPL v3.0. No warranty. Independent receiver.\nBased on LIVI by Lasse Heitgres and SensusCarPlay by klusekP.\nComplete source and build instructions: https://github.com/wasprocker/Pontus-Maps\nSource dependencies:\nhttps://github.com/klusekP/SensusCarPlay-Source/tree/'+SC+'\nhttps://github.com/aaayd/SensusAndroidAutoPlus/tree/'+AA+'\nSee rxbuild.py for the exact build and changes.\n'.replace('\\\n','\n'))

if __name__=='__main__':
    root=Path(__file__).resolve().parent
    os.chdir(root)
    (root/'build/pkg').mkdir(parents=True,exist_ok=True)
    build_rx(root,root/'build',root/'build/pkg')
