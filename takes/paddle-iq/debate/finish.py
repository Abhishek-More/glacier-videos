"""python finish.py <aces|poach|lob> proof|encode   Captions, headings, ball trail and sound for the debate takes. No spoken sign-off."""
from pathlib import Path
from functools import lru_cache
import json,sys,math,subprocess,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont
kind=sys.argv[1];proof='proof' in sys.argv;ROOT=Path(__file__).resolve().parent;out=ROOT/kind
load=lambda n:json.loads((out/(n+'.json')).read_text())
sys.path.insert(0,str(ROOT.parents[2]/'blender'))
from frames import write_frames
meta=load('words');words=meta['words'];rows={r['frame']:r for r in load('tracks')};script=load('script');fps=24;N=math.ceil((meta['duration']+.65)*fps)
assert ' '.join(w['text'] for w in words)==' '.join(b['narration'] for b in script['beats'])
assert proof or list(rows)==list(range(1,N+1))
endpoints=[];size=0  # Up to three words, never across a pause.
for i,w in enumerate(words,1):
    size+=1
    if size==3 or w['text'][-1] in '.,?!' or i==len(words):endpoints.append(i);size=0
(out/'phrases.json').write_text(json.dumps([b-a for a,b in zip([0]+endpoints,endpoints)]))
ink='#081327';lime='#deff38';yellow='#ffe183';ice='#76f5dd';red='#ff6b5e'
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
shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(222*max(0,1-y/495,(y-1330)/590)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920));d=ImageDraw.Draw(shade)
for x in (73,94):d.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=lime)
d.text((137,134),'PADDLE IQ',font=face(35),anchor='lm',fill='#FFFBF1')
glow=Image.new('RGB',(1080,1920),lime)
HEADS={'aces':dict(long='OUT',cost='BIG SERVE',miss='LONG',lose='RALLY OVER',**{'else':'NOBODY MOVED'},pace='LESS PACE',deep='AIM DEEP',spare='LEAVE ROOM',back='PUSHED BACK',set='SHORT RETURN',third='EASIER THIRD',aces='BE HONEST',really='BE HONEST'),
 'poach':dict(steal='YOUR BALL?',stare='YOUR BALL?',letthem='LET THEM',moving='ALREADY MOVING',better='BETTER SHOT',space='OPEN SIDE',slide='SLIDE BEHIND',sulk='DON\'T SULK',next='UH OH',gap='WIDE OPEN',hog='POACHER?',end='OR BALL HOG?'),
 'lob':dict(over='CHEAP SHOT?',more='LOB MORE',lean='LEANING IN',weight='WRONG WAY',setup='LOOKS LIKE A DINK',lift='NOW LIFT',shoulder='BACKHAND SIDE',chase='THEY\'RE CHASING',line='YOUR KITCHEN',cheap='CHEAP SHOT?',end='OR JUST MAD?')}[kind]
