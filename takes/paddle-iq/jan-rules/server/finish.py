from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import json,sys,bisect,math,subprocess as sp,wave
import numpy as np
out=Path(__file__).resolve().parent
name=sys.argv[1];assert out.name==name;pd=out.parents[1];here=pd/'follow-release';closing=pd/'rules-24/outro'
from itertools import accumulate
sys.path.insert(0,str(pd.parents[1]/'blender'))
from frames import write_frames
tracks=json.loads((out/'tracks.json').read_text())
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'tools'));from reframe import shift;shift(tracks,out.name)
fps=24
end=len(tracks);outro=json.loads((closing/'tracks.json').read_text());total=end+len(outro)
assert len(outro)==51
for segment in (tracks,outro):
    assert all(row['frame']==i for i,row in enumerate(segment,1))
meta=json.loads((out/'body.json').read_text());words=meta['words']
assert meta['duration']<end/fps
tail=json.loads((here/'words.json').read_text())
words.extend(dict(w,start=w['start']+end/fps,end=w['end']+end/fps) for w in tail['words'])
starts=[w['start'] for w in words]
indices=list(accumulate(json.loads((out/'phrases.json').read_text())))
assert len(words)==indices[-1]
(out/'words.json').write_text(json.dumps(dict(words=words,duration=total/fps),indent=2))
(out/'script.txt').write_text(' '.join(w['text'] for w in words)+'\n')
# Reuse the series caption renderer and closing toss; the body is a fresh camera take.
release=(here/'release.py').read_text()
exec(release[release.index('def stamp'):release.index('with wave.open')].replace('total/30','total/fps')+release[release.index('shade=Image.new'):release.index('@lru_cache(2)')])
orange='#ff8558'; ice='#76f5dd'
heads={'stop':'NEW RULE','wide':'NEW RULE','raise':'WRONG SERVER!','guilty':'WRONG SERVER!','right':'YOU’RE RIGHT','lost':'YOU LOST IT',
'rewind':'REWIND','serves':'HE SERVED','return':'YOUR RETURN','reach':'LOSING NOW','sly':'CONVENIENT','whose':'CONVENIENT',
'track':'FROM JANUARY 1','intime':'BEFORE THE RETURN','contact':'AFTER THE RETURN','late':'FAULT ON YOU','noscore':'NO SCORE CALLED?',
'speak':'SPEAK UP','replay':'REPLAY IT','check':'CHECK FIRST','who':'WHO’S SERVING?','sayso':'SAY IT NOW','play':'YOU HIT IT','keep':'KEEP PLAYING',
**{f'm{k}':'SIX MORE SHOTS' for k in range(1,7)}}
events=json.loads((out/'events.json').read_text())
def draw(i):
    if i>=end:
        with Image.open(closing/'frames'/f'shot_{i-end+1:04}.png') as png:im=png.convert('RGB')
        im.paste(shade,mask=shade)
    else:
        p=tracks[i];j=p['shot'];u=p['u']
        with Image.open(out/'frames'/f"shot_{p['frame']:04}.png") as png:im=png.convert('RGB')
        if 'proof' in sys.argv:im=im.resize((1080,1920))
        assert im.size==(1080,1920)
        if p.get('trail'):
            # A short comet tail behind the ball, tapering to nothing.
            tail=Image.new('L',im.size);d=ImageDraw.Draw(tail);pts=[q for q in p['trail'] if q[2]>.5];n=len(pts)
            size=max(6,min(30,round(1400*44/36*.074*1.05/max(.5,p['trail'][0][2]))))
            for k in range(n-1,0,-1):
                fade=1-k/n;w=max(2,round(size*fade));a,b=pts[k][:2],pts[k-1][:2];tone=round(165*fade)
                d.line([*a,*b],fill=tone,width=w);d.ellipse((b[0]-w/2,b[1]-w/2,b[0]+w/2,b[1]+w/2),fill=tone)
            bx,by,_=p['ball'];r=size*.6;d.ellipse((bx-r,by-r,bx+r,by+r),fill=0);im.paste(lime,(0,0,1080,1920),tail)
        im.paste(shade,mask=shade)
        d=ImageDraw.Draw(im)
        def path(points,color,w=7):
            pts=list(map(tuple,points))
            for width,c in [(w+6,ink),(w,color)]:d.line(pts,fill=c,width=width,joint='curve')
        def label(x,y,txt,c,size=61):
            d.text((x,y),txt,font=face(size),anchor='mm',stroke_width=7,fill=c,stroke_fill=ink)
        now=i/fps;title=heads[j]
        def arrow(seg,c,progress=1):
            (ax,ay),(bx,by)=[s[:2] for s in seg];dx=bx-ax;dy=by-ay;a=math.atan2(dy,dx)
            q=(ax+dx*progress,ay+dy*progress);path([(ax,ay),q],c,11)
            path([(q[0]-34*math.cos(a-.53),q[1]-34*math.sin(a-.53)),q,(q[0]-34*math.cos(a+.53),q[1]-34*math.sin(a+.53))],c,10)
        def say(x,y,txt,c,size,at=0):
            if now>=at:label(x,y,txt,c,round(size*(1+.12*max(0,1-(now-at)*6)*(at>0))))
        if j=='stop':say(815,300,'WRONG',yellow,88);say(815,394,'SERVER!',yellow,88)
        if j=='wide':say(820,470,'STOP!',yellow,92)
        if j=='guilty':
            x,y,_=p['heads'][0];say(x+40,y-350,'WRONG GUY',orange,80,5.4)
            if now>5.4:arrow([(x,y-290),(x,y-165)],orange,min(1,(now-5.4)*5))
        if j=='whose' and now>17.25:
            x,y,_=p['heads'][0];arrow([(x,y-330),(x,y-130)],yellow,min(1,(now-17.25)*5))
        if j[0]=='m':say(165,400,j[1],yellow,210,p['frame']/fps-1/fps)
        if j=='rewind':
            for x in (150,250):d.polygon([(x+92,350),(x+92,470),(x,410)],fill=yellow,outline=ink,width=6)
        if j=='intime':say(285,330,'IN TIME',lime,104,20.95)
        if j=='contact':say(300,262,'TOO LATE',orange,100,23.42)
        if j=='speak':say(790,470,'SCORE?',yellow,92,28.62)
        if j=='replay' and 30.05<now<31.05:say(860,470,'4–2–1',yellow,92,30.05)
        if j=='sayso' and 35.25<now<36.5:say(850,340,'WAIT!',yellow,96,35.25)
        if j=='who' and now>=33.92:title='WHAT’S THE SCORE?'
        size=min(65,round(579*72/face(72).getlength(title)));label(686,134,title,lime,size)
    k=max(0,bisect.bisect_right(starts,(i+.5)/fps)-1);j=bisect.bisect_right(indices,k)
    bar=line(j,k-phrases[j][0]);im.paste(bar,(0,1256),bar)
    return im

