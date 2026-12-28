// Standalone IHU 3.0 tile. Startup adapted from aaayd/SPAppstore view/main.cpp.
// Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)
// PolyForm Noncommercial 1.0.0, see LICENSE.md.
#include "view.h"
#include "args.h"
wchar_t g_base[260];
void operator delete(void *) noexcept {}
void operator delete(void *, unsigned int) noexcept {}
static QString qs(const wchar_t *s) {
    return QString::fromWCharArray((const ushort_t*)s,(int)ihu_wcslen(s));
}


#include "second.h"
#include "tone.h"
// Only user-initiated reads. A display preference is not a vehicle option.
static HANDLE appSettings() {
    static HANDLE lib=0;
    if(!lib) lib=LoadLibraryW(L"\\Windows\\AppSettingLib.dll");
    return lib;
}
static const wchar_t *readViewName=L"?GetDriverDisplayBackGroundSettings@APS_UserDataSetting@@QAAEXZ";
static int backgroundReader() {
    HANDLE lib=appSettings();
    return lib && GetProcAddressW(lib,readViewName) ? 1:0;
}
enum Setting { Instrument, Background, Level, Navigation, CountSettings };
// The last getter is an optional ABI hypothesis. Only use the exact
// no-argument byte getter on the same interface as the instrument type.
// Its raw result has no confirmed mapping to an OrBit configuration item.
static int readSetting(Setting id) {
    const bool view=id==Background;
    const wchar_t *names[]={
        L"?GetCombinedInstrument@APS_SharedMemoryCarConfigGetter@@QAAEXZ",
        readViewName,
        L"?GetIHULevel@APS_SharedMemoryCarConfigGetter@@QAAEXZ",
        L"?GetNavigationSystemAndInternetMap@APS_SharedMemoryCarConfigGetter@@QAAEXZ"
    };
    typedef void *(*Make)(void *);
    typedef void (*Drop)(void *);
    typedef unsigned char (*Byte)(void *);
    static bool disabled=false;
    static struct { unsigned room[256]; volatile unsigned guard; } slot __attribute__((aligned(64)));
    HANDLE lib=appSettings();
    if(disabled || !lib) return -1;
    Make make=(Make)GetProcAddressW(lib,view?L"??0APS_UserDataSetting@@QAA@XZ":L"??0APS_SystemSetting@@QAA@XZ");
    Drop drop=(Drop)GetProcAddressW(lib,view?L"??1APS_UserDataSetting@@UAA@XZ":L"??1APS_SystemSetting@@UAA@XZ");
    Byte get=(Byte)GetProcAddressW(lib,names[id]);
    if(!make || !get || !drop) return -1;
    memset(slot.room,0,sizeof slot.room);
    const unsigned check=0xb8674d33u;
    slot.guard=check;
    if(make(slot.room)!=slot.room || slot.guard!=check) { disabled=true; return -1; }
    int value=get(slot.room);
    if(slot.guard!=check) { disabled=true; return -1; }
    drop(slot.room);
    if(slot.guard!=check) { disabled=true; return -1; }
    return value;
}
// These optional interfaces are resolved only for the selected parked test.
// The secondary surface is opened for a size query only. No drawing or mapping.
typedef void (*Lifetime)(void *);
typedef int (*Query)(void *);
typedef int (*Acquire)(void *,int,int);
struct PreviewSurface {
    unsigned char storage[4096];
    unsigned fence;
};
static PreviewSurface secondary __attribute__((aligned(64)));
static bool surfaceDisabled;
static int querySecondary(int &w,int &h,int &displayAPI) {
    if(surfaceDisabled) return -10;
    static HANDLE g=0;
    if(!g) g=LoadLibraryW(L"\\Windows\\GraphicsLib.dll");
    if(!g) return -7;
    Lifetime construct=(Lifetime)GetProcAddressW(g,L"??0NPrimarySurface@@QAA@XZ");
    Lifetime destroy=(Lifetime)GetProcAddressW(g,L"??1NPrimarySurface@@UAA@XZ");
    Acquire acquire=(Acquire)GetProcAddressW(g,L"?Open@NPrimarySurface@@QAAHHH@Z");
    Query width=(Query)GetProcAddressW(g,L"?GetWidth@NSurface@@QAAHXZ");
    Query height=(Query)GetProcAddressW(g,L"?GetHeight@NSurface@@QAAHXZ");
    // Check whether a future client could both show and withdraw its view.
    // These functions are never invoked by this build.
    const wchar_t *names[]={L"?Show@NPrimarySurface@@QAAXH@Z",L"?Hide@NPrimarySurface@@QAAXH@Z",
        L"?Flip@NPrimarySurface@@QAAXHH@Z",L"?WaitForFlipDone@NPrimarySurface@@QAAXXZ"};
    displayAPI=0;
    for(int i=0;i<4;i++) if(GetProcAddressW(g,names[i])) displayAPI|=1<<i;
    if(!construct || !destroy || !acquire || !width || !height) return -7;
    const unsigned edge=0x18750187;
    secondary.fence=edge;
    volatile unsigned char *ptr=secondary.storage;
    for(unsigned i=0;i<sizeof secondary.storage;i++) ptr[i]=0;
    construct(secondary.storage);
    if(secondary.fence!=edge) { surfaceDisabled=true; return -10; }
    int ok=acquire(secondary.storage,1,1);
    if(secondary.fence!=edge) { surfaceDisabled=true; return -10; }
    bool stable=true;
    if(ok==1) {
        w=width(secondary.storage);
        h=height(secondary.storage);
        int againW=width(secondary.storage);
        int againH=height(secondary.storage);
        stable=w==againW && h==againH;
    }
    destroy(secondary.storage);
    if(secondary.fence!=edge) { surfaceDisabled=true; return -10; }
    if(ok!=1) return -8;
    if(!stable || w<=0 || h<=0 || w>8192 || h>8192) { w=h=0; return -12; }
    return w==640 && h==480 ? 2 : -9;
}

