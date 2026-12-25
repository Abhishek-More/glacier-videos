# Composite body.mp4 (no audio, no word captions). uv run --offline --with pillow python finish.py [proof]
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import math, json, subprocess, sys
from math import sin, cos, pi
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[2]/'blender'))
from frames import write_frames
motion=json.loads((out/'motion.json').read_text());N=len(motion)
words=json.loads((out/'words.json').read_text())['words'];W=[w['text'] for w in words]
ATP=words[W.index('A')]['start']
ink='#081327';white='#FFFBF1';ice='#76f5dd';yellow='#ffe183';lime='#deff38';orange='#ff8558'
@lru_cache(None)
def face(size):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=8)
shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(222*max(0,1-y/480,(y-1350)/570)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920))
brand=ImageDraw.Draw(shade)
for x in (73,94):brand.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=lime)
brand.text((137,134),'PADDLE IQ',font=face(35),anchor='lm',fill=white)
headline=Image.new('RGBA',(1080,200));d0=ImageDraw.Draw(headline)
items=[('LEGAL',lime,111),('OR',white,57),('FAULT?',orange,111)]
x=(1048-sum(face(z).getlength(l) for l,_,z in items)-56)/2
for l,c,z in items:d0.text((x,103),l,font=face(z),fill=c,anchor='lm',stroke_width=8,stroke_fill=ink);x+=face(z).getlength(l)+28
@lru_cache(6)
def raw(f):
    with Image.open(out/'frames'/f'shot_{f:04}.png') as im:return im.convert('RGB')
def draw(i):
    p=motion[i];t=i/30;shot=p['shot'];dt=t-p['cut'];a=p['phase'];img=raw(p['frame']).copy();d=ImageDraw.Draw(img)
    def path(pts,c,width=7):
        for w,col in ((width+7,ink),(width,c)):d.line(pts,fill=col,width=w,joint='curve')
    def dash(pts,c,width=6,on=30,off=20):
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            n=math.hypot(x1-x0,y1-y0)
            for k in range(0,math.ceil(n) if n<8000 else 0,on+off):
                e=min(n,k+on);path([(x0+(x1-x0)*k/n,y0+(y1-y0)*k/n),(x0+(x1-x0)*e/n,y0+(y1-y0)*e/n)],c,width)
    def ring(pt,r,c):
        x,y=pt
        for w,col in ((14,ink),(7,c)):
            q=r+w//2;d.ellipse((x-q,y-q,x+q,y+q),outline=col,width=w)
    def head(a,b,c):
        x,y=b;g=math.atan2(y-a[1],x-a[0]);path([(x-35*cos(g-.58),y-35*sin(g-.58)),b,(x-35*cos(g+.58),y-35*sin(g+.58))],c)
    def arrow(a,b,c):path([a,b],c);head(a,b,c)
    def burst(pt,r,k,c):
        x,y=pt
        for j in range(8):
            g=j*pi/4+.19;path([(x+rr*cos(g),y+rr*sin(g)) for rr in (r+k*54,r+54+k*8)],c,9)
    def label(pos,text,c,size=60):d.text(pos,text,font=face(size),anchor='mm',fill=c,stroke_width=6,stroke_fill=ink)
    def anger(pt,big):
        x,y=pt[0]+(230 if big else 120),pt[1]-(230 if big else 125);z=(1.1 if big else .8)+.16*sin(13*t)
        for k in range(4):
            g=k*pi/2+.25;path([(x+z*(u*cos(g)-v*sin(g)),y+z*(u*sin(g)+v*cos(g))) for u,v in [(5,-47),(16,-21),(45,-9)]],orange,11)
    def trail(c):
        pts=[tuple(motion[j]['ball']) for j in range(max(0,i-8),i+1,2) if motion[j]['shot']==shot and abs(motion[j]['phase']-a)<.2]
        if len(pts)>1:path(pts,c,6)
    def grow(pts,k,c):
        n=max(2,round(len(pts)*sat(k)))
        dash(pts[:n],c);head(pts[n-2],pts[n-1],c)
    ball=p['ball']
    if shot in ('hook','replay','below'):dash([p['tapeA'],p['tapeB']],orange)
    if shot=='hook':path(p['path'][:int((a-1)/.5*16)+1]+[ball],lime,9);ring(ball,74+5*sin(t*9),yellow)
    if shot=='winner':
        if a<1.5:trail(lime);ring(ball,56,yellow)
        elif a<1.66:burst(p['land'],50,(a-1.5)/.16,lime)
    if shot=='protest':anger(p['head'],False);x,y=p['post'];arrow((x-150,y-170+12*sin(9*t)),(x-20,y-25),orange)
    if shot=='replay':label((540,300),'REPLAY',white,52);trail(ice);ring(ball,52,ice)
    if shot=='rally':anger(p['head'],True);label((540,300),'STILL YOUR POINT',lime)
    if shot=='name':
        grow(p['path'],dt/1.4,ice);ring(p['base'],40,orange);anger(p['head'],False)
        label((540,300),'AROUND THE POST',lime)
        if t>=ATP:label((540,390),'= A T P',white,70)
    if shot=='dink' and a>-1:grow(p['inc'],(a+1)*1.15,orange);ring(ball,52,yellow)
    if shot=='wait':
        for pt in p['feet']:ring((pt[0],pt[1]+12),80,orange)
        ring(ball,52,yellow)
    if shot=='wider':
        trail(lime);ring(ball,52,yellow)
        bx,by=p['B'];sx,sy=p['S'];arrow((bx,by),(bx+(sx-bx)*1.05,by+(sy-by)*1.05),ice)
    if shot=='low':
        for pt in p['feet']:ring((pt[0],pt[1]+12),84,ice)
        x,y=p['hip'];arrow((x-180,y-170),(x-180,y+30+10*sin(8*t)),ice)
    if shot=='path':grow(p['path'],dt/1.6,ice);ring(p['land'],50,ice);ring(p['post'],38,orange)
    if shot=='below':trail(ice);ring(ball,52,ice)
    if shot=='clear':
        dash(p['path'],ice);trail(ice)
        if a<1.5:ring(ball,52,yellow)
        ring(p['land'],56,ice)
        if 1.5<=a<1.66:burst(p['land'],56,(a-1.5)/.16,ice)
    if shot=='net':
        dash(p['over'],orange);x,y=p['post'];arrow((x-160,y-200+12*sin(9*t)),(x-20,y-25),orange)
    if shot=='around':
        trail(ice)
        if a<1.5:ring(ball,52,yellow)
        else:ring(p['land'],56,ice);dash(p['path'],ice)
        if t>30.05:anger(p['head'],False)
    img.paste(shade,mask=shade)
    if t<1.55:img.paste(headline,(0,171),headline)
    return img
def sat(x):return min(1,max(0,x))
if 'proof' in sys.argv:
    samples=[0,.7,1.6,2.5,3.6,5.6,7.4,9.0,10.6,12.0,13.4,14.6,16.4,18.0,19.6,21.8,22.6,24.4,27.0,30.6]
    draw(0).save(out/'first.png')
    img=Image.new('RGB',(5*216,4*384))
    for k,t in enumerate(samples):img.paste(draw(round(t*30)).resize((216,384)),(k%5*216,k//5*384))
    img.save(out/'proof.jpg',quality=92)
else:
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-frames:v',str(N),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','81','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | Around the post',str(out/'body.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:write_frames(enc.stdin,draw,N)
    if enc.returncode:raise SystemExit(enc.returncode)
    print('Wrote',N,'frames')
