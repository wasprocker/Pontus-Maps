"""Build the standalone CE7 ARM tile and its public SPAppstore index."""
import json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
vendor = root / 'vendor'
pin = 'a5ff9c18846f41927f01d5d5110e9dc9ea142e59'
if not vendor.exists():
    subprocess.check_call(['git','clone','--no-checkout','https://github.com/aaayd/SPAppstore.git',str(vendor)])
    subprocess.check_call(['git','-C',str(vendor),'checkout','--detach',pin])
if (vendor/'.git').exists():
    assert subprocess.check_output(['git','-C',str(vendor),'rev-parse','HEAD'],text=True).strip()==pin
ihu = vendor/'ihu'
view = vendor/'view'
sys.path.insert(0,str(ihu))
import manifest, toolchain
work = root/'build'
work.mkdir(exist_ok=True)
cfg = manifest.read_conf(root/'app.conf')
pkg = work/'pkg'
repo = work/'repository'
pkg.mkdir(exist_ok=True)
(pkg/'qml').mkdir(exist_ok=True)

def adapt():
    # Keep the native HMI state transitions. Repurpose the two unused debug slots.
    src=(view/'shell.cpp').read_text(encoding='utf-8')
    src=src.replace('L"Homebrew"','L"Pontus Maps"')
    # Give the start slot a single int argument. Qt 5's metadata stores
    # return type, parameter types and parameter names in that order.
    for old,new in [('6, 0, 48, 2, 0x0a','6, 1, 48, 2, 0x0a'),
                    ('7, 0, 49, 2, 0x0a','7, 0, 51, 2, 0x0a'),
                    ('43, 43, 43, 43, 43, 43,','43, 43, 43, 43, 43, 2, 2, 43,')]:
        assert src.count(old)==1,old
        src=src.replace(old,new)
    src=src[:src.index('  /* Only logged,')] + '''  else if (id == 4 && a && a[1]) beginTest(*static_cast<int *>(a[1]));
  else if (id == 5) stopTest();
''' + src[src.index('}\n\nstatic bool link_signal'):]
    src='\n'.join(l for l in src.splitlines() if '2notifyImageOperation' not in l and '2notifySwitchImage' not in l and 'sysui->requestSwitchImageOperationOnTile' not in l)
    src=src.replace('  shell->start();','''  if (root) {
    bool beginOK=link_signal(root,"2testAsked(int)",shell,"1onGesture(int)",L"display");
    bool stopOK=link_signal(root,"2cancelAsked()",shell,"1onSwitch()",L"cancel");
    root->setProperty("nativeReady",QVariant(beginOK && stopOK ? 1 : 0));
  }
  shell->start();''')
    src=src.replace('allowed = on;', 'allowed = on;\n    if (!on) stopTest();')
    # Cancel an experiment at the start of a swipe, even if the swipe is reversed.
    assert src.count('changing = true;') == 1
    src=src.replace('changing = true;', '''changing = true;
      QObject *r = reinterpret_cast<QObject *>(view->rootObject());
      if (r) r->setProperty("changingView", QVariant(1));
      stopTest();''').replace('changing = false;\n    applyLayout();','''changing = false;
    applyLayout();
    QObject *r = reinterpret_cast<QObject *>(view->rootObject());
    if (r) r->setProperty("changingView", QVariant(0));''')
    assert src.count('"changingView"')==2
    assert 'testAsked' in src and '2notifyImageOperation' not in src and 'if (!on) stopTest' in src
    (work/'shell.cpp').write_text('void beginTest(int); void stopTest();\n'+src+'\n',encoding='utf-8')

def assets():
    manifest.write_manifest(cfg,str(pkg/'ManifestFile.ini'))
    for f in ['main.qml','Viewport.js','Second.qml','Clip.qml']:
        shutil.copyfile(root/f,pkg/'qml'/f)
    shutil.copyfile(vendor/'LICENSE.md',pkg/'LICENSE.md')
    shutil.copyfile(ihu/'openihu'/'LICENSE',pkg/'OpenIHU.txt')
    from artwork import render
    render(pkg)
    meta=dict(version=cfg['VersionName'],ihu=['3.0'],author='wasprocker',
              summary='Wired CarPlay and instrument map via Now Playing. IHU 3.0. No audio or Siri.')
    (pkg/'store.json').write_text(json.dumps(meta),encoding='utf-8')

