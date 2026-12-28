// SPDX-License-Identifier: GPL-3.0-only
// PontusRX. Standalone wired receiver with separate live and test profiles.
// Based on LIVI by Lasse Heitgres and SensusCarPlay by klusekP. See RX/NOTICE.txt.
// No writes to other processes, network policy or display hardware.
#include <ihu/ihu.h>
#include "raster.h"
extern "C" {
#include "h264_port.h"
void rx_select(unsigned);
}
static bool outputVideo(bool,unsigned char*,unsigned);
static bool wideMode();
#define ihu_log(...) ((void)0)
#include "session.h"
#include "chip.h"
#include "finder.h"
static check::Status stats;
static shared::Area localArea;
static wchar_t base[64];
static unsigned started,serial[2],last[2],errors,mode,beat;
static bool opened[2],ready[2],streaming;
static bool live(){return mode==5;}
static unsigned slot(unsigned seq){return live()?1+(seq-1)%8:seq;}
static bool wideMode(){return mode==3;}
static unsigned char pixels[54+640*384*3];
static Raster::Png cover;
extern "C" int cr_random(void *p,unsigned n) {
    HANDLE l=LoadLibraryW(L"coredll.dll");
    typedef BOOL (*Random)(DWORD,BYTE*);
    Random f=l?(Random)GetProcAddressW(l,L"CeGenRandom"):0;
    return f && f(n,(BYTE*)p);
}
namespace pairing {
// Test identities only live in this process. No backup of phone identifiers.
bool load(const char*,void*,unsigned) { return false; }
void save(const char*,const void*,unsigned) {}
unsigned certificate(const u8 *&p) {return chip::certificate(p);}
unsigned sign(const u8 d[20],u8 *p,unsigned n) {return chip::sign(d,p,n);}
}
namespace session {
static bool allowed(const sock::Address &a) {
    return finder::stage==5 && sock::same(a,finder::phone) &&
        !memcmp(a.b+24,finder::phone.b+24,4);
}
}
static bool exists(const wchar_t *file) {
    wchar_t path[96]; wsprintfW(path,L"%s%s",base,file); return ihu_file_exists(path);
}
static bool emitFile(const wchar_t *file,const void *data,unsigned bytes,bool fresh) {
    wchar_t path[96]; wsprintfW(path,L"%s%s",base,file);
    HANDLE h=CreateFileW(path,GENERIC_WRITE,0,0,fresh?CREATE_NEW:CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,0);
    if(h==INVALID_HANDLE_VALUE) return false;
    DWORD out=0;
    bool ok=WriteFile(h,data,bytes,&out,0)&&out==bytes;
    CloseHandle(h);
    if(!ok) DeleteFileW(path);
    return ok;
}
static void report(unsigned phase) {
    const unsigned info[]={live()?2u:1u,phase,stats.phone,stats.asked,stats.joined,stats.paired,stats.verified,
        stats.offers,stats.main,stats.map,serial[0],serial[1],errors,stats.chip,GetTickCount()};
    emitFile(L"status",info,live()?sizeof info:sizeof info-4,false);
}
static bool outputVideo(bool map,unsigned char *p,unsigned size) {
    const unsigned i=map?1:0;
    if((mode==1 && map)||((mode==2 || wideMode()) && !map)) return true;
    const auto flags=projection::inspect(p,size).mask;
    if(flags&projection::NalSps) {
        const auto dim=projection::pictureSize(p,size);
        ready[i]=map?(dim.w==640 && dim.h==(wideMode()?384:480)):(dim.w==748 && dim.h==856);
    }
    if(!ready[i] || size>1024*1024) { ++errors; return false; }
    rx_select(i);
    if(!opened[i]) {
        if(!(flags&projection::NalKey)) return false;
        opened[i]=h264_open()!=0;
        if(!opened[i]) { ++errors; return false; }
    }
    h264_picture f={};
    if(h264_decode(p,(int)size,&f)!=1) {
        ++errors;
        if(h264_dead()) {h264_close();opened[i]=false;ready[i]=false;}
        else h264_forget();
        return false;
    }
    const unsigned now=GetTickCount();
    if(serial[i] && now-last[i]<(map?1000u:250u)) return true;
    last[i]=now;
    if((map && (f.w!=640||f.h!=(wideMode()?384:480))) || (!map && (f.w!=748||f.h!=856))) {++errors;return false;}
    Raster::Image im={f.y,f.u,f.v,f.y_row,f.uv_row,f.w,f.h};
    bool album=map && !wideMode();
    unsigned bytes=album?cover.draw(im):Raster::bitmap(im,pixels,sizeof pixels,wideMode());
    wchar_t name[32],old[96];
    const unsigned seq=serial[i]+1;
    const wchar_t *form=wideMode()?L"wide%u.bmp":map?L"map%u.png":L"screen%u.bmp";
    wsprintfW(name,form,slot(seq));
    if(!bytes || !exists(L"go") || !emitFile(name,album?cover.data:pixels,bytes,!live())) {++errors;return false;}
    serial[i]=seq;
    if(seq>3) {wsprintfW(name,form,slot(seq-3));wsprintfW(old,L"%s%s",base,name);DeleteFileW(old);}
    return true;
}
static bool alive() {
    unsigned now=GetTickCount();
    if(!exists(L"go")) return false;
    if(live()) {
        if(!streaming && now-started>=90000) return false;
        if(streaming && (!stats.now || stats.verified!=1)) return false;
    } else if(now-started>=60000) return false;
    wchar_t name[96]; wsprintfW(name,L"%spulse",base);
    HANDLE h=CreateFileW(name,GENERIC_READ,FILE_SHARE_READ,0,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,0);
    if(h!=INVALID_HANDLE_VALUE) {
        unsigned b=0; DWORD n=0;
        if(ReadFile(h,&b,4,&n,0)&&n==4 && now-b<2500u) beat=now;
        CloseHandle(h);
    }
    return now-beat<3000u;
}
static void readTap() {
    wchar_t name[96]; wsprintfW(name,L"%stap",base);
    HANDLE h=CreateFileW(name,GENERIC_READ,0,0,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,0);
    if(h==INVALID_HANDLE_VALUE) return;
    unsigned tap=0;DWORD n=0;
    bool ok=ReadFile(h,&tap,4,&n,0)&&n==4;
    CloseHandle(h);DeleteFileW(name);
    if(ok && stats.now && stats.verified==1 && serial[0] && (tap&1023)<748 && (tap>>10)<856) {
        shared::touch(tap|(1u<<20));shared::touch(tap);
    }
}
static int receive() {
    using namespace finder;
    shared::area=&localArea;
    status=&stats;
    report(1);
    if(!sock::start() || !load()) return 11;
    if(!pairing::begin()) return 12;
    if(api.browse(&ref[1],0,0,"_carplay-ctrl._tcp",0,(void*)onFound,0)) return 13;
    unsigned phase=2,sent=0;
    bool connected=false;
    report(phase);
    while(alive()) {
        sock::S list[4]; unsigned char r[4]={};
        for(int i=0;i<4;i++) list[i]=ref[i]?(sock::S)api.socket(ref[i]):sock::None;
        if(sock::wait(list,4,r,connected?0:80)>0)
            for(int i=0;i<4;i++) if(r[i] && ref[i] && api.process(ref[i])) return 14;
        if(connected && stage!=5) return 20;
        if(stage==1) {
            stage=2;
            if(api.resolve(&ref[2],0,card,name,kind,domain,(void*)onPort,0)) return 14;
        }
        if(stage==3) {
            stage=4;
            if(api.address(&ref[3],0,card,2,host,(void*)onAddress,0)) return 14;
        }
        if(stage==5 && !connected) {
            if(!card || !farPort || phone.b[8]!=0xfe || (phone.b[9]&0xc0)!=0x80) return 14;
            if(!session::openDoors()) return 15;
            session::begin(stats); door=session::port[session::Control];
            announce();
            if(!ref[0]) return 16;
            phase=3;connected=true;report(phase);
        }
        if(connected) {
            if(stats.shown>1) return 16;
            if(!sent && stats.shown==1 && !stats.joined) {
                sent=GetTickCount()|1;
                ask(pairing::me.mac);
            }
            session::step(12);
            if(stats.ended || (live() && streaming && (!stats.now || stats.verified!=1))) return 20;
            if(live() && stats.verified==1 && stats.now && (serial[0] || serial[1])) streaming=true;
            phase=stats.now?6:stats.verified==1?5:stats.joined?4:3;
        }
        static unsigned posted;
        if(GetTickCount()-posted>=120) {
            posted=GetTickCount(); report(phase);
            if(connected && stats.now) readTap();
        }
    }
    return 21;
}
__attribute__((noinline)) static void stack(int pages) {
    char p[3700];p[0]=p[3699]=(char)pages;
    __asm__ volatile(""::"r"(p):"memory");
    if(pages>1)stack(pages-1);
    __asm__ volatile(""::"r"(p):"memory");
}
extern "C" int ihu_main() {
    // Decimal session number and display mode only. No path supplied by a caller.
    const wchar_t *a=ihu_cmdline;
    unsigned id=0,k=0;
    if(!a) return 1;
    while(a[k]>='0' && a[k]<='9' && k<10) {id=10*id+(a[k]-'0');++k;}
    if(!k || a[k]!=',' || a[k+1]<'0' || (a[k+1]>'3' && a[k+1]!='5') || a[k+2]) return 1;
    mode=a[k+1]-'0';
    wsprintfW(base,L"\\Temp\\PMX%u\\",id);
    if(!exists(L"go")) return 1;
    started=beat=GetTickCount();
    stack(20);
    int end=receive();
    if(session::status) session::finish();
    for(int i=0;i<4;i++) finder::drop(i);
    for(int i=0;i<2;i++) if(opened[i]) {rx_select(i);h264_close();}
    if(exists(L"go")) report(end);
    if(live()) {
        // The parent could have disappeared in the middle of a write.
        wchar_t file[100];
        for(unsigned j=1;j<=8;j++) {
            wsprintfW(file,L"%sscreen%u.bmp",base,j);DeleteFileW(file);
            wsprintfW(file,L"%smap%u.png",base,j);DeleteFileW(file);
        }
    }
    return 0;
}
