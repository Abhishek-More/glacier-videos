# Tracked teaching graphics, brand and hook title over the clean Blender poses. No word captions.
import sys, math, json, subprocess
from math import sin, cos, pi
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw
out=Path(__file__).resolve().parent
from PIL import ImageFont
sys.path.insert(0,str(out.parents[2]/'blender'))
from frames import write_frames
# Same palette, font, shade and brand as erne-silent/finish.py (not imported: it rewrites Erne.srt on import).
ink='#081327';white='#FFFBF1';ice='#76f5dd';yellow='#ffe183';lime='#deff38';orange='#ff8558'
@lru_cache(None)
def face(size):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=8)
w=[x['start'] for x in json.loads((out/'words.json').read_text())['words']]
motion=json.loads((out/'motion.json').read_text());N=len(motion)
shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(222*max(0,1-y/480,(y-1350)/570)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920))
brand=ImageDraw.Draw(shade)
for x in (73,94):brand.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=lime)
brand.text((137,134),'PADDLE IQ',font=face(35),anchor='lm',fill=white)
headline=Image.new('RGBA',(1080,200));d0=ImageDraw.Draw(headline)
items=[('SAVE',lime,111),('OR',white,57),('FAULT?',orange,111)]
x=(1048-sum(face(z).getlength(l) for l,_,z in items)-56)/2
for l,c,z in items:d0.text((x,103),l,font=face(z),fill=c,anchor='lm',stroke_width=8,stroke_fill=ink);x+=face(z).getlength(l)+28
@lru_cache(6)
def raw(f):
    with Image.open(out/'frames'/f'shot_{f:04}.png') as im:
        im=im.convert('RGB');return im if im.width==1080 else im.resize((1080,1920))
