#pragma once
// Transport-independent AVC ingress. A caller supplies one complete sample,
// including in-band SPS/PPS at the start of a session, and an output span.
// There are no device, pairing or network dependencies.
struct AvcReceiver {
    bool sps,pps,synced;
    AvcReceiver() { reset(); }
    void reset() { sps=pps=synced=false; }
    unsigned reject() { reset(); return 0; }
    unsigned accept(const unsigned char *src,unsigned size,unsigned char *dst,unsigned capacity) {
        if(!src || !dst || size<5 || size>capacity || size>1048576u) return reject();
        unsigned i=0,count=0;
        while(i<size) {
            if(size-i<5 || ++count>256) return reject();
            unsigned n=0;
            for(unsigned k=0;k<4;k++) n=(n<<8)|src[i+k];
            if(!n || n>size-i-4 || (src[i+4]&128)) return reject();
            unsigned type=src[i+4]&31;
            if(type==7) { reset(); sps=true; }
            else if(type==8) { if(!sps) return reject(); pps=true; synced=false; }
            else if(type==5) { if(!sps || !pps) return reject(); synced=true; }
            else if(type==1) { if(!synced) return reject(); }
            else if(type!=6 && type!=9 && type!=12) return reject();
            dst[i]=dst[i+1]=dst[i+2]=0; dst[i+3]=1;
            i+=4;
            for(unsigned k=0;k<n;k++,i++) dst[i]=src[i];
        }
        return i;
    }
};