def compile_tile():
    tc=toolchain.Ihu(str(ihu/'openihu'),str(work))
    tc.imports('coredll',[str(ihu/'openihu/spec/coredll.spec'),str(ihu/'coredll_store.spec')])
    tc.cxx_imports('qt',str(view/'qt.imports'))
    objects=[]
    for src in [root/'main.cpp',work/'shell.cpp']:
        obj=str(work/(src.stem+'.o'))
        subprocess.check_call(tc.cxx+tc.cflags+tc.cxxflags+['-I',str(view),'-I',str(ihu),'-Wall','-c',str(src),'-o',obj])
        objects.append(obj)
    exe=tc.link(cfg['ViewProcess'],objects,['coredll','qt'])
    # Compare every imported function against the 3.0 and 3.2 firmware list.
    sys.path.insert(0,str(vendor/'tests'))
    import names
    dlls,_=names.known()
    imports=toolchain.pe_info(exe)[1]
    missing=[(d,n) for d,ns in imports.items() for n in ns if n not in dlls.get(d.lower(),set())]
    late=(view/'qt.imports').read_text().split('@late IVIExtension.dll')[1].splitlines()
    late=[n.strip() for n in late if n.startswith('?')]
    late.append('?registerAppDescriptions@QIVIBuiltInSystemUI@@QAAXVQString@@00W4SliderType@1@III_N@Z')
    missing += [('IVIExtension.dll',n) for n in late if n not in dlls['iviextension.dll']]
    assert imports and not missing, missing
    print('IHU 3.0 verified imports:',sum(map(len,imports.values()))+len(late))
    shutil.copyfile(exe,pkg/cfg['ViewProcess'])
    assert {f.name for f in pkg.glob('*.exe')}in ({cfg['ViewProcess']},{cfg['ViewProcess'],'PontusRX.exe'}), 'Build into a clean package directory'

def publish_folder():
    def tool(*args):
        subprocess.check_call([sys.executable,str(vendor/'tools/repo-tool.py'),*map(str,args)])
    repo.mkdir(exist_ok=True)
    index=repo/'spappstore.json'
    index.write_text(json.dumps(dict(format=1,name="Pontus Maps",discoverable=False,apps=[])),encoding='utf-8')
    tool('add',repo,pkg,'--summary','IHU 3.0. Wired CarPlay with a map in Now Playing. Start while parked. No sound or Siri. Temporary images. Optional 60-second checks.')
    for version in ('0.11.0','0.10.1','0.10.0','0.9.0','0.8.0','0.7.0','0.6.0','0.5.0','0.4.0','0.3.2','0.3.1','0.3.0','0.2.0','0.1.1','0.1.0'):
        old=root/'packages'/('0x000000B8-'+version+'.zip')
        if old.exists():
            tool('add',repo,old,'--older','--version',version,'--ihu','3.0')
    tool('check',repo,'--offline')
    data=json.loads(index.read_text(encoding='utf-8'))
    assert data['discoverable'] is False and data['apps'][0]['ihu']==['3.0']
    assert 'spappstore' in (root/'README.md').read_text(encoding='utf-8').lower()
    assert data['apps'][0]['name']==cfg['ApplicationName']=='Pontus Maps'
    print('Homebrew repository:',repo)

if __name__=='__main__':
    adapt()
    assets()
    if '--assets' not in sys.argv:
        subprocess.check_call(['g++','-std=c++17','-Wall','-O2','course_check.cpp','-o',str(work/'course_check')])
        subprocess.check_call([str(work/'course_check')],cwd=pkg)
        # Match the proven RGB album format for the bundled 30 s demo.
        frames=[]
        for i in range(56):
            path=pkg/('route%d.png'%i)
            with Image.open(path) as src:
                src.load()
                assert src.size==(160,160)
                im=src.convert('RGB')
            frames.append(im)
            im.save(path,optimize=True)
        assert len({im.tobytes() for im in frames})==56
        assert frames[0].getpixel((117,13))==(76,248,203)
        assert frames[8].getpixel((43,26))==(76,248,203)
        assert frames[27].getpixel((80,113))==(4,13,26)
        # Location is north-up in the overview. At 160m the position must
        # have advanced north; at 300m it should have moved east.
        for i,x,y in [(0,61,129),(8,61,84),(15,99,84)]:
            assert frames[28+i].getpixel((x,y))==(32,111,240)
        assert frames[-1].getpixel((99,17))==(4,13,26)
        strip=Image.new('RGB',(4*160,320))
        for j,i in enumerate([0,8,15,27]):
            strip.paste(frames[i],(160*j,0))
            strip.paste(frames[i+28],(160*j,160))
        strip.save(work/'album.png')
        from video_test import make_clip
        make_clip(pkg,work)
        compile_tile()
        from rxbuild import build_rx
        build_rx(root,work,pkg)
        publish_folder()
