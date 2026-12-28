#pragma once
#include <ihu/ihu.h>

// Manual parked check. The caller must own entertainment focus until stop().
// Use only the output Sensus selects for music. No mapper, mute or volume calls.
// These optional exports are resolved at runtime so a missing one is local
// to this test. The worker is the CE wave driver, with no callback into Qt.
class TestTone {
    struct Format {
        WORD tag, channels;
        DWORD samplesPerSecond, bytesPerSecond;
        WORD blockAlign, bits, extra;
    };
    struct Header {
        short *data;
        DWORD bytes, recorded, user;
        volatile DWORD flags;
        DWORD loops;
        Header *next;
        DWORD reserved;
    };
    static_assert(sizeof(Header)==32 && sizeof(short)==2, "WinCE 32-bit wave header");
    typedef void *(*Media)();
    typedef int (*Device)(void *,int,DWORD *);
    typedef int (*Open)(HANDLE *,UINT,const Format *,DWORD,DWORD,DWORD);
    typedef int (*BufferOp)(HANDLE,Header *,UINT);
    typedef int (*DeviceOp)(HANDLE);
    Media media;
    Device selectDevice;
    Open open;
    BufferOp prepare, write, unprepare;
    DeviceOp reset, close;
    HANDLE out;
    // The music paths in SensusAndroidAutoPlus and SensusCarPlay queue
    // six 480-frame blocks. Keep the header and its PCM alive together.
    enum { Frames=480, Blocks=6 };
    Header header[Blocks];
    int prepared, queued;
    alignas(16) short samples[Frames*Blocks*2];
    bool resolve() {
        static HANDLE core=0, qvi=0;
        if(!core) core=LoadLibraryW(L"coredll.dll");
        if(!qvi) qvi=LoadLibraryW(L"\\Windows\\QtVictoriaIF.dll");
        if(!core || !qvi) return false;
        media=(Media)GetProcAddressW(qvi,L"?GetInstance@QVICIFMedia@@SAPAV1@XZ");
        selectDevice=(Device)GetProcAddressW(qvi,L"?GetWaveDeviceId@QVICIFMedia@@QBA_NW4QVICIF_SOUND_WAVE_DEVICE_TYPE@1@PAK@Z");
        open=(Open)GetProcAddressW(core,L"waveOutOpen");
        prepare=(BufferOp)GetProcAddressW(core,L"waveOutPrepareHeader");
        write=(BufferOp)GetProcAddressW(core,L"waveOutWrite");
        reset=(DeviceOp)GetProcAddressW(core,L"waveOutReset");
        unprepare=(BufferOp)GetProcAddressW(core,L"waveOutUnprepareHeader");
        close=(DeviceOp)GetProcAddressW(core,L"waveOutClose");
        return media && selectDevice && open && prepare && write && reset && unprepare && close;
    }
    void generate() {
        // A 60-65 ms pulse, with a continuous phase and a fade at both ends.
        // Peak -30 dBFS. Never change the system volume.
        static const short sine[64]={
            0,100,200,297,392,483,569,650,724,792,851,903,946,980,1004,1019,
            1024,1019,1004,980,946,903,851,792,724,650,569,483,392,297,200,100,
            0,-100,-200,-297,-392,-483,-569,-650,-724,-792,-851,-903,-946,-980,-1004,-1019,
            -1024,-1019,-1004,-980,-946,-903,-851,-792,-724,-650,-569,-483,-392,-297,-200,-100
        };
        const int frames=Frames*Blocks;
        for(int i=0;i<frames;i++) {
            int level=((i<frames/2?i:frames-1-i)-48)*4;
            if(level<0) level=0;
            if(level>1024) level=1024;
            short sample=(short)((sine[i&63]*level)/1024);
            samples[2*i]=samples[2*i+1]=sample;
        }
        memset(&header,0,sizeof header);
        for(int i=0;i<Blocks;i++) {
            header[i].data=samples+i*Frames*2;
            header[i].bytes=Frames*4;
        }
    }
public:
    int rate, error, failedBlock;
    int start(int (*focusCheck)()=0) {
        if(out) return -6; // Never reuse memory still owned by the driver.
        rate=error=failedBlock=0;
        if(!resolve()) return -1;
        DWORD id=~0u;
        void *m=media();
        if(!m || !(selectDevice(m,4,&id)&255) || id==~0u) return -2;
        for(int i=0;i<2;i++) {
            if(focusCheck && focusCheck()!=1) return -7;
            DWORD hz=i?44100:48000;
            rate=(int)hz;
            Format f={1,2,hz,hz*4,4,16,0};
            HANDLE device=0;
            error=open(&device,id,&f,0,0,0);
            if(error || !device) continue;
            out=device;
            generate();
            while(prepared<Blocks) {
                error=prepare(out,&header[prepared],sizeof(Header));
                if(error) break;
                ++prepared;
            }
            if(prepared==Blocks) break;
            failedBlock=prepared+1;
            if(!stop()) return -6;
            // Retry only before any samples have been submitted, and only
            // after every prepared header and the first device are released.
            if(i || error!=11) return -4;
        }
        if(!out) return -3;
        while(queued<Blocks) {
            if(focusCheck && focusCheck()!=1) return stop()?-7:-6;
            error=write(out,&header[queued],sizeof(Header));
            if(error) return stop()?-5:-6;
            ++queued;
        }
        return 1;
    }
    // WHDR_DONE reports the driver returned a block, not audibility.
    bool done() const {
        for(int i=0;i<queued;i++) if(!(header[i].flags&1)) return false;
        return queued==Blocks;
    }
    bool stop() {
        if(!out) return true;
        int e;
        if(queued && !done() && (e=reset(out))!=0) { error=e; return false; }
        queued=0;
        while(prepared) {
            if((e=unprepare(out,&header[prepared-1],sizeof(Header)))!=0) { error=e; return false; }
            --prepared;
        }
        if((e=close(out))!=0) { error=e; return false; }
        out=0;
        return true;
    }
};

// Process lifetime, zero-initialized. The buffer must outlive a failed reset.
static TestTone testTone;
