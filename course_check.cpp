#include <cassert>
#include <cstring>
#include <cstdio>
#include "album.h"
static AlbumMap art;
static Course c;
static bool read(const char *doc) { return c.parse(doc,(unsigned)strlen(doc)); }
int main() {
    assert(!art.render(c,0));
    c.demo();
    assert(!art.render(c,-1) && !art.render(c,541));
    for(int i=0;i<56;i++) {
        unsigned n=art.render(c,(i%28)*20,i>=28);
        assert(n>AlbumMap::rawSize && n<=sizeof art.png);
        char name[64];
        snprintf(name,sizeof name,"route%d.png",i);
        FILE *f=fopen(name,"wb");
        assert(f && fwrite(art.png,1,n,f)==n && !fclose(f));
    }
    assert(c.cue(0).icon==2 && c.cue(0).meters==160);
    assert(c.cue(160).icon==1 && c.cue(160).meters==140);
    assert(c.cue(301).icon==0 && c.cue(539).icon==3);
    assert(c.cue(900).left==0 && c.cue(540).percent==100);
    const char *track="<?xml version='1.0'?><gpx><trk><trkseg><trkpt lon='15' lat='60'><ele>40</ele></trkpt>"
        "<trkpt lat = '60.001' lon='15'/><trkpt lat='60.001' lon='15.002'/></trkseg></trk></gpx>";
    for(unsigned i=0;i<strlen(track);i++) assert(!c.parse(track,i));
    assert(read(track) && c.n==3 && c.total()>220 && c.total()<224);
    assert(c.cue(0).icon==2 && c.cue(0).meters==111);
    int fmt=0;
    assert(c.match(600000000,150000000,fmt)==0 && fmt==1);
    assert(c.match(600005000,150000000,fmt)>55);
    assert(c.match(150000000,600000000,fmt)<0);
    fmt=0;
    assert(c.match(15000000,60000000,fmt)==0 && fmt==4);
    assert(c.match(0,0,fmt)<0 && c.match(43500000,60500000,fmt)<0);
    assert(!read("<gpx><rte><rtept lat='90' lon='10'/></rte></gpx>"));
    assert(!read("<gpx><rte><rtept lat='60' lon='15'/><rtept lat='60.01' lon='15' lat='60'/></rte></gpx>"));
    assert(!read("<gpx><rte><rtept lat='60' lon='15'/><rtept lat='60.1' lon='15'/></rte></gpx>"));
    assert(!read("<gpx><rte><rtept lat='60' lon='15'/><rtept lat='60.01' lon='15'/></rte><rte></rte></gpx>"));
    assert(!read("<!DOCTYPE gpx><gpx/>"));
    assert(read("<gpx><rte><rtept lat='-60' lon='15'/><rtept lat='-60.001' lon='15'/><rtept lat='-60' lon='15'/></rte></gpx>"));
    assert(c.project(-60,15)<0 && c.cue(0).icon==4);
    assert(art.render(c,c.total()/2)>0);
    assert(!c.parse(track,Course::maxBytes+1));
    assert(!art.render(c,0));
    c.n=0;
    for(int i=0;i<51;i++) assert(c.append(65+i*0.017,12));
    assert(c.prepare() && art.render(c,1200)>0 && art.render(c,c.total())>0);
    assert(art.render(c,c.total()/2,true));
    c.n=0;
    for(int i=0;i<3000;i++) assert(c.append(65,12+i*0.00005));
    assert(c.prepare() && art.render(c,0,true) && art.render(c,c.total(),true));
    puts("Route and album checks OK");
}
