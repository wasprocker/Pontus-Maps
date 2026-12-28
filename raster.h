// SPDX-License-Identifier: MIT
// A planar YUV420 frame to a Windows bitmap, or an indexed PNG for Sensus.
// Both buffers belong to the caller. No I/O and no allocation here.
#pragma once
namespace Raster {
using B=unsigned char;
struct Image {
    const B *y,*u,*v;
    int pitch,chroma,w,h;
    bool valid() const {
        return y&&u&&v && w>=16&&h>=16 && w<=768&&h<=1024 &&
            !((w|h)&1) && pitch>=w&&pitch<=4096&&chroma>=w/2&&chroma<=2048;
    }
    static B clamp(int x) { return x<0?0:x>255?255:(B)x; }
    void rgb(int x,int row,B &r,B &g,B &b) const {
        int i=(row/2)*chroma+x/2,a=298*(y[row*pitch+x]-16)+128;
        int s=u[i]-128,t=v[i]-128;
        r=clamp((a+409*t)>>8); g=clamp((a-100*s-208*t)>>8); b=clamp((a+516*s)>>8);
    }
};
static void le(B *p,unsigned v) { for(int i=0;i<4;i++){p[i]=(B)v;v>>=8;} }
static unsigned bitmap(const Image &im,B *p,unsigned room,bool cluster=false) {
    if(!im.valid() || !p) return 0;
    // Keep portrait aspect and the whole touch surface. Limit writes on CE.
    if(cluster && (im.w!=640 || im.h!=384)) return 0;
    const int w=cluster?640:374,h=cluster?384:428,stride=(w*3+3)&~3;
    unsigned n=54+stride*h;
    if(room<n) return 0;
    for(int i=0;i<54;i++) p[i]=0;
    p[0]='B'; p[1]='M'; le(p+2,n); le(p+10,54); le(p+14,40);
    le(p+18,w); le(p+22,h); p[26]=1; p[28]=24; le(p+34,n-54);
    for(int j=0;j<h;j++) {
        B *line=p+54+(h-1-j)*stride;
        for(int i=0;i<w;i++) im.rgb(i*im.w/w,j*im.h/h,line[3*i+2],line[3*i+1],line[3*i]);
        for(int i=w*3;i<stride;i++) line[i]=0;
    }
    return n;
}
struct Png {
    B data[27000]; unsigned n;
    void put(unsigned a){data[n++]=(B)a;}
    void word(unsigned a){put(a>>24);put(a>>16);put(a>>8);put(a);}
    void crc(unsigned begin){
        unsigned c=~0u;
        for(unsigned k=begin;k<n;k++){ c^=data[k]; for(int i=0;i<8;i++) c=(c>>1)^((0-(c&1))&0xedb88320u); }
        word(~c);
    }
    unsigned draw(const Image &im) {
        n=0;
        if(!im.valid() || im.w<im.h || im.w>2*im.h) return 0;
        word(0x89504e47);word(0x0d0a1a0a);
        word(13);word(0x49484452);word(160);word(160);word(0x08030000);put(0);crc(12);
        word(768);unsigned tag=n;word(0x504c5445);
        for(unsigned k=0;k<256;k++){put((k>>5)*255/7);put((k>>2&7)*255/7);put((k&3)*85);}
        crc(tag);
        unsigned len=161*160;
        word(len+11);tag=n;word(0x49444154);put(120);put(1);put(1);
        put(len);put(len>>8);put(~len);put(~len>>8);
        unsigned a=1,b=0;
        auto raw=[&](unsigned v){ put(v);a=(a+v)%65521;b=(b+a)%65521; };
        for(int j=0;j<160;j++){
            raw(0);
            for(int i=0;i<160;i++){
                B r,g,blue;
                // The cluster safe area is centred inside this square.
                im.rgb((im.w-im.h)/2+i*im.h/160,j*im.h/160,r,g,blue);
                raw((r&224)|((g>>3)&28)|(blue>>6));
            }
        }
        word((b<<16)|a);crc(tag);word(0);word(0x49454e44);word(0xae426082);
        return n;
    }
};
}
