from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import math, json, subprocess, sys
from math import sin, cos, pi
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[2]/'blender'))
from frames import write_frames
motion=json.loads((out/'motion.json').read_text())
cues=[
    (0,'You just jumped'),(1.03,'over the kitchen'),(2,'and absolutely'),(3,'demolished your opponent.'),
    (4.2,'Naturally,'),(5.21,'he’s pissed.'),(6.4,'He’s pointing'),(7.27,'at the kitchen.'),
    (8.4,'He’s explaining'),(9.5,'the rules.'),(10.6,'He’s getting'),(11.33,'quite emotional.'),
    (12.4,'There’s just one'),(13.52,'small problem.'),(14.6,'You never'),(15.44,'touched it.'),
    (16.6,'This is called'),(17.53,'an Erne.'),(18.6,'When your opponent'),(19.78,'dinks down'),(20.52,'the sideline,'),
    (21.4,'you jump diagonally'),(22.56,'from behind'),(23.36,'the kitchen line,'),(24.57,'clear the corner'),
    (25.6,'and land outside'),(26.74,'the sideline.'),(27.8,'Let the whole ball'),(28.88,'cross the net.'),
    (29.91,'Hit it first.'),(30.71,'Then follow through.'),(31.68,'Don’t touch the net.'),(32.77,'Perfectly legal.'),
    (33.8,'Your opponent'),(34.79,'is now on'),(35.67,'page thirty'),(36.71,'of the fucking'),(37.69,'rulebook.'),
    (len(motion)/30,'')]
ink='#081327';white='#FFFBF1';ice='#76f5dd';yellow='#ffe183';lime='#deff38';orange='#ff8558'
@lru_cache(None)
def face(size):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=8)
def stamp(t):
    ms=round(t*1000);return '00:00:%02d,%03d'%(ms//1000,ms%1000)
with (out/'Erne.srt').open('w') as sub:
    for k,((a,text),(b,_)) in enumerate(zip(cues,cues[1:]),1):print(k,stamp(a)+' --> '+stamp(b),text,'',sep='\n',file=sub)
shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(222*max(0,1-y/480,(y-1350)/570)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920))
brand=ImageDraw.Draw(shade)
for x in (73,94):brand.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=lime)
brand.text((137,134),'PADDLE IQ',font=face(35),anchor='lm',fill=white)
@lru_cache(14)
def line(text,word):
    font=face(min(75,int(75*863/face(75).getlength(text))))
    strip=Image.new('RGBA',(1080,122));d=ImageDraw.Draw(strip);x=(1040-font.getlength(text))/2
    for i,w in enumerate(text.split()):
        d.text((x,84),w,font=font,anchor='ls',fill=yellow if i==word else 'white',stroke_width=6,stroke_fill=ink);x+=font.getlength(w+' ')
    assert x<1050
    return strip
@lru_cache(6)
def raw(f):
    with Image.open(out/'frames'/f'shot_{f:04}.png') as im:
        return im.convert('RGB')
def draw(i):
    p=motion[i];t=i/30;shot=p['shot'];dt=t-p['cut'];img=raw(p['frame']).copy();d=ImageDraw.Draw(img)
    def path(points,c,width=7):
        for w,col in ((width+7,ink),(width,c)):d.line(points,fill=col,width=w,joint='curve')
    def ring(pt,r,c):
        x,y=pt
        for w,col in ((14,ink),(7,c)):
            a=r+w//2;d.ellipse((x-a,y-a,x+a,y+a),outline=col,width=w)
    def arrow(a,b,c):
        x,y=b;angle=math.atan2(y-a[1],x-a[0]);path([a,b],c);path([(x-35*cos(angle-.58),y-35*sin(angle-.58)),b,(x-35*cos(angle+.58),y-35*sin(angle+.58))],c)
    def burst(pt,r,phase,c):
        x,y=pt
        for k in range(8):
            a=k*pi/4+.19;path([(x+rr*cos(a),y+rr*sin(a))for rr in (r+phase*54,r+54+phase*8)],c,9)
    def label(pos,text,c):d.text(pos,text,font=face(45),anchor='mm',fill=c,stroke_width=5,stroke_fill=ink)
    a=p['phase'];bx,by=p['ball'];hx,hy=p['head']
    if shot=='impact':
        if t<1.08:ring((bx,by),66+10*(1-t)**3,yellow)
        elif t<1.41:burst(motion[34]['ball'],62,(t-1.08)/.34,lime)
    if shot=='winner' and 55<bx<1000:
        trail=[tuple(row['ball'])for row in motion[max(60,i-6):i:2]]
        if len(trail)>1:path(trail,lime,5)
        ring((bx,by),63,yellow)
    if shot in ('outrage','meltdown'):
        big=shot=='meltdown';x=hx+(280 if big else 138);y=hy-(273 if big else 141);size=(1.19 if big else .79)+.16*sin(13*t)
        for k in range(4):
            ang=k*pi/2+.25;path([(x+size*(u*cos(ang)-v*sin(ang)),y+size*(u*sin(ang)+v*cos(ang)))for u,v in [(5,-47),(16,-21),(45,-9)]],orange,11)
    if shot=='point':arrow((330,1030),(492,1378+32*sin(9*t)),orange)
    if shot in ('rewind','clear','load','land'):
        for x,y in p['feet']:ring((x,y+13),94 if shot in ('rewind','land') else 84,orange if shot=='rewind' else ice)
    if shot=='erne':label((540,294),'THE ERNE',lime)
    if shot=='dink' and dt>.35:ring((bx,by),57,yellow)
    if shot=='load':
        x,y=p['line'];arrow((x+110,y+154),(x+34,y+25),yellow)
    if shot=='plan':
        x,y=p['origin'];xx,yy=p['goal'];ring((x,y),53,ice);ring((xx,yy),53,ice)
        for k in range(11):
            path([(x+(xx-x)*v/12,y+(yy-y)*v/12) for v in (k+.85,k+1.32)],ice,6)
        arrow((xx-44,yy+94),(xx-19,yy+44),ice)
    if shot=='cross':
        x=p['plane'][0];passed=bx-42>x
        for y in range(376,1100,49):path([(x,y),(x,y+24)],ice if passed else orange,5)
        ring((bx,by),57,ice if passed else yellow)
    if shot=='net':
        x,y=p['post'];arrow((x-63,y-203),(x+24,y-31),orange)
    img.paste(shade,mask=shade)
    (start,text),(end,_)=next((v,w)for v,w in zip(cues,cues[1:])if v[0]<=t<w[0]);words=text.split();now=min(len(words)-1,int((t-start)/(end-start)*len(words)))
    strip=line(text,now);img.paste(strip,(0,1547),strip);return img
if __name__=='__main__':
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','81','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | The Erne',str(out/'Erne.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:write_frames(enc.stdin,draw,len(motion))
    if enc.returncode:raise SystemExit(enc.returncode)
