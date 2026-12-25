from pathlib import Path
import json, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
kind,folder=sys.argv[1:3]
out=Path(__file__).resolve().parent.parent/folder
load=lambda name: json.loads((out/(name+'.json')).read_text())
sys.path.insert(0,str(out.resolve().parents[1]/'blender'))
from frames import write_frames
words=load('words')['words']; frames=load('tracks'); script=load('script')
assert ' '.join(w['text'] for w in words)==' '.join(b['narration'] for b in script['beats'])
fps=30; length=len(frames)/fps
from itertools import accumulate
endpoints=list(accumulate(load('phrases')))
assert endpoints[-1]==len(words)
assert ' '.join(w['text'] for w in words[endpoints[-2]:])=='Follow for more tips.'
orange='#ff8558';ice='#76f5dd';yellow='#ffe183';ivory='#fffbef';ink='#081327'
@lru_cache(None)
def face(size,index=8):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=index)
@lru_cache(None)
def line(first,last,now):
    texts=[w['text'] for w in words[first:last]]
    font=face(min(75,int(75*870/face(75).getlength(' '.join(texts)))))
    strip=Image.new('RGBA',(1080,122));d=ImageDraw.Draw(strip)
    x=(1040-font.getlength(' '.join(texts)))/2
    for i,v in enumerate(texts,first):
        d.text((x,84),v,font=font,anchor='ls',fill=yellow if i==now else 'white',stroke_width=6,stroke_fill=ink)
        x+=font.getlength(v+' ')
    assert x<1050
    return strip

def stamp(t):
    ms=round(t*1000);return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
with (out/(kind+'.srt')).open('w') as sub:
    for j,(a,b) in enumerate(zip([0]+endpoints,endpoints),1):
        start=words[a]['start'];end=words[b]['start'] if b<len(words) else words[b-1]['end']+.22
        text=' '.join(x['text'] for x in words[a:b]);print(j,stamp(start)+' --> '+stamp(end),text,'',sep='\n',file=sub)
        for k in range(a,b):line(a,b,k)

shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(219*max(0,1-y/480,(y-1360)/560)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920))
brand=ImageDraw.Draw(shade)
for x in (73,94):brand.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=orange)
brand.text((137,134),'CRUX LAB',font=face(35),anchor='lm',fill=ivory)
@lru_cache(6)
def source(num):
    with Image.open(out/'frames'/f'shot_{num:04}.png') as frame:
        frame.load()
        return frame

