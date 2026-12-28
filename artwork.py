"""Generate original synthetic test fixtures at build time. No location or map service."""
from PIL import Image, ImageDraw

def render(pkg):
    ink='#0b1c2a'
    mint='#6aebc8'
    img=Image.new('RGBA',(400,400))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((3,3,396,396),radius=92,fill='#14364c')
    d.arc((64,64,336,336),28,327,fill='#6594ad',width=15)
    d.polygon([(200,57),(314,309),(200,250),(86,309)],fill=mint)
    d.polygon([(200,57),(314,309),(200,250)],fill='#edf9fe')
    for f,n in [('icon',84),('app_pane',84),('mini',80),('tile_icon',176)]:
        img.resize((n,n),Image.Resampling.LANCZOS).save(pkg/(f+'.png'))
    for i,colour in enumerate(['#26a5ff','#ff963c']):
        im=Image.new('RGB',(400,400),ink)
        d=ImageDraw.Draw(im)
        for k in range(-400,800,80):
            d.line([(k,0),(k+130,400)],fill='#253c50',width=8)
            d.line([(0,k),(400,k-130)],fill='#253c50',width=8)
        d.line([(0,90),(132,90),(188,158),(400,158)],fill='#22647b',width=32)
        d.line([(120,400),(120,265),(254,265),(254,94),(400,94)],fill=colour,width=34,joint='curve')
        d.ellipse((87,300,153,366),fill=colour,outline='white',width=9)
        d.rounded_rectangle((17,17,175,175),radius=28,fill=colour)
        if i: d.line([(56,65),(56,48),(134,48),(134,98),(56,98),(56,143),(138,143)],fill=ink,width=21)
        else: d.line([(63,75),(99,47),(99,150)],fill=ink,width=23)
        im.resize((200,200),Image.Resampling.LANCZOS).save(pkg/('orange.png' if i else 'blue.png'))
    # A fictional waterfront and road grid. Waypoints match the QML marker.
    im=Image.new('RGB',(1280,960),'#172e40')
    d=ImageDraw.Draw(im)
    d.polygon([(0,0),(450,0),(342,205),(164,190),(110,339),(0,390)],fill='#194742')
    d.polygon([(1060,640),(1280,620),(1280,960),(980,960)],fill='#194742')
    for k in range(-400,1600,88):
        d.line([(k,0),(k-270,960)],fill='#28465b',width=7)
        d.line([(0,k),(1280,k+360)],fill='#28465b',width=7)
    d.line([(1000,-60),(1000,130),(720,410),(310,410),(0,670)],fill='#155a74',width=118,joint='curve')
    streets=[[(0,825),(400,825),(785,695),(1280,695)],[(535,960),(535,620),(840,315),(840,0)],[(420,0),(306,448),(0,448)],[(705,960),(705,585),(950,340),(1280,340)]]
    route=[(360,866),(360,590),(660,590),(660,226),(992,226)]
    for line in streets+[route]:
        d.line(line,fill='#0d2234',width=32,joint='curve')
        d.line(line,fill='#527085',width=18,joint='curve')
    d.line(route,fill='#2387ef',width=29,joint='curve')
    d.line(route,fill='#88e5ff',width=10,joint='curve')
    d.ellipse((965,199,1019,253),fill=mint,outline=ink,width=10)
    im.resize((640,480),Image.Resampling.LANCZOS).save(pkg/'map.png')

    # A sequence of original test cards. A unique path avoids album-art caching.
    digits=['','0110000','1101101','1111001','0110011','1011011','1011111','1110000','1111111']
    bars=[(0,0,45,9),(36,0,45,40),(36,33,45,74),(0,65,45,74),(0,33,9,74),(0,0,9,40),(0,32,45,41)]
    track=[(92,346),(92,232),(135,232),(200,232),(200,162),(200,90),(247,90),(349,90)]
    for i,(x,y) in enumerate(track,1):
        col='#6ceccc' if i<=4 else '#ffae4f'
        tile=Image.new('RGB',(400,400),'#0c2032')
        p=ImageDraw.Draw(tile)
        for k in range(-400,800,65):
            p.line([(k,0),(k+130,400)],fill='#213d50',width=6)
            p.line([(0,k),(400,k-130)],fill='#213d50',width=6)
        p.line([(0,157),(125,157),(288,320),(400,320)],fill='#145b75',width=40)
        p.line(track,fill='#337eaa',width=37,joint='curve')
        p.line(track,fill='#d2f3ff',width=12,joint='curve')
        p.ellipse((x-30,y-30,x+30,y+30),fill=col,outline='white',width=6)
        p.rounded_rectangle((14,14,127,128),radius=23,fill=col)
        for bit,(l,t,r,b) in zip(digits[i],bars):
            if bit=='1': p.rectangle((47+l,34+t,47+r,34+b),fill=ink)
        tile.resize((200,200),Image.Resampling.LANCZOS).save(pkg/('step%d.png'%i))

    # A full square followed by two equally sized landscape files with
    # different amounts of text. Corner marks expose cropping or stretching.
    for i,colour in enumerate(['#81ddff','#ffd06a','#6ceccc']):
        w,h=(200,200) if not i else (640,480)
        tile=im.resize((w,h),Image.Resampling.LANCZOS) if i else im.crop((160,0,1120,960)).resize((w,h),Image.Resampling.LANCZOS)
        p=ImageDraw.Draw(tile)
        p.rectangle((0,0,w-1,h-1),outline=colour,width=h//30)
        for cx in (w//10,9*w//10):
            for cy in (h//10,9*h//10):
                r=h//20
                p.ellipse((cx-r,cy-r,cx+r,cy+r),fill=colour)
        scale=h//100
        ox,oy=w//2-23*scale,h//2-37*scale
        p.rounded_rectangle((ox-5*scale,oy-5*scale,ox+50*scale,oy+79*scale),radius=6*scale,fill=ink)
        for bit,(l,t,r,b) in zip(digits[i+1],bars):
            if bit=='1': p.rectangle((ox+l*scale,oy+t*scale,ox+r*scale,oy+b*scale),fill=colour)
        tile.quantize(48).save(pkg/('area%d.png'%(i+1)))

    # Bold, high-contrast shapes survive the small Now Playing thumbnail.
    for i in range(5):
        canvas=Image.new("RGB",(400,400),"#0d2b40")
        pen=ImageDraw.Draw(canvas)
        line="#65f0cd"
        if i==0:
            pen.polygon([(200,28),(350,186),(268,186),(236,150),(236,360),(164,360),(164,150),(132,186),(50,186)],line)
        elif i in (1,2):
            pen.line([(293,355),(293,155),(112,155)],line,68)
            pen.polygon([(27,155),(174,32),(174,278)],line)
            if i==2: canvas=canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        elif i==3:
            pen.ellipse((70,25,330,285),line)
            pen.polygon([(87,218),(313,218),(200,385)],line)
            pen.ellipse((142,97,258,213),"#0d2b40")
        else:
            pen.arc((78,55,352,321),180,360,line,62)
            pen.line([(321,180),(321,360)],line,62)
            pen.line([(109,180),(109,270)],line,62)
            pen.polygon([(109,335),(11,213),(207,213)],line)
        canvas.resize((200,200),Image.Resampling.LANCZOS).save(pkg/('nav%d.png'%i))

    # A distance is part of the image itself. The DIM may truncate text.
    for i,number in enumerate(('300','150','50'),1):
        canvas=Image.new("RGB",(400,400),"#0d2b40")
        pen=ImageDraw.Draw(canvas)
        pen.polygon([(34,74),(244,74),(244,15),(366,108),(244,197),(244,142),(34,142)],mint)
        for j,ch in enumerate(number):
            dx=200-60*len(number)+14+j*120
            bits='1111110' if ch=='0' else digits[int(ch)]
            for bit,(l,t,r,b) in zip(bits,bars):
                if bit=='1':
                    pen.rectangle((dx+2*l,217+2*t,dx+2*r,217+2*b),fill='#ffffff')
        canvas.resize((200,200),Image.Resampling.LANCZOS).save(pkg/('dist%d.png'%i))
