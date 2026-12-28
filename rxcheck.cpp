#include "raster.h"
#include <cassert>
#include <cstdio>
static unsigned char y[640*480],u[320*240],v[320*240],out[740000];
static Raster::Png png;
int main(){
    Raster::Image f={y,u,v,640,320,640,480};
    for(int i=0;i<640*480;i++) y[i]=i<640*240?235:16;
    for(int i=0;i<320*240;i++) u[i]=v[i]=128;
    assert(!Raster::bitmap(f,out,32));
    unsigned n=Raster::bitmap(f,out,sizeof out);
    FILE *p=fopen("build/rx.bmp","wb");assert(n&&p&&fwrite(out,1,n,p)==n);fclose(p);
    n=png.draw(f);p=fopen("build/rx.png","wb");
    assert(n&&p&&fwrite(png.data,1,n,p)==n);fclose(p);
    assert(!Raster::bitmap(f,out,sizeof out,true));
    f.h=384;
    assert(!Raster::bitmap(f,out,490000,true));
    n=Raster::bitmap(f,out,sizeof out,true);
    p=fopen("build/cluster.bmp","wb");assert(n==54+640*384*3&&p&&fwrite(out,1,n,p)==n);fclose(p);
    f.h=480;
    f.pitch=16;assert(!png.draw(f)&&!Raster::bitmap(f,out,sizeof out));
    f.pitch=640;f.h=479;assert(!png.draw(f));f.h=480;f.u=nullptr;assert(!png.draw(f));
}
