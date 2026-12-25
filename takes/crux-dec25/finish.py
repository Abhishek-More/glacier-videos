"""python finish.py <dab|skip|down> proof|encode"""
from pathlib import Path
import json,sys,math,subprocess,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
kind=sys.argv[1];ROOT=Path(__file__).resolve().parent;out=ROOT/kind
load=lambda n:json.loads((out/(n+'.json')).read_text())
sys.path.insert(0,str(ROOT.parents[1]/'blender'))
from frames import write_frames
words=load('words')['words'];frames=load('tracks');script=load('script');proof='proof' in sys.argv
assert ' '.join(w['text'] for w in words)==' '.join(b['narration'] for b in script['beats'])
fps=24;N=math.ceil((load('words')['duration']+.65)*fps);length=N/fps
rows={r['frame']:r for r in frames};assert proof or list(rows)==list(range(1,N+1))
# Captions: up to three words, never across a pause.
endpoints=[];size=0
for i,w in enumerate(words,1):
    size+=1
    if size==3 or w['text'][-1] in '.,?!' or i==len(words):endpoints.append(i);size=0
(out/'phrases.json').write_text(json.dumps([b-a for a,b in zip([0]+endpoints,endpoints)]))
orange='#ff8558';ice='#76f5dd';yellow='#ffe183';ivory='#fffbef';ink='#081327';red='#ff5d5d'
@lru_cache(None)
def face(size,index=8):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=index)
@lru_cache(None)
def line(first,last,now):
    texts=[w['text'] for w in words[first:last]]
    font=face(min(75,int(75*740/face(75).getlength(' '.join(texts)))))
    strip=Image.new('RGBA',(1080,122));d=ImageDraw.Draw(strip);x=(1040-font.getlength(' '.join(texts)))/2
    for i,v in enumerate(texts,first):
        d.text((x,84),v,font=font,anchor='ls',fill=yellow if i==now else 'white',stroke_width=6,stroke_fill=ink);x+=font.getlength(v+' ')
    assert x<1050;return strip
def stamp(t):
    ms=round(t*1000);return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
with (out/(kind+'.srt')).open('w') as sub:
    for j,(a,b) in enumerate(zip([0]+endpoints,endpoints),1):
        end=words[b]['start'] if b<len(words) else words[b-1]['end']+.22
        print(j,stamp(words[a]['start'])+' --> '+stamp(end),' '.join(x['text'] for x in words[a:b]),'',sep='\n',file=sub)
        for k in range(a,b):line(a,b,k)
shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(219*max(0,1-y/480,(y-1360)/560)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920))
brand=ImageDraw.Draw(shade)
for x in (73,94):brand.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=orange)
brand.text((137,134),'CRUX LAB',font=face(35),anchor='lm',fill=ivory)

def draw(i):
    t=i/fps;p=rows[i+1]
    with Image.open(out/'frames'/f"shot_{i+1:04}.png") as f:img=f.convert('RGB').resize((1080,1920)) if proof else f.convert('RGB')
    late=[]
    d=ImageDraw.Draw(img);j=p['view'];pt=p['points'];a=t-p['cut'];x,y=p['hips']
    def path(pts,c):
        for w,col in ((13,ink),(7,c)):d.line(pts,fill=col,width=w,joint='curve')
    def arrow(a,b,c):
        x,y=b;ang=math.atan2(y-a[1],x-a[0]);path([a,b],c)
        path([(x-30*math.cos(ang-.6),y-30*math.sin(ang-.6)),b,(x-30*math.cos(ang+.6),y-30*math.sin(ang+.6))],c)
    def ring(q,r,c,since=9):
        r+=round(14*max(0,1-since*4)**2);x,y=q
        for col,w in ((ink,13),(c,7)):
            k=r+w//2;d.ellipse((x-k,y-k,x+k,y+k),outline=col,width=w)
    def cross(q,r,c):
        x,y=q
        for w,col in ((21,ink),(12,c)):
            d.line([(x-r,y-r),(x+r,y+r)],fill=col,width=w);d.line([(x-r,y+r),(x+r,y-r)],fill=col,width=w)
    def heading(txt,c=ivory):late.append((txt,c))
    OVER[kind](j,t,a,p,pt,x,y,arrow,ring,cross,heading)
    img.paste(shade,mask=shade);d=ImageDraw.Draw(img)
    for txt,c in late:
        font=face(min(86,int(800*70/face(70).getlength(txt))));d.text((540,240),txt,font=font,fill=c,anchor='mm',stroke_width=7,stroke_fill=ink)
    now=max(k for k,w in enumerate(words) if w['start']<=t);g=next(j for j,b in enumerate(endpoints) if b>now)
    if t<words[now]['end']+.43 or now==len(words)-1:
        strip=line(endpoints[g-1] if g else 0,endpoints[g],now);img.paste(strip,(0,1256),strip)
    return img
