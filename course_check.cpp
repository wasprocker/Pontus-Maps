#include <cassert>
#include <cstring>
#include <cstdio>
#include "course.h"
static Course c;
static bool read(const char *doc) { return c.parse(doc,(unsigned)strlen(doc)); }
int main() {
    c.demo();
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
    assert(!c.parse(track,Course::maxBytes+1));
    puts("Route checks OK");
}
