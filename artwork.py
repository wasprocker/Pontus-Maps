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
