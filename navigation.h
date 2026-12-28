#pragma once
#include "course.h"
static Course course;
// An IHU USB volume can have a longer name than UH0. Only inspect the
// requested file in the volume root, never subdirectories or other files.
static bool mountedRoute(wchar_t *file) {
    WIN32_FIND_DATAW entry;
    HANDLE h=FindFirstFileW(L"\\UH*",&entry);
    if(h==INVALID_HANDLE_VALUE) return false;
    bool found=false;
    int limit=32;
    do {
        if(!(entry.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY)) continue;
        wchar_t *v=entry.cFileName;
        if(v[0]!='U' || v[1]!='H') continue;
        int j=2;
        while(j<64 && v[j] && v[j]!='\\' && v[j]!='/' && v[j]!=':') ++j;
        if(j>=64 || v[j]) continue;
        wsprintfW(file,L"\\%s\\Pontus.gpx",v);
        if(ihu_file_exists(file)) { found=true; break; }
    } while(--limit && FindNextFileW(h,&entry));
    FindClose(h);
    return found;
}
static int loadCourse() {
    wchar_t file[300];
    for(int i=0;i<=21;i++) {
        if(i==20) { if(!mountedRoute(file)) continue; }
        else if(i==21) wsprintfW(file,L"%sdata\\Pontus.gpx",g_base);
        else wsprintfW(file,i<10?L"\\UH%d\\Pontus.gpx":L"\\USB%d\\Pontus.gpx",i%10);
        if(!ihu_file_exists(file)) continue;
        HANDLE h=CreateFileW(file,GENERIC_READ,FILE_SHARE_READ,0,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,0);
        if(h==INVALID_HANDLE_VALUE) return -31;
        DWORD high=0,size=GetFileSize(h,&high),got=0;
        char *data=!high && size && size<=Course::maxBytes?(char*)ihu_alloc(size):0;
        bool ok=data && ReadFile(h,data,size,&got,0) && got==size;
        CloseHandle(h);
        bool valid=ok && course.parse(data,size);
        if(data) ihu_free(data);
        return valid?1:ok?-32:-31;
    }
    return -30;
}
// Optional QVICIFLocation listener. ABI reference: Lysview view/online.c.
// The callback never touches Qt or retains pointers owned by the head unit.
namespace Position {
    typedef int (*Switch)(void*,int);
    static Switch enable;
    static void *source;
    static unsigned lock,active,count,received;
    static int a,b;
    static void ignore(void*) {}
    static void sample(void*,int x,int y,int,int,int,int,const void*,unsigned) {
        if(__atomic_exchange_n(&lock,1u,__ATOMIC_ACQUIRE)) return;
        if(active) {
            a=x; b=y; received=GetTickCount(); ++count;
        }
        __atomic_store_n(&lock,0u,__ATOMIC_RELEASE);
    }
    static bool snapshot(int &x,int &y,unsigned &seq,unsigned &tick) {
        if(__atomic_exchange_n(&lock,1u,__ATOMIC_ACQUIRE)) return false;
        x=a; y=b; seq=count; tick=received;
        __atomic_store_n(&lock,0u,__ATOMIC_RELEASE);
        return true;
    }
    static void reset(bool on) {
        while(__atomic_exchange_n(&lock,1u,__ATOMIC_ACQUIRE)) Sleep(1);
        active=on; count=received=0; a=b=0;
        __atomic_store_n(&lock,0u,__ATOMIC_RELEASE);
    }
    static bool running;
    static bool stop() {
        if(!running) return true;
        running=false;
        reset(false);
        return (enable(source,0)&255)!=0;
    }
    static int start() {
        if(!source) {
            static HANDLE lib=0;
            if(!lib) lib=LoadLibraryW(L"\\Windows\\QtVictoriaIF.dll");
            if(!lib) return -33;
            Instance get=(Instance)GetProcAddressW(lib,L"?GetInstance@QVICIFLocation@@SAPAV1@XZ");
            Init init=(Init)GetProcAddressW(lib,L"?Initialize@QVICIFLocation@@QAAXXZ");
            typedef int (*Listen)(void*,void*);
            Listen listen=(Listen)GetProcAddressW(lib,L"?SetOnEventCallback@QVICIFLocation@@QAA_NPAVAbstractQVICIFLocationCallback@@@Z");
            enable=(Switch)GetProcAddressW(lib,L"?RequestGNSSData@QVICIFLocation@@QBA_N_N@Z");
            if(!get || !init || !listen || !enable) return -33;
            void *obj=get();
            if(!obj) return -33;
            init(obj);
            static void *slotsTable[]={(void*)ignore,(void*)sample};
            static void **client=slotsTable;
            if(!(listen(obj,&client)&255)) return -34;
            source=obj;
        }
        reset(true);
        running=true;
        if(!(enable(source,1)&255)) { stop(); return -34; }
        return 1;
    }
}
static void distanceText(char *out,unsigned meters,const char *prefix) {
    while(*prefix) *out++=*prefix++;
    char rev[8]; int k=0;
    do { rev[k++]=char('0'+meters%10); meters/=10; } while(meters);
    while(k) *out++=rev[--k];
    *out++=' '; *out++='m'; *out=0;
}
