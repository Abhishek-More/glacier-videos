from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import json,sys,bisect,math,subprocess as sp,wave
import numpy as np
out=Path(__file__).resolve().parent
pd=out.parent;here=pd/'follow-release';original=pd/'shoelaces-release'
sys.path.insert(0,str(out.parents[2]/'blender'))
from frames import write_frames
tracks=json.loads((out/'tracks.json').read_text())
fps=24
end=len(tracks);outro=json.loads((out/'outro/tracks.json').read_text());total=end+len(outro)
assert total==30*fps
for segment in (tracks,outro):
    assert all(row['frame']==i for i,row in enumerate(segment,1))
meta=json.loads((original/'words.json').read_text());words=meta['words'][:91]
assert words[-1]['text']=='shot.' and words[-1]['end']<27.37<meta['words'][91]['start']
tail=json.loads((here/'words.json').read_text())
words.extend(dict(w,start=w['start']+end/fps,end=w['end']+end/fps) for w in tail['words'])
starts=[w['start'] for w in words]
indices=[3,6,9,12,16,19,22,24,27,28,32,35,38,40,43,47,49,52,55,57,60,64,67,70,73,76,79,82,85,88,91,94,96]
assert len(words)==indices[-1]
(out/'words.json').write_text(json.dumps(dict(words=words,duration=total/fps),indent=2))
(out/'script.txt').write_text(' '.join(w['text'] for w in words)+'\n')
# Reuse the series caption renderer and closing toss; the body is a fresh camera take.
release=(here/'release.py').read_text()
exec(release[release.index('def stamp'):release.index('with wave.open')].replace('total/30','total/fps')+release[release.index('shade=Image.new'):release.index('@lru_cache(2)')])
orange='#ff8558'; ice='#76f5dd'
heads={'jam':'TOO EARLY?', 'back':'REWIND','steps':'TWO STEPS IN','follow':'THE RETURN','stuck':'NO ROOM','reset':'TRY AGAIN','hold':'STAY BACK','space':'LET IT BOUNCE','gap':'ROOM TO SWING','third':'THIRD SHOT'}
@lru_cache(5)
def image(f):
    with Image.open(out/'frames'/f'shot_{f:04}.png') as im:return im.convert('RGB')

def draw(i):
    if i>=end:
        with Image.open(out/'outro/frames'/f'shot_{i-end+1:04}.png') as png:im=png.convert('RGB')
        im.paste(shade,mask=shade)
    else:
        p=tracks[i];j=p['shot'];u=p['u'];ball=p['ball'];x,y=ball
        im=image(p['frame']).copy();assert im.size==(1080,1920)
        d=ImageDraw.Draw(im)
        def path(points,color,w=7):
            pts=list(map(tuple,points))
            if len(pts)<2:return
            for width,c in [(w+6,ink),(w,color)]:d.line(pts,fill=c,width=width,joint='curve')
        def ring(point,r,c):
            a,b=point
            if not r+6<a<1074-r or not 180+r<b<1530-r:return
            for w,col in [(13,ink),(7,c)]:
                h=r+w/2;d.ellipse((a-h,b-h,a+h,b+h),outline=col,width=w)
        if j in ('jam','panic','track','stuck','laces','space','gap','swing','soft'):
            ring(ball,76 if j in ('laces','stuck') else 48,yellow)
        if j=='jam':
            path([(x-197,y-199),(x-42,y-46)],orange,10)
            path([(x-96,y-52),(x-42,y-46),(x-50,y-99)],orange,10)
        if j in ('steps','hold'):
            for pt in p['feet']:
                ring(pt,60 if j=='hold' else 70,lime if j=='hold' else orange)
        if j in ('shoulder','strike','opp','drop','hit','serve','go','load') and 58<x<1022 and 240<y<1490:
            if j in ('shoulder','strike','drop','hit'):
                q=[r['ball'] for r in tracks[max(0,i-5):i] if r['shot']==j and all(abs(a)<2600 for a in r['ball'])]
                path(q,ice,5)
            ring(ball,45,yellow)
        if j=='third':
            path(p['route'],ice,7);ring(ball,36,yellow)
        im.paste(shade,mask=shade)
        if j in heads:
            txt=heads[j];c=orange if j in ('steps','stuck') else ice if j in ('follow','back','reset','gap') else lime
            size=min(66,round(574*72/face(72).getlength(txt)))
            d.text((682,134),txt,font=face(size),anchor='mm',stroke_width=6,fill=c,stroke_fill=ink)
    k=max(0,bisect.bisect_right(starts,i/fps)-1);j=bisect.bisect_right(indices,k)
    bar=line(j,k-phrases[j][0]);im.paste(bar,(0,1547),bar)
    return im

def mix():
    rate=24000;samples=rate//fps;audio=np.zeros(total*samples);rng=np.random.default_rng(618)
    for folder,start,count in [(original,0,round(27.37*rate)),(here,end*samples,len(outro)*samples)]:
        with wave.open(str(folder/'voice.wav'),'rb') as v:
            assert v.getparams()[:3]==(1,2,rate)
            sound=np.frombuffer(v.readframes(count),dtype='<i2')/32768
            audio[start:start+len(sound)]=sound
    def pop(at,pitch,amp):
        t=np.arange(4100)/rate;z=np.pi*2*t*pitch
        y=(np.sin(z)+.44*np.sin(2.26*z)+.38*rng.standard_normal(t.shape))*np.exp(-t*53)+.45*np.sin(.44*z)*np.exp(-t*31)
        begin=round(at*rate);audio[begin:begin+len(t)]+=amp*y*np.minimum(1,t*1500)
    for t in [1.73,5.86,12.97,20.52,25.32]:pop(t,787,.113)
    for t in [.16,4.21,12.38,17.53,23.12,27.25]:pop(t,384,.069)
    for t in [7.35,7.77,11.42,12.08]:pop(t,126,.032)
    for start,width,vol in [(9.6,.55,.022),(13.98,2.1,.018),(18.99,.55,.022)]:
        n=round(width*rate);u=np.arange(n)/n
        noise=np.convolve(rng.normal(size=n),np.ones(14)/np.sqrt(14),'same')
        a=round(start*rate);audio[a:a+n]+=vol*noise*np.sin(np.pi*u)**2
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
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | Stop Chasing Your Serve',str(out/'video.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:write_frames(enc.stdin,draw,total)
    assert enc.returncode==0;print('Encoded',total,'frames')