def lowfoot(p):return max(p['feet'],key=lambda q:q[1])
def dab(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    if j in ('brush','little') and .30<p['u']<.75:ring(lowfoot(p),95,red)
    if j=='dab':
        heading('DAB',red)
        if p['u']>.3:ring(lowfoot(p),110,red)
    if j=='toes' and t>13.4:q=p['feet'][0];arrow((q[0]+40,q[1]+110),(q[0]+250,q[1]+110),ice)
    if j in ('stay','nothing'):heading('FEET ON',ice)
    if j=='end':heading('DOES IT COUNT?',yellow)
def skip(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    if j=='past':ring(pt['tiny'],80,yellow,a)
    if j=='color':
        for n,k in enumerate(('s0','s1','s2','s3','target')):
            if a>.25+.22*n:ring(pt[k],62 if k!='target' else 100,ice,a-.25-.22*n)
        if a>1.45:ring(pt['tiny'],52,yellow,a-1.45)
    if j=='tiny':ring(pt['tiny'],115,yellow,a);heading('NOT REQUIRED',yellow)
    if j=='sink':arrow((x+230,y-190),(x+230,y+40),yellow)
    if j=='push':
        for q in p['feet']:arrow((q[0],q[1]+190),(q[0],q[1]+60),ice)
    if j=='hips':arrow((x+60,y-10),(x-120,y-60),ice)
    if j=='less':ring(pt['tiny'],75,yellow,a);heading('SKIPPED',yellow)
    if j=='end':heading('SMART OR CHEATING?',yellow)
def down(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    if j in ('knees','bend'):
        for q in p['kneepts']:ring(q,58,red if j=='knees' else ice,a)
    if j=='near':q=lowfoot(p);arrow((q[0]+110,q[1]+10),(q[0]+110,pt['mat'][1]),ice)
    if j=='roll':heading('ROLL BACK',ice)
OVER=dict(dab=dab,skip=skip,down=down)
SOUND={'dab':([.05,2.0,6.2,10.5,14.6,17.9],[.95,5.4,15.3,18.7]),
       'skip':([.05,1.3,12.7,14.6,18.1],[2.98,7.2,16.3,18.3]),
       'down':([.05,2.5,13.7,16.5,21.2],[6.1,7.2,9.2,10.2,11.4,14.4,16.0])}
def mix():
    with wave.open(str(out/'voice.wav')) as f:
        rate=f.getframerate();voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')/32768
    body=np.zeros(round(rate*length));body[:len(voice)]=voice;pad=np.zeros_like(body);rng=np.random.default_rng(700)
    def hit(at,freq,amp,decay,noise=0,attack=.006):
        start=round(at*rate);chunk=pad[start:start+int(rate*1.3)];t=np.arange(len(chunk))/rate
        tone=np.sin(2*math.pi*freq*t)+.2*np.sin(2*math.pi*2.002*freq*t)
        if noise:tone=(1-noise)*tone+noise*np.convolve(rng.standard_normal(len(t)),[.25,.5,.25],'same')
        chunk+=amp*tone*np.exp(-t*decay)*np.minimum(1,t/attack)*np.minimum(1,(1.3-t)*20)
    finish=words[-1]['end']
    for j in range(int((finish-1)/.6)):
        at=.12+j*.6;root=[146.83,130.81,110,98][j//8%4]
        if j%2==0:hit(at,root/2,.024,4);hit(at,58,.051,17)
        if j%8 in (0,3,4,6):hit(at,root*[2,3,3,3,4,6,3,4][j%8],.014,4.6)
        hit(at+.3,0,.012,39,1)
    swish,taps=SOUND[kind]
    for t in swish:hit(t,0,.022,5,1,.14)
    for t in taps:hit(t,134,.079,22,.22);hit(t,0,.045,29,1)
    for i,n in enumerate([293.66,440,587.33]):hit(finish-.1+i*.103,n,.038,5)
    pad[-rate//2:]*=np.linspace(1,0,rate//2);body+=pad
    with wave.open(str(out/'mix.wav'),'wb') as f:
        f.setparams((1,2,rate,0,'NONE',''));f.writeframes((body*30000/max(abs(body))).astype('<i2').tobytes())
if proof:
    ids=[r['frame']-1 for r in frames];sheet=Image.new('RGB',(9*192,math.ceil(len(ids)/9)*341))
    for j,i in enumerate(ids):sheet.paste(draw(i).resize((1080,1920)).resize((192,341)),(j%9*192,j//9*341))
    sheet.save(out/'storyboard.jpg',quality=94)
else:
    mix();cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','160k','-c:v','h264_videotoolbox','-q:v','80','-profile:v','high','-movflags','+faststart','-metadata','title='+script['title'],str(out/'video.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:write_frames(enc.stdin,draw,N)
    if enc.returncode:raise SystemExit(enc.returncode)
