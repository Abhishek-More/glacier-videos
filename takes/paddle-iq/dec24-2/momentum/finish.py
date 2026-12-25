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
orange='#ff8558'
heads={'hook':'CLEAN WINNER','nobody':'CLEAN WINNER','toe':'POINT LOST','ignore':'NOT THE BALL','point':'YOUR FOOT?','foot':'YOUR FOOT?',
'rewind':'REWIND','air':'GOOD VOLLEY','perfect':'GOOD VOLLEY','lunge':'CAN’T STOP','steps':'CAN’T STOP','kitchen':'IN THE KITCHEN',
'momentum':'MOMENTUM COUNTS','cross':'MOMENTUM COUNTS','double':'BALL IS DEAD','dead':'STILL A FAULT',
'again':'TRY AGAIN','set':'SET YOUR FEET','swing':'THEN SWING','balance':'HIT AND STOP','stop':'HIT AND STOP','relax':'UNDER CONTROL'}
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
        d=ImageDraw.Draw(im)
        def arrow(points,color,w=8):
            """A line with a plain arrowhead at its end."""
            pts=list(map(tuple,points));(ax,ay),(bx,by)=pts[-4 if len(pts)>3 else 0],pts[-1];a=math.atan2(by-ay,bx-ax);h=4.2*w
            tip=[(bx-h*math.cos(a+s),by-h*math.sin(a+s)) for s in (-.55,.55)]
            for width,c in [(w+7,ink),(w,color)]:
                d.line(pts,fill=c,width=width,joint='curve');d.line([tip[0],pts[-1],tip[1]],fill=c,width=width,joint='curve')
        def label(x,y,txt,c,size):d.text((x,y),txt,font=face(size),anchor='mm',stroke_width=7,fill=c,stroke_fill=ink)
        if j=='hook':arrow(p['route'][:55],yellow,6)
        if j=='momentum' and p['t']>.2:
            (ax,ay),(bx,by)=p['drift'];g=min(1,(p['t']-.2)/.3);arrow([(ax,ay),(ax+(bx-ax)*g,ay+(by-ay)*g)],orange,14)
        if j=='perfect' and p['t']>=events['bounce']:label(540,420,'IN',lime,128)
        im.paste(shade,mask=shade);title=heads[j]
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
    # Sound follows the baked clock: paddle, bounces and shoe landings, only where they are on screen and playing forward.
    seen={'hit':('air','lunge','momentum','swing'),'bounce':('nobody','perfect'),'dead':('ignore','double'),'one':('lunge','steps','momentum'),'two':('steps','cross','dead')}
    tone={'hit':(785,.104),'bounce':(386,.07),'dead':(386,.08),'one':(150,.1),'two':(130,.12)}
    for r,q in zip(tracks,tracks[1:]):
        if r['shot']==q['shot']:
            for key,at in events.items():
                if q['shot'] in seen[key] and r['t']<at<=q['t']:pop((q['frame']-1)/fps,*tone[key])
    cut=next(r['frame'] for r in tracks if r['shot']=='rewind')-1
    for at,width,vol in [(cut/fps,1.05,.022)]:
        n=round(width*rate);noise=np.convolve(rng.normal(size=n),np.ones(14)/np.sqrt(14),'same')
        a=round(at*rate);audio[a:a+n]+=vol*noise*np.sin(np.pi*np.arange(n)/n)**2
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