def mix():
    rate=24000;samples=rate//fps;audio=np.zeros(total*samples);rng=np.random.default_rng(618)
    for file,offset in [(out/'body.wav',0),(here/'voice.wav',end*samples)]:
        with wave.open(str(file),'rb') as v:
            count=v.getnframes()
            assert v.getparams()[:3]==(1,2,rate)
            sound=np.frombuffer(v.readframes(count),dtype='<i2')/32768
            audio[offset:offset+len(sound)]=sound
    def pop(at,pitch,amp):
        t=np.arange(4100)/rate;z=np.pi*2*t*pitch
        y=(np.sin(z)+.44*np.sin(2.26*z)+.38*rng.standard_normal(t.shape))*np.exp(-t*53)+.45*np.sin(.44*z)*np.exp(-t*31)
        begin=round(at*rate);audio[begin:begin+len(t)]+=amp*y*np.minimum(1,t*1500)
    # Sound follows the baked clock: paddle and bounces only where they are on screen and playing forward.
    seen={'hit':('guilty','serves','noscore','keep'),'ret':('return','contact','play'),'bounce':('return','track','speak'),'stop':('raise',)}
    for r,q in zip(tracks,tracks[1:]):
        j=q['shot'];at=(q['frame']-1)/fps
        if r['shot']!=j:continue
        for key,when in dict(events,hit=0).items():
            if (j in seen[key] or key=='hit' and j[0]=='m') and r['t']<when<=q['t']:pop(at,*((785,.104) if key in ('hit','ret') else (386,.07)))
    for at in (.02,8.0,20.95,23.42):pop(at,178,.072)
    cut=next(r['frame'] for r in tracks if r['shot']=='rewind')-1
    for at,width,vol in [(cut/fps,1.1,.022)]:
        n=round(width*rate);u=np.arange(n)/n
        noise=np.convolve(rng.normal(size=n),np.ones(14)/np.sqrt(14),'same')
        a=round(at*rate);audio[a:a+n]+=vol*noise*np.sin(np.pi*u)**2
    with wave.open(str(out/'voice.wav'),'wb') as dst:
        dst.setparams((1,2,rate,0,'NONE',''));dst.writeframes((audio.clip(-1,1)*32767).astype('<i2').tobytes())
    sp.run(['ffmpeg','-v','error','-y','-i',str(out/'voice.wav'),'-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000',str(out/'mix.wav')],check=True)

if 'proof' in sys.argv:
    ids=json.loads((out/'samples.json').read_text())+[end]
    sheet=Image.new('RGB',(192*6,341*math.ceil(len(ids)/6)))
    for n,i in enumerate(ids):sheet.paste(draw(i).resize((192,341)),(192*(n%6),341*(n//6)))
    sheet.save(out/'storyboard.jpg',quality=95)
else:
    mix()
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | '+json.loads((out/'script.json').read_text())['title'],str(out/'video.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:write_frames(enc.stdin,draw,total)
    assert enc.returncode==0;print('Encoded',total,'frames')