// The callback may run outside the UI thread. Keep it alive until process exit.
// Never manipulate QML, call the media API or start a test from a callback.
typedef void (*Notify)(void *,int);
typedef int (*Subscribe)(void *,const Notify *const *);
static int focus;
static void ignoreEvent(void *,int) {}
static void focusUpdate(void *,int granted) {
    __atomic_store_n(&focus,(granted&255)==1?1:-1,__ATOMIC_RELEASE);
}
static void focusEnd(void *,int) { focusUpdate(0,0); }
static const Notify handlers[14]={
    ignoreEvent,ignoreEvent,ignoreEvent,ignoreEvent,focusUpdate,focusEnd,focusUpdate,
    ignoreEvent,ignoreEvent,ignoreEvent,ignoreEvent,ignoreEvent,ignoreEvent,ignoreEvent
};
static const Notify *const events=handlers;
static int focusStatus() { return __atomic_load_n(&focus,__ATOMIC_ACQUIRE); }

struct DimText { const char *s; unsigned bytes; };
static DimText field(const char *s) {
    DimText t={s,*s?(unsigned)strlen(s)+1:0};
    return t;
}
typedef void *(*Instance)();
typedef void (*Init)(void *);
typedef int (*Send)(const void *,const DimText *,const DimText *,const DimText *,const DimText *,const DimText *);
#include "navigation.h"
#include "album.h"
static AlbumMap album;
static wchar_t albumPaths[3][96];
static bool clearAlbumSlot(int i) {
    wchar_t *path=albumPaths[i];
    if(!path[0]) return true;
    if(!DeleteFileW(path)) return false;
    path[0]=0;
    return true;
}
static bool clearAlbum() {
    bool ok=true;
    for(int i=0;i<3;i++) if(!clearAlbumSlot(i)) ok=false;
    memset(&album,0,sizeof album);
    return ok;
}
static bool makeAlbum(char *out,int session,int number,double at,bool whole) {
    int index=number%3;
    if(!clearAlbumSlot(index)) return false;
    wchar_t *path=albumPaths[index];
    unsigned n=album.render(course,at,whole);
    if(!n) return false;
    wsprintfW(path,L"\\Temp\\PMB8_%d_%d.png",session,number);
    // Never open an existing file for writing or claim ownership on failure.
    HANDLE h=CreateFileW(path,GENERIC_WRITE,0,0,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,0);
    if(h==INVALID_HANDLE_VALUE) { path[0]=0; return false; }
    DWORD put=0;
    bool ok=WriteFile(h,album.png,n,&put,0) && put==n;
    if(!CloseHandle(h) || !ok) { clearAlbumSlot(index); return false; }
    int k=0;
    while(path[k]) { out[k]=(char)path[k]; k++; }
    out[k]=0;
    return true;
}
#include "bench.h"
static const wchar_t *rxFiles[]={L"go",L"pulse",L"tap",L"status"};
static const char *rxFields[]={"rxPhone","rxAsked","rxJoined","rxPaired","rxVerified","rxOffer","rxMain","rxCluster","rxFrames","rxMaps","rxErrors","rxChip"};
class DisplayTest : public QObject {
    wchar_t rxBase[64];
    HANDLE rxChild=0;
    unsigned rxId,rxType,rxFrame,rxMap,rxSeen,rxPulse,rxChanged,rxWait,rxPulseOk;
    bool rxHeld,rxStarted,rxEnabled,rxPaused;
    unsigned rxGood;
    bool live() const { return rxType==5; }
    unsigned slot(unsigned n) const {return live()?1+(n-1)%8:n;}
    int wideRoute;
    void wideState(int code) {
        wideRoute=code; prop("wideRoute",code);
    }
    void wideCheck() {
        int w=0,h=0,api=-1;
        int state=querySecondary(w,h,api);
        int count=preview.screenCount();
        prop("wideQt",count);prop("wideW",w);prop("wideH",h);
        wideState(state!=2 || w!=640 || h!=480 || api!=15?-6:count==2?0:-2);
    }
    void wideShow(int seq) {
        prop("wideFrame",seq);
        if(wideRoute==0) wideState(preview.start(secondPath,(int)rxId,seq));
        else if(wideRoute==1 && preview.valid()) preview.image((int)rxId,seq);
    }
    bool rxWrite(const wchar_t *file,unsigned data,bool fresh=false) {
        wchar_t path[96]; wsprintfW(path,L"%s\\%s",rxBase,file);
        HANDLE h=CreateFileW(path,GENERIC_WRITE,0,0,fresh?CREATE_NEW:CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,0);
        if(h==INVALID_HANDLE_VALUE) return false;
        DWORD put=0;
        bool ok=WriteFile(h,&data,4,&put,0) && put==4;CloseHandle(h);return ok;
    }
    void rxRelease() {
        if(requested) {
            if(owns && sent && focusStatus()==1) post(-1);
            if(focusStatus()<0 && owns) stopped(audio);
            else if(focusStatus()>=0) release(audio);
        }
        owns=requested=false;
    }
    void rxClose() {
        if(rxType>=3 && !live()) {preview.hide();prop("wideFrame",0);}
        prop("rxPicture",0);
        rxRelease();
        if(rxBase[0]) {
            wchar_t path[96];
            for(auto s : rxFiles) { wsprintfW(path,L"%s\\%s",rxBase,s); DeleteFileW(path); }
            if(rxChild) { WaitForSingleObject(rxChild,150); CloseHandle(rxChild); rxChild=0; }
            for(unsigned i=1;i<=(live()?8u:245u);i++) {
                wsprintfW(path,L"%s\\screen%u.bmp",rxBase,i);
                if(ihu_file_exists(path)) DeleteFileW(path);
                if(i<=64) {
                    wsprintfW(path,rxType==3?L"%s\\wide%u.bmp":L"%s\\map%u.png",rxBase,i);
                    if(ihu_file_exists(path)) DeleteFileW(path);
                }
            }
            prop("rxClean",RemoveDirectoryW(rxBase)?1:-1);
            rxBase[0]=0;
        }
    }
    void rxEnd(int code) { prop("rxPhase",code); finish(3); }
    void rxStart(unsigned kind) {
        rxBase[0]=0;rxType=kind;rxFrame=rxMap=rxSeen=rxPulse=rxChanged=rxWait=rxPulseOk=0;
        rxHeld=rxStarted=rxPaused=false;rxEnabled=true;rxGood=0;
        prop("rxEnabled",1);
        sent=0; mode=20; began=GetTickCount();rxId=began&0x7fffffffu;
        prop("activeTest",20);prop("rxId",rxId);prop("rxPhase",1);
        for(auto s:rxFields) prop(s,0);
        prop("rxClean",1);prop("rxPosted",0);prop("rxPicture",0);prop("rxAudio",0);
        prop("wideFrame",0);wideState(0);
        prop("rxSeconds",live()?90:kind==4?10:60);
        if(kind>=3 && !live()) wideCheck();
        if(kind==4) {
            timer=startTimer(120,Qt::CoarseTimer);
            if(!timer){rxEnd(-3);return;}
            prop("rxPhase",7);wideShow(-1);return;
        }
        wchar_t exe[280],args[48];
        wsprintfW(exe,L"%sPontusRX.exe",packageDir);
        if(!packageDir[0] || !ihu_file_exists(exe)) {rxEnd(-1);return;}
        wsprintfW(rxBase,L"\\Temp\\PMX%u",rxId);
        if(!CreateDirectoryW(rxBase,0)) {rxBase[0]=0;rxEnd(-2);return;}
        if(!rxWrite(L"go",began,true)||!rxWrite(L"pulse",began,true)){rxEnd(-2);return;}
        timer=startTimer(120,Qt::CoarseTimer);
        if(!timer){rxEnd(-3);return;}
        wsprintfW(args,L"%u,%u",rxId,kind);
        PROCESS_INFORMATION pi={};
        if(!CreateProcessW(exe,args,0,0,0,0,0,0,0,&pi)){rxEnd(-3);return;}
        CloseHandle(pi.hThread);rxChild=pi.hProcess;
    }
    void rxTick(unsigned ms) {
        if(rxType>=3 && wideRoute==1 && !preview.valid()) {
            wideState(-5);rxEnd(23);return;
        }
        if(rxType==4) {
            if(ms>=10000) {rxEnd(21);return;}
            prop("rxSeconds",10-ms/1000);return;
        }
        if(live()) {
            if(!rxStarted && ms>=90000) {rxEnd(21);return;}
            if(ms-rxGood>8000) {rxEnd(25);return;}
        } else if(ms>=60000) {rxEnd(21);return;}
        if(rxType==3 && rxMap && ms-rxSeen>2500) {rxEnd(24);return;}
        if(ms-rxPulse>=500) {
            rxPulse=ms;
            if(rxWrite(L"pulse",GetTickCount())) rxPulseOk=ms;
            else if(ms-rxPulseOk>=1500) {rxEnd(-2);return;}
            prop("rxSeconds",live()?(rxStarted?0:90-ms/1000):60-ms/1000);
        }
        if(rxFrame && ms-rxChanged>2500) prop("rxPicture",0);
        if(requested && (focusStatus()<0 || (!owns && ms-rxWait>3000) || ms-rxSeen>4000)) {
            // A quiet map may resume. Never take focus back from a new audio source.
            rxPaused=live() && owns && focusStatus()==1 && ms-rxSeen>4000;
            rxRelease();rxHeld=true;prop("rxAudio",rxPaused?-4:-2);
        }
        wchar_t path[96];wsprintfW(path,L"%s\\status",rxBase);
        unsigned info[15]={};DWORD got=0,bytes=live()?60:56;
        HANDLE h=CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,0,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,0);
        if(h!=INVALID_HANDLE_VALUE){ReadFile(h,info,bytes,&got,0);CloseHandle(h);}
        if(got!=bytes || info[0]!=(live()?2u:1u)) {
            if(ms>4000 && WaitForSingleObject(rxChild,0)==0)rxEnd(-4);
            return;
        }
        if(info[1]>21 || (!live() && (info[10]>245 || info[11]>64))) {rxEnd(-5);return;}
        if(live()) {
            if(GetTickCount()-info[14]>2500) return;
            rxGood=ms;
            if(info[10]>0x7fffffffu || info[11]>0x7fffffffu ||
               info[10]<rxFrame || info[11]<rxMap) {rxEnd(-5);return;}
        }
        prop("rxPhase",info[1]);
        for(unsigned j=0;j<12;j++) prop(rxFields[j],(int)info[j+2]);
        if(info[1]>=10) {rxEnd(info[1]);return;}
        if(WaitForSingleObject(rxChild,0)==0) {rxEnd(-4);return;}
        if(info[6]!=1 || info[1]!=6) {
            if((rxType==3 && rxMap) || (live() && rxStarted)) rxEnd(20);
            return;
        }
        if(live() && (info[10] || info[11])) rxStarted=true;
        if(rxType==3) {
            if(info[11]>rxMap) {
                wsprintfW(path,L"%s\\wide%u.bmp",rxBase,info[11]);
                if(!ihu_file_exists(path)) return;
                rxMap=info[11];rxSeen=ms;
                wideShow((int)rxMap);
            }
            return;
        }
        if(rxType!=2 && info[10]>rxFrame) {
            if(live() && rxFrame && slot(rxFrame)==slot(info[10])) prop("rxPicture",0);
            rxChanged=ms;rxFrame=info[10];prop("rxPicture",(int)rxFrame);
        }
        if(rxType==1 || !info[11]) return;
        if(rxMap!=info[11]) {
            rxSeen=ms;rxMap=info[11];
            if(rxPaused && rxEnabled) { rxHeld=rxPaused=false; }
        }
        if(rxHeld || !rxEnabled || (live() && ms-rxSeen>4000)) return;
        if(!requested) {
            rxHeld=true;
            if(!openMedia()) {prop("rxAudio",-1);return;}
            __atomic_store_n(&focus,0,__ATOMIC_RELEASE);
            if(!(request(audio)&255)) {prop("rxAudio",-2);return;}
            requested=true;rxHeld=false;rxWait=ms;prop("rxAudio",1);return;
        }
        if(focusStatus()!=1 || sent==(int)rxMap) return;
        owns=true;
        wsprintfW(path,L"%s\\map%u.png",rxBase,slot(rxMap));
        if(!ihu_file_exists(path)) return;
        char local[96];int i=0;
        while(path[i]) {local[i]=(char)path[i];i++;}local[i]=0;
        DimText a=field("Pontus Maps"),b=field("CarPlay"),c=field(live()?"":"Parked test"),d=field(live()?"Karta":"Map"),picture=field(local);
        if(focusStatus()!=1 || !(send(dim,&a,&b,&c,&d,&picture)&255)) {
            rxRelease();rxHeld=true;prop("rxAudio",-3);return;
        }
        sent=rxMap;prop("rxPosted",sent);prop("rxAudio",2);
    }

    QObject *root;
    void *dim;
    Send send;
    int timer,mode,last,sent;
    unsigned began;
    bool owns;
    bool requested;
    void *audio;
    Query request,release,stopped;
    Second preview;
    wchar_t secondPath[288];
    char files[21][260];
    unsigned navTick,navSeen,navFresh,navFocus,navGood;
    int navFormat;
    double navAt;
    bool navHasFix,withMap,wholeMap,allowMap,paused,dirty;
    unsigned playClock,clockTick;
    int acceptedCovers;
    unsigned duration() const { return mode==12?27000u:60000u; }
    void control(int which) {
        if(mode<12 || mode>14 || !owns || !sent || focusStatus()!=1) return;
        if(which<=42) {
            if(which!=42 && !allowMap) return;
            wholeMap=which==41; withMap=which!=42;
            currentFrame=-1;
            prop("albumStatus",0);
        } else {
            if(mode==14) return;
            if(which==44) { paused=!paused; prop("navPaused",paused?1:0); }
            else if(which==43) playClock=playClock>10000?playClock-10000:0;
            else if(which==45) playClock=playClock+10000>duration()?duration():playClock+10000;
            clockTick=GetTickCount()-began;
        }
        dirty=true;
    }
    int albumSession;
    wchar_t packageDir[260];
    char currentCover[288];
    int currentFrame;
    double coverAt;
    bool chooseCover(unsigned play) {
        if(mode==12) {
            unsigned frame=play/1000;
            if(frame>27) frame=27;
            if(wholeMap) frame+=28;
            wchar_t path[288];
            if(!packageDir[0]) return false;
            wsprintfW(path,L"%sroute%d.png",packageDir,frame);
            if(!ihu_file_exists(path)) return false;
            int k=0;
            while(path[k] && path[k]<128) { currentCover[k]=(char)path[k]; k++; }
            if(path[k]) return false;
            currentCover[k]=0;
            currentFrame=(int)frame;
            return true;
        }
        // Keep a still image while parked with a stable fix.
        if(currentFrame>=0 && Course::mag(coverAt-navAt)<0.5) return true;
        if(!makeAlbum(currentCover,albumSession,sent,navAt,wholeMap)) return false;
        coverAt=navAt; currentFrame=sent;
        return true;
    }
    // Independent from display tests, audio focus, GNSS and diagnostics.
    int firstSample[CountSettings];
    void readMapStatus(unsigned ms) {
        if(last && ms<750) return;
        const char *fields[]={"mapKind","mapView","mapLevel","mapNav"};
        for(int i=0;i<CountSettings;i++) {
            int value=readSetting((Setting)i);
            if(!last) firstSample[i]=value;
            else prop(fields[i],value==firstSample[i]?value:-2);
        }
        if(!last) { last=1; return; }
        finish(2);
    }
    Bench suite;
    void startBench() {
        memset(&suite,0,sizeof suite);
        prop("runState",1); prop("runStep",0); prop("runBits",0); prop("runSec",0);
        prop("runClean",0); prop("runRelease",0); prop("runStop",0); prop("runFocus",-1);
        prop("runGap",0); prop("runDelay",0); prop("runFirst",-1); prop("runCount",0);
        prop("runGood",0); prop("runChanges",0); prop("runHits",0); prop("runBest",0);
        prop("runApi",-1); prop("runW",0); prop("runH",0); prop("runQt",-1);
        prop("runSurface",0); prop("runFiles",0); prop("runGPS",0); prop("runMedia",0);
        prop("runEngine",checkEngine(course));
        memset(&course,0,sizeof course);
        if(mode!=18) {
            int w=0,h=0,api=-1;
            int rc=querySecondary(w,h,api);
            prop("runSurface",rc); prop("runW",w); prop("runH",h);
            prop("runApi",api); prop("runQt",preview.screenCount());
            int count=0;
            for(int i=0;i<Bench::frames;i++) {
                int id=Bench::art(i);
                if(id>=0 && files[id][0]) ++count;
            }
            prop("runFiles",count);
            suite.media=openMedia()?1:-2;
        }
        if(mode!=17) {
            suite.gpx=loadCourse();
            suite.gps=Position::start();
        }
        prop("runGPX",suite.gpx);
        prop("runGPS",suite.gps);
        began=GetTickCount();
        timer=startTimer(100,Qt::CoarseTimer);
        if(!timer) { finish(-1); return; }
        if(suite.media==1) {
            __atomic_store_n(&focus,0,__ATOMIC_RELEASE);
            requested=(request(audio)&255)!=0;
            if(!requested) suite.media=-5;
        }
        prop("runMedia",suite.media);
    }
    void benchStep(unsigned ms) {
        prop("runSec",(int)(ms/1000));
        if(ms>=47000) { finish(-6); return; }
        if(suite.gps==1) {
            unsigned n=0,tick=0; int a=0,b=0;
            if(Position::snapshot(a,b,n,tick) && n!=suite.seq) {
                // Receipt time, not the next UI poll, determines freshness.
                unsigned at=tick-began;
                if(at>0x7fffffffu) at=0;
                suite.observe(a,b,n,at>ms?ms:at);
                prop("runFirst",(int)suite.first); prop("runCount",(int)n);
                prop("runGood",(int)suite.values); prop("runChanges",(int)suite.changes);
                prop("runHits",suite.hits); prop("runBest",suite.best);
            }
            unsigned age=ms-suite.latest;
            prop("runGap",(int)(age>suite.gap?age:suite.gap));
            if(ms>=20000) {
                suite.gps=!suite.seq?-35:!suite.values?-37:age>3500?-38:2;
                prop("runGPS",suite.gps);
                if(!Position::stop()) { prop("runStop",-1); finish(-39); return; }
                prop("runStop",1);
            }
        }
        if(requested && owns && focusStatus()!=1) { prop("runMedia",-11); finish(-11); return; }
        if(suite.media==1 && !owns) {
            int status=focusStatus();
            if(status<0 || ms>=3000) {
                suite.media=status<0?-5:-6;
                prop("runMedia",suite.media);
                if(requested && status>=0) prop("runRelease",(release(audio)&255)?1:-1);
                requested=false;
            } else if(status==1) {
                owns=true;
                prop("runFocus",(int)ms);
            }
        }
        if(owns && suite.media==1) {
            unsigned delta=ms-suite.stamp;
            if(suite.index && delta<Bench::interval(suite.index-1)) return;
            if(suite.index) {
                unsigned delay=delta-Bench::interval(suite.index-1);
                if(delay>suite.cadence) { suite.cadence=delay; prop("runDelay",(int)delay); }
            }
            if(suite.index>=Bench::frames) {
                suite.media=suite.accepted==((1<<Bench::frames)-1)?2:4;
                prop("runMedia",suite.media);
            } else {
                int i=suite.index++,id=Bench::art(i);
                suite.stamp=ms;
                prop("runStep",i+1);
                if(id>=0 && !files[id][0]) return;
                DimText a=field("Pontus Maps"),b=field("DISPLAY TEST"),c=field("Parked only");
                DimText d=field(Bench::label(i)),path=field(id<0?"":files[id]);
                if(focusStatus()!=1) { prop("runMedia",-11); finish(-11); return; }
                if(send(dim,&a,&b,&c,&d,&path)&255) {
                    sent++;
                    suite.accepted|=1<<i;
                    prop("runBits",suite.accepted);
                }
                return;
            }
        }
        if(suite.media!=1 && suite.gps!=1) finish(2);
    }
    void startNav() {
        currentFrame=-1; acceptedCovers=0;
        allowMap=mode==12 || withMap;
        paused=dirty=false;
        playClock=clockTick=0;
        prop("navPaused",0); prop("navSeconds",0);
        prop("allowMap",allowMap?1:0);
        albumSession=(int)(GetTickCount()&0x7fffffffu);
        prop("albumSession",albumSession); prop("albumFrame",-1);
        prop("albumStatus",0); prop("albumSent",0);
        prop("albumClean",clearAlbum()?1:-1);
        navTick=navSeen=navFresh=navFocus=navGood=0;
        navAt=0; navHasFix=false; navFormat=0;
        prop("navMode",mode); prop("navState",1);
        prop("navCount",0); prop("navGood",0); prop("navTotal",0);
        prop("navIcon",-1); prop("navPercent",0); prop("navSent",0);
        prop("navCleanup",0); prop("navRelease",0); prop("navGPSStop",0);
        if(mode==12) course.demo();
        if(mode==13 || mode==14) {
            int rc=loadCourse();
            if(rc<0) { finish(rc); return; }
        }
        if(mode!=15) {
            prop("navTotal",(int)(course.total()+.5));
            for(int i=13;i<18;i++) if(!files[i][0]) { finish(-4); return; }
            if(!openMedia()) { finish(-2); return; }
        }
        if(mode>=14) {
            int rc=Position::start();
            if(rc<0) { finish(rc); return; }
        }
        began=GetTickCount();
        timer=startTimer(100,Qt::CoarseTimer);
        if(!timer) finish(-1);
    }
    void navStep(unsigned ms) {
        if(requested && focusStatus()<0) { finish(owns?-11:-5); return; }
        if(mode>=14) {
            if(mode==14 && !requested && ms>=20000) { finish(navGood?-36:-35); return; }
            if(mode==14 && requested && ms-navFresh>3500) { finish(-35); return; }
            if(mode==14 && ms>=120000) { finish(5); return; }
            bool matched=false;
            unsigned seq=0,tick=0; int a=0,b=0;
            if(Position::snapshot(a,b,seq,tick) && seq!=navSeen) {
                navSeen=seq;
                prop("navCount",(int)seq);
                if(a || b) prop("navGood",(int)++navGood);
                if(mode==14) {
                    unsigned at=tick-began;
                    if(at>0x7fffffffu) at=0;
                    if(at>ms) at=ms;
                    if(ms-at>3500) { finish(-35); return; }
                    double pos=course.match(a,b,navFormat);
                    if(pos<0 || (navHasFix && (pos<navAt-15 || pos>navAt+60))) {
                        if(owns || requested) { finish(-36); return; }
                        navHasFix=false; navFormat=0;
                    } else {
                        if(navHasFix && at-navFresh<=3500 && at-navFresh>=300) {
                            navAt=pos; navFresh=at;
                            matched=true;
                        } else if(!navHasFix || at-navFresh>3500) {
                            navAt=pos; navFresh=at; navHasFix=true;
                            return;
                        } else if(!requested) return;
                    }
                }
            }
            if(mode==15) {
                if(ms>=15000) finish(navGood?2:-35);
                return;
            }
            if(!requested && !matched) {
                return;
            }
        }
        if(!requested) {
            __atomic_store_n(&focus,0,__ATOMIC_RELEASE);
            navFocus=ms;
            requested=(request(audio)&255)!=0;
            if(!requested) finish(-5);
            return;
        }
        if(!owns) {
            if(ms-navFocus>=3000) { finish(-6); return; }
            if(focusStatus()!=1) return;
            owns=true;
            navFocus=ms;
            prop("navState",4);
        }
        if(mode<14) {
            // Hard wall limit remains active during pause and repeated seeks.
            if(ms-navFocus>=120000u) { finish(5); return; }
            if(sent && !paused) playClock+=ms-clockTick;
            clockTick=ms;
            if(playClock>=duration()+3000) { finish(2); return; }
            if(paused && !dirty) return;
        }
        if(sent && ms-navTick<1000) return;
        navTick=ms; dirty=false;
        unsigned play=playClock;
        if(mode<14) {
            if(play>duration()) play=duration();
            // The demo image and text must refer to the same whole second.
            if(mode==12) play=play/1000*1000;
            navAt=play==duration()?course.total():course.total()*play/duration();
            prop("navSeconds",(int)(play/1000));
        }
        Course::Cue c=course.cue(navAt);
        const char *names[]={"Fortsatt","Vanster","Hoger","Mal","Vandning"};
        char title[40],remain[32];
        distanceText(title,c.meters,"");
        int k=(int)strlen(title);
        title[k++]=' ';
        const char *label=names[c.icon];
        while(*label) title[k++]=*label++;
        title[k]=0;
        distanceText(remain,c.left,"Kvar ");
        DimText a=field("Pontus Maps"),b=field(mode==12?"DEMO":mode==13?"GPX / REPLAY":"GPS / TEST");
        DimText d=field(title),r=field(remain);
        if(withMap && !chooseCover(play)) { withMap=false; prop("albumStatus",-1); }
        if(withMap) {
            DimText path=field(currentCover);
            if(focusStatus()!=1) { finish(-11); return; }
            if(send(dim,&a,&b,&r,&d,&path)&255) {
                prop("albumFrame",currentFrame);
                prop("albumSent",++acceptedCovers);
                prop("albumStatus",1);
            } else {
                withMap=false;
                prop("albumStatus",-2);
            }
        }
        if(!withMap) {
            prop("albumFrame",-1);
            DimText path=field(files[13+c.icon]);
            if(focusStatus()!=1) { finish(-11); return; }
            if(!(send(dim,&a,&b,&r,&d,&path)&255)) { finish(-3); return; }
        }
        prop("navSent",++sent);
        prop("navDistance",c.meters); prop("navLeft",c.left);
        prop("navPercent",c.percent); prop("navIcon",c.icon);
    }
    void prop(const char *key,int n) { root->setProperty(key,QVariant(n)); }
    bool openMedia() {
        if(dim && audio) return true;
        static HANDLE lib=0;
        if(!lib) lib=LoadLibraryW(L"\\Windows\\QtVictoriaIF.dll");
        if(!lib) return false;
        Instance get=(Instance)GetProcAddressW(lib,L"?GetInstance@QVICIFBuiltInDIM@@SAPAV1@XZ");
        Init init=(Init)GetProcAddressW(lib,L"?Initialize@QVICIFBuiltInDIM@@QAAXXZ");
        send=(Send)GetProcAddressW(lib,L"?RequestSetNowPlayingInfo@QVICIFBuiltInDIM@@QBA_NUQVICIF_Common_String@@0000@Z");
        if(!get || !init || !send) return false;
        Instance stat=(Instance)GetProcAddressW(lib,L"?GetInstance@QVICIFResourceStat@@SAPAV1@XZ");
        Subscribe subscribe=(Subscribe)GetProcAddressW(lib,L"?SetOnEventCallback@QVICIFResourceStat@@QAA_NPAVAbstractQVICIFResourceStatCallBack@@@Z");
        request=(Query)GetProcAddressW(lib,L"?RequestAudioOutputEntertainment@QVICIFResourceStat@@QBA_NXZ");
        release=(Query)GetProcAddressW(lib,L"?ReleaseAudioOutputEntertainment@QVICIFResourceStat@@QBA_NXZ");
        stopped=(Query)GetProcAddressW(lib,L"?ReportStoppedOutEntertainment@QVICIFResourceStat@@QBA_NXZ");
        if(!stat || !subscribe || !request || !release || !stopped) return false;
        if(!dim) { dim=get(); if(!dim) return false; init(dim); }
        void *r=stat();
        if(!r || !(subscribe(r,&events)&255)) return false;
        audio=r;
        return true;
    }
    bool post(int id) {
        bool clear=id<0;
        if(!clear && mode==10) {
            DimText a=field(id==2?"":"Pontus Maps"),b=field(id==0?"DISPLAY TEST":"");
            DimText c=field(id==0?"Not navigation":""),d=field(id==0?"1 / 200":id==1?"2 / 640":"");
            DimText path=field(files[id+10]);
            return (send(dim,&a,&b,&c,&d,&path)&255)!=0;
        }
        if(!clear && mode==6) {
            const char *name[]={"M1 / 2 s","M2 / 2 s","M3 / 2 s","M4 / 2 s","M5 / 1 s","M6 / 1 s","M7 / 1 s","M8 / 1 s"};
            DimText a=field("Pontus Maps"),b=field("MAP TEST"),c=field("Not navigation");
            DimText d=field(name[id]),path=field(files[id+2]);
            return (send(dim,&a,&b,&c,&d,&path)&255)!=0;
        }
        DimText a=field(clear?"":"Pontus Maps"),b=field(clear?"":"DISPLAY TEST");
        DimText c=field(clear?"":"Not navigation"),d=field(clear?"":id==2?"A0 / TEXT":id?"A2 / ORANGE":"A1 / BLUE");
        DimText path=field(clear || id==2?"":files[id]);
        return (send(dim,&a,&b,&c,&d,&path)&0xff)!=0;
    }
    void stage(int n) {
        last=n;
        prop("stageA",n+1);
        // Keep the text-only control independent of the two image files.
        if(mode!=10 && (mode==6 ? !files[n+2][0] : n>0 && !files[n-1][0])) return;
        if(post((mode==6 || mode==10)?n:n?n-1:2)) {
            sent|=1<<n;
            prop("accepted",sent);
        }
    }
    void finish(int state) {
        int oldTimer=timer;
        timer=0;
        if(oldTimer) killTimer(oldTimer);
        if(mode==20) { rxClose(); mode=0; prop("activeTest",0); return; }
        if(mode==19) {
            mode=0;
            prop("mapRead",state);
            prop("activeTest",0);
            return;
        }
        if(mode==5) preview.hide();
        if(mode==8 && !testTone.stop()) {
            prop("toneError",testTone.error);
            state=-26;
        }
        if(mode>=14 && Position::running) prop(mode>=16?"runStop":"navGPSStop",Position::stop()?1:-1);
        if(owns && sent && focusStatus()==1) prop(mode>=16?"runClean":mode>=12?"navCleanup":"cleanup",post(-1)?1:-1);
        if(requested) {
            requested=false;
            int owner=focusStatus();
            const char *key=mode>=16?"runRelease":mode>=12?"navRelease":mode==8?"toneReturn":"returned";
            // ReportStopped is an acknowledgement after revocation, not a release.
            if(owner<0 && owns) prop(key,(stopped(audio)&255)?2:-2);
            else if(owner>=0) prop(key,(release(audio)&255)?1:-1);
        }
        owns=false;
        if(mode>=12) {
            prop("navIcon",-1);
            prop("navPaused",0);
            if(mode<=15) {
                prop("albumFrame",-1);
                prop("albumClean",clearAlbum()?1:-1);
            }
            memset(&course,0,sizeof course);
        }
        if(mode>=16) memset(&suite,0,sizeof suite);
        prop(mode>=16?"runState":mode>=12?"navState":mode==8?"toneState":mode==2 || mode==5 || mode==11?"resultB":"resultA",state);
        mode=0;
        prop("activeTest",0);
    }