def draw(i):
    t=i/fps;p=frames[i]
    img=source(p['frame']).copy();d=ImageDraw.Draw(img)
    def ring(pt,r,c,phase=0):
        x,y=pt;r+=round(12*max(0,1-phase*4)**2)
        for stroke,w in ((ink,13),(c,7)):
            a=r+w//2;d.ellipse((x-a,y-a,x+a,y+a),outline=stroke,width=w)
    def path(pts,c):
        for w,col in ((12,ink),(6,c)):d.line(pts,fill=col,width=w,joint='curve')
    def arrow(a,b,c):
        x,y=b;ang=math.atan2(y-a[1],x-a[0]);path([a,b],c)
        path([(x-28*math.cos(ang-.6),y-28*math.sin(ang-.6)),b,(x-28*math.cos(ang+.6),y-28*math.sin(ang+.6))],c)
    def mark(k,r,c,dy=0):
        x,y=p[k];ring((x,y if k in ('hand','right') else y+dy),r,c,t-p['cut'])
    j=p['view'];a=t-p['cut'];x,y=p['hips'];hx,hy=p['hand'];tx,ty=p['target']
    def heading(txt,c=ivory):
        font=face(min(82,int(790*70/face(70).getlength(txt))))
        d.text((524,256),txt,font=font,fill=c,anchor='mm',stroke_width=7,stroke_fill=ink)
    def dust(cx,cy,age,size,spill=False):
        layer=Image.new('RGBA',(1080,1920));g=ImageDraw.Draw(layer);rng=np.random.default_rng(74);alpha=max(0,min(1,1.4-age*.73)) if not spill else 1
        for q,(u,v,r,w) in enumerate(rng.random((215,4))):
            radius=(.045+r*.24)*size if q<61 else size*(.004+.018*r)
            if spill:
                if age<w*.72:continue
                dt=age-w*.72;dx=dt*(u-.5)*220+(u-.5)*69;dy=(240+240*v)*dt+380*dt**2;radius*=.39
            else:
                phase=math.pi*u*2;reach=(.22+.78*v)*size*(.43+age*.96);dx=math.cos(phase)*reach;dy=.59*math.sin(phase)*reach+size*(.14*age**2-.27*age)
            px=cx+dx;py=cy+dy;g.ellipse((px-radius,py-radius,px+radius,py+radius),fill=(255,252,244,round((52 if q<61 else 213)*alpha)))
        img.paste(layer,mask=layer)
    if kind=='dyno':
        if j in ('gap','freeze'):
            start=tx+75;stop=hx-53
            for q in range(start,stop,35):path([(q,ty),(min(q+17,stop),ty)],yellow)
            if j=='freeze':heading('ENOUGH HEIGHT',ice);mark('hand',62,ice,11)
        if j in ('away','hard','drift'):
            if j=='hard':heading('TRY HARDER?',orange)
            if j=='drift' or j=='away' and a<1.86:
                mark('hips',76,orange);arrow((x-259,y-26),(x-96,y),orange)
        if j=='base':heading('SMALL DYNO');mark('target',130,yellow,36)
        if j=='bend':arrow((x+165,y-170),(x+165,y+48),yellow)
        if j=='push':
            for q,w in p['feet']:arrow((q,w-63),(q,w-240),ice)
        if j=='guide':
            for label in ('hand','right'):mark(label,93,yellow,18)
        if j=='hips':heading('IN + UP',ice);mark('hips',88,ice);arrow((x-64,y-82),(x-163,y-291),ice)
        if j=='rise' and a<1.09:mark('target',119,ice,29)
        if j=='jug':
            for label in ('hand','right'):mark(label,91,ice,19)
        if j=='elbows':
            for q,w in p['elbows']:ring((q,w),66,ice,a)
        if j=='replay':heading('FULL SPEED',ice)
    elif kind=='bat':
        if j=='free':
            for k in ('hand','right'):mark(k,71,yellow,-6)
        if j in ('twin','front','hooks'):
            for q,w in p['hook']:ring((q,w-32),111,orange if j=='hooks' else yellow,a)
        if j=='bat':heading('BAT HANG')
        if j in ('lip','edge'):
            q,w=p['hook'][0];arrow((q-196,w+228),(q-25,w+40),yellow)
        if j=='flex':
            q,w=p['hook'][0];arrow((q+137,w-151),(q+151,w+91),ice)
        if j=='legs':
            for q,w in p['hook']:path([(q,w+118),(x+(q-x)*.78,y-97)],ice)
        if j=='tight':heading('TWO TOE HOOKS',ice)
        if j=='head':heading('HEADFIRST FALL',orange)
        if j in ('coach','steady'):heading('TRAIN WITH A COACH',yellow)
        if j=='bag' and a>.21:
            q,w=p['bag'];dust(q,w,a-.21,285,True)
    else:
        if j in ('dust','slide','more','cloud'):
            age={'dust':a+.39,'slide':a+.26,'more':a-.58,'cloud':a+.15}[j]
            if age>=0:dust(tx+34,ty+91,age,538 if j=='cloud' else 412)
        if j=='side':mark('hand',67,yellow,24)
        if j=='out':heading('HIPS OUT',orange);mark('hips',76,orange);arrow((x+94,y),(x+258,y-52),orange)
        if j=='peel':mark('hand',94,orange,23)
        if j=='dome':heading('SLOPER');arrow((tx-240,ty-112),(tx-86,ty-4),yellow)
        if j=='patch':ring((tx+91,ty+58),110,yellow,a)
        if j=='palm':heading('OPEN HAND',ice);mark('hand',111,ice,27)
        if j=='feet':
            for q,w in p['feet']:ring((q,w+23),104,yellow,a)
        if j=='sink':mark('hips',80,ice);arrow((x-75,y+69),(x-188,y+225),ice)
        if j in ('under','down'):
            heading('PULL DOWN',ice);arrow((hx-105,hy+90),(hx-105,hy+394),ice)
        if j=='pair' and t>27.48:
            for k in ('hand','right'):mark(k,78,ice,17)
    start=round(p['cut']*fps)
    scale=1+.048*min(1,(i-start)/170)
    if scale>1:
        w,h=1080/scale,1920/scale;x=(1080-w)/2;y=(1920-h)/2
        img=img.resize((1080,1920),Image.Resampling.BILINEAR,box=(x,y,x+w,y+h))
    img.paste(shade,mask=shade)
    now=max(k for k,w in enumerate(words) if w['start']<=t);g=next(j for j,b in enumerate(endpoints) if b>now)
    if t<words[now]['end']+.43 or now==len(words)-1:
        strip=line(endpoints[g-1] if g else 0,endpoints[g],now);img.paste(strip,(0,1547),strip)
    return img

