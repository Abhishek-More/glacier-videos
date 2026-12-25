from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import json,sys,bisect,math,subprocess as sp,wave
import numpy as np
out=Path(__file__).resolve().parent;pd=out.parents[1];here=pd/'follow-release';closing=pd/'rules-24/outro'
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
orange='#ff8558'
heads={'grab':'NEW RULE','cheeks':'NEW RULE','wide':'BLOWING ON IT?','candle':'BLOWING ON IT?','front':'BIRTHDAY CANDLE','work':'IT’S WORKING','follow':'DRIFTING OUT','land':'IT’S OUT',
'stand':'YOU WON IT?','point':'FAULT','caught':'FROM JANUARY 1','fault':'FAULT','live':'NO BLOWING','wave':'NO WAVING','paddle':'NOT A PADDLE','hat':'NOT A HAT','hatwide':'NOT A HAT','says':'IT SAYS HAT',
'moves':'STILL A FAULT','trying':'TRYING COUNTS','look':'WHERE IS IT GOING?','back':'GOING OUT?','letland':'LET IT LAND','drop':'GOING IN?','hit':'HIT IT'}
def draw(i):
    if i>=end:
        with Image.open(closing/'frames'/f'shot_{i-end+1:04}.png') as png:im=png.convert('RGB')
        im.paste(shade,mask=shade)
    else:
        p=tracks[i];j=p['shot']
        with Image.open(out/'frames'/f"shot_{p['frame']:04}.png") as png:im=png.convert('RGB')
        assert im.size==(1080,1920)
        if 'trail' in p:
            # A short comet tail behind the ball, tapering to nothing.
            tail=Image.new('L',im.size);d=ImageDraw.Draw(tail);pts=p['trail'];n=len(pts);size=p['size']*.62
            for k in range(n-1,0,-1):
                fade=1-k/n;w=max(2,round(size*fade));a,b=pts[k][:2],pts[k-1][:2];tone=round(150*fade)
                d.line([*a,*b],fill=tone,width=w);d.ellipse((b[0]-w/2,b[1]-w/2,b[0]+w/2,b[1]+w/2),fill=tone)
            bx,by,_=p['ball'];w=p['size'];d.ellipse((bx-w,by-w,bx+w,by+w),fill=0);im.paste(lime,(0,0,1080,1920),tail)
        d=ImageDraw.Draw(im)
        def path(points,color,w=7):
            pts=list(map(tuple,points))
            if len(pts)<2:return
            for width,c in [(w+6,ink),(w,color)]:d.line(pts,fill=c,width=width,joint='curve')
        def label(x,y,txt,c,size=61):
            d.text((x,y),txt,font=face(size),anchor='mm',stroke_width=7,fill=c,stroke_fill=ink)
        title=heads[j];col=orange if j in ('point','fault','moves') else lime
        if 'route' in p:
            # The ball stays on top of its own path.
            x,y,_=p['ball'];w=p['size'];box=(x-w,y-w,x+w,y+w);keep=im.crop(box);disc=Image.new('L',keep.size);ImageDraw.Draw(disc).ellipse((0,0,2*w-1,2*w-1),fill=255)
            for k in range(0,len(p['route'])-1,2):path([q[:2] for q in p['route'][k:k+2]],yellow,6)
            im.paste(keep,box,disc)
        if 'breath' in p and j!='follow':
            # Short puffs that fade with the breath, only in the air between the lips and the ball.
            pts=[q[:2] for a,b,_ in p['breath'] for q in (a,b)];x0,y0=(min(q[k] for q in pts)-20 for k in (0,1));size=[max(q[k] for q in pts)+20-o for k,o in ((0,x0),(1,y0))]
            for grow,color in ((3,ink),(0,'#eafcff')):
                air=Image.new('L',[4*v for v in size]);m=ImageDraw.Draw(air)
                for a,b,s in p['breath']:
                    s*=p['puff'];w=2*max(4,10*s)+4*grow
                    if s<=.12:continue
                    ends=[(4*(q[0]-x0),4*(q[1]-y0)) for q in (a,b)];m.line(ends,fill=255,width=round(2*w))
                    for x,y in ends:m.ellipse((x-w,y-w,x+w,y+w),fill=255)
                for x,y,w in (p['face'],(*p['ball'][:2],p['size']+5)):m.ellipse([4*v for v in (x-w-x0,y-w-y0,x+w-x0,y+w-y0)],fill=0)
                im.paste(color,(x0,y0),air.resize(size,Image.LANCZOS))
        if j=='letland' and p['bounce']>=0:label(300,470,'OUT',lime,128)
        im.paste(shade,mask=shade)
        if j=='look':a,b,_=p['mark'];label(max(a,190),b+60,'LANDS OUT',orange,54)
        size=min(65,round(579*72/face(72).getlength(title)));label(686,134,title,col,size)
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
        j=r['shot'];t=(r['frame']-1)/fps;first.setdefault(j,t)
        if r['t']==0:pop(t,785,.06)
        if r['hit']==0 and j=='hit':pop(t,785,.104)
        if r['bounce']==0:pop(t,386,.09)
    for j in ('stand','point','says'):pop(first[j],178,.072)
    def air(at,width,vol,smooth=9):
        n=round(width*rate);u=np.arange(n)/n;noise=np.convolve(rng.normal(size=n),np.ones(smooth)/np.sqrt(smooth),'same')
        a=round(at*rate);audio[a:a+n]+=vol*noise*np.sin(np.pi*u)**2
    # Breath under each puff, a soft swish under each fan stroke.
    level=np.repeat([r.get('puff',0) if r['shot']!='land' else 0 for r in tracks],samples);n=len(level)
    level=np.convolve(level,np.ones(1200)/1200,'same');noise=np.convolve(rng.normal(size=n),np.ones(5)/np.sqrt(5),'same');audio[:n]+=.010*level*noise
    for j,rhythm in (('wave',1.55),('paddle',1.55),('hat',1.5),('hatwide',1.5)):
        stop=first['hat' if j=='paddle' else 'paddle' if j=='wave' else 'hatwide' if j=='hat' else 'says'];k=0
        while k/(2*rhythm)<stop:
            if k/(2*rhythm)>=first[j]:air(k/(2*rhythm)-.08,min(.3,total/fps),.016,14)
            k+=1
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
