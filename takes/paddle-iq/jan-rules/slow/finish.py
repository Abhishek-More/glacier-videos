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
# Reuse the series caption renderer and closing toss; the body is a fresh camera take.
release=(here/'release.py').read_text()
exec(release[release.index('def stamp'):release.index('with wave.open')].replace('total/30','total/fps')+release[release.index('shade=Image.new'):release.index('@lru_cache(2)')])
orange='#ff8558'; ice='#76f5dd'
heads={'wait':'NEW RULE','ache':'NEW RULE','stuck':'ANY DAY NOW','legs':'ANY DAY NOW','score':'STILL WAITING','cap':'NOW HIS HAT','stare':'NOPE',
'date':'FROM JANUARY 1','lower':'NOT AUTOMATIC','clock':'10 SECONDS','ref':'WITH A REFEREE','first':'FIRST: WARNING','again':'SCORE AGAIN','tech':'NEXT: TECH WARNING',
'casual':'CASUAL GAME','noref':'NO REFEREE','rise':'STAND UP','eyes':'EYES ON HIS PADDLE','swing':'HERE IT COMES','low':'NOW GET LOW','legs2':'LEGS STILL WORK','back':'CLEAN RETURN'}
def heading(p):
    j,t=p['shot'],p['t']
    if j=='nine':return f"BOUNCE {6+p['count']}"
    if j=='yell':return 'FAULT?' if t>=.98 else f'COUNT: {8+min(2,int(t/.33))}'
    if j=='loose':return 'STAND TALL' if t<.92 else 'STAY LOOSE'
    return heads[j]
def draw(i):
    if i>=end:
        with Image.open(closing/'frames'/f'shot_{i-end+1:04}.png') as png:im=png.convert('RGB')
        im.paste(shade,mask=shade)
    else:
        p=tracks[i];j=p['shot'];u=p['u']
        with Image.open(out/'frames'/f"shot_{p['frame']:04}.png") as png:im=png.convert('RGB')
        assert im.size==(1080,1920)
        if p.get('trail'):
            # A short comet tail behind the ball, tapering to nothing.
            tail=Image.new('L',im.size);d=ImageDraw.Draw(tail);pts=[q for q in p['trail'] if q[2]>.5];n=len(pts)
            size={'legs2':13,'back':16}.get(j,12)
            for k in range(n-1,0,-1):
                fade=1-k/n;w=max(2,round(size*fade));a,b=pts[k][:2],pts[k-1][:2];tone=round(165*fade)
                d.line([*a,*b],fill=tone,width=w);d.ellipse((b[0]-w/2,b[1]-w/2,b[0]+w/2,b[1]+w/2),fill=tone)
            bx,by,_=p['ball'];r=size*.6;d.ellipse((bx-r,by-r,bx+r,by+r),fill=0);im.paste(lime,(0,0,1080,1920),tail)
        d=ImageDraw.Draw(im)
        def path(points,color,w=7):
            pts=list(map(tuple,points))
            for width,c in [(w+6,ink),(w,color)]:d.line(pts,fill=c,width=width,joint='curve')
        def label(x,y,txt,c,size=61):
            d.text((x,y),txt,font=face(size),anchor='mm',stroke_width=7,fill=c,stroke_fill=ink)
        now=i/fps;title=heading(p)
        def arrow(seg,c,progress=1):
            (ax,ay),(bx,by)=[s[:2] for s in seg];dx=bx-ax;dy=by-ay;a=math.atan2(dy,dx)
            q=(ax+dx*progress,ay+dy*progress);path([(ax,ay),q],c,11)
            path([(q[0]-34*math.cos(a-.53),q[1]-34*math.sin(a-.53)),q,(q[0]-34*math.cos(a+.53),q[1]-34*math.sin(a+.53))],c,10)
        hx,hy=p['head'][:2];t=p['t']
        if j=='score' and t>.12:label(888,hy+40,'0-0',yellow,round(108+12*max(0,1-(t-.12)*6)))
        if j=='yell' and t>=.98:label(hx+260,hy-190,'FAULT!',yellow,round(112+14*max(0,1-(t-.98)*6)))
        if j=='clock':label(190,560,str(min(10,1+int(u*10))),yellow,190)
        if j=='legs':
            # Shiver marks beside each knee.
            for (x,y,_),side in zip(p['knees'],(1,-1)):
                for k in range(2):
                    r=62+30*k+5*math.sin(i*2.4+k);path([(x+side*r*math.cos(a),y+r*math.sin(a)) for a in (-.42,-.14,.14,.42)],ice,6)
        if j=='eyes' and u>.12:
            x,y,_=p['paddle'];g=min(1,.4+(u-.12)*4);arrow([(x+190,y-150),(x+48,y-34)],yellow,g)
        im.paste(shade,mask=shade)
        size=min(65,round(579*72/face(72).getlength(title)));label(686,134,title,lime,size)
    k=max(0,bisect.bisect_right(starts,i/fps)-1);j=bisect.bisect_right(indices,k)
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
    first={}
    for r in tracks:
        t=(r['frame']-1)/fps;first.setdefault(r['shot'],t)
        if r.get('hit') in ('serve','return'):pop(t,785,.104)
        if r.get('hit')=='bounce' or r.get('floor'):pop(t,386,.09)
    for at in (first['yell']+.98,first['stare'],first['first'],first['rise']+.3):pop(at,178,.072)
    for at,width,vol in [(first['yell']+.8,.4,.018),(first['rise']+.3,1.1,.015),(first['swing']+.45,.9,.018)]:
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
    script=json.loads((out/'script.json').read_text())
    (out/'meta.json').write_text(json.dumps(dict(title=script['title'],caption=script['caption'],video=str(out/'video.mp4')),indent=2,ensure_ascii=False)+'\n')