protected:
    void timerEvent(QTimerEvent *) override {
        if(!timer) return;
        unsigned elapsed=GetTickCount()-began;
        if(mode==20) {rxTick(elapsed);return;}
        if(mode==19) { readMapStatus(elapsed); return; }
        if(mode>=16) { benchStep(elapsed); return; }
        if(mode>=12) { navStep(elapsed); return; }
        if(mode==5 && last==1) {
            if(!preview.valid()) { prop("windowCode",-5); finish(-13); }
            else if(elapsed>=2500) { prop("windowCode",2); finish(2); }
            return;
        }
        if(mode==2 || mode==5 || mode==11) {
            int w=0,h=0,api=-1;
            int state=querySecondary(w,h,api);
            prop("displayAPI",api);
            if(w>0 && w<=8192 && h>0 && h<=8192) {
                prop("pixelW",w); prop("pixelH",h);
            }
            if(state==2) {
                prop("qtCount",preview.screenCount());
                prop("reader",backgroundReader());
                if(mode==11) {
                    prop("dimKind",readSetting(Instrument));
                    prop("dimView",readSetting(Background));
                }
            }
            if(mode==5 && state==2) {
                int code=api==15?preview.start(secondPath):-6;
                prop("windowCode",code);
                if(code==1) { last=1; began=GetTickCount(); return; }
                state=-13;
            }
            finish(state);
            return;
        }
        int owner=focusStatus();
        if(!owns) {
            if(owner<0 || elapsed>=3000) { finish(owner<0?-5:-6); return; }
            if(owner==0) return;
            owns=true;
            if(mode==8) {
                int rc=testTone.start(focusStatus);
                prop("toneRate",testTone.rate);
                prop("toneBlock",testTone.failedBlock);
                prop("toneError",testTone.error);
                if(rc!=1) { finish(rc-20); return; }
                prop("toneState",4);
                began=GetTickCount();
                return;
            }
            prop("granted",1);
            prop("waitMs",(int)elapsed);
            stage(0);
            began=GetTickCount();
            return;
        }
        if(owner!=1) { finish(-11); return; }
        if(mode==8) {
            if(testTone.done()) finish(2);
            else if(elapsed>=2000) finish(-28);
            return;
        }
        if(elapsed>=(mode==6?12000u:9000u)) {
            finish(sent==(mode==6?255:7)?2:sent?4:-3);
            return;
        }
        // Never catch up by sending several updates at once after a long stall.
        int next=mode==6?(elapsed<8000?elapsed/2000:4+(elapsed-8000)/1000):elapsed>=6000?2:elapsed>=3000?1:0;
        if(next>last) stage(next);
        prop("frame",(int)(elapsed/100));
    }
