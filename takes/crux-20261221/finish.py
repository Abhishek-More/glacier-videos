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
        x,y=p[k];ring((x,y+dy),r,c,t-p['cut'])
    def trace(k,a,c):
        pts=[tuple(row[k]) for row in frames[round(a*fps):i+1:2]]
        if len(pts)>1:path(pts,c)
    def arm(c):
        path([tuple(p[k]) for k in ('shoulder','elbow','wrist')],c)
        mark('elbow',38,c)
    def vertical(direction,c):
        x,y=p['hips'];arrow((x-143,y-96*direction),(x-143,y+83*direction),c)
    if kind=='quiet':
        if t<5.2:mark('foot',78,orange,-26)
        elif t<9.12:mark('foot',62,yellow,-16)
        elif 12.94<=t<14.96:
            for k in ['hand','right']:mark(k,76,ice,18)
        elif 14.96<=t<17.12:mark('goal',154,yellow,55)
        elif 17.12<=t<19.44:mark('goal',39,ice)
        elif 19.44<=t<21.49:
            x,y=p['hips'];arrow((x-30,y),(x-210,y),ice);mark('left',63,ice,-22)
        elif 21.49<=t<23.76:mark('foot',68,ice,-18)
        elif 25.27<=t<28.96:
            trace('foot',25.33,ice);mark('goal',34,yellow)
        elif 28.96<=t<33.32:mark('goal',81,ice,-12)
        elif 33.32<=t<38.56:
            mark('foot',82 if p['view']=='toe' else 57,ice,-18)
            if t>36.56:vertical(-1,ice)
        elif 39.74<=t<42.82:trace('foot',39.74,ice);mark('foot',67,ice,-20)
    if kind=='rest':
        if t<10.16:arm(orange)
        elif 12.12<=t<14.24:mark('right',78,yellow,24)
        elif 14.24<=t<17.92:
            for k in ['foot','left']:mark(k,62,ice,-15)
        elif 18.07<=t<21.04:vertical(1,ice)
        elif 21.04<=t<23.04 or 25.28<=t<30.96:arm(ice)
        elif 23.04<=t<24.7:mark('shoulder',64,yellow)
        elif 30.96<=t<36.24:arm(orange if 32.8<t<35.07 else ice)
        elif 37.46<=t<41.84:mark('goal',81 if t<39.2 else 55,ice,26)
    if kind=='dead':
        if t<1.75:mark('goal',118,yellow,37)
        elif t<3.36:mark('hand',54,orange,14)
        elif t<7.48:
            trace('hips',4.27,orange);mark('hips',69,orange)
            if t>5.9:vertical(1,orange)
        elif t<9.6:vertical(1,orange)
        elif 13.68<=t<16.88:mark('goal',113,yellow,44)
        elif 16.88<=t<18.4 or 41.6<=t<43.2:
            for k in ['foot','left']:mark(k,61,ice,-14)
        elif 19.22<=t<21.28:vertical(1,ice)
        elif 21.28<=t<23.05:vertical(-1,ice)
        elif 23.05<=t<26.08:mark('right',55,ice,21)
        elif 26.08<=t<29.62:trace('hand',26.14,ice);mark('hand',78,ice,22)
        elif 29.62<=t<31.6:
            x,y=p['hips'];path([(x-145,y),(x+145,y)],ice);mark('hand',56,ice,18)
        elif 31.6<=t<35.04:mark('hand',90,ice,26)
        elif 35.04<=t<37.36:mark('hand',55,ice,13)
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
        if kind=='quiet' and (at<4.75 or 27.2<at<31.5 or at>38.4):continue
        root=[146.83,130.81,110,98][j//8%4]
        if j%2==0:hit(at,root/2,.024,4);hit(at,58,.051,17)
        if j%8 in (0,3,4,6):hit(at,root*[2,3,3,3,4,6,3,4][j%8],.014,4.6)
        hit(at+.3,0,.012,39,1)
    swish,taps={'quiet':([5.57,14.76,19.29,25.2,36.57],[1.31,2.66,4.24,30.81,41.56]),'rest':([2.68,10.03,18.18,21.28,32.51,34.64,40.02],[5.67,12.94,15.15,22.72,40.98]),'dead':([.16,4.42,8.1,18.67,21.38,26.63,40.04],[.98,6.93,14.37,17.35,29.13,40.84])}[kind]
    for t in swish:hit(t,0,.022,5,1,.14)
    for t in taps:
        volume=(.31 if t>29 else 1.55) if kind=='quiet' else 1
        hit(t,134,.079*volume,22,.22);hit(t,0,.045*volume,29,1)
    for i,n in enumerate([293.66,440,587.33]):hit(finish-.48+i*.103,n,.038,5)
    pad[-rate//2:]*=np.linspace(1,0,rate//2);body+=pad
    with wave.open(str(out/'mix.wav'),'wb') as f:
        f.setparams((1,2,rate,0,'NONE',''));f.writeframes((body*30000/max(abs(body))).astype('<i2').tobytes())

if 'proof' in sys.argv:
    sheet=Image.new('RGB',(6*192,4*341))
    for j,t in enumerate(load('samples')):
        sheet.paste(draw(round(t*30)).resize((192,341)),(j%6*192,j//6*341))
    sheet.save(out/'storyboard.jpg',quality=94)
else:
    mix();cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(out/'mix.wav'),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','160k','-c:v','h264_videotoolbox','-q:v','80','-profile:v','high','-movflags','+faststart','-metadata','title='+script['title'],str(out/'video.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        write_frames(enc.stdin,draw,len(frames))
    if enc.returncode:raise SystemExit(enc.returncode)
