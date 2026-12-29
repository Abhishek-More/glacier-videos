"""python finish.py <take> proof|encode"""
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
    p['d']=d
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
OVER={}  # take name: function(j,t,a,p,pt,x,y,arrow,cross,heading), registered under its definition
def side(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    """Yellow: where the good edge is. Red: pulling down. Teal: the hand's pull. Orange: the feet's push."""
    d=p['d'];hx,hy=p['right'];(lx,ly),(rx,ry)=p['feet'];sx,sy=pt['sho'];e=[pt['e%d'%n] for n in range(8)];grow=min(1,.6+a*4);throb=1+.05*math.sin(7*t)
    def force(q,v,c,w=34,since=None):
        """A solid arrow from q along v."""
        k=(grow if since is None else min(1,.6+since*4))*throb;n=math.hypot(*v);ux,uy=v[0]/n,v[1]/n;n*=k;b=n-1.5*w
        at_=lambda f,s:(q[0]+ux*f-uy*s,q[1]+uy*f+ux*s);shape=[at_(0,w/2),at_(b,w/2),at_(b,1.25*w),at_(n,0),at_(b,-1.25*w),at_(b,-w/2),at_(0,-w/2)]
        d.line(shape+shape[:2],fill=ink,width=16,joint='curve');d.polygon(shape,fill=c)
    def tag(q,txt,c):d.text(q,txt,font=face(48),anchor='mm',fill=c,stroke_width=6,stroke_fill=ink)
    def edge(pts):
        if len(pts)>1:
            for w,c in ((26,ink),(15,yellow)):d.line(pts,fill=c,width=w,joint='curve')
    def streaks(gap,n):
        for i,o in enumerate((-26,0,26)):
            top=hy-gap-n*(1+.25*math.sin(19*t+2*i));d.line([(hx+o,hy-gap),(hx+o,top)],fill=ink,width=15);d.line([(hx+o,hy-gap),(hx+o,top)],fill=ivory,width=7)
    if j=='pull':streaks(50,90);force((hx+215,hy-70),(0,260),red,40,since=1)
    if j=='skid':streaks(90,120);force((hx+260,hy-90),(0,280),red,44)
    if j=='name':heading('SIDE PULL',yellow)
    if j=='edge':
        edge([q for q in e if q[1]<hy-20] if a<1.2 else e)
        if t>at(20):force((e[4][0]+45,e[4][1]),(230,0),yellow,44,t-at(20))
        heading('BEST EDGE' if t<at(20) else 'FACES SIDEWAYS',yellow)
    if j=='down':force((hx+260,hy-80),(0,250),red,40);heading('PULLING DOWN',red)
    if j=='little':edge(e);force((hx+25,hy+80),(0,125),red,40,1);heading('LITTLE TO HOLD',red)
    if j=='across':force((hx-60,hy-190),(-330,0),ice,46);heading('PULL ACROSS',ice)
    if j=='arm':
        for w,c in ((30,ink),(16,ice)):d.line([(sx,sy),(hx-50,hy+50*(sy-hy)/(hx-sx))],fill=c,width=w)
        heading('STRAIGHT ARM',ice)
    if j=='lean':force((x-85,y+45),(-220,0),ice);heading('LEAN AWAY',ice)
    if j=='feet':force((lx-20,ry+90),(330,0),orange,46);heading('PUSH THE OPPOSITE WAY',orange)
    if j=='balance':
        force((hx+20,hy-105),(-260,0),ice);tag((hx+110,hy-105),'HAND',ice)
        force((lx-30,ry+95),(260,0),orange);tag((lx-115,ry+95),'FEET',orange);heading('FORCES BALANCE')
    if j=='more':force((x-90,y+50),(-240,0),ice);heading('LEAN MORE',ice)
    if j=='secure':force((hx-60,hy-150),(-300,0),ice,42);heading('SECURE GRIP',ice)
    if j=='free':heading('LEFT HAND FREE',ice)
    if j=='reach':heading('NEXT HOLD',ice)
    if j=='before':heading('BEFORE YOU CLIMB',yellow)
    if j in('read','plan'):
        for i,(k,ux,uy) in enumerate((('s',1,0),('n',0,-1),('u1',-1,0),('u2',0,1),('h',0,-1))):
            q=pt[k];s=a-.18*i
            if s>0:force((q[0]+22*ux,q[1]+22*uy),(105*ux,105*uy),yellow,24,s) if j=='read' else force((q[0]+135*ux,q[1]+135*uy),(-115*ux,-115*uy),ice,24,s)
        heading(*(('CHECK EACH EDGE',yellow) if j=='read' else ('PULL AGAINST THE EDGE',ice)))
OVER['side']=side
# Seconds of each whoosh and tap, from the shot that causes it: (word index, delay).
SOUND={}
SOUND['side']=([at(0,.02),at(6,.02),at(10,.1),at(22,.05),at(40),at(62,.1),at(79)],[at(16,.02),at(20,.02),at(31,.1),at(35,.02),at(47,.05),at(56,.02),at(66,.02),at(82,.42),*(at(87,.18*n) for n in range(5)),at(93,.02)])
def toes(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    d=p['d'];glove=p['right'];first=next(r for r in frames if r['view']==j);tip=(pt['t0'],pt['t1']);arch=(pt['a0'],pt['a1']);heel=pt['heel']
    def bar(ab,c):
        for w,col in ((30,ink),(18,c)):d.line([tuple(q) for q in ab],fill=col,width=w)
    def dash(q,r,c,n=9):
        for w,col in ((15,ink),(8,c)):
            for k in range(n):d.line([(q[0]+(r[0]-q[0])*(k+e)/n,q[1]+(r[1]-q[1])*(k+e)/n) for e in (.15,.70)],fill=col,width=w)
    def off(q,dx,dy):return (q[0]+dx,q[1]+dy)
    if j in('middle','arch'):bar(arch,red);heading('MIDDLE OF THE FOOT' if j=='middle' else 'ARCH ON THE HOLD',red)
    if j in('next','gap'):
        k=62 if j=='next' else 125;g=pt['g'];m=math.hypot(g[0]-glove[0],g[1]-glove[1]);q=off(glove,(g[0]-glove[0])*k/m,(g[1]-glove[1])*k/m)
        dash(q,g,yellow,2 if j=='next' else 4)
        if j=='gap':heading('OUT OF REACH',yellow)
    if j=='noturn':bar(arch,red);arrow(off(tip[0],-30,-60),off(tip[0],-190,-130),ivory);cross(off(tip[0],-110,-95),44,red);heading("FOOT CAN'T TURN",red)
    if j=='norise':bar(arch,red);arrow(off(heel,95,30),off(heel,95,-150),ivory);cross(off(heel,95,-60),44,red);heading("HEEL CAN'T RISE",red)
    if j=='place':bar(tip,ice);heading('TIP ON THE HOLD',ice)
    if j=='bigtoe':bar(tip,ice);heading('UNDER THE BIG TOE',ice)
    if j=='pivot':
        q=[tuple(pt['h%d'%k]) for k in range(5)];bar(tip,ice)
        for w,col in ((13,ink),(7,ice)):d.line(q,fill=col,width=w,joint='curve')
        arrow(q[3],q[4],ice);heading('FOOT PIVOTS',ice)
    if j=='hips':heading('HIPS TURN IN',ice)
    if j=='heel':bar(tip,ice);h=first['points']['heel'];arrow(off(h,110,20),off(h,110,-230),ice);heading('HEEL UP',ice)
    if j=='grow':
        g=first['right'];dash(off(g,40,0),off(g,230,0),yellow,4)
        if g[1]-glove[1]>45:arrow(off(g,135,0),(g[0]+135,glove[1]),ice)
        heading('MORE REACH',ice)
    if j=='take':heading('MORE REACH',ice)
    if j in('watch','set'):
        if j=='watch':dash(pt['eye'],tip[0],yellow,11)
        else:bar(tip,ice)
        heading('WATCH YOUR TOE',yellow)
    if j=='stand':heading('STAND UP',ice)
    if j=='updown':
        up=(t-at(94,.08))/.92%1>=.5;bar(tip,ice);z=min(q['points']['heel'][1] for q in frames if q['view']==j);b=max(q['points']['heel'][1] for q in frames if q['view']==j);q=((1000,b),(1000,z))
        arrow(*(q if up else q[::-1]),ice);heading('HEEL MOVES FREELY',ice)
    if j=='right':heading('TOE, NOT ARCH',ice)
OVER['toes']=toes
SOUND['toes']=([at(0,.02),at(35,.02),at(54,-.1),at(66,-.05),at(77,.1),at(87,.0)],[at(7),at(16),at(22),at(28),at(33),at(43),at(49),at(62),at(76,.08),at(84),at(94),at(96),at(102)])
def hip(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    d=p['d'];right=p['right'];left=p['hand'];q={k:tuple(v) for k,v in pt.items()}
    def stroke(pts,c,w=8):
        for k,col in ((w+7,ink),(w,c)):d.line([tuple(v) for v in pts],fill=col,width=k,joint='curve')
    def dot(v,c,r=15):
        for k,col in ((r+4,ink),(r,c)):d.ellipse((v[0]-k,v[1]-k,v[0]+k,v[1]+k),fill=col)
    def dash(u,v,c):
        n=max(1,round(math.dist(u,v)/38))
        for k in range(n):stroke([(u[0]+(v[0]-u[0])*(k+e)/n,u[1]+(v[1]-u[1])*(k+e)/n) for e in (0,.5)],c)
    def bar(u,v,c):stroke([u,v],c);dot(u,c);dot(v,c)
    def far(u,v):return math.dist(u,v)>70
    if j=='short' and t>=at(10):
        u=(right[0],right[1]-82);v=q['under'];m=((u[0]+v[0])/2,(u[1]+v[1])/2);arrow(m,u,red);arrow(m,v,red);heading('A FEW INCHES SHORT',red)
    if j=='hips':bar(q['h0'],q['h1'],red);heading('LOOK AT THE HIPS',yellow)
    if j=='face':u=((q['tl'][0]+q['tr'][0])/2,(q['tl'][1]+q['tr'][1])/2);arrow(u,(u[0]+205,u[1]+15),red);heading('HIPS FACE THE WALL',red)
    if j=='far':bar(q['sr'],q['sw'],red);heading('SHOULDER TOO FAR',red)
    if j=='right':arrow((right[0]+130,right[1]-190),(right[0]+38,right[1]-62),ice);heading('RIGHT HAND',ice)
    if j=='turn':
        if far(q['tr'],q['t1']):arrow(q['tr'],q['t1'],ice)
        bar(q['h0'],q['h1'],ice);heading('RIGHT HIP IN',ice)
    if j=='toes':
        for k,f in (('L','fl'),('R','fr')):
            arc=[q[f'h{k}{n}'] for n in range(9)];stroke(arc,ice);arrow(arc[-2],arc[-1],ice);dot(q[f],yellow)
        heading('PIVOT ON YOUR TOES',ice)
    if j=='knees':
        for u,v in (('u0','kl'),('v0','kr')):
            if far(q[u],q[v]):arrow(q[u],q[v],ice)
            dot(q[v],ice)
        heading('KNEES TURN TOO',ice)
    if j=='closer':
        dot(q['s0'],red);dash(q['sr'],q['under'],ice)
        if far(q['s0'],q['sr']):arrow(q['s0'],q['sr'],ice)
        dot(q['sr'],ice);heading('SHOULDER CLOSER',ice)
    if j=='straight':bar(q['sl'],left,ice);heading('LEFT ARM STRAIGHT',ice)
    if j=='again':heading('REACH AGAIN',ice)
    if j=='same':
        for k,dx,dy in (('hl',-100,-110),('g',130,-70),('fl',-150,-20),('fr',150,-20)):
            v=q[k];arrow((v[0]+dx,v[1]+dy),(v[0]+dx*.4,v[1]+dy*.4),yellow)
        heading('SAME HOLDS',yellow)
    if j=='longer':
        u=q['old'];v=u[1]-14-(u[1]-14-q['g'][1])*min(1,.3+a/.5);stroke([(u[0]+60,u[1]),(u[0]+270,u[1])],red);arrow((u[0]+215,u[1]-14),(u[0]+215,v),ice);heading('LONGER REACH',ice)
    if j=='steep':dash(q['base'],q['plumb'],ivory);stroke([q['base'],q['lean']],yellow);heading('STEEP WALL',yellow)
    if j=='bent':
        for k,g in (('l',left),('r',right)):stroke([q['s'+k],q['e'+k],g],red,12)
        heading('BENT ARMS TIRE',red)
    if j=='rest':bar(q['sl'],left,ice);heading('STRAIGHT ARM',ice)
OVER['hip']=hip
SOUND['hip']=([at(10,-.1),at(33),at(38,.1),at(45,.1),at(57),at(71),at(80,-.1)],[at(7,.02),at(10,.05),at(19),at(27),at(37,.1),at(48),at(51),at(65),at(72,.35),at(77),at(82),at(87),at(91),at(94,.02)])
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
