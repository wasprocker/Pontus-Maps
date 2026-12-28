// Local, short GPX tracks only. No dependencies on the WinCE runtime.
#pragma once
struct Course {
    enum { limit=3000, maxBytes=524288 };
    struct Point { double x,y,s; int turn; } p[limit];
    int n;
    double lat0,lon0,east;
    struct Cue { int icon,meters,left,percent; };
    static double mag(double x) { return x<0?-x:x; }
    static double length(double x,double y) {
        double q=x*x+y*y, r=mag(x)+mag(y);
        if(!r) return 0;
        for(int i=0;i<5;i++) r=(r+q/r)*0.5;
        return r;
    }
    bool append(double lat,double lon) {
        if(mag(lat)>80 || mag(lon)>180 || n>=limit) return false;
        if(!n) {
            lat0=lat; lon0=lon;
            double a=lat*0.01745329252, t=a*a;
            east=111320*(1-t*(0.5-t*(1./24-t*(1./720-t/40320))));
        }
        double x=(lon-lon0)*east,y=(lat-lat0)*111200, s=0;
        if(n) {
            Point &a=p[n-1];
            double d=length(x-a.x,y-a.y);
            if(d<1) return true;
            if(d>2000 || a.s+d>100000) return false;
            s=a.s+d;
        }
        p[n++]={x,y,s,0};
        return true;
    }
    bool prepare() {
        if(n<2 || total()<20) return false;
        int previous=0;
        for(int i=1;i<n-1;i++) {
            // Use a wider baseline on densely sampled tracks to suppress jitter.
            int a=i-1,b=i+1;
            while(a>0 && p[i].s-p[a].s<15) --a;
            while(b<n-1 && p[b].s-p[i].s<15) ++b;
            double x=p[i].x-p[a].x, y=p[i].y-p[a].y;
            double u=p[b].x-p[i].x, v=p[b].y-p[i].y;
            double l=length(x,y),r=length(u,v);
            if(l<6 || r<6 || p[i].s-p[previous].s<15) continue;
            double dot=(x*u+y*v)/(l*r);
            if(dot>0.75) continue;
            p[i].turn=dot<-.85?4:(x*v-y*u>0?1:2);
            previous=i;
        }
        return true;
    }
    double total() const { return n?p[n-1].s:0; }
    Cue cue(double s) const {
        if(s<0) s=0;
        if(s>total()) s=total();
        int i=1;
        while(i<n-1 && (!p[i].turn || p[i].s<=s)) ++i;
        int left=int(total()-s+0.5);
        int icon=i==n-1?(left<=200?3:0):p[i].turn;
        return {icon,int(p[i].s-s+0.5),left,int(100*s/total())};
    }
    static bool ws(char c) { return c==' ' || c=='\n' || c=='\r' || c=='\t'; }
    static bool eq(const char *a,const char *b,const char *word) {
        while(a<b && *word && *a==*word) { ++a; ++word; }
        return a==b && !*word;
    }
    static bool number(const char *a,const char *b,double &v) {
        v=0;
        bool neg=a<b && *a=='-';
        if(neg) a++;
        if(a==b || *a<'0' || *a>'9' || b-a>16) return false;
        double scale=1;
        for(;a<b;a++) {
            if(*a=='.' && scale==1 && a+1<b) { scale=.1; continue; }
            if(*a<'0' || *a>'9') return false;
            if(scale==1) v=v*10+(*a-'0');
            else { v+=(*a-'0')*scale; scale*=.1; }
        }
        if(neg) v=-v;
        return true;
    }
    // A strict subset. Only one trk/trkseg or rte. No DTD, external
    // references, CDATA, implicit track joining or coordinate guessing.
    bool parse(const char *s,unsigned size) {
        n=0;
        if(!size || size>maxBytes) return false;
        const char *end=s+size,*names[24],*ends[24];
        int depth=0,kind=0;
        bool root=false,section=false;
        while(s<end) {
            if(!*s) return false;
            if(*s++!='<') continue;
            if(s==end || *s=='!') return false;
            bool close=*s=='/';
            if(close) s++;
            const char *a=s;
            while(s<end && !ws(*s) && *s!='/' && *s!='>') ++s;
            const char *b=s;
            while(s<end && *s!='>') { if(!*s || *s=='<') return false; ++s; }
            if(a==b || s==end) return false;
            const char *stop=s++;
            if(*a=='?' && !root && stop[-1]=='?') continue;
            if(close) {
                if(!depth) return false;
                --depth;
                const char *q=names[depth];
                while(a<b && q<ends[depth] && *a==*q) { ++a; ++q; }
                if(a!=b || q!=ends[depth]) return false;
                if(depth==1 || (kind==1 && depth==2)) section=false;
                continue;
            }
            if(!depth) {
                if(root || !eq(a,b,"gpx")) return false;
                root=true;
            }
            bool empty=stop[-1]=='/';
            if(eq(a,b,"trkseg") || eq(a,b,"rte")) {
                if(kind || empty) return false;
                kind=eq(a,b,"trkseg")?1:2;
                if(kind==1?(depth!=2 || !eq(names[1],ends[1],"trk")):depth!=1) return false;
                section=true;
            }
            if(eq(a,b,"trkpt") || eq(a,b,"rtept")) {
                if(!section || depth!=(kind==1?3:2) || !eq(a,b,kind==1?"trkpt":"rtept")) return false;
                int mask=0;
                double lat=0,lon=0;
                const char *q=b,*e=stop-(empty?1:0);
                while(q<e) {
                    if(!ws(*q)) return false;
                    while(q<e && ws(*q)) ++q;
                    if(q==e) break;
                    const char *key=q;
                    while(q<e && !ws(*q) && *q!='=') ++q;
                    int bit=eq(key,q,"lat")?1:eq(key,q,"lon")?2:0;
                    while(q<e && ws(*q)) ++q;
                    if(q==e || *q++!='=') return false;
                    while(q<e && ws(*q)) ++q;
                    if(q==e || (*q!='"' && *q!='\'')) return false;
                    char quote=*q++;
                    const char *start=q;
                    while(q<e && *q!=quote) ++q;
                    if(q==e || (bit && ((mask&bit) || !number(start,q,bit==1?lat:lon)))) return false;
                    mask|=bit; ++q;
                }
                if(mask!=3 || !append(lat,lon)) return false;
            }
            if(!empty) {
                if(depth>=24) return false;
                names[depth]=a; ends[depth++]=b;
            }
        }
        return depth==0 && root && prepare();
    }
    void demo() {
        n=4;
        p[0]={0,0,0,0}; p[1]={0,160,160,0};
        p[2]={140,160,300,0}; p[3]={140,400,540,0};
        prepare();
    }
    // Snap only to an unambiguous nearby segment. Crossings, parallel
    // roads and unknown GNSS units must not silently advance the route.
    double project(double lat,double lon) const {
        double x=(lon-lon0)*east,y=(lat-lat0)*111200;
        if(mag(x)>100050 || mag(y)>100050) return -1;
        double at=-1, best=30*30,lo=total(),hi=0;
        for(int i=1;i<n;i++) {
            const Point &a=p[i-1],&b=p[i];
            double u=b.x-a.x,v=b.y-a.y,d=b.s-a.s;
            double t=((x-a.x)*u+(y-a.y)*v)/(d*d);
            t=t<0?0:t>1?1:t;
            double dx=x-a.x-u*t,dy=y-a.y-v*t,err=dx*dx+dy*dy;
            if(err>900) continue;
            double pos=a.s+t*d;
            if(pos<lo) lo=pos;
            if(pos>hi) hi=pos;
            if(err<=best) { best=err; at=pos; }
        }
        return hi-lo>80?-1:at;
    }
    double match(int a,int b,int &format) const {
        if(!a && !b) return -1;
        const double scales[]={1e7,1e6,3600000,3686400,921600,360000,100000,460800};
        int found=0; double pos=-1;
        for(int i=0;i<16;i++) {
            if(format && format!=i+1) continue;
            double scale=scales[i/2];
            double s=project((i&1?b:a)/scale,(i&1?a:b)/scale);
            if(s<0) continue;
            if(found) return -1;
            found=i+1; pos=s;
        }
        if(found) format=found;
        return pos;
    }
};
