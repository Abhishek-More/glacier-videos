"""python finish.py <take> proof|encode   Captions, headings, sparkles and sound. Titles and overlay points come from tracks.json."""
from pathlib import Path
from functools import lru_cache
import json,sys,math,subprocess,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont
kind=sys.argv[1];proof='proof' in sys.argv;ROOT=Path(__file__).resolve().parent;out=ROOT/kind
load=lambda n:json.loads((out/(n+'.json')).read_text())
sys.path.insert(0,str(ROOT.parents[1]/'blender'))
from frames import write_frames
meta=load('words');words=meta['words'];rows={r['frame']:r for r in load('tracks')};script=load('script');fps=24;N=math.ceil((meta['duration']+.65)*fps)
assert ' '.join(w['text'] for w in words)==' '.join(b['narration'] for b in script['beats'])
assert proof or list(rows)==list(range(1,N+1))
endpoints=[];size=0  # Up to three words, never across a pause.
for i,w in enumerate(words,1):
    size+=1
    if size==3 or w['text'][-1] in '.,?!' or i==len(words):endpoints.append(i);size=0
(out/'phrases.json').write_text(json.dumps([b-a for a,b in zip([0]+endpoints,endpoints)]))
ink='#1b0d26';peach='#ffb59e';yellow='#ffe183'
@lru_cache(None)
def face(size):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=8)
@lru_cache(None)
def line(a,b,now):
    text=' '.join(w['text'] for w in words[a:b]);font=face(min(75,int(75*740/face(75).getlength(text))));x=(1040-font.getlength(text))/2
    strip=Image.new('RGBA',(1080,122));d=ImageDraw.Draw(strip)
    for k in range(a,b):
        d.text((x,84),words[k]['text'],font=font,anchor='ls',fill=yellow if k==now else 'white',stroke_width=6,stroke_fill=ink);x+=font.getlength(words[k]['text']+' ')
    assert x<1050;return strip
