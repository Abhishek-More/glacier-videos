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
meta=json.loads((out/'body.json').read_text());words=meta['words'];end=round((meta['duration']+.23)*fps);outro=json.loads((closing/'tracks.json').read_text());total=end+len(outro)
assert len(outro)==51
if 'proof' not in sys.argv:assert len(tracks)==end and all(row['frame']==i for segment in (tracks,outro) for i,row in enumerate(segment,1))
tail=json.loads((here/'words.json').read_text())
words.extend(dict(w,start=w['start']+end/fps,end=w['end']+end/fps) for w in tail['words'])
starts=[w['start'] for w in words]
indices=list(accumulate(json.loads((out/'phrases.json').read_text())))
assert len(words)==indices[-1]
(out/'words.json').write_text(json.dumps(dict(words=words,duration=total/fps),indent=2))
# Reuse the series caption renderer and closing toss; the body is a fresh camera take.
release=(here/'release.py').read_text()
exec(release[release.index('def stamp'):release.index('with wave.open')].replace('total/30','total/fps')+release[release.index('shade=Image.new'):release.index('@lru_cache(2)')])
heads={'hook':'NEW RULE','hook2':'NEW RULE','two':'TWO PADDLES?','none':'ZERO PADDLES','coming':'INCOMING','flew':'BUTTERFINGERS','fly':'BUTTERFINGERS',
'sweaty':'SWEATY HAND','pick':'YOU GRAB IT','jan':'FROM JANUARY 1','allowed':'ALLOWED','grab':'ALLOWED','rally':'MID RALLY','back':'GIVE IT BACK',
'hit':'ONE AT A TIME','both':'HOLDING BOTH','fault':'FAULT','swap':'NO SWAPPING','over':'HAND IT OVER','notime':'NO TIME?','drop':'DROP IT BEHIND YOU',
'away':'CLEAR OF THE KITCHEN','one':'ONE PADDLE','swing':'NOW SWING'}
row={r['frame']:r for r in tracks}
def draw(i):
    if i>=end:
        with Image.open(closing/'frames'/f'shot_{i-end+1:04}.png') as png:im=png.convert('RGB')
        im.paste(shade,mask=shade)
    else:
        p=row[i+1];j=p['shot']
        with Image.open(out/'frames'/f"shot_{p['frame']:04}.png") as png:im=png.convert('RGB').resize((1080,1920)) if png.size!=(1080,1920) else png.convert('RGB')
        if j in ('hook','hook2','coming','flew','rally','hit','both','swing'):
            # A short comet tail behind the ball, tapering to nothing.
            tail=Image.new('L',im.size);d=ImageDraw.Draw(tail);pts=[q for q in p['trail'] if q[2]>.5];n=len(pts)
            size={'hook':17,'hook2':24,'coming':22,'rally':14,'flew':12}.get(j,15)
            for k in range(n-1,0,-1):
                fade=1-k/n;w=max(2,round(size*fade));a,b=pts[k][:2],pts[k-1][:2];tone=round(165*fade)
                d.line([*a,*b],fill=tone,width=w);d.ellipse((b[0]-w/2,b[1]-w/2,b[0]+w/2,b[1]+w/2),fill=tone)
            bx,by,_=p['ball'];r=size*.6;d.ellipse((bx-r,by-r,bx+r,by+r),fill=0);im.paste(lime,(0,0,1080,1920),tail)
        d=ImageDraw.Draw(im);title=heads[j];im.paste(shade,mask=shade)
        size=min(65,round(579*72/face(72).getlength(title)))
        d.text((686,134),title,font=face(size),anchor='mm',stroke_width=7,fill=lime,stroke_fill=ink)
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
    def pop(at,pitch,amp,decay=53):
        t=np.arange(4100)/rate;z=np.pi*2*t*pitch
        y=(np.sin(z)+.44*np.sin(2.26*z)+.38*rng.standard_normal(t.shape))*np.exp(-t*decay)+.45*np.sin(.44*z)*np.exp(-t*31)
        begin=round(at*rate);audio[begin:begin+len(t)]+=amp*y*np.minimum(1,t*1500)
    def whoosh(at,width,vol):
        n=round(width*rate);u=np.arange(n)/n
        noise=np.convolve(rng.normal(size=n),np.ones(14)/np.sqrt(14),'same')
        a=round(at*rate);audio[a:a+n]+=vol*noise*np.sin(np.pi*u)**2
    cut={}
    for r in tracks:
        t=(r['frame']-1)/fps;cut.setdefault(r['shot'],t)
        if r['hit']:pop(t,785,.05 if r['shot'] in ('coming','rally') else .104)
        # The loose paddle clatters: lower and drier than the ball, louder on harder knocks.
        if 'knock' in r:pop(t,300,min(.10,.03+.011*r['knock']),70)
        if r['shot'] in ('pick','grab','allowed','back','over') and r['frame']>1:
            q0=row[r['frame']-1]['q']
            if row[r['frame']-1]['shot']==r['shot'] and q0<0<=r['q']:pop(t,240,.045,80)
    for shot in ('hook','fault','notime'):pop(cut[shot]+.02,178,.072)
    whoosh(0,.5,.02);whoosh(cut['flew']+.32,.8,.016);whoosh(cut['drop']+.2,.45,.012)
    with wave.open(str(out/'voice.wav'),'wb') as dst:
        dst.setparams((1,2,rate,0,'NONE',''));dst.writeframes((audio.clip(-1,1)*32767).astype('<i2').tobytes())
    sp.run(['ffmpeg','-v','error','-y','-i',str(out/'voice.wav'),'-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000',str(out/'mix.wav')],check=True)

if 'proof' in sys.argv:
    ids=json.loads((out/'samples.json').read_text())+[end]
    sheet=Image.new('RGB',(192*9,341*math.ceil(len(ids)/9)))
    for n,i in enumerate(ids):sheet.paste(draw(i).resize((192,341)),(192*(n%9),341*(n//9)))
    sheet.save(out/'storyboard.jpg',quality=95)
else:
    mix()
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | '+json.loads((out/'script.json').read_text())['title'],str(out/'video.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:write_frames(enc.stdin,draw,total)
    assert enc.returncode==0
    script=json.loads((out/'script.json').read_text())
    (out/'meta.json').write_text(json.dumps(dict(title=script['title'],caption=script['caption'],video=str(out/'video.mp4')),indent=2,ensure_ascii=False)+'\n')
    print('Encoded',total,'frames')
