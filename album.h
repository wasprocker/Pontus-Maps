#pragma once
#include "course.h"

// Route-relative artwork, no lat/lon, street names or map provider.
// One fixed-size indexed PNG. No heap, callbacks or disk access here.
struct AlbumMap {
    enum { W=160, X=80, Y=113, rawSize=(W+1)*W };
    typedef unsigned char Byte;
    Byte png[rawSize+256];
    unsigned size;
    unsigned table[256];
    void word(unsigned n) {
        png[size++]=n>>24; png[size++]=n>>16; png[size++]=n>>8; png[size++]=n;
    }
    void crc(unsigned begin) {
        unsigned c=~0u;
        for(unsigned i=begin;i<size;i++) c=table[(c^png[i])&255]^(c>>8);
        word(~c);
    }
    static int absInt(int n) { return n<0?-n:n; }
    void disc(Byte *image,int x,int y,int r,Byte color) {
        for(int j=-r;j<=r;j++) {
            if((unsigned)(y+j)>=W) continue;
            int k=r;
            while(k*k+j*j>r*r) --k;
            int a=x-k,b=x+k;
            if(a<0) a=0;
            if(b>=W) b=W-1;
            if(a<=b) memset(image+(y+j)*(W+1)+1+a,color,b-a+1);
        }
    }
    void line(Byte *image,int x,int y,int u,int v,int r,Byte color) {
        int dx=absInt(u-x),dy=-absInt(v-y),e=dx+dy;
        for(;;) {
            disc(image,x,y,r,color);
            if(x==u && y==v) break;
            int twice=e*2;
            if(twice>=dy) { e+=dy; x+=x<u?1:-1; }
            if(twice<=dx) { e+=dx; y+=y<v?1:-1; }
        }
    }
    // Fixed north-up projection for the entire track. A single scale keeps
    // the position moving even when a bend is far from the next one.
    void overview(Byte *image,const Course &c,double pos) {
        double west=c.p[0].x,east=west,south=c.p[0].y,north=south;
        for(int i=1;i<c.n;i++) {
            double x=c.p[i].x,y=c.p[i].y;
            if(x<west) west=x;
            if(x>east) east=x;
            if(y<south) south=y;
            if(y>north) north=y;
        }
        double span=east-west>north-south?east-west:north-south;
        double scale=112/(span>0?span:1);
        double cx=(west+east)/2,cy=(south+north)/2;
        for(int y=0;y<W;y++) {
            Byte *row=image+y*(W+1);
            row[0]=0;
            for(int x=0;x<W;x++) row[x+1]=(x%32==16 || y%32==8)?1:0;
        }
        int px=0,py=0;
        for(int pass=0;pass<2;pass++) {
            for(int i=1;i<c.n;i++) {
                const Course::Point &a=c.p[i-1],&b=c.p[i];
                int x=X+int((a.x-cx)*scale),y=73-int((a.y-cy)*scale);
                int u=X+int((b.x-cx)*scale),v=73-int((b.y-cy)*scale);
                if(!pass) line(image,x,y,u,v,8,4);
                else if(a.s<=pos && (pos<b.s || i==c.n-1)) {
                    double t=(pos-a.s)/(b.s-a.s);
                    px=X+int((a.x-cx+(b.x-a.x)*t)*scale);
                    py=73-int((a.y-cy+(b.y-a.y)*t)*scale);
                    line(image,x,y,px,py,5,2);
                    line(image,px,py,u,v,5,3);
                } else line(image,x,y,u,v,5,b.s<=pos?2:3);
            }
        }
        int fx=X+int((c.p[c.n-1].x-cx)*scale),fy=73-int((c.p[c.n-1].y-cy)*scale);
        disc(image,fx,fy,12,4); disc(image,fx,fy,9,5); disc(image,fx,fy,4,4);
        disc(image,px,py,15,4); disc(image,px,py,12,7);
        disc(image,px,py,9,c.total()-pos<0.5?5:6);
        if(c.total()-pos<0.5) disc(image,px,py,4,4);
    }
    void closeUp(Byte *image,const Course &c,double pos) {
        for(int y=0;y<W;y++) {
            Byte *row=image+y*(W+1);
            row[0]=0;
            for(int x=0;x<W;x++) {
                int d=(x-X)*(x-X)+(y-Y)*(y-Y);
                row[x+1]=(absInt(d-2500)<100 || absInt(d-10000)<200)?1:0;
            }
        }
        int seg=1;
        while(seg<c.n-1 && c.p[seg].s<=pos) ++seg;
        const Course::Point &a=c.p[seg-1],&b=c.p[seg];
        double ux=(b.x-a.x)/(b.s-a.s),uy=(b.y-a.y)/(b.s-a.s);
        double cx=a.x+(pos-a.s)*ux,cy=a.y+(pos-a.s)*uy;
        int target=seg;
        while(target<c.n-1 && !c.p[target].turn) ++target;
        double ahead=c.p[target].s-pos;
        double zoom=0.625;
        double range=145/zoom;
        // Limit even very long segments to the visible neighbourhood.
        for(int layer=0;layer<2;layer++) {
            for(int i=1;i<c.n;i++) {
                const Course::Point &p=c.p[i-1],&q=c.p[i];
                if(q.s<pos-range) continue;
                if(p.s>pos+range) break;
                double start=p.s<pos-range?pos-range:p.s;
                double end=q.s>pos+range?pos+range:q.s;
                if(i==seg) end=pos;
                for(int half=0;half<(i==seg?2:1);half++) {
                    if(half) { start=pos; end=q.s>pos+range?pos+range:q.s; }
                    double m=(start-p.s)/(q.s-p.s),n=(end-p.s)/(q.s-p.s);
                    double x=p.x-cx,y=p.y-cy,dx=q.x-p.x,dy=q.y-p.y;
                    int x1=X+int(((x+dx*m)*uy-(y+dy*m)*ux)*zoom);
                    int y1=Y-int(((x+dx*m)*ux+(y+dy*m)*uy)*zoom);
                    int x2=X+int(((x+dx*n)*uy-(y+dy*n)*ux)*zoom);
                    int y2=Y-int(((x+dx*n)*ux+(y+dy*n)*uy)*zoom);
                    line(image,x1,y1,x2,y2,layer?6:9,layer?(end<=pos?2:3):4);
                }
            }
        }
        if(ahead<=165) {
            double x=c.p[target].x-cx,y=c.p[target].y-cy;
            int tx=X+int((x*uy-y*ux)*zoom),ty=Y-int((x*ux+y*uy)*zoom);
            disc(image,tx,ty,12,4); disc(image,tx,ty,9,5);
            if(target==c.n-1) disc(image,tx,ty,4,4);
        }
        disc(image,X,Y,20,4); disc(image,X,Y,17,6);
        for(int j=0;j<=20;++j) for(int x=-j/2;x<=j/2;++x)
            if(j<=15+absInt(x)/2) image[(Y-11+j)*(W+1)+1+X+x]=7;
        if(c.total()-pos<0.5) { disc(image,X,Y,12,5); disc(image,X,Y,6,4); }
    }
    unsigned render(const Course &c,double pos,bool whole=false) {
        size=0;
        if(c.n<2 || c.total()<=0 || !(pos>=0 && pos<=c.total())) return 0;
        for(unsigned i=0;i<256;++i) {
            unsigned v=i;
            for(int j=0;j<8;j++) v=(v>>1)^((v&1)?0xedb88320u:0);
            table[i]=v;
        }
        word(0x89504e47); word(0x0d0a1a0a);
        word(13); word(0x49484452); word(W); word(W); word(0x08030000); png[size++]=0; crc(12);
        const Byte palette[]={10,27,45, 28,53,78, 93,115,142, 76,248,203,
                              4,13,26, 255,184,64, 32,111,240, 255,255,255};
        word(sizeof palette); unsigned tag=size; word(0x504c5445);
        for(unsigned i=0;i<sizeof palette;i++) png[size++]=palette[i];
        crc(tag);
        word(rawSize+11); tag=size; word(0x49444154);
        png[size++]=0x78; png[size++]=1; png[size++]=1;
        word(((rawSize&255u)<<24)|((rawSize>>8)<<16)|((255u-(rawSize&255u))<<8)|(255u-(rawSize>>8)));
        Byte *image=png+size;
        if(whole) overview(image,c,pos); else closeUp(image,c,pos);
        int progress=int(135*pos/c.total());
        line(image,12,151,147,151,3,1);
        line(image,12,151,12+progress,151,3,3);
        unsigned a=1,b=0;
        for(int i=0;i<rawSize;i++) {
            a+=image[i]; if(a>=65521) a-=65521;
            b+=a; if(b>=65521) b-=65521;
        }
        size+=rawSize; word((b<<16)|a); crc(tag);
        word(0); word(0x49454e44); word(0xae426082);
        return size;
    }
};