public:
    const QMetaObject *metaObject() const override { return qobject_meta_import; }
    DisplayTest(QObject *o,const wchar_t *dir):QObject(0),root(o),dim(0),send(0),timer(0),mode(0),last(0),sent(0),began(0),owns(false),requested(false),audio(0),request(0),release(0) {
        packageDir[0]=0;
        if(ihu_wcslen(dir)<250) wsprintfW(packageDir,L"%s",dir);
        wsprintfW(secondPath,L"%sqml\\Second.qml",dir);
        const wchar_t *clips[]={L"screen.mp4",L"small.mp4",L"wide.mp4",L"frames.png"};
        int installed=0;
        for(int i=0;i<4;i++) {
            wchar_t path[288];
            wsprintfW(path,L"%s%s",dir,clips[i]);
            if(ihu_file_exists(path)) installed|=1<<i;
        }
        prop("installedMedia",installed);
        const wchar_t *names[]={L"blue.png",L"orange.png",L"step1.png",L"step2.png",L"step3.png",L"step4.png",
                                L"step5.png",L"step6.png",L"step7.png",L"step8.png",L"area1.png",L"area2.png",L"area3.png",
                                L"nav0.png",L"nav1.png",L"nav2.png",L"nav3.png",L"nav4.png",L"dist1.png",L"dist2.png",L"dist3.png"};
        static_assert(sizeof names/sizeof names[0]==sizeof files/sizeof files[0],"Image file table mismatch");
        for(unsigned i=0;i<sizeof names/sizeof names[0];i++) {
            files[i][0]=0;
            if(ihu_wcslen(dir)>240) continue;
            wchar_t path[260];
            wsprintfW(path,L"%s%s",dir,names[i]);
            if(!ihu_file_exists(path)) continue;
            int k=0;
            while(path[k] && path[k]<128) { files[i][k]=(char)path[k]; k++; }
            files[i][k]=0;
            if(path[k]) files[i][0]=0;
        }
    }
    void stop() { if(mode==20) rxEnd(22); else if(mode) finish(3); }
    void run(int which) {
        if(mode==20) {
            if(live() && (which==76 || which==77)) {
                if(which==76) {
                    rxRelease();rxEnabled=false;rxHeld=true;rxPaused=false;
                    sent=0;prop("rxAudio",0);prop("rxEnabled",0);
                } else if(!rxEnabled || rxHeld) {
                    rxEnabled=true;rxHeld=rxPaused=false;sent=0;
                    prop("rxEnabled",1);prop("rxAudio",0);
                }
                return;
            }
            if(which>=0x1000000 && which<0x1100000 && rxFrame && GetTickCount()-began-rxChanged<2500) {
                unsigned v=which-0x1000000;
                if((v&1023)<748 && (v>>10)<856) rxWrite(L"tap",v,true);
            }
            return;
        }
        if(!mode && which>=70 && which<=75) {rxStart(which-70);return;}
        if(which>=40 && which<=45) { control(which); return; }
        if(mode) return;
        wholeMap=which>=32 && which<=34;
        withMap=wholeMap || (which>=22 && which<=24);
        if(withMap) which-=wholeMap?20:10;
        if((which!=1 && which!=2 && which!=5 && which!=6 && which!=8 && which!=10 && which!=11 && (which<12 || which>19))) return;
        mode=which; last=0; sent=0;
        prop("activeTest",mode);
        if(mode==19) {
            prop("mapRead",1);
            prop("mapKind",-1); prop("mapView",-1); prop("mapLevel",-1); prop("mapNav",-1);
            began=GetTickCount();
            timer=startTimer(100,Qt::CoarseTimer);
            if(!timer) finish(-1);
            return;
        }
        if(mode>=16) { startBench(); return; }
        if(mode>=12) { startNav(); return; }
        bool media=mode!=2 && mode!=5 && mode!=11;
        if(mode==11) { prop("dimKind",-1); prop("dimView",-1); }
        prop(mode==8?"toneState":media?"resultA":"resultB",1);
        if(mode==8) {
            prop("toneBlock",0); prop("toneRate",0); prop("toneError",0); prop("toneReturn",0);
            if(!openMedia()) { finish(-2); return; }
        } else if(media) {
            prop("frame",0);
            prop("accepted",0); prop("cleanup",0); prop("returned",0); prop("granted",0);
            prop("stageA",0); prop("waitMs",0);
            prop("fileBits",(files[0][0]?1:0)|(files[1][0]?2:0));
            if(mode==10) for(int n=10;n<13;n++) if(!files[n][0]) { finish(-4); return; }
            if(mode==6) for(int n=2;n<10;n++) if(!files[n][0]) { finish(-4); return; }
            if(!openMedia()) { finish(-2); return; }
        } else { if(mode==5) prop("windowCode",0); prop("reader",-1); prop("qtCount",-1); prop("displayAPI",-1); prop("pixelW",0); prop("pixelH",0); }
        began=GetTickCount();
        timer=startTimer(100,Qt::CoarseTimer);
        if(!timer) { finish(-1); return; }
        if(media) {
            __atomic_store_n(&focus,0,__ATOMIC_RELEASE);
            requested=(request(audio)&255)!=0;
            if(!requested) { finish(-5); return; }
        }
    }
};
static DisplayTest *test;
void beginTest(int mode) { if(test) test->run(mode); }
void stopTest() { if(test) test->stop(); }

