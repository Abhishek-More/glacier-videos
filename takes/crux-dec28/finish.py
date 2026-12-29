"""python finish.py <beta|grip|fall> proof|encode"""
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
    def heading(txt,c=ivory,size=86):late.append((txt,c,size))
    bubbles=[]
    def say(q,txt,tail,since,n=0,k=1):bubbles.append((q,txt,tail,since,n,k))
    def mark(q,txt,c):
        x,y=q[0],q[1]-88;r=42;d.ellipse((x-r-7,y-r-7,x+r+7,y+r+7),fill=ink);d.ellipse((x-r,y-r,x+r,y+r),fill=c);d.text((x,y+1),txt,font=face(56),anchor='mm',fill=ink)
    def meter(v,line_):
        """How hard he squeezes, bottom to top on the left."""
        x0,x1,y0,y1=70,142,430,1080;shake=round(5*math.sin(60*t)) if v>.85 else 0;top=round(y1-(y1-y0)*v);c=ice if v<.45 else yellow if v<.8 else red
        d.rounded_rectangle((x0-9+shake,y0-9,x1+9+shake,y1+9),30,fill=ink);d.rounded_rectangle((x0+shake,y0,x1+shake,y1),23,fill='#22324f');d.rounded_rectangle((x0+shake,top,x1+shake,y1),23,fill=c)
        if line_:
            z=round(y1-(y1-y0)*.3);d.line((x0-16,z,x1+30,z),fill=ivory,width=9)
        d.text(((x0+x1)//2+14,y1+46),'SQUEEZE',font=face(36),anchor='mm',fill=ivory,stroke_width=5,stroke_fill=ink)
    p.update(say=say,mark=mark,meter=meter)
    OVER[kind](j,t,a,p,pt,x,y,arrow,ring,cross,heading)
    img.paste(shade,mask=shade);d=ImageDraw.Draw(img)
    for (x,y),txt,(tx,ty),since,n,k in bubbles:
        k*=min(1,.55+since*4);x+=round(4*math.sin(31*t+n));y+=round(4*math.cos(27*t+2*n));font=face(max(20,round(58*k)));w=font.getlength(txt)/2+36*k;h=54*k;dx,dy=tx-x,ty-y;m=math.hypot(dx,dy);px,py=-dy/m*30*k,dx/m*30*k;ex,ey=x+dx*min(1,(h+75*k)/abs(dy or 1)),y+dy*min(1,(h+75*k)/abs(dy or 1))
        for g,col in ((8,ink),(0,'white')):
            d.polygon([(x+px*(1+g/20),y+py),(x-px*(1+g/20),y-py),(ex+dx/m*g*2,ey+dy/m*g*2)],fill=col) if not g else d.line([(x+px,y+py),(ex,ey),(x-px,y-py)],fill=ink,width=18,joint='curve')
            d.rounded_rectangle((x-w-g,y-h-g,x+w+g,y+h+g),40*k+g,fill=col)
        d.polygon([(x+px,y+py),(x-px,y-py),(ex,ey)],fill='white');d.text((x,y+2),txt,font=font,anchor='mm',fill=ink)
    for txt,c,size in late:
        font=face(min(size,int(800*70/face(70).getlength(txt))));d.text((540,240 if size<100 else 270),txt,font=font,fill=c,anchor='mm',stroke_width=7,stroke_fill=ink)
    now=max(k for k,w in enumerate(words) if w['start']<=t);g=next(j for j,b in enumerate(endpoints) if b>now)
    if t<words[now]['end']+.43 or now==len(words)-1:
        strip=line(endpoints[g-1] if g else 0,endpoints[g],now);img.paste(strip,(0,1256),strip)
    return img
at=lambda k,d=0:words[min(k,len(words)-1)]['start']+d
def beta(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    say=p['say'];foot=p['feet'][0]
    if j=='yell':
        for n,(q,txt,tail) in enumerate((((255,360),'LEFT FOOT!',(20,560)),((815,455),'HIGHER!',(1070,640)),((215,790),'NO, LEFT!',(10,980)),((850,900),'TRUST IT!',(1075,1080)))):say(q,txt,tail,a+.2,n)
    if j=='guy':say((290,420),'LEFT FOOT!',(10,640),a,0,1.25)
    if j=='foot':ring((foot[0]+50,foot[1]-12),108,red,a);say((760,430),'LEFT FOOT!',(1070,620),a+.2,1,1.15)
    if j=='annoy':say((255,880),'LEFT FOOT!',(5,1060),a+.2,2)
    if j=='right':ring(pt['l'],82,ice,a);heading("HE'S RIGHT",ice)
    if j=='move':ring(pt['l'],70,ice,a)
    if j=='works':ring(pt['g'],80,ice,a)
    if j=='hate':heading('HATE HIM',red)
    if j=='fun':
        for n,k in enumerate(('l','g','a')):
            if a>.25*n:p['mark'](pt[k],'?',yellow)
        heading('THE FUN PART',yellow)
    if j=='took':
        say((280,400),'LEFT FOOT!',(5,600),a+.2,0)
        if t>at(46):say((790,560),'RIGHT HAND!',(1075,740),t-at(46),1)
        if t>at(47):say((520,930),"NOW YOU'RE DONE!",(1075,1120),t-at(47),2)
    if j=='ask':
        heading('ASK FIRST',ice)
        if t>at(59):say((800,345),'WANT A TIP?',(640,480),t-at(59),0,1.1)
    if j=='no' and t>at(65):say((890,420),'NO.',(1070,620),t-at(65),0,1.7)
    if j=='shut':heading('SHUT UP',yellow)
    if j=='sit':heading('SIT DOWN',ice)
    if j=='help':say((540,285),'LEFT FOOT!',(540,430),a+.1,1,1.3)
    if j=='show':heading('SHOWING OFF?',yellow)
def grip(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    meter=p['meter'];fall_=lambda k,d,u,v:u+(v-u)*max(0,min(1,(t-at(k))/d))
    level=dict(crush=1,arms=1,easy=.9,low=.9,soft1=fall_(40,.8,.9,.62),soft2=fall_(43,.7,.62,.42),slip=fall_(45,1.1,.42,.12) if t<at(50)+.35 else .3,all=.3,rest=fall_(57,.8,.3,1),scared=1,save=fall_(66,1.0,.3,1),hard=1).get(j)
    if level is not None:meter(level,j in('all','rest','scared'))
    if j=='bolt':ring(pt['b'],150,yellow,a);heading('BOLTED ON',yellow)
    if j=='not':heading('STILL THERE',yellow)
    if j=='arms':heading('ARMS: DONE',red)
    if j=='three':
        for n,k in enumerate(('sa','sb','a')):p['mark'](pt[k],str(n+1),yellow)
        heading('MOVE 3',yellow)
    if j=='low':heading('STAY LOW',ice)
    if j=='soft1':heading('SOFTER',ice)
    if j=='soft2':heading('SOFTER',ice)
    if j=='slip':heading('ALMOST...' if t<at(50) else 'THERE!',yellow if t<at(50) else ice)
    if j=='all':heading('ENOUGH',ice)
    if j=='scared':heading('JUST SCARED',red)
    if j=='hard':ring(pt['g'],80,ice,a);heading('NOW SQUEEZE',yellow)
    if j=='how':heading('HOW HARD?',yellow)
def fall(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    hands=(p['hand'],p['right'])
    if j in('hands','break'):
        for q in hands:ring(q,64 if j=='hands' else 88,red,a)
    if j=='dont':
        for q in hands:cross(q,52,red)
        heading("DON'T",red,130)
    if j=='way':heading('BAD IDEA',red)
    if j=='break':heading('BYE, WRIST',red)
    if j=='pull':heading('ARMS IN',ice)
    if j=='hug':heading('HUG YOUR CHEST',ice)
    if j=='feet':
        for q in p['feet']:ring((q[0]+45,q[1]-8),70,ice,a)
        heading('FEET FIRST',ice)
    if j=='bend':heading('BEND',ice)
    if j=='sit':heading('SIT',ice)
    if j=='roll':heading('ROLL',ice)
    if j=='turtle':heading('TURTLE',yellow)
    if j=='wrists':
        for q in hands:ring(q,70,ice,a)
        heading('WRISTS: FINE',ice)
    if j=='do':heading('ROLL?',yellow)
    if j=='stick':heading('OR STICK IT?',yellow)
OVER=dict(beta=beta,grip=grip,fall=fall)
# Seconds of each whoosh and tap, from the shot that causes it: (word index, delay).
SOUND={'beta':([at(23,.1),at(28,.1),at(69,.02)],[at(0,.02),at(6,.02),at(12,.05),at(25,.35),at(29,.35),at(44,.02),at(46),at(47),at(59),at(65),at(71,.02)]),
       'grip':([at(50,-.05),at(70,.1)],[at(9,.1),at(18,.02),at(25,.02),at(40),at(43),at(50,.45),at(72,.35)]),
       'fall':([at(0,.05),at(16,.05),at(24,.1),at(45,.1),at(62,.05)],[at(14,.02),at(20,.05),at(34,.35),at(43,.1),at(49,.05),at(66,.05)])}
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
