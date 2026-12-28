#include <cassert>
#include <cstdio>
#include "Receiver.h"
int main() {
    AvcReceiver session;
    unsigned char predictive[]={0,0,0,2,1,1},bad[]={255,255,255,255,5};
    static unsigned char in[1048576],out[1048576];
    assert(!session.accept(predictive,6,out,6));
    assert(!session.accept(bad,5,out,5));
    assert(!session.accept(bad,5,out,2));
    unsigned len;
    while(std::fread(&len,sizeof len,1,stdin)==1) {
        assert(len<=sizeof in && std::fread(in,1,len,stdin)==len);
        unsigned size=session.accept(in,len,out,sizeof out);
        assert(size && std::fwrite(out,1,size,stdout)==size);
    }
    assert(session.synced);
    assert(!session.accept(predictive,5,out,6));
    assert(!session.synced);
    assert(!session.accept(predictive,6,out,6));
}