extern "C" int ihu_main() {
    static prog_args args;
    wchar_t dir[260], qdir[300], path[320];
    int n=(int)GetModuleFileNameW(0,dir,260);
    if(n<=0 || n>=260) return 1;
    while(n && dir[n-1]!=L'\\') --n;
    if(n<5) return 1;
    dir[n]=0;
    int b=n-1;
    while(b && dir[b-1]!=L'\\') --b;
    for(int k=0;k<b;k++) g_base[k]=dir[k];
    g_base[b]=0;
    args_get(&args);
    wsprintfW(qdir,L"%sqml",dir);
    wsprintfW(path,L"%s\\main.qml",qdir);
    if(!ihu_file_exists(path)) return 2;
    new (ihu_alloc(1024)) QGuiApplication(args.argc,args.argv,0x050100);
    QQuickView *v=new (ihu_alloc(1024)) QQuickView(0);
    v->setResizeMode(QQuickView::SizeRootObjectToView);
    v->window()->resize(768,1024);
    v->quickWindow()->setColor(QColor(Qt::transparent));
    v->quickWindow()->setClearBeforeRendering(true);
    v->engine()->addImportPath(qs(qdir));
    StoreShell *shell=shell_start(v);
    v->setSource(QUrl::fromLocalFile(qs(path)));
    if(!v->rootObject()) return 3;
    test=new (ihu_alloc(sizeof(DisplayTest))) DisplayTest(reinterpret_cast<QObject*>(v->rootObject()),dir);
    shell_qml_loaded(shell);
    int rc=QGuiApplication::exec();
    stopTest();
    clearAlbum();
    return rc;
}
