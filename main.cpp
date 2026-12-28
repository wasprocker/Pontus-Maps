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


// Two independent trials. No socket, vehicle command, display buffer access
// or hardware register access. Calls to the optional media interface only in A.
struct DimText { const char *s; unsigned bytes; };
static DimText field(const char *s) {
    DimText t={s,*s?(unsigned)strlen(s)+1:0};
    return t;
}
typedef void *(*Instance)();
typedef void (*Init)(void *);
typedef int (*Send)(const void *,const DimText *,const DimText *,const DimText *,const DimText *,const DimText *);
class DisplayTest : public QObject {
    QObject *root;
    void *dim;
    Send send;
    int timer,mode,last;
    unsigned began;
    bool owns;
    char files[2][260];
    void prop(const char *key,int n) { root->setProperty(key,QVariant(n)); }
    bool openMedia() {
        if(dim) return true;
        static HANDLE lib=0;
        if(!lib) lib=LoadLibraryW(L"\\Windows\\QtVictoriaIF.dll");
        if(!lib) return false;
        Instance get=(Instance)GetProcAddressW(lib,L"?GetInstance@QVICIFBuiltInDIM@@SAPAV1@XZ");
        Init init=(Init)GetProcAddressW(lib,L"?Initialize@QVICIFBuiltInDIM@@QAAXXZ");
        send=(Send)GetProcAddressW(lib,L"?RequestSetNowPlayingInfo@QVICIFBuiltInDIM@@QBA_NUQVICIF_Common_String@@0000@Z");
        if(!get || !init || !send) return false;
        dim=get();
        if(!dim) return false;
        init(dim);
        return true;
    }
    bool post(int id) {
        bool clear=id<0;
        DimText a=field(clear?"":"Pontus Maps"),b=field(clear?"":"DISPLAY TEST");
        DimText c=field(clear?"":"Not navigation"),d=field(clear?"":id?"A2 / ORANGE":"A1 / BLUE");
        DimText path=field(clear?"":files[id]);
        return (send(dim,&a,&b,&c,&d,&path)&0xff)!=0;
    }
    void inspectMap() {
        // Only check the presence of the rendering interface. Never call it.
        static HANDLE lib=0;
        if(!lib) lib=LoadLibraryW(L"\\Windows\\GraphicsLib.dll");
        static const wchar_t *const names[]={
            L"?Open@NPrimarySurface@@QAAHHH@Z",L"?GetWidth@NSurface@@QAAHXZ",
            L"?GetHeight@NSurface@@QAAHXZ",L"?Show@NPrimarySurface@@QAAXH@Z",
            L"?Flip@NPrimarySurface@@QAAXHH@Z",L"?WaitForFlipDone@NPrimarySurface@@QAAXXZ"
        };
        int bits=0;
        if(lib) for(unsigned i=0;i<6;i++) if(GetProcAddressW(lib,names[i])) bits|=1<<i;
        prop("graphics",lib?bits:-1);
    }
    void finish(int state) {
        if(timer) killTimer(timer);
        timer=0;
        if(owns) {
            owns=false;
            prop("cleanup",post(-1)?1:-1);
        }
        prop(mode==1?"resultA":"resultB",state);
        mode=0;
        prop("activeTest",0);
    }
protected:
    void timerEvent(QTimerEvent *) override {
        if(!timer) return;
        unsigned elapsed=GetTickCount()-began;
        if(elapsed>=8000) { finish(2); return; }
        if(mode==1 && elapsed>=4000 && last==0) {
            last=1;
            if(!post(1)) { finish(-3); return; }
            prop("accepted",2);
        }
        prop("frame",(int)(elapsed/100));
    }
public:
    const QMetaObject *metaObject() const override { return qobject_meta_import; }
    DisplayTest(QObject *o,const wchar_t *dir):QObject(0),root(o),dim(0),send(0),timer(0),mode(0),last(0),began(0),owns(false) {
        for(int i=0;i<2;i++) {
            files[i][0]=0;
            if(ihu_wcslen(dir)>240) continue;
            wchar_t path[260];
            wsprintfW(path,L"%s%s",dir,i?L"orange.png":L"blue.png");
            if(!ihu_file_exists(path)) continue;
            int k=0;
            while(path[k] && path[k]<128) { files[i][k]=(char)path[k]; k++; }
            files[i][k]=0;
            if(path[k]) files[i][0]=0;
        }
    }
    void stop() { if(mode) finish(3); }
    void run(int which) {
        if(mode || (which!=1 && which!=2)) return;
        mode=which; last=0;
        prop("frame",0); prop("activeTest",mode);
        prop(mode==1?"resultA":"resultB",1);
        if(mode==1) {
            prop("accepted",0); prop("cleanup",0);
            if(!files[0][0] || !files[1][0]) { finish(-4); return; }
            if(!openMedia()) { finish(-2); return; }
        } else inspectMap();
        began=GetTickCount();
        timer=startTimer(100,Qt::CoarseTimer);
        if(!timer) { finish(-1); return; }
        if(mode==1) {
            if(!post(0)) { finish(-3); return; }
            owns=true;
            prop("accepted",1);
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
    return rc;
}
