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
# Seconds of each whoosh and tap, from the shot that causes it: SOUND[take]=([whooshes],[taps]), each at(word index, delay).
SOUND={}
def legs(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    d=p['d'];glove={'L':p['hand'],'R':p['right']};q={k:tuple(v) for k,v in pt.items()}
    def limb(k,c,w=20,arm=False):
        v=[q['s'+k],q['e'+k],tuple(glove[k])] if arm else [q['h'+k],q['k'+k],q['a'+k]]
        for z,col in ((w+14,ink),(w,c)):
            d.line(v,fill=col,width=z,joint='curve')
            for u in (v[0],v[2]):d.ellipse((u[0]-z//2,u[1]-z//2,u[0]+z//2,u[1]+z//2),fill=col)
    def block(u,v,c,w=34,since=9):
        """A solid arrow from u to v that grows in."""
        k=min(1,.35+since*4);v=(u[0]+(v[0]-u[0])*k,u[1]+(v[1]-u[1])*k);m=math.dist(u,v)
        if m<12:return
        e=((v[0]-u[0])/m,(v[1]-u[1])/m);n=(-e[1],e[0]);h=min(1.25*w,.7*m);f=lambda s,o:(u[0]+e[0]*s+n[0]*o,u[1]+e[1]*s+n[1]*o)
        shape=[f(0,-w/2),f(m-h,-w/2),f(m-h,-w*1.1),f(m,0),f(m-h,w*1.1),f(m-h,w/2),f(0,w/2)]
        d.line(shape+shape[:2],fill=ink,width=15,joint='curve');d.polygon(shape,fill=c)
    first=next(r for r in frames if r['view']==j)
    if j=='elbows':limb('L',red,arm=True);limb('R',red,arm=True);heading('BENT ARMS',red)
    if j=='tired':limb('L',red,16,True);heading('ARMS DO THE WORK',red)
    if j=='feet':
        for k,g in (('L',-1),('R',1)):u=q['l'+k];block((u[0]+g*210,u[1]+20),(u[0]+g*85,u[1]+5),yellow,30,a)
        heading('LOOK AT YOUR FEET',yellow)
    if j=='straight':limb('L',red);heading('LEGS STRAIGHT',red)
    if j=='nothing':
        u=(first['points']['aR'][0]+190,first['points']['aR'][1]);block(u,(u[0],u[1]-300),red);cross((u[0],u[1]-150),58,ivory);heading('NO PUSH LEFT',red)
    if j=='unused':
        for k in 'LR':u=q['u'+k];block((u[0],u[1]-190),(u[0],u[1]-55),yellow,30,a)
        heading('UNUSED FOOTHOLDS',yellow)
    if j=='strong':limb('L',ice,26);limb('R',ice,26);heading('STRONGER LEGS',ice)
    if j=='weak':limb('R',red,14,True);heading('WEAKER ARMS',red)
    if j=='hang':
        c=ice if t>at(39) else yellow;limb('L',c,16,True);heading('STRAIGHT ARMS',ice)
    if j=='step':
        for k,g,s in (('L',-1,a),('R',1,t-at(45,-.1))):
            u,v=q['l'+k],q['u'+k]
            if s>0:block((u[0]+g*105,u[1]),(u[0]+g*105,v[1]),ice,30,s)
        heading('FEET UP FIRST',ice)
    if j=='bent':limb('L',ice);heading('KNEES BENT',ice)
    if j=='load':heading('READY TO PUSH',ice)
    if j in('load','stand'):
        u=q['uR'];b=first['points']['uR'];s=a if j=='stand' else t-at(55,-.05)
        if s>0:block((u[0]+130,u[1]+10),(u[0]+130,u[1]-(130+170*min(1,s))),ice,40)
    if j=='stand':heading('LEGS PUSH',ice)
    if j=='reach':limb('L',ice,14,True);heading('ARM STAYS LONG',ice)
    if j=='take':heading('NEXT HOLD',ice)
    if j=='next':heading('YOUR NEXT MOVE',yellow)
    if j=='ask':heading('WHAT GOES FIRST?',yellow)
    if j=='choose':
        for u,k,dx in ((first['right'],77,75),(first['points']['lR'],80,95)):
            g=24*max(0,1-abs(t-at(k,.12))*5);block((u[0]+dx,u[1]+20),(u[0]+dx,u[1]-130-g),yellow,34+g/2,a)
        heading('HANDS OR FEET?',yellow)
OVER['legs']=legs
SOUND['legs']=([at(0,.02),at(36,.05),at(42),at(45,-.1),at(56),at(62)],[at(4),at(9),at(14),at(19),at(26),at(29),at(35),at(40),at(44,.1),at(46,.35),at(51),at(55),at(67,.04),at(73),at(77),at(80)])
def step(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    d=p['d'];q={k:tuple(v) for k,v in pt.items()};first={k:tuple(v) for k,v in next(r for r in frames if r['view']==j)['points'].items()}
    def stroke(pts,c,w=8):
        for k,col in ((w+7,ink),(w,c)):d.line([tuple(v) for v in pts],fill=col,width=k,joint='curve')
    def dot(v,c,r=15):
        for k,col in ((r+4,ink),(r,c)):d.ellipse((v[0]-k,v[1]-k,v[0]+k,v[1]+k),fill=col)
    def dash(u,v,c):
        n=max(1,round(math.dist(u,v)/38))
        for k in range(n):stroke([(u[0]+(v[0]-u[0])*(k+e)/n,u[1]+(v[1]-u[1])*(k+e)/n) for e in (0,.5)],c)
    def bold(u,v,c,w=15):
        g=math.atan2(v[1]-u[1],v[0]-u[0]);stroke([u,v],c,w);stroke([(v[0]-40*math.cos(g+e),v[1]-40*math.sin(g+e)) if e else v for e in (-.7,0,.7)],c,w);stroke([u,v],c,w-1)
    def span(u,v,c):
        """A gap: an arrow each way from its middle, or a plain bar when it is too short for arrowheads."""
        m=((u[0]+v[0])/2,(u[1]+v[1])/2)
        if math.dist(u,v)<110:stroke([u,v],c,14);dot(u,c);dot(v,c)
        else:bold(m,u,c);bold(m,v,c)
    off=lambda v,dx,dy:(v[0]+dx,v[1]+dy)
    if j=='short':
        u,v=off(q['high'],70,0),off((q['high'][0],q['ft'][1]),70,0);dash(u,off(u,190,0),ivory);dash(v,off(v,190,0),red);bold(off(v,120,-8),off(u,120,12),red);heading('A FEW INCHES SHORT',red)
    if j=='higher':heading("WON'T GO HIGHER",red)
    if j=='flex':heading('FLEXIBILITY?',yellow)
    if j=='look':stroke([q['tl'],q['tr']],yellow,14);dot(q['tl'],yellow,20);dot(q['tr'],yellow,20);heading('LOOK AT THE HIPS',yellow)
    if j=='tight':span(q['hf'],q['hw'],red);heading('HIPS TOO CLOSE',red)
    if j=='jam':stroke([q['w0'],q['w1']],red,14);dot(q['kr'],red,20);heading('KNEE HITS THE WALL',red)
    if j=='noroom':stroke([q['w0'],q['w1']],red,14);dot(q['kr'],red,20);bold(off(q['kr'],-62,-95),off(q['kr'],-62,-275),ivory);cross(off(q['kr'],-62,-175),40,red);heading('NO ROOM',red)
    if j=='arms':
        for k,g in (('l',p['hand']),('r',p['right'])):stroke([q['s'+k],q['e'+k],g],ice,12)
        heading('STRAIGHT ARMS',ice)
    if j=='back':span(q['hf'],q['hw'],ice);heading('HIPS BACK',ice)
    if j=='room':span(q['kr'],q['kw'],ice);heading('ROOM FOR THE KNEE',ice)
    if j=='out':
        if math.dist(first['kr'],q['kr'])>70:bold(first['kr'],q['kr'],ice)
        dot(q['kr'],ice,18);heading('KNEE OUT',ice)
    if j in('toe','placed'):
        if R_on(p):stroke([q['t0'],q['t1']],ice,14)
        heading('TOE ON THE HOLD',ice)
    if j=='in':
        if math.dist(first['h'],q['h'])>70:bold(first['h'],q['h'],ice)
        heading('HIPS IN',ice)
    if j=='over':dash((q['ft'][0],y+30),(q['ft'][0],q['ft'][1]-120),ice);heading('HIPS OVER THE FOOT',ice)
    if j=='stand':heading('STAND UP',ice)
    if j=='tall':heading('FLEXIBILITY?',yellow)
    if j=='end':heading('OR YOUR HIPS?',yellow)
R_on=lambda p:'Pivot.R' in p['motion']
OVER['step']=step
SOUND['step']=([at(0,.02),at(9,.02),at(16,.30),at(45,.05),at(49,.05),at(57,.1),at(68,.05),at(77,.1)],[at(6),at(14),at(16,.58),at(25),at(30),at(36),at(41),at(54,.1),at(64,.07),at(73),at(80),at(85)])
def slab(j,t,a,p,pt,x,y,arrow,ring,cross,heading):
    """Red: hips past the feet, shoes sliding. Teal: hips over the feet, shoes pressed into the wall."""
    d=p['d'];q={k:tuple(v) for k,v in pt.items()}
    def stroke(pts,c,w=9):
        for k,col in ((w+8,ink),(w,c)):d.line([tuple(v) for v in pts],fill=col,width=k,joint='curve')
    def dot(v,c,r=22):
        for k,col in ((r+5,ink),(r,c)):d.ellipse((v[0]-k,v[1]-k,v[0]+k,v[1]+k),fill=col)
    def dash(u,v,c,w=12):
        n=max(1,round(math.dist(u,v)/44))
        for k in range(n):stroke([(u[0]+(v[0]-u[0])*(k+e)/n,u[1]+(v[1]-u[1])*(k+e)/n) for e in (0,.55)],c,w)
    def arrow(u,v,c,w=13):
        m=math.dist(u,v);ux,uy=(v[0]-u[0])/m,(v[1]-u[1])/m;h=min(44,.8*m)
        for k,col in ((w+9,ink),(w,c)):
            for s in ([u,v],[(v[0]-h*(ux+.75*g*uy),v[1]-h*(uy-.75*g*ux)) for g in (1,0,-1)]):
                if len(s)==3:s[1]=v
                d.line(s,fill=col,width=k,joint='curve')
    def slip(dx):
        for (fx,fy) in p['feet']:arrow((fx+dx,fy-120),(fx+dx,fy+45),red)
    hips,line=q['hip'],q['over']
    if j=='slide':fx,fy=p['feet'][1];arrow((fx+195,fy-130),(fx+195,fy+35),red)
    if j=='skid':slip(-120);heading('SHOES SLIDE',red)
    if j=='lean':
        dash(q['w0'],q['plumb'],ivory);stroke([q['w0'],q['w1']],yellow,11)
        k=min(1,a/.5);u=[q['plumb'][i]+(q['w0'][i]-q['plumb'][i])*.22 for i in (0,1)];v=[q['w1'][i]+(q['w0'][i]-q['w1'][i])*.22 for i in (0,1)];m=math.dist(u,v);u=(u[0]-18,u[1])
        if k*m>70:arrow(u,(u[0]+(v[0]+24-u[0])*k,u[1]+(v[1]-u[1])*k),yellow)
        heading('LEANS AWAY FROM YOU',yellow)
    if j=='slab':heading('SLAB',yellow)
    if j=='close':heading('STAYING CLOSE',yellow)
    if j=='safer':heading('FEELS SAFER',yellow)
    if j=='look':b=8*math.sin(7*t);arrow((x-390+b,y+60),(x-165+b,y+15),yellow);heading('LOOK AT THE HIPS',yellow)
    if j=='leanin':arrow(q['back'],hips,red);heading('LEANING IN',red)
    if j=='miss':dash(q['foot'],q['top'],red);stroke([hips,line],red,12);dot(hips,red);heading('HIPS NOT OVER FEET',red)
    if j=='slip':slip(120);heading('SHOES SLIP',red)
    if j in('hipsout','away'):arrow(hips,q['back'],ice);heading('HIPS OUT',ice)
    if j=='over':
        met=abs(hips[0]-line[0])<14;c=ice if met else red;dash(q['foot'],q['top'],c)
        if line[0]-hips[0]>60:arrow(hips,line,ice)
        dot(hips,c);heading('HIPS OVER FEET' if met else 'HIPS OUT',ice)
    if j=='low':heading('HANDS LOW',ice)
    if j=='light':heading('LIGHT TOUCH',ice)
    if j=='balance':heading('FOR BALANCE',ice)
    if j=='weight':dash(hips,q['top'],ice);arrow(hips,(q['foot'][0],hips[1]+(q['foot'][1]-hips[1])*min(1,.35+a/.5)),ice);dot(hips,ice);heading('WEIGHT ON THE SHOES',ice)
    if j=='press':
        for k in 'LR':
            u,v=q['q'+k],q['p'+k];g=.12*math.sin(8*t);arrow((u[0]+(v[0]-u[0])*g,u[1]+(v[1]-u[1])*g),v,ice)
        heading('PRESS INTO THE WALL',ice)
    if j=='hold':heading('SHOES HOLD',ice)
    if j=='trust':heading('TRUST YOUR FEET?',ice)
    if j=='end':heading('OR HUG THE WALL?',yellow)
OVER['slab']=slab
SOUND['slab']=([at(0,.0),at(9),at(34),at(47),at(49),at(52),at(64,-.1)],[at(4),at(12),at(18),at(24),at(31),at(37),at(45),at(61),at(65,.35),at(66,.19),at(66,.56),at(67,.8),at(73),at(76,.05),at(80,.45),at(86),at(89)])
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