def stamp(t):
    ms=round(t*1000);return '00:00:%02d,%03d'%(ms//1000,ms%1000)
with (out/'captions.srt').open('w') as srt:
    for j,(a,b) in enumerate(zip([0]+endpoints,endpoints),1):
        end=words[b]['start'] if b<len(words) else words[b-1]['end']+.22
        print(j,stamp(words[a]['start'])+' --> '+stamp(end),' '.join(w['text'] for w in words[a:b]),'',sep='\n',file=srt)
shade=Image.new('RGBA',(1,1920));shade.putdata([(24,10,34,round(215*max(0,1-y/470,(y-1360)/560)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920));d=ImageDraw.Draw(shade)
for x in (73,94):d.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=peach)
d.text((137,134),'GLOW THEORY',font=face(35),anchor='lm',fill='#FFFBF1')
def draw(i):
    t=i/fps;p=rows[i+1];j=p['shot'];a=i/fps-p['cut']/fps;pts=p['points']
    with Image.open(out/'frames'/f'shot_{i+1:04}.png') as png:im=png.convert('RGB').resize((1080,1920)) if proof else png.convert('RGB')
    d=ImageDraw.Draw(im)
    def ring(q,r,c):
        r+=round(14*max(0,1-a*4)**2)
        for col,w in ((ink,14),(c,8)):
            k=r+w//2;d.ellipse((q[0]-k,q[1]-k,q[0]+k,q[1]+k),outline=col,width=w)
    def sparkle(q,r,c='#fff6d6'):
        for grow,col in ((9,ink),(0,c)):
            R=r+grow*1.6;s=r*.20+grow*.75;d.polygon([(q[0]+(R if k%2==0 else s)*math.sin(k*math.pi/4),q[1]-(R if k%2==0 else s)*math.cos(k*math.pi/4)) for k in range(8)],fill=col)
    if j=='damp' or j=='stop' and a>1:
        ring(pts['cheek'],74,p['color'])
    if kind=='seven' and j=='clear' and a>.12:  # The arm passed.
        k=min(1,(a-.12)*7)*(1+.25*max(0,1-(a-.12)*5));x,y=pts['arm'][0]-30,pts['arm'][1]-170;tick=[(x-86*k,y+3*k),(x-22*k,y+64*k),(x+97*k,y-78*k)]
        for col,w in ((ink,66),('#7dea7a',40)):
            w=round(w*k);d.line(tick,fill=col,width=w,joint='curve')
            for q in (tick[0],tick[2]):d.ellipse((q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2),fill=col)
    if kind=='seven' and j=='face':
        for n,(dx,dy) in enumerate(((0,0),(-300,-70),(20,150))):
            r=(44-8*n)*min(1,max(0,a-.35-.12*n)*6)*(1+.22*math.sin(7*a+2*n))
            if r>4:sparkle((pts['glow'][0]+dx,pts['glow'][1]+dy),r)
    if j=='soft':
        for n,(k,q) in enumerate(sorted(pts.items())):
            r=(46-9*n)*min(1,max(0,a-.12*n)*6)*(1+.22*math.sin(7*a+2*n))
            if r>4:sparkle(q,r)
    if kind=='pop':
        if j=='scar' and a>.35 or j=='another' and a>.34:a-=.34;ring(*((pts['scar'],92) if j=='scar' else (pts['dot'],66)),p['color']);a+=.34
        if j=='hurts':
            q=pts['ow'];w=(a/.45)%1
            for k in range(5):
                e=math.radians(-62+31*k);r0,r1=165+34*w,165+34*w+66*math.sin(math.pi*min(1,w+.12))
                for c,z in ((ink,30),('#ffe183',16)):d.line([(q[0]+r0*math.cos(e),q[1]+r0*math.sin(e)),(q[0]+r1*math.cos(e),q[1]+r1*math.sin(e))],fill=c,width=z)
        if j=='look':
            for n,(k,q) in enumerate(sorted(pts.items())):
                r=(50-8*n)*min(1,max(0,a-.10*n)*7)*(1+.22*math.sin(8*a+2*n))
                if r>4:sparkle(q,r)
    if kind=='lips':
        if j=='eleven':  # Counts the used balms as each one hops.
            step=(words[8]['start']-words[5]['start'])/11.5;n=min(11,int(a/step)+1);d.text(pts['count'],str(n),font=face(round(190*(1+.22*max(0,1-(a-(n-1)*step)*9)**2))),anchor='mm',fill=yellow,stroke_width=14,stroke_fill=ink)
        if j=='calm':
            for n,(k,q) in enumerate(sorted(pts.items())):
                r=(50-8*n)*min(1,max(0,a-.12*n)*7)*(1+.22*math.sin(8*a+2*n))
                if r>4:sparkle(q,r)
    if kind=='sun':
        def tag(q,body,c,size=58):d.text((q[0],q[1]),body,font=face(round(size*(1+.22*max(0,1-a*6)**2))),anchor='mm',fill=c,stroke_width=8,stroke_fill=ink)
        if j=='half':tag((pts['used'][0]+20,pts['used'][1]+130),'YOU USE','#ff9a9a');tag((pts['need'][0]-20,pts['need'][1]+130),'YOU NEED','#8fe9e0')
        if j=='rub' and a>.45:tag((pts['clock'][0],pts['clock'][1]+195),'+15 MIN',yellow)
        if j=='two' and a>.2:tag((pts['clock'][0],pts['clock'][1]+330),'+2 HOURS',yellow,68)
        if j=='covered':
            for n,(k,q) in enumerate(sorted(pts.items())):
                r=(50-8*n)*min(1,max(0,a-.12*n)*6)*(1+.22*math.sin(7*a+2*n))
                if r>4:sparkle(q,r)
    if kind=='shave':
        if 'arrow' in pts:  # Red goes up, green goes down.
            up=j in('up','against','going');k=min(1,.55+a*5)*(1+.05*math.sin(9*a));x,y=pts['arrow'];g=-1 if up else 1;y+=g*22*math.sin(7*a)
            for grow,col in ((13,ink),(0,'#ff5a5a' if up else '#7dea7a')):
                d.polygon([(x+k*(dx*(1+grow/62)),y+g*k*(dy+(grow*1.5 if dy==150 else -grow if dy==-150 else -grow if abs(dx)==76 else 0))) for dx,dy in ((-27,-150),(27,-150),(27,40),(76,40),(0,150),(-76,40),(-27,40))],fill=col)
        if j=='smooth':
            for n,(k,q) in enumerate(sorted(pts.items())):
                r=(54-8*n)*min(1,max(0,a-.12*n)*7)*(1+.22*math.sin(8*a+2*n))
                if r>4:sparkle(q,r)
    if kind=='scrub' and 'x' in pts and a>.08:  # Crossed out, one stroke then the other.
        x,y=pts['x'];R=235 if j=='dont' else 165;since=a-.27*(j=='dont')
        for n,g in enumerate((1,-1)):
            k=min(1,max(0,since-.08-.10*n)*8)
            if k>0:
                for w,c in ((46,ink),(28,'#ff4a4a')):
                    q0,q1=(x-g*R,y-R*.72),(x-g*R+2*g*R*k,y-R*.72+1.44*R*k);d.line([q0,q1],fill=c,width=w)
                    for q in (q0,q1):d.ellipse((q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2),fill=c)
    if kind=='paste':
        if 'mark' in pts and a>.18:  # A tick for the right match, a cross for the wrong one.
            k=min(1,(a-.18)*8);x,y=pts['mark'];good=j!='harsh';lines=[[(x-46,y+2),(x-12,y+34),(x+50,y-42)]] if good else [[(x-40,y-40),(x+40,y+40)],[(x+40,y-40),(x-40,y+40)]]
            for col,w in ((ink,44),('#7dea7a' if good else '#ff4a4a',26)):
                w=round(w*k)
                for run in lines:
                    d.line(run,fill=col,width=w,joint='curve')
                    for q in (run[0],run[-1]):d.ellipse((q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2),fill=col)
        if j=='before':
            for n,c in (('before','white'),('after','#ff9a9a')):d.text((pts[n][0],pts[n][1]-400),n.upper(),font=face(round(70*(1+.18*max(0,1-a*6)**2))),anchor='mm',fill=c,stroke_width=9,stroke_fill=ink)
        if j in ('teeth','work'):
            for n,k in enumerate('abc'):
                r=((36 if j=='teeth' else 50)-7*n)*min(1,max(0,a-.12*n)*7)*(1+.22*math.sin(8*a+2*n))
                if r>4:sparkle(pts[k],r)
    if kind=='hands':
        def tag(q,body,c,size,since):
            if since>0:d.text(q,body,font=face(round(size*(1+.22*max(0,1-since*6)**2))),anchor='mm',fill=c,stroke_width=14 if size>150 else 9,stroke_fill=ink)
        if j=='five':  # Counts each press of a pump.
            n=min(5,int((a-.06)/.21)+1) if a>=.06 else 0
            if n:tag(pts['count'],str(n),yellow,230,a-.06-.21*(n-1)+.001)
        if j=='thick':tag(pts['thin'],'THIN','#ff9a9a',100,a);tag(pts['thick'],'THICK','#8fe9e0',100,a-.16)
        if j=='more':  # Drops of water for moisture: one over the lotion, three over each tub.
            for k,at in(('one',((0,0),)),('two',((0,-78),(-46,0),(46,0))),('three',((0,-78),(-46,0),(46,0)))):
                for n,(dx,dy) in enumerate(at):
                    since=a-{'one':.12,'two':.46,'three':.58}[k]-.11*(len(at)-1-n);z=(1+.35*max(0,1-since*5)**2)*(1+.03*math.sin(6*a+2*n+dx))
                    if since<=0:continue
                    x,y=pts[k][0]+dx,pts[k][1]+dy
                    for g,c in((9,ink),(0,'#6cc6f5')):r=(30*z+g);d.ellipse((x-r,y-r,x+r,y+r),fill=c);d.polygon([(x-r*.94,y-r*.34),(x,y-62*z-g*1.9),(x+r*.94,y-r*.34)],fill=c)
                    d.ellipse((x-16*z,y-4*z,x-5*z,y+13*z),fill='white')
        if j=='heal':
            for n,(k,q) in enumerate(sorted(pts.items())):
                r=(56-7*n)*min(1,max(0,a-.12*n)*7)*(1+.22*math.sin(8*a+2*n))
                if r>4:sparkle(q,r)
    if kind=='mole':
        def say(q,body,c,size,since=9):d.text(q,body,font=face(round(size*(1+.20*max(0,1-since*6)**2))),anchor='mm',fill=c,stroke_width=16 if size>200 else 8,stroke_fill=ink)
        def bar(q,r,c,cap=0,w=8):  # A straight line, or a width with an end stop on each side.
            e=math.atan2(r[1]-q[1],r[0]-q[0]);x,y=-math.sin(e)*cap,math.cos(e)*cap
            for g,col in ((6,ink),(0,c)):
                for m,n in ((q,r),*(((v[0]-x,v[1]-y),(v[0]+x,v[1]+y)) for v in (q,r) if cap)):
                    d.line([m,n],fill=col,width=w+2*g)
                    for v in (m,n):h=w/2+g;d.ellipse((v[0]-h,v[1]-h,v[0]+h,v[1]+h),fill=col)
        def arrow(q,deg,c,reach=170):  # The point is at q and the tail lies in the direction deg.
            e=math.radians(deg);u,v=(math.cos(e),-math.sin(e)),(math.sin(e),math.cos(e));off=12+9*math.sin(8*a)
            for g,col in ((8,ink),(0,c)):d.polygon([(q[0]+u[0]*(off+s)+v[0]*h,q[1]+u[1]*(off+s)+v[1]*h) for s,h in ((-1.9*g,0),(62+g,-44-1.7*g),(62+g,-15-g),(reach+g,-15-g),(reach+g,15+g),(62+g,15+g),(62+g,44+1.7*g))],fill=col)
        for c,k,end,col in (('A',25,38,'#ffd84d'),('B',38,48,'#4fe0d2'),('C',48,59,'#ffb59e'),('D',59,75,'#8fd0ff'),('E',75,86,'#c9b2ff')):
            if words[k]['start']<=t+.5/fps and t+.5/fps<words[end]['start']:
                since=t-words[k]['start'];s=min(1,max(0,(since-.95)/.25));say((895+15*s,460-20*s),c,col,round((300 if j=='evolve' else 350)*(1-s)+240*s),since)
        if j=='edge':
            for n,(k,deg) in enumerate((('n1',124),('n2',186),('n3',240))):
                if a>.12+.17*n:arrow(pts[k],deg,'#4fe0d2',150)
        if j=='blurry':arrow(pts['soft'],-35,'#4fe0d2',190)
        if j=='shade':
            for n,(k,x,y,dx,dy) in enumerate((('tan',925,700,-78,-6),('brown',815,1185,-30,-42),('black',185,1185,30,-42))):
                if a>.10+.36*n:bar((x+dx,y+dy),pts[k],'#ffffff');say((x,y),k.upper(),'#ffffff',66,a-.10-.36*n)
        if j in ('d','eraser','smaller'):
            y=pts['top'][1]-34;k=1 if j!='d' else min(1,max(.02,(a-.72)/.35));l,r=pts['l'][0],pts['r'][0];m=(l+r)/2
            if j!='d' or a>.72:bar((m+(l-m)*k,y),(m+(r-m)*k,y),'#ffd84d',24)
            if j!='d' and (j=='smaller' or a>.42):
                for q in (pts['e0'],pts['e1']):
                    for s in range(24):
                        y0=q[1]-14-36*s
                        if y0-22>y+34:d.line([(q[0],y0),(q[0],y0-22)],fill=ink,width=18);d.line([(q[0],y0-4),(q[0],y0-18)],fill='#ff8fa8',width=10)
                say((pts['e1'][0]+170,pts['e1'][1]+85),'ABOUT\n6 MM','#ffb3c4',50,a-.42 if j=='eraser' else 9)
        if j=='change':
            for k,w in ((82,'SIZE'),(83,'SHAPE'),(85,'COLOR')):
                if words[k]['start']<=t+.5/fps and not (k<85 and words[k+1 if k==82 else 85]['start']<=t+.5/fps):say(pts['tag'],w,'#c9b2ff',92,t-words[k]['start'])
        if j=='itch':
            x,y=pts['itch'];g=.5+.5*math.sin(15*a)
            for e in (-85,-45,-5):
                e=math.radians(e);r0,r1=72+10*g,118+22*g;bar((x+r0*math.cos(e),y-r0*math.sin(e)),(x+r1*math.cos(e),y-r1*math.sin(e)),'#ffb59e',0,10)
    if kind=='puffy':
        def arrow(q,deg,c,reach=170):  # The point is at q and the tail lies in the direction deg.
            e=math.radians(deg);u,v=(math.cos(e),-math.sin(e)),(math.sin(e),math.cos(e));off=10+12*math.sin(8*a)
            for g,col in ((9,ink),(0,c)):d.polygon([(q[0]+u[0]*(off+s)+v[0]*h,q[1]+u[1]*(off+s)+v[1]*h) for s,h in ((-1.9*g,0),(70+g,-50-1.7*g),(70+g,-18-g),(reach+g,-18-g),(reach+g,18+g),(70+g,18+g),(70+g,50+1.7*g))],fill=col)
        if j=='bags' and a>.15:arrow((pts['bag'][0]+45,pts['bag'][1]+75),-58,'#ff7b7b',230)
        if j in ('flat','pillow') and a>.05:  # The same line, level and then raised.
            c='#ff7b7b' if j=='flat' else '#7dea7a';k=min(1,max(0,a-.05)*6);x,y=pts['hip'];q=(x+(pts['head'][0]-x)*k,y+(pts['head'][1]-y)*k)
            for w,col in ((34,ink),(18,c)):
                d.line([(x,y),q],fill=col,width=w)
                for m in ((x,y),q):d.ellipse((m[0]-w/2,m[1]-w/2,m[0]+w/2,m[1]+w/2),fill=col)
        if j in ('collect','higher') and a>.10:  # Red up to the eyes, green down and away.
            for k in ('left','right'):arrow((pts[k][0],pts[k][1]+(-95 if j=='collect' else 95)),-90 if j=='collect' else 90,'#ff7b7b' if j=='collect' else '#7dea7a')
        if j=='sit' and a>.10:arrow((pts['up'][0],pts['up'][1]-120),-90,'#7dea7a',240)
        if j=='settled':
            for n,(k,q) in enumerate(sorted(pts.items())):
                r=(52-8*n)*min(1,max(0,a-.12*n)*7)*(1+.22*math.sin(8*a+2*n))
                if r>4:sparkle(q,r)
    im.paste(shade,mask=shade);d=ImageDraw.Draw(im);title=p['title'];pop=1+.10*max(0,1-a*6)**2
    d.text((732,134),title,font=face(round(min(65,520*72/face(72).getlength(title))*pop)),anchor='mm',fill=p['color'],stroke_width=7,stroke_fill=ink)
    if kind=='order':  # Step numbers and layer names, coloured like the product.
        steps=sum(n.isdigit() for n in pts);hue=lambda n:next((c for k,c in (('1TREATMENT','#c9adff'),('2MOISTURIZER','#a9d8ff'),('3SUNSCREEN','#ffe183'),('4MAKEUP','#ff9db8')) if n.split('\n')[0] in k),'white')
        for n,q in pts.items():
            big=(290 if steps==1 else 120) if n.isdigit() else 54;d.text(q,n,font=face(round(big*(1+.16*max(0,1-a*6)**2))),anchor='mm',align='center',fill=hue(n),stroke_width=16 if big>200 else 9,stroke_fill=ink)
    now=max(a for a,w in enumerate(words) if w['start']<=t);g=next(a for a,b in enumerate(endpoints) if b>now)
    if t<words[now]['end']+.43 or now==len(words)-1:bar=line(endpoints[g-1] if g else 0,endpoints[g],now);im.paste(bar,(0,1256),bar)
    return im
def mix():
    rate=24000;audio=np.zeros(N*rate//fps);rng=np.random.default_rng(618);cuts={}
    for r in rows.values():cuts.setdefault(r['shot'],(r['frame']-1)/fps)
    with wave.open(str(out/'voice.wav')) as v:
        assert v.getparams()[:3]==(1,2,rate);x=np.frombuffer(v.readframes(v.getnframes()),dtype='<i2')/32768;audio[:len(x)]=x
    def add(at,y):
        a=round(at*rate);n=min(len(y),len(audio)-a);audio[a:a+n]+=y[:n]
    def tone(at,pitch,amp,decay=16,slide=0):
        t=np.arange(round(.5*rate))/rate;f=pitch*(1+slide*t);z=2*np.pi*np.cumsum(f)/rate;add(at,amp*(np.sin(z)+.25*np.sin(2*z))*np.exp(-decay*t)*np.minimum(1,t*400))
    def hush(at,length,amp,soft=14):
        n=round(length*rate);noise=np.convolve(rng.normal(size=n),np.ones(soft)/soft**.5,'same');add(at,amp*noise*np.sin(np.pi*np.arange(n)/n)**2)
    for k in list(cuts.values())[1:]:hush(max(0,k-.12),.3,.012)
    for name,delay,play in SOUND[kind]:play(cuts[name]+delay,tone,hush)
    with wave.open(str(out/'mix.wav'),'wb') as dst:dst.setparams((1,2,rate,0,'NONE',''));dst.writeframes((audio.clip(-1,1)*32767).astype('<i2').tobytes())
# (shot, seconds after its cut, sound)
ding=lambda p,a=.05:lambda at,tone,hush:(tone(at,p,a,9),tone(at,p*1.5,a*.5,11))
plip=lambda p,a=.07:lambda at,tone,hush:tone(at,p,a,26,3.2)
rubs=lambda n,gap,a=.035:lambda at,tone,hush:[hush(at+k*gap,gap*1.1,a,5) for k in range(n)]
spoken=len(words);words+=[words[-1]]*99  # Every take's sounds are built below, some timed by a word that a shorter script does not reach.
SOUND={'damp':[('hook',.02,ding(880)),('lake',.1,rubs(7,.27,.012)),('fine',.02,plip(300)),('late',.30,ding(523)),('wash',0,rubs(5,.2,.05)),('rub',0,rubs(9,.125,.05)),
    ('watch',.05,rubs(10,.12,.008)),('soup',.05,ding(660,.035)),*[('leave',.1+.42*k,plip(420+60*k)) for k in range(6)],('layer',.1,rubs(1,1.2,.05)),
    *[('give',.12+.2*k,plip(560+90*k)) for k in range(3)],('pat',.12,rubs(1,.2,.05)),('stop',.1,rubs(1,.2,.05)),*[('not',.05+.09*k,plip(500+70*(k%4),.04)) for k in range(9)],
    ('damp',.03,ding(784)),('on',.2,rubs(4,.24,.035)),*[('soft',.05+.12*k,ding(1046*2**(k/6),.03)) for k in range(4)],('end',.36,plip(260)),('follow',.05,ding(784))]}
SOUND['seven']=[*[('hook',.03+.22*k,plip(420+45*k,.03)) for k in range(6)],('night',0,rubs(6,.2,.04)),('see',.35,plip(300)),('mad',0,rubs(6,.17,.05)),('lineup',.02,ding(392,.05)),
    ('quiet',.55,plip(240,.05)),('quiet',1.15,plip(220,.05)),*[('pile',.01+.165*k,plip(230+30*k,.08)) for k in range(7)],('itch',0,rubs(10,.13,.05)),('three',.1,rubs(1,.55,.07)),('three',.66,ding(660,.04)),
    ('wash',.03,ding(659)),('moist',.03,ding(784)),('block',.03,ding(988)),('calm',.05,rubs(1,1.1,.03)),('add',.30,plip(420)),('add',.52,plip(520)),('test',.28,plip(760)),*[('week',.02+.145*k,plip(480+40*k,.05)) for k in range(7)],
    ('clear',.12,ding(1046)),('face',.05,rubs(4,.24,.03)),*[('face',.36+.12*k,ding(1046*2**(k/6),.025)) for k in range(3)],*[('again',.06+.085*k,plip(300-14*k,.05)) for k in range(8)],
    ('stare',.45,plip(260)),('busted',.02,ding(330,.06)),('follow',.05,ding(784))]
SOUND['pop']=[('hook',.02,plip(240)),('hook',.1,rubs(8,.22,.022)),('squeeze',0,rubs(7,.125,.045)),('money',.02,ding(988)),('proud',.05,rubs(6,.2,.03)),('didnt',.20,plip(300)),
    *[('push',.05+.36*k,plip(420-35*k)) for k in range(4)],*[('deeper',.12+.36*k,plip(270-22*k)) for k in range(4)],('bigger',.05,lambda at,tone,hush:tone(at,150,.09,5,1.6)),('angrier',0,rubs(9,.1,.03)),
    ('scar',.34,ding(392)),('off',.30,rubs(1,.45,.05)),*[('hurts',.45*k,plip(200)) for k in range(2)],('ice',.28,ding(1175,.04)),('wrap',.34,plip(620)),('wrap',.62,rubs(1,.4,.05)),('treat',.22,plip(360)),
    *[('weeks',.08*k,plip(900 if k%2 else 760,.022)) for k in range(18)],*[('look',.05+.12*k,ding(1046*2**(k/6),.03)) for k in range(4)],('notouch',.05,rubs(1,.3,.04)),('another',.22,plip(300)),('follow',.05,ding(784))]
SOUND['sun']=[('hook',.02,ding(880)),('hook',.1,rubs(12,.2,.012)),*[('day',.08+.185*k,rubs(1,.12,.05)) for k in range(6)],('sun',.05,ding(659)),('sun',.2,ding(988,.03)),('thanks',.05,plip(520)),('thanks',.55,plip(240)),
    ('half',.02,plip(420)),('half',1.1,plip(620)),('less',.2,plip(260)),('number',.05,ding(784)),('number',.35,plip(500)),('isnt',.05,rubs(3,.24,.03)),('isnt',.92,ding(415)),('face',.05,plip(560)),
    *[('spoon',.05+.17*k,plip(300+45*k,.045)) for k in range(8)],('spoon',1.42,ding(1046)),('rub',0,rubs(9,.125,.045)),*[('rub',.45+.1*k,plip(900,.025)) for k in range(5)],('out',.05,ding(784)),
    ('more',0,rubs(7,.125,.045)),*[('two',.08+.07*k,plip(900+30*(k%2),.03)) for k in range(8)],('there',.05,ding(784)),*[('covered',.05+.12*k,ding(1046*2**(k/6),.03)) for k in range(4)],
    ('hurt',.02,plip(520)),('hurt',.46,ding(440)),('hurt',.85,ding(330)),('hurt',1.3,plip(700,.04)),('follow',.05,ding(784))]
SOUND['lips']=[('hook',0,rubs(5,.24,.04)),*[('eleven',.01+.133*k,plip(300+34*k,.05)) for k in range(11)],('still',.35,plip(280)),('paint',.10,rubs(4,.16,.045)),('tingle',0,rubs(4,.24,.03)),*[('tingle',.04+.10*k,ding(1318*2**((5*k%7)/12),.016)) for k in range(9)],
    *[('proud',.03+.13*k,ding(1318*2**((5*k%7)/12),.014)) for k in range(9)],('proud',.10,ding(784,.04)),('isnt',.16,plip(240,.08)),*[('sting',.03+.09*k,plip(900+70*(k%4),.030)) for k in range(10)],('irritate',0,rubs(10,.12,.03)),('irritate',.02,lambda at,tone,hush:tone(at,170,.08,5,1.2)),
    ('read',.16,rubs(1,.45,.06)),('chapped',.05,rubs(4,.28,.03)),*[('skip',words[k]['start']-words[42]['start']+.02,rubs(1,.20,.10)) for k in (43,44,46)],*[('skip',words[k]['start']-words[42]['start']+.10,plip(260)) for k in (43,44,46)],
    ('boring',.02,rubs(1,.42,.06)),('boring',.26,plip(220,.08)),('jar',words[53]['start']-words[50]['start'],plip(480)),*[('day',(words[63]['start']-words[55]['start'])/3*(k+.30),plip(420+60*k)) for k in range(3)],*[('day',.09*k,plip(900 if k%2 else 760,.020)) for k in range(16)],
    ('bed',.05,ding(392,.05)),('bed',.34,plip(420)),*[('notingle',.38*k,plip(620,.04)) for k in (1,2)],*[('fun',.33*k,plip(600,.04)) for k in range(4)],*[('heal',.13*k,plip(520+50*k,.045)) for k in range(6)],*[('calm',.05+.12*k,ding(1046*2**(k/6),.03)) for k in range(4)],('follow',.05,ding(784))]
SOUND['shave']=[('hook',.02,ding(392)),('hook',.45,plip(300)),('now',.05,plip(260)),('twin',.03,ding(660)),('twin',.38,plip(280)),('up',0,rubs(4,.19,.06)),('closer',.05,rubs(6,.2,.03)),
    ('against',0,rubs(7,.19,.06)),('going',0,rubs(5,.19,.07)),*[('bumps',.03+.075*k,plip(300+45*k,.07)) for k in range(8)],('burn',.02,ding(330,.05)),('burn',.05,rubs(8,.125,.03)),
    ('water',0,rubs(9,.16,.045)),*[('water',.1+.2*k,plip(620+80*(k%3),.035)) for k in range(6)],*[('soft',.08+.19*k,plip(700-55*k,.05)) for k in range(6)],('foam',0,rubs(1,1.0,.07)),('foam',1.0,plip(520)),
    ('down',0,rubs(1,.65,.07)),('grows',0,rubs(1,.9,.06)),('grows',.85,ding(1046,.03)),('rinse',0,rubs(6,.125,.055)),*[('rinse',.05+.12*k,plip(760+60*(k%3),.03)) for k in range(5)],('swipe',0,rubs(1,.6,.07)),
    ('blade',.10,plip(300)),('blade',.46,ding(1175)),*[('seven',d,plip(p)) for d,p in ((.17,460),(.38,540),(.52,640))],('seven',.54,ding(880,.03)),('old',.03,ding(262,.06)),('vote',.10,rubs(1,.2,.05)),('vote',.31,ding(784)),
    *[('smooth',.05+.12*k,ding(1046*2**(k/6),.03)) for k in range(4)],('jealous',.25,plip(300)),('back',.05,plip(240)),('back',.35,plip(210)),('follow',.05,ding(784))]
SOUND['order']=[('hook',.02,ding(392)),*[('hook',.30+.45*k,plip(420-30*k,.03)) for k in range(3)],*[('drop',.30+.36*k,plip(620+50*k)) for k in range(3)],('ontop',.26,plip(300)),*[('mixed',.12+.24*k,plip(380+50*k,.05)) for k in range(5)],('compare',.05,ding(523,.04)),*[('compare',.25+.22*k,plip(560-40*k,.04)) for k in range(4)],
    ('wash',0,rubs(5,.2,.045)),('cleanser',0,rubs(5,.22,.035)),('cleanser',.03,ding(659,.04)),*[('pat',.12+.40*k,rubs(1,.18,.05)) for k in range(3)],('pick',.03,ding(659)),*[('apply',.18+.34*k,plip(620+60*k)) for k in range(3)],*[('direct',.32+.12*k,plip(520-30*k,.045)) for k in range(4)],
    ('cream',.03,ding(784)),('cream',.05,rubs(4,.23,.035)),('after',.02,rubs(1,.8,.05)),('morning',.05,ding(988,.04)),('spf',.03,ding(880)),*[('spf',.08+.11*k,plip(560+50*k,.035)) for k in range(4)],('spf',.60,rubs(3,.25,.03)),('makeup',.03,ding(988)),*[('last',.14+.34*k,rubs(1,.14,.05)) for k in range(4)],
    *[('lineup',.10+.13*k,ding(659*2**(k/6),.035)) for k in range(4)],('note',.05,rubs(1,.25,.05)),('those',.05,ding(784,.04)),('those',.35,rubs(3,.22,.025)),('follow',.05,ding(784))]
SOUND['scrub']=[('hook',0,rubs(9,.125,.06)),('five',0,rubs(7,.125,.05)),*[('five',.09*k,plip(900 if k%2 else 760,.022)) for k in range(8)],('five',.72,ding(880,.05)),('sore',.05,ding(330,.05)),('sore',.65,plip(260)),
    ('lift',.12,rubs(3,.70,.035)),*[('lift',.35+.24*k,plip(520+50*k,.045)) for k in range(7)],('toomuch',0,rubs(6,.155,.07)),('irritates',0,rubs(3,.155,.07)),('irritates',.45,ding(294,.05)),
    ('light',.10,rubs(1,.55,.025)),('circles',0,rubs(2,.55,.025)),('thirty',0,rubs(1,.55,.025)),*[(n,.13*k,plip(900 if k%2 else 760,.016)) for n,c in (('light',5),('circles',8),('thirty',6)) for k in range(c)],('thirty',words[34]['start']-words[30]['start'],ding(1046,.06)),
    ('rinse',0,rubs(5,.17,.045)),*[('rinse',.08+.18*k,plip(620+80*(k%3),.035)) for k in range(4)],('lukewarm',0,rubs(9,.13,.03)),('lukewarm',.38,ding(784,.045)),('nothot',0,rubs(9,.13,.035)),('nothot',.12,ding(294,.06)),
    ('jar',.05,plip(420)),('jar',.80,rubs(1,.3,.04)),('away',0,rubs(4,.18,.035)),('away',.05,ding(988,.03)),('dry',.0,rubs(1,.4,.025)),*[('dry',.70+.11*k,plip(330+40*(k%3),.03)) for k in range(6)],
    ('dont',.36,ding(294,.06)),('dont',words[59]['start']-words[57]['start'],rubs(1,.45,.06)),('sunburn',.05,ding(392,.045)),('cut',.05,plip(360)),*[('often',.05+.052*k,plip(480+18*k,.025)) for k in range(24)],
    ('toooften',.05,ding(330,.05)),*[('fewer',.06+.052*k,plip(760-20*k,.030)) for k in range(16)],('follow',.05,ding(784))]
SOUND['mole']=[('hook',.02,ding(784)),('cheek',.05,plip(420)),*[('letters',.04+.19*k,plip(420*2**(k/6),.06)) for k in range(5)],('spot',0,rubs(1,.45,.05)),('melanoma',.03,rubs(1,.3,.05)),('serious',.05,ding(440,.04)),
    ('a',words[25]['start']-words[23]['start'],ding(523)),*[('line',.05+.075*k,plip(620,.025)) for k in range(8)],('half',.02,rubs(1,.6,.05)),('match',.05,rubs(1,.5,.06)),('match',.52,plip(360)),
    ('b',0,ding(587)),('b',.05,rubs(1,1.1,.03)),*[('edge',.12+.17*k,plip(480+60*k,.05)) for k in range(3)],('blurry',.05,rubs(1,.7,.04)),('c',0,ding(659)),*[('shade',.10+.36*k,plip(620-90*k,.06)) for k in range(3)],
    ('d',0,ding(740)),('d',.72,rubs(1,.35,.04)),('eraser',0,rubs(1,.4,.05)),('eraser',.40,plip(340)),('smaller',.62,lambda at,tone,hush:tone(at,330,.05,5,1.2)),('evolve',0,ding(784)),*[('evolve',.04+.27*k,plip(440+50*k,.05)) for k in range(4)],
    *[('change',words[k]['start']-words[79]['start'],s) for k in (82,83,85) for s in (rubs(1,.2,.07),plip(500))],*[('notice',.30+.17*k,plip(420*2**(k/6),.045)) for k in range(5)],('itch',0,rubs(5,.21,.04)),('bleed',.03,plip(420)),
    ('doctor',0,rubs(1,.38,.06)),('doctor',.38,ding(784)),('follow',.05,ding(784))]
SOUND['paste']=[('hook',.02,ding(392)),('hook',.12,plip(420,.05)),('hook',.54,plip(460,.05)),*[('crust',.10+.42*k,plip(300-20*k,.06)) for k in range(3)],('crust',.05,rubs(4,.30,.02)),('off',.08,rubs(1,.35,.06)),('off',.14,plip(520)),('redder',.05,ding(294,.06)),('redder',.05,lambda at,tone,hush:tone(at,170,.07,5,1.2)),
    ('tube',.18,plip(420)),('tube',.05,ding(659,.04)),('teeth',0,rubs(8,.12,.05)),('teeth',.10,ding(1046,.05)),('near',.02,plip(320)),('near',.30,plip(280,.05)),('harsh',.20,plip(240)),('harsh',.24,ding(294,.06)),
    *[('sting',.03+.10*k,plip(900+70*(k%4),.030)) for k in range(10)],('burn',0,rubs(5,.125,.04)),*[('spread',.03+.12*k,plip(860+70*(k%4),.026)) for k in range(9)],('spread',.05,lambda at,tone,hush:tone(at,150,.07,4,1.2)),('before',.02,plip(520)),('before',.22,ding(294,.06)),
    ('rinse',0,rubs(4,.17,.05)),*[('rinse',.08+.14*k,plip(620+80*(k%3),.035)) for k in range(4)],('gently',0,rubs(6,.13,.035)),*[('gently',.10+.16*k,plip(700-50*k,.035)) for k in range(5)],('leave',.10,rubs(1,.5,.07)),('leave',.60,plip(300)),
    ('spot',.05,ding(784)),('made',.02,plip(520)),('made',.20,ding(1046,.05)),('look',.02,rubs(1,.35,.05)),('look',words[58]['start']-words[56]['start'],ding(880,.06)),('acid',words[61]['start']-words[60]['start'],ding(1046,.06)),('dab',.28,plip(520)),
    *[('time',(words[74]['start']-words[68]['start'])*(k+.75)/6.4,plip(480+45*k,.05)) for k in range(6)],*[('work',.05+.12*k,ding(1046*2**(k/6),.03)) for k in range(4)],('back',.02,rubs(1,.4,.05)),('back',.62,plip(360)),('cup',.05,ding(988,.05)),('cup',.10,plip(620,.04)),('cup',.46,plip(700,.04)),('follow',.05,ding(784))]
SOUND['puffy']=[('hook',.05,plip(240)),('hook',.65,plip(210,.05)),*[('woke',.055*k,ding(1318 if k%2 else 1175,.022)) for k in range(14)],('bags',.03,ding(330,.05)),('bags',.15,plip(300)),*[('fluid',.05+.19*k,plip(560+70*(k%4),.045)) for k in range(6)],
    ('flat',0,rubs(1,.45,.05)),('flat',.55,ding(392,.03)),*[('collect',.08+.17*k,plip(420+45*k,.045)) for k in range(9)],('salty',0,rubs(1,.2,.05)),*[('salty',.12+.11*k,rubs(1,.09,.05)) for k in range(8)],('worse',.02,lambda at,tone,hush:tone(at,160,.08,5,1.4)),*[('hold',.30+.11*k,plip(500+55*k,.055)) for k in range(6)],
    ('sit',.06,rubs(1,.55,.06)),('sit',.62,ding(784,.04)),*[('cloth',.10+.16*k,plip(680+70*(k%3),.04)) for k in range(7)],('under',.05,rubs(1,.25,.05)),('other',.02,rubs(1,.25,.05)),*[('other',.10*k,plip(900 if k%2 else 760,.020)) for k in range(9)],('night',.03,ding(392,.05)),
    ('pillow',0,rubs(1,.42,.07)),('pillow',.42,plip(260)),*[('higher',.08+.17*k,plip(760-45*k,.045)) for k in range(7)],('salt',.40,rubs(1,.95,.06)),('easing',.03,lambda at,tone,hush:tone(at,420,.05,6,-.7)),*[('settled',.05+.12*k,ding(1046*2**(k/6),.03)) for k in range(4)],('follow',.05,ding(784))]
SOUND['hands']=[('hook',.02,ding(392)),('hook',.10,rubs(6,.19,.025)),*[('five',.06+.21*k,s) for k in range(5) for s in(plip(420+70*k,.07),rubs(1,.12,.05))],('still',.05,rubs(2,.34,.04)),('crack',.02,ding(330,.05)),*[('crack',.12+.21*k,plip(300-20*k,.035)) for k in range(4)],
    *[('lotion',.08+.62*k,rubs(1,.34,.06)) for k in(0,1)],*[('lotion',.42+.13*k,plip(820+50*(k%3),.03)) for k in range(8)],('thick',.02,plip(620,.05)),('thick',.18,ding(659)),('thick',.05,rubs(1,.75,.04)),('more',.12,plip(420,.06)),*[('more',.46+.11*k,plip(560+60*k,.06)) for k in range(4)],('more',.80,ding(784,.04)),
    ('timing',.05,rubs(1,.9,.035)),*[('timing',.12+.09*k,plip(900 if k%2 else 760,.022)) for k in range(13)],('timing',words[32]['start']-words[28]['start'],ding(880,.05)),('wash',0,rubs(8,.14,.05)),*[('wash',.05+.18*k,plip(620+80*(k%3),.035)) for k in range(6)],
    ('dryout',.05,rubs(1,.9,.05)),*[('dryout',.15+.14*k,plip(520-45*k,.045)) for k in range(6)],*[('pat',.08+.46*k,rubs(1,.24,.06)) for k in range(2)],('pat',1.02,rubs(1,.35,.05)),('beads',.04,ding(784)),*[('beads',.30+.42*k,plip(700,.05)) for k in range(3)],
    ('cream',.05,rubs(1,.28,.05)),('cream',.36,plip(260,.10)),('cream',.42,ding(659,.04)),('now',.05,ding(988,.045)),('now',.20,rubs(2,.26,.04)),('rub',0,rubs(7,.21,.05)),*[(w,0,rubs(3,.15,.055)) for w in('wash1','wash2')],*[(w,.03+.13*k,plip(640+90*k,.045)) for w in('wash1','wash2') for k in range(3)],
    *[(w,.02,plip(280,.09)) for w in('cream1','cream2')],*[(w,.06,rubs(2,.18,.05)) for w in('cream1','cream2')],*[('helps',.05+.10*k,plip(420*2**(k/6),.045)) for k in range(6)],*[('heal',.05+.12*k,ding(1046*2**(k/6),.03)) for k in range(4)],('follow',.05,ding(784))]
del words[spoken:]
if proof:
    ids=[f-1 for f in rows];sheet=Image.new('RGB',(9*192,math.ceil(len(ids)/9)*341))
    for n,i in enumerate(ids):sheet.paste(draw(i).resize((192,341)),(n%9*192,n//9*341))
    sheet.save(out/'storyboard.jpg',quality=94)
else:
    mix();cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-af','loudnorm=I=-14:TP=-1.5:LRA=8','-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title='+script['title'],str(out/'video.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:write_frames(enc.stdin,draw,N)
    if enc.returncode:raise SystemExit(enc.returncode)
