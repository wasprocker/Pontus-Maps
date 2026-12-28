#pragma once
// Parked test sequence. A session has no persistent state or raw GPS log.
static int checkEngine(Course &track) {
    int passed=0;
    track.demo();
    if(track.cue(0).icon==2 && track.cue(0).meters==160) ++passed;
    if(track.cue(160).icon==1 && track.cue(160).meters==140) ++passed;
    if(track.cue(301).icon==0 && track.cue(540).icon==3 && !track.cue(541).left) ++passed;
    const char invalid[]="<gpx><rte><rtept lat='not-a-number' lon='15'/></rte></gpx>";
    if(!track.parse(invalid,sizeof invalid-1)) ++passed;
    const char demo[]="<gpx><trk><trkseg><trkpt lat='60' lon='15'/><trkpt lat='60.001' lon='15'/>"
        "<trkpt lon='15.002' lat='60.001'/></trkseg></trk></gpx>";
    if(!track.parse(demo,sizeof demo-1)) return passed;
    if(track.n==3 && track.cue(0).icon==2 && track.cue(0).meters==111) ++passed;
    int f=0;
    if(track.match(600000000,150000000,f)==0 && f==1) ++passed;
    if(track.match(600005000,150000000,f)>55 && track.match(600005000,150000000,f)<56) ++passed;
    if(track.match(601000000,150000000,f)<0 && track.match(0,0,f)<0) ++passed;
    f=0;
    if(track.match(15000000,60000000,f)==0 && f==4) ++passed;
    track.n=0;
    if(track.append(60,15) && track.append(60.001,15) && track.append(60,15) && track.prepare()
        && track.cue(0).icon==4 && track.project(60,15)<0) ++passed;
    return passed;
}

struct Bench {
    enum { frames=20 };
    int index,accepted,media,gps,gpx,format,hits,streak,best;
    unsigned stamp,first,latest,seq,values,changes,gap,cadence,lastHit;
    int x,y;
    bool started;
    // Text, five arrow shapes, repeated icon with a new distance, eight
    // different map images, three distance cards.
    static int art(int i) {
        const int ids[frames]={-1,-1,13,14,15,17,16,15,15,2,3,4,5,6,7,8,9,18,19,20};
        return ids[i];
    }
    static const char *label(int i) {
        const char *labels[frames]={"T1 / TEXT","T2 / 250 m","P1 / STRAIGHT","P2 / LEFT","P3 / RIGHT",
            "P4 / U-TURN","P5 / END","P6 / 120 m","P7 / 60 m","M1 / 8","M2 / 8","M3 / 8","M4 / 8",
            "M5 / 8","M6 / 8","M7 / 8","M8 / 8","D1 / 300 m","D2 / 150 m","D3 / 50 m"};
        return labels[i];
    }
    static unsigned interval(int i) { return i>=9 && i<=16?1000:2000; }
    void observe(int a,int b,unsigned n,unsigned now) {
        if(seq==n) return;
        if(!seq) first=now;
        if(seq && now-latest>gap) gap=now-latest;
        if(seq && (a!=x || b!=y)) ++changes;
        latest=now; seq=n; x=a; y=b;
        if(a || b) ++values;
        if(gpx!=1) return;
        int f=0;
        double s=course.match(a,b,f);
        if(s<0) { streak=0; return; }
        ++hits;
        if(!streak || format!=f || now-lastHit>3500) streak=1;
        else if(now-lastHit>=300) ++streak;
        else return;
        lastHit=now; format=f;
        if(streak>best) best=streak;
    }
};
