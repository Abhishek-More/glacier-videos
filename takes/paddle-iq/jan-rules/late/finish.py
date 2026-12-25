from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import json,sys,bisect,math,subprocess as sp,wave
import numpy as np
out=Path(__file__).resolve().parent
name=sys.argv[1];assert name==out.name;pd=out.parents[1];here=pd/'follow-release';closing=pd/'rules-24/outro'
from itertools import accumulate
sys.path.insert(0,str(out.parents[3]/'blender'))
from frames import write_frames
tracks=json.loads((out/'tracks.json').read_text())
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'tools'));from reframe import shift;shift(tracks,out.name)
fps=24
end=len(tracks);outro=json.loads((closing/'tracks.json').read_text());total=end+len(outro)
assert len(outro)==51
for segment in (tracks,outro):
    assert all(row["frame"]==i for i,row in enumerate(segment,1))
meta=json.loads((out/'body.json').read_text());words=meta['words']
assert meta['duration']<end/fps
tail=json.loads((here/'words.json').read_text())
words.extend(dict(w,start=w['start']+end/fps,end=w['end']+end/fps) for w in tail['words'])
starts=[w['start'] for w in words]
indices=list(accumulate(json.loads((out/'phrases.json').read_text())))
assert len(words)==indices[-1]
(out/'words.json').write_text(json.dumps(dict(words=words,duration=total/fps),indent=2))
assert (out/'script.txt').read_text().split()==[w['text'] for w in words]
# Reuse the series caption renderer and closing toss; the body is a fresh camera take.
release=(here/'release.py').read_text()
exec(release[release.index('def stamp'):release.index('with wave.open')].replace('total/30','total/fps')+release[release.index('shade=Image.new'):release.index('@lru_cache(2)')])
heads={'hook':'NEW RULE','profile':'NEW RULE','slide':'SEE THAT SHOE?','saw':'YOU SAW IT','silent':'SAY SOMETHING','youlook':'SAY SOMETHING','matelook':'ANYBODY?',
'server':'NEXT SERVE','score':'SCORE CALL','yell':'TOO LATE','late':'TOO LATE','jan':'NEW DEADLINE','before':'NEW DEADLINE','was':'OLD DEADLINE',
'ways':'YOUR SHOE TOO','mine':'YOUR SHOE TOO','self':'CALL YOURSELF','noref':'NO REFEREE','again':'SAY IT NOW','kitchen':'SAY IT NOW','need':'THAT’S ALL',
'disagree':'THEY DISAGREE?','replay':'REPLAY IT','wait':'TOO LATE','nothing':'YOU GET NOTHING'}
# Seconds into the shot when each part of a spoken word appears beside the speaker.
said={'score':[(.08,'5'),(.48,'5-3'),(.88,'5-3-1')],'before':[(.72,'5'),(1.12,'5-3'),(1.52,'5-3-1')],'wait':[(.12,'5'),(.48,'5-3'),(.84,'5-3-1')],
'yell':[(starts[45]-starts[42],'KITCHEN!')],'kitchen':[(0,'KITCHEN!'),(starts[101]-starts[100],'FOOT!')]}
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
        ahead=next((k for k,v in enumerate(p.get('trail',[])) if v[2]<.3),99)
        if min(ahead,len(p.get('trail',[])))>1:
            # A short comet tail behind the ball, tapering to nothing.
            tail=Image.new('L',im.size);t=ImageDraw.Draw(tail);pts=p['trail'][:ahead];n=len(pts);width={'hook':26,'profile':22,'ways':20}.get(j,13)
            for k in range(n-1,0,-1):
                w=max(2,round(width*(1-k/n)));a,b=pts[k][:2],pts[k-1][:2];tone=round(165*(1-k/n))
                t.line([*a,*b],fill=tone,width=w);t.ellipse((b[0]-w/2,b[1]-w/2,b[0]+w/2,b[1]+w/2),fill=tone)
            x,y,_=p['ball'];r=width*.6;t.ellipse((x-r,y-r,x+r,y+r),fill=0);im.paste(lime,(0,0,1080,1920),tail)
        im.paste(shade,mask=shade)
        title=heads[j]
        d=ImageDraw.Draw(im)
        call=[(at,txt) for at,txt in said.get(j,[]) if p['q']>=at-.02]
        if call:
            at,txt=call[-1];x,y=p['you' if j in ('yell','kitchen') else 'foe'][:2]
            if j in ('yell','kitchen'):x,y,size,anchor=x+70,y-(310 if j=='yell' else 340),104,'mm'
            else:x,y,size,anchor=x+(250 if j=='wait' else 225),y-(120 if j=='wait' else 30),100,'lm'
            d.text((x,y),txt,font=face(round(size*(1+.12*max(0,1-(p['q']-at)*7)))),anchor=anchor,stroke_width=7,fill=yellow,stroke_fill=ink)
        size=min(65,round(579*72/face(72).getlength(title)));d.text((686,134),title,font=face(size),anchor='mm',stroke_width=7,fill=lime,stroke_fill=ink)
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
    # Sound follows the baked clock: paddle, shoe landings and bounces, only where they are on screen.
    seen={'hit':('hook','profile','late','was','ways','again','replay','nothing'),'land':('ways','mine','again'),'bounce':('again',)}
    tone={'hit':(785,.104),'land':(150,.11),'bounce':(386,.05)}
    for r,q in zip(tracks,tracks[1:]):
        if r['shot']==q['shot']:
            for key,at in events.items():
                if q['shot'] in seen[key] and r['t']<at<=q['t']:pop((q['frame']-1)/fps,*tone[key])
    # Air under the slide to the shoe.
    slide=[r['frame'] for r in tracks if r['shot']=='slide'];n=(slide[-1]-slide[0])*samples
    noise=np.convolve(rng.normal(size=n),np.ones(14)/np.sqrt(14),'same');a=(slide[0]-1)*samples;audio[a:a+n]+=.018*noise*np.sin(np.pi*np.arange(n)/n)**2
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