def draw(i):
    p=motion[i];t=i/30;shot=p['shot'];img=raw(p['frame']).copy();d=ImageDraw.Draw(img)
    def path(pts,c,width=7):
        for wd,col in ((width+7,ink),(width,c)):d.line(pts,fill=col,width=wd,joint='curve')
    def ring(pt,r,c):
        x,y=pt
        for wd,col in ((14,ink),(7,c)):
            q=r+wd//2;d.ellipse((x-q,y-q,x+q,y+q),outline=col,width=wd)
    def arrow(a,b,c):
        x,y=b;g=math.atan2(y-a[1],x-a[0]);path([a,b],c);path([(x-35*cos(g-.58),y-35*sin(g-.58)),b,(x-35*cos(g+.58),y-35*sin(g+.58))],c)
    def burst(pt,r,ph,c):
        x,y=pt
        for k in range(8):
            g=k*pi/4+.19;path([(x+rr*cos(g),y+rr*sin(g)) for rr in (r+ph*54,r+54+ph*8)],c,9)
    def label(pos,text,c,size=96):d.text(pos,text,font=face(size),anchor='mm',fill=c,stroke_width=8,stroke_fill=ink)
    def tension(a,b,c,n=5):
        # Strain ticks across a stretched fabric span.
        (x0,y0),(x1,y1)=a,b;L=math.hypot(x1-x0,y1-y0) or 1;nx,ny=-(y1-y0)/L,(x1-x0)/L
        for k in range(n):
            v=(k+.5)/n;cx,cy=x0+(x1-x0)*v,y0+(y1-y0)*v;h=26+8*sin(18*t+k*2)
            for sgn in (-1,1):path([(cx+nx*sgn*(h+14),cy+ny*sgn*(h+14)),(cx+nx*sgn*(h+46),cy+ny*sgn*(h+46))],c,6)
    def dashes(a,b,c):
        (x0,y0),(x1,y1)=a,b
        for k in range(22):path([(x0+(x1-x0)*v/22,y0+(y1-y0)*v/22) for v in (k+.2,k+.7)],c,7)
    onscreen=lambda pt:pt and -200<pt[0]<1280 and -200<pt[1]<2120
    pf=p['pfeet'][0]
    if shot=='hook':
        if t<1.55:
            x,y=pf;radius=104+7*sin(t*10);ring((x,y),radius,orange)
            end=(x+96,y+92);tail=(x+270,y+180);ctrl=(x+165,y+215)
            path([tuple((1-a)**2*v+2*a*(1-a)*b+a*a*z for v,b,z in zip(tail,ctrl,end)) for a in [k/25 for k in range(26)]],orange,12)
            path([(end[0]+2,end[1]+53),end,(end[0]+49,end[1]+22)],orange,12)
        tension(p['anchor'],p['hand'],yellow)
        if t>1.1 and onscreen(p['ball']):ring(p['ball'],48,yellow)
    if shot=='volley':
        if t<w[11] and onscreen(p['ball']):ring(p['ball'],52,yellow)
        if w[11]<=t<w[11]+.35:burst(p['ball'],50,(t-w[11])/.35,lime)
        if t>=w[12]:ring(p['ptorso'],120+8*sin(t*9),yellow)
    if shot=='fall':
        hx,hy=p['head'];ax,ay=p['ahead'];arrow((hx,hy+80),(hx+(ax-hx)*.55,hy+80+(ay-hy-80)*.55),orange)
    if shot in ('grab','reflex','hook') and p['anchor']:
        if shot!='hook' and p['a']>1.15:tension(p['anchor'],p['hand'],yellow)
        if shot=='grab' and t>w[25]+.2:ring(p['hand'],70,yellow)
    if shot=='feet':
        if t>=w[34]:
            for pt in p['feet']:ring(pt,92,ice)
        if t>=w[36]:dashes(*p['line'],ice)
    if shot=='his':
        if t>=w[44]:ring(pf,96+6*sin(t*10),orange)
        if w[45]<=t<w[45]+.4:burst(pf,96,(t-w[45])/.4,orange)
    if shot=='rule':
        if t>=w[54]:ring(p['hand'],62,yellow);path([p['hand'],p['anchor'],p['ptorso']],orange,9)
        if t>=w[57]:path([p['ptorso'],pf],orange,9);ring(pf,74,orange)
        if t>=w[60]:label((540,420),'FAULT',orange,140)
    if shot=='dead' and t>=w[66]:ring(p['ball'],70,yellow)
    if shot=='fix':
        if t>=w[74]:
            for pt in p['pfeet']:ring(pt,64,ice)
            dashes(*p['line'],ice)
        if t>=w[81]+.15:ring(p['pgrip'],58,ice);label((540,420),'LEGAL',ice,140)
    if shot=='save':
        if onscreen(p['ball']) and t<w[85]:ring(p['ball'],50,yellow)
        if w[85]<=t<w[85]+.35:burst(p['ball'],46,(t-w[85])/.35,lime)
    if shot=='string':
        if t>=w[91]:tension(p['waist'],p['pgrip'],yellow,4)
        if t>=w[96]:
            ring(p['bow'],78+6*sin(t*8)*(t<w[96]+.6),ice);bx,by=p['bow'];arrow((bx-230,by+190),(bx-70,by+60),ice)
    img.paste(shade,mask=shade)
    if shot=='hook' and t<1.55:img.paste(headline,(0,171),headline)
    return img
if 'proof' in sys.argv:
    frames=sorted({r['frame'] for r in json.loads((out/'tracks.json').read_text())})
    idx=[next(i for i,r in enumerate(motion) if r['frame']==f) for f in frames]
    sheet=Image.new('RGB',(5*216,4*384))
    for k,i in enumerate(idx[:20]):sheet.paste(draw(i).resize((216,384)),(k%5*216,k//5*384))
    sheet.save(out/'proof.jpg',quality=92);draw(0).save(out/'first-frame.png')
else:
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','81','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | Partner kitchen fault',str(out/'body.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:write_frames(enc.stdin,draw,N)
    if enc.returncode:raise SystemExit(enc.returncode)
    print('Wrote',N,'frames')
