from pathlib import Path
import json, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
kind=sys.argv[1]
out=Path(__file__).resolve().parent/kind
load=lambda name: json.loads((out/(name+'.json')).read_text())
sys.path.insert(0,str(out.resolve().parents[2]/'blender'))
from frames import write_frames
words=load('words')['words']; frames=load('tracks'); script=load('script')
assert ' '.join(w['text'] for w in words)==' '.join(b['narration'] for b in script['beats'])
fps=24; length=len(frames)/fps
assert len(frames)==math.ceil((load('words')['duration']+.65)*fps)
assert all(r['frame']==i for i,r in enumerate(frames,1))
from itertools import accumulate
endpoints=list(accumulate(load('phrases')))
assert endpoints[-1]==len(words)
assert ' '.join(w['text'] for w in words[endpoints[-3]:])=='Follow for more tips.'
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
def draw(i):
    t=i/fps;p=frames[i]
    with Image.open(out/'frames'/f"shot_{p['frame']:04}.png") as f:img=f.convert('RGB')
    d=ImageDraw.Draw(img)
    def path(pts,c):
        for w,col in ((12,ink),(6,c)):d.line(pts,fill=col,width=w,joint='curve')
    def arrow(a,b,c):
        x,y=b;ang=math.atan2(y-a[1],x-a[0]);path([a,b],c)
        path([(x-28*math.cos(ang-.6),y-28*math.sin(ang-.6)),b,(x-28*math.cos(ang+.6),y-28*math.sin(ang+.6))],c)
    j=p['view'];x,y=p['hips'];tx,ty=p['target']
    def heading(txt,c=ivory):
        font=face(min(82,int(790*70/face(70).getlength(txt))))
        d.text((524,224),txt,font=font,fill=c,anchor='mm',stroke_width=7,stroke_fill=ink)
    if kind=='swap':
        if j=='space':
            heading('LEAVE ROOM',yellow)
            path([(tx-224,ty+152),(tx-224,ty+192),(tx-224+int(448*p['u']),ty+192)],yellow)
        if j=='weight':
            heading('SHIFT RIGHT',ice);arrow((x+88,y),(x+249,y),ice)
    elif kind=='under':
        rx,ry=p['right']
        if j=='flip':arrow((tx+160,ty+340),(tx+36,ty+147),yellow)
        if j=='under':heading('UNDERCLING',ice)
        if j in ('up','pull'):arrow((rx+147,ry+84),(rx+147,ry-154),ice)
        if j=='press':
            for q,w in p['feet']:arrow((q,w-270),(q,w-85),ice)
        if j=='waist':path([(x,y),(rx-65,y)],ice)
    else:
        ex,ey=p['heel']
        if j=='lower':arrow((ex+141,ey-133),(ex+141,ey+94),ice)
        if j=='skate':arrow((tx-80,ty-78),(tx-19,ty+190),orange)
        if j in ('slab','angle'):
            (ax,ay),(bx,by)=p['wall'];path([(ax,ay),(bx,by)],ice)
            if j=='angle':heading('SLAB',ice)
        if j in ('smear','friction'):heading(j.upper(),ice)
        if j=='press':arrow((tx+390,ty+114),(tx+194,ty+26),ice)
        if j=='shift':arrow((x-94,y),(x-253,y),ice)
    img.paste(shade,mask=shade)
    now=max(k for k,w in enumerate(words) if w['start']<=t);g=next(j for j,b in enumerate(endpoints) if b>now)
    if t<words[now]['end']+.43 or now==len(words)-1:
        strip=line(endpoints[g-1] if g else 0,endpoints[g],now);img.paste(strip,(0,1610),strip)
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
    swish,taps={
        'swap':([.07,1.27,11.18,14.68,21.59,26.71],[.33,11.51,15.68,20.73,22.83,27.97]),
        'under':([.16,2.08,4.42,8.48,19.78,26.94],[1.54,3.92,10.25,20.52,21.72,28.06]),
        'smear':([2.4,7.61,10.12,15.51,25.61,32.49],[8.59,16.72,26.64,33.43])}[kind]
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
        sheet.paste(draw(t).resize((192,341)),(j%6*192,j//6*341))
    sheet.save(out/'storyboard.jpg',quality=94)
else:
    mix();cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','160k','-c:v','h264_videotoolbox','-q:v','80','-profile:v','high','-movflags','+faststart','-metadata','title='+script['title'],str(out/'video.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        write_frames(enc.stdin,draw,len(frames))
    if enc.returncode:raise SystemExit(enc.returncode)