def draw(i):
    t=i/fps;p=rows[i+1];j=p['shot'];u=p['u'];k=p['marks']
    with Image.open(out/'frames'/f'shot_{i+1:04}.png') as png:im=png.convert('RGB').resize((1080,1920)) if proof else png.convert('RGB')
    if p.get('trail'):
        tail=Image.new('L',im.size);d=ImageDraw.Draw(tail);pts=[q for q in p['trail'] if q[2]>.4];n=len(pts);size=max(11,min(24,95/max(1,p['ball'][2])))
        for a in range(n-1,0,-1):
            f=1-a/n;w=max(2,round(size*f));q,r=pts[a][:2],pts[a-1][:2];tone=round(170*f);d.line([*q,*r],fill=tone,width=w);d.ellipse((r[0]-w/2,r[1]-w/2,r[0]+w/2,r[1]+w/2),fill=tone)
        x,y,_=p['ball'];r=size*.6;d.ellipse((x-r,y-r,x+r,y+r),fill=0);im.paste(glow,(0,0),tail)
    d=ImageDraw.Draw(im)
    def path(pts,c,w=9):
        for width,col in ((w+7,ink),(w,c)):d.line(pts,fill=col,width=width,joint='curve')
    def arrow(seg,c,g=1,both=False):
        (ax,ay),(bx,by)=[q[:2] for q in seg];bx=ax+(bx-ax)*g;by=ay+(by-ay)*g;a=math.atan2(by-ay,bx-ax);path([(ax,ay),(bx,by)],c)
        for x,y,b in [(bx,by,a)]+([(ax,ay,a+math.pi)] if both else []):path([(x-32*math.cos(b-.55),y-32*math.sin(b-.55)),(x,y),(x-32*math.cos(b+.55),y-32*math.sin(b+.55))],c)
    def ring(q,r,c):
        for col,w in ((ink,14),(c,8)):
            a=r+w//2;d.ellipse((q[0]-a,q[1]-a,q[0]+a,q[1]+a),outline=col,width=w)
    def label(q,txt,c,size=66):d.text(q,txt,font=face(size),anchor='mm',fill=c,stroke_width=8,stroke_fill=ink)
    after=lambda at:max(0,min(1,(u-at)*5))
    if kind=='aces':
        if j=='long' and u>.45:x,y,_=p['ball'];label((x-10,y-105),'OUT!',red,round(80+22*max(0,1-(u-.45)*7)))
        if j=='miss' and u>.86:x,y,_=p['ball'];label((x+40,y-70),'OUT',red,58)
        if j=='spare' and u>.35:
            seg=k['gap'];arrow(seg,yellow,after(.35),True)
        if j in('aces','really'):x,y,_=p['heads'][0];label((x+(265 if j=='aces' else 290),y+(20 if j=='aces' else 90)),'0?',yellow,150)
    if kind=='poach':
        if j in('moving','space') and u>(.06 if j=='moving' else .3):arrow(k['go'],yellow if j=='moving' else ice,after(.06 if j=='moving' else .3))
    if kind=='lob':
        if j=='weight':x,y,_=p['heads'][2];arrow([(x+10,y+600),(x+390,y+530)],red,after(.05))
        if j=='shoulder' and u<.75:ring(k['shoulder'][0],46,yellow)
    im.paste(shade,mask=shade);d=ImageDraw.Draw(im);title=HEADS[j];d.text((686,134),title,font=face(min(65,round(579*72/face(72).getlength(title)))),anchor='mm',fill=lime,stroke_width=7,stroke_fill=ink)
    now=max(a for a,w in enumerate(words) if w['start']<=t);g=next(a for a,b in enumerate(endpoints) if b>now)
    if t<words[now]['end']+.43 or now==len(words)-1:bar=line(endpoints[g-1] if g else 0,endpoints[g],now);im.paste(bar,(0,1256),bar)
    return im
def mix():
    rate=24000;audio=np.zeros(N*rate//fps);rng=np.random.default_rng(618)
    with wave.open(str(out/'voice.wav')) as v:
        assert v.getparams()[:3]==(1,2,rate);x=np.frombuffer(v.readframes(v.getnframes()),dtype='<i2')/32768;audio[:len(x)]=x
    def pop(at,pitch,amp):
        t=np.arange(4100)/rate;z=2*np.pi*t*pitch;y=(np.sin(z)+.44*np.sin(2.26*z)+.38*rng.standard_normal(t.shape))*np.exp(-t*53)+.45*np.sin(.44*z)*np.exp(-t*31)
        a=round(at*rate);audio[a:a+len(t)]+=(amp*y*np.minimum(1,t*1500))[:len(audio)-a]
    was=None
    for r in rows.values():
        at=(r['frame']-1)/fps
        if r['hit']:strokes=any(kind_ in('serve','drive','drop','dink','volley') and t==0 for kind_,t,_ in r['motion']['players'].values());pop(at,785 if strokes else 386,.10 if strokes else .085)
        if r['shot']!=was and was:
            a=round(max(0,at-.12)*rate);n=round(.3*rate);noise=np.convolve(rng.normal(size=n),np.ones(14)/14**.5,'same');audio[a:a+n]+=.012*noise*np.sin(np.pi*np.arange(n)/n)**2
        was=r['shot']
    with wave.open(str(out/'mix.wav'),'wb') as dst:dst.setparams((1,2,rate,0,'NONE',''));dst.writeframes((audio.clip(-1,1)*32767).astype('<i2').tobytes())
if proof:
    ids=[f-1 for f in rows];sheet=Image.new('RGB',(9*192,math.ceil(len(ids)/9)*341))
    for n,i in enumerate(ids):sheet.paste(draw(i).resize((192,341)),(n%9*192,n//9*341))
    sheet.save(out/'storyboard.jpg',quality=94)
else:
    mix();cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-af','loudnorm=I=-14:TP=-1.5:LRA=8','-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title='+script['title'],str(out/'video.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:write_frames(enc.stdin,draw,N)
    if enc.returncode:raise SystemExit(enc.returncode)