def mix():
    with wave.open(str(out/'voice.wav')) as f:
        rate=f.getframerate();voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')/32768
    body=np.zeros(round(rate*length));body[:len(voice)]=voice; pad=np.zeros_like(body);rng=np.random.default_rng(700)
    def hit(at,freq,amp,decay,noise=0,attack=.006):
        start=round(at*rate);chunk=pad[start:start+int(rate*1.3)];t=np.arange(len(chunk))/rate
        tone=np.sin(2*math.pi*freq*t)+.2*np.sin(2*math.pi*2.002*freq*t)
        if noise:tone=(1-noise)*tone+noise*np.convolve(rng.standard_normal(len(t)),[.25,.5,.25],'same')
        chunk+=amp*tone*np.exp(-t*decay)*np.minimum(1,t/attack)*np.minimum(1,(1.3-t)*20)
    finish=words[-4]['start']
    for j in range(int((finish-1)/.6)):
        at=.12+j*.6
        root=[146.83,130.81,110,98][j//8%4]
        if j%2==0:hit(at,root/2,.024,4);hit(at,58,.051,17)
        if j%8 in (0,3,4,6):hit(at,root*[2,3,3,3,4,6,3,4][j%8],.014,4.6)
        hit(at+.3,0,.012,39,1)
    swish,taps={'dyno':([.04,2.31,5.85,7.36,12.32,17.64,22.58,27.88],[5.11,10.06,24.16,28.35]),'bat':([2.71,5.3,8.8,13.66,20.72,26.16,29.18],[4.52,11.15,18.46,28.97]),'sloper':([.13,3.52,5.34,7.25,11.37,20.4],[.06,5.3,17.8,21.71,27.48])}[kind]
    for t in swish:hit(t,0,.022,5,1,.14)
    for t in taps:
        hit(t,134,.079,22,.22);hit(t,0,.045,29,1)
    for i,n in enumerate([293.66,440,587.33]):hit(finish-.48+i*.103,n,.038,5)
    pad[-rate//2:]*=np.linspace(1,0,rate//2);body+=pad
    with wave.open(str(out/'mix.wav'),'wb') as f:
        f.setparams((1,2,rate,0,'NONE',''));f.writeframes((body*30000/max(abs(body))).astype('<i2').tobytes())

if 'proof' in sys.argv:
    sheet=Image.new('RGB',(6*192,math.ceil(len(load('samples'))/6)*341))
    for j,t in enumerate(load('samples')):
        sheet.paste(draw(round(t*30)).resize((192,341)),(j%6*192,j//6*341))
    sheet.save(out/'storyboard.jpg',quality=94)
else:
    mix();cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(out/'mix.wav'),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','160k','-c:v','h264_videotoolbox','-q:v','80','-profile:v','high','-movflags','+faststart','-metadata','title='+script['title'],str(out/'video.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        write_frames(enc.stdin,draw,len(frames))
    if enc.returncode:raise SystemExit(enc.returncode)
