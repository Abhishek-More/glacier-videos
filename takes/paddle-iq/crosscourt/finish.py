from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import json,sys,bisect,math,subprocess as sp,wave
import numpy as np
root=Path(__file__).resolve().parent
out=root;pd=out.parent;here=pd/'follow-release';closing=pd/'rules-24/outro'
from itertools import accumulate
sys.path.insert(0,str(root.parents[2]/'blender'))
from frames import write_frames
tracks=json.loads((out/'tracks.json').read_text())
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
heads={'snag':'INTO THE NET','drop':'INTO THE NET','lane':'DOWN THE LINE','feed':'SHORT BOUNCE','strike':'DINK','straight':'STRAIGHT AHEAD','tape':'THE TAPE','net':'NET HEIGHT','edge':'SIDELINE','middle':'CENTER','extra':'LOWER CENTER','rise':'COMPARE PATHS','lift':'SOFT LIFT','clear':'OVER THE MIDDLE','land':'IN THE KITCHEN','replay':'FULL SPEED','room':'CROSSCOURT','low':'LOWER NET','finish':'SOFT LANDING'}
def draw(i):
    if i>=end:
        with Image.open(closing/'frames'/f'shot_{i-end+1:04}.png') as png:im=png.convert('RGB')
        im.paste(shade,mask=shade)
    else:
        p=tracks[i];j=p['shot'];u=p['u'];ball=p['ball'];x,y=ball
        with Image.open(out/'frames'/f"shot_{p['frame']:04}.png") as png:im=png.convert('RGB')
        assert im.size==(1080,1920)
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
        pulse=round(6*math.cos(2*math.pi*u))
        def label(x,y,txt,c,size=61):
            d.text((x,y),txt,font=face(size),anchor='mm',stroke_width=7,fill=c,stroke_fill=ink)
        if j in ('snag','drop','lane','strike','straight','tape','lift','clear','low'):
            radius={'snag':113,'tape':102,'drop':62,'strike':70}.get(j,47)
            ring(ball,radius+pulse,orange if j in ('snag','drop','tape') else yellow)
        if j in ('edge','middle'):
            base,top,_=p['ruler'];a,b=top;c=orange if j=='edge' else ice
            q=base[1]-round((base[1]-b)*min(1,u*3))
            path([(a,base[1]),(a,q)],c,9)
            for yy in (q,base[1]):path([(a-42,yy),(a+42,yy)],c,9)
            if u>.31:label(a-181,(b+base[1])/2,'36 IN' if j=='edge' else '34 IN',c,81)
        if j=='extra':
            _,top,high=p['ruler'];a,b=top;h=high[1]
            for x0 in range(158,916,52):path([(x0,h),(x0+25,h)],orange,6)
            path([(155,b),(925,b)],ice,8)
            path([(a,h),(a,b)],yellow,9)
            label(540,1234,'2 INCHES LOWER',ice,69)
        if 'route' in p:
            if j=='rise':
                start,stop=p['line'];x0,y0=start;dx=stop[0]-x0;dy=stop[1]-y0
                for n in range(0,24,2):path([(x0+dx*i/24,y0+dy*i/24) for i in (n,n+1)],orange,8)
                ring(stop,38,orange)
            route=p['route'];length=min(41,max(0,round(p['t']/.808*40)+1))
            path(route[:length],lime,9)
            if length>28:ring(route[-1],50+pulse,lime)
            ring(ball,31,yellow)
        if 'target' in p:
            ring(p['target'],73+pulse,lime);ring(ball,42,yellow)
        im.paste(shade,mask=shade)
        txt='FULL SPEED' if j=='again' else heads[j];c=orange if j in ('snag','drop','lane','straight','tape','edge') else ice if j in ('middle','extra','net','rise','replay','again') else lime
        if j not in ('snag','strike'):label(682,134,txt,c,min(65,round(575*72/face(72).getlength(txt))))
        if j=='again':return im
    k=max(0,bisect.bisect_right(starts,i/fps)-1);j=bisect.bisect_right(indices,k)
    bar=line(j,k-phrases[j][0]);im.paste(bar,(0,1547),bar)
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
    for r in tracks:
        j=r['shot'];t=(r['frame']-1)/fps
        if r['t']==0:pop(t,785,.104)
        if j in ('land','finish','replay','again') and r['t']>=.808 and tracks[r['frame']-2]['t']<.808:pop(t,382,.075)
    for t in [0,4.12,7.44,11.96]:pop(t,148,.064)
    for t in [4.16]:pop(t,382,.065)
    for at,width,vol in [(16.08,2.22,.017)]:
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
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | '+'Why Dink Crosscourt?',str(out/'video.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:write_frames(enc.stdin,draw,total)
    assert enc.returncode==0;print('Encoded',total,'frames')
