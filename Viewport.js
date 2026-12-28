// Fit a source image in the app area, excluding the status and climate bars.
// The inverse transform rejects taps in unused margins instead of clamping them.
function fit(w,h,sw,sh) {
    if (!(w>0 && h>0 && sw>0 && sh>0)) return null
    var k=Math.min(w/sw,h/sh)
    return {x:(w-k*sw)/2,y:(h-k*sh)/2,w:k*sw,h:k*sh,scale:k,sw:sw,sh:sh}
}
function inverse(r,x,y) {
    if (!r || x<r.x || y<r.y || x>=r.x+r.w || y>=r.y+r.h) return null
    return {x:(x-r.x)/r.scale,y:(y-r.y)/r.scale}
}
function point(r,i) {
    var dx=54/r.scale, dy=54/r.scale
    if(i===4) return {x:r.sw/2,y:r.sh/2}
    return {x:(i===0 || i===3)?dx:r.sw-dx,y:i<2?dy:r.sh-dy}
}
function report(n,miss,dist) {
    return n+"/5"+(n===5?"  ·  "+dist+" px":"")+(miss?"  ·  "+miss+" miss":"")
}
