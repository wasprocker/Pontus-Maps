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

    # Separate startup tests with no audio at the same frame rate. The
    # undersized portrait and the stock landscape both keep the route's aspect.
    for name,w,h in [('small',576,648),('wide',748,480)]:
        path=pkg/(name+'.mp4')
        vf='scale=%d:%d:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=0x14364c,setsar=1'%(w,h,w,h)
        sp.check_call([ff,'-v','error','-y','-i',str(clip),'-vf',vf,'-an','-frames:v','45',
                       '-c:v','libx264','-preset','veryfast','-crf','27','-pix_fmt','yuv420p',
                       '-profile:v','baseline','-g','15','-movflags','+faststart',str(path)])
        assert len(set(hashes(['-i',str(path)])))==45
    # One small, indexed contact sheet, not sixteen full-sized textures.
    data=sp.check_output([ff,'-v','error','-i',str(clip),'-vf','fps=3,scale=192:216',
                          '-frames:v','16','-pix_fmt','rgb24','-f','rawvideo','-'])
    size=192*216*3
    assert len(data)==16*size
    atlas=Image.new('RGB',(768,864))
    for i in range(16):
        frame=Image.frombytes('RGB',(192,216),data[i*size:(i+1)*size])
        atlas.paste(frame,((i%4)*192,(i//4)*216))
    atlas.quantize(32,dither=Image.Dither.NONE).save(pkg/'frames.png',optimize=True)
    print("45 + 45 comparison frames decoded, 16 reference frames packed")
