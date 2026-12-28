"""Generate and validate the silent 748x840 clip that exercises fullscreen playback."""
import re, shutil, struct, subprocess as sp, sys
from pathlib import Path
from PIL import Image,ImageDraw

def make_clip(pkg,work):
    ff=shutil.which("ffmpeg")
    if not ff:
        sp.check_call([sys.executable,'-m','pip','install','imageio-ffmpeg==0.6.0'])
        from imageio_ffmpeg import get_ffmpeg_exe
        ff=get_ffmpeg_exe()
    base=Image.open(pkg/'map.png').resize((1120,840),Image.Resampling.LANCZOS)
    path=[(315,757),(315,516),(578,516),(578,198),(868,198)]
    stream=[ff,'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','748x840','-r','15','-i','-',
            '-an','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-profile:v','baseline',
            '-g','30','-x264-params','aud=1:repeat-headers=1','-f','h264','-']
    def frames():
        for i in range(90):
            k=min(i*4//90,3)
            x,y=path[k]
            a,b=path[k+1]
            t=i*4/90-k
            x,y=round(x+(a-x)*t),round(y+(b-y)*t)
            left=min(372,max(0,x-374))
            frame=base.crop((left,0,left+748,840))
            d=ImageDraw.Draw(frame)
            x-=left
            d.ellipse((x-25,y-25,x+25,y+25),fill='#2786f5',outline='white',width=6)
            d.rounded_rectangle((12,12,736,24),radius=6,fill='#081b2a')
            d.rounded_rectangle((12,12,25+i*8,24),radius=6,fill='#64ead4')
            yield frame.tobytes()
    data=sp.check_output(stream,input=b''.join(frames()))
    # Convert Annex B to length-prefixed samples as delivered by an AVC source.
    nals=[n for n in re.split(b'\x00\x00(?:\x00)?\x01',data) if n]
    samples=[]
    for n in nals:
        if n[0]&31==9: samples.append(bytearray())
        assert samples
        samples[-1].extend(struct.pack('>I',len(n))+n)
    assert len(samples)==90
    src=b''.join(struct.pack('<I',len(s))+s for s in samples)
    exe=work/'avc-test'
    sp.check_call(['c++','-std=c++11','-O2','receiver_check.cpp','-o',str(exe)])
    recovered=sp.check_output([str(exe)],input=src)
    clip=pkg/'screen.mp4'
    sp.run([ff,'-v','error','-y','-r','15','-f','h264','-i','-','-an','-c','copy','-movflags','+faststart',str(clip)],input=recovered,check=True)
    def hashes(args,payload=None):
        output=sp.check_output([ff,'-v','error','-xerror',*args,'-an','-f','framemd5','-'],input=payload)
        return [s.split(b',')[-1] for s in output.splitlines() if s and not s.startswith(b'#')]
    original=hashes(['-f','h264','-i','-'],data)
    assert len(original)==90 and len(set(original))==90 and original==hashes(['-i',str(clip)])
    print('AVC receiver: 90 decoded frames match after conversion and muxing')
