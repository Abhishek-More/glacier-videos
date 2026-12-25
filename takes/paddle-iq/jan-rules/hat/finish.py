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
# Reuse the series caption renderer and closing toss; the body is a fresh camera take.
release=(here/'release.py').read_text()
exec(release[release.index('def stamp'):release.index('with wave.open')].replace('total/30','total/fps')+release[release.index('shade=Image.new'):release.index('@lru_cache(2)')])
heads={'hook':'NEW RULE','stare':'NEW RULE','volley':'PERFECT VOLLEY','winner':'PERFECT VOLLEY','shoes':'BEHIND THE LINE','capdown':'YOUR HAT?',
'swing':'TOO HARD','fly':'THERE IT GOES','point':'HE SAW IT','look':'REALLY?','right':'HE’S RIGHT','when':'IT ALL COUNTS','hat':'YOUR HAT','paddle':'YOUR PADDLE',
'partner':'YOUR PARTNER','book':'IT’S IN THE BOOK','off':'EVEN AFTER IT FALLS','drop':'EVEN AFTER IT FALLS','tug':'TIGHTEN IT','grip':'FIRM GRIP',
'again':'HAT STAYS ON','bounce':'BOUNCE? NO PROBLEM','hitit':'BOUNCE? NO PROBLEM','safe':'ONLY VOLLEYS'}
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
        if 'trail' in p:
            # A short comet tail behind the ball, tapering to nothing.
            tail=Image.new('L',im.size);d=ImageDraw.Draw(tail);pts=p['trail'];n=len(pts);size=p['size']
            for k in range(n-1,0,-1):
                fade=1-k/n;w=max(2,round(size*fade));a,b=pts[k],pts[k-1];tone=round(150*fade)
                d.line([*a,*b],fill=tone,width=w);d.ellipse((b[0]-w/2,b[1]-w/2,b[0]+w/2,b[1]+w/2),fill=tone)
            bx,by=p['ball'];r=size*.55;d.ellipse((bx-r,by-r,bx+r,by+r),fill=0);im.paste(lime,(0,0,1080,1920),tail)
        d=ImageDraw.Draw(im)
        if 'arrow' in p and u>.12:
            # He points, a plain arrow finishes the line to the cap.
            (ax,ay),(bx,by)=p['arrow'];g=min(1,(u-.12)/.14);bx,by=ax+(bx-ax)*g,ay+(by-ay)*g;a=math.atan2(by-ay,bx-ax)
            tip=[(bx-38*math.cos(a+q),by-38*math.sin(a+q)) for q in (-.55,.55)]
            for w,c in ((17,ink),(9,'#ff8558')):d.line([(ax,ay),(bx,by)],fill=c,width=w);d.line([tip[0],(bx,by),tip[1]],fill=c,width=w,joint='curve')
        def label(x,y,txt,c,size):d.text((x,y),txt,font=face(size),anchor='mm',stroke_width=7,fill=c,stroke_fill=ink)
        im.paste(shade,mask=shade);title='FAULT' if j=='right' and i/fps>=16.69 else heads[j]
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
    seen={'hit':('volley','swing','when','again','hitit'),'bounce':('winner',),'cap':('fly','drop'),'legal':('bounce',)}
    tone={'hit':(785,.104),'bounce':(386,.07),'cap':(118,.10),'legal':(386,.085)}
    for r,q in zip(tracks,tracks[1:]):
        if r['shot']==q['shot']:
            for key,at in events.items():
                if q['shot'] in seen[key] and r['t']<at<=q['t']:pop((q['frame']-1)/fps,*tone[key])
    # Air around the cap as it leaves the head.
    for shot,width,vol in (('fly',1.0,.022),('off',1.2,.018)):
        at=(next(r['frame'] for r in tracks if r['shot']==shot)-1)/fps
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
