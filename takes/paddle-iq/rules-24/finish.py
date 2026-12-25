from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import json,sys,bisect,math,subprocess as sp,wave
import numpy as np
root=Path(__file__).resolve().parent
name=sys.argv[1];out=root/name;toe=name=='one-toe'
pd=root.parent;here=pd/'follow-release';original=pd/(name+'-release');closing=root/'outro'
sys.path.insert(0,str(root.parents[2]/'blender'))
from frames import write_frames
tracks=json.loads((out/'tracks.json').read_text())
fps=24
end=len(tracks);outro=json.loads((closing/'tracks.json').read_text());total=end+len(outro)
assert len(outro)==51
for segment in (tracks,outro):
    assert all(row['frame']==i for i,row in enumerate(segment,1))
meta=json.loads((original/'words.json').read_text());n=81 if toe else 88
words=meta['words'][:n];splice=23.735 if toe else 24.71
start=round((23.75 if toe else 24.83)*fps)/fps
assert words[-1]['text']==('legal.' if toe else 'fault.') and words[-1]['end']<splice<start<meta['words'][n]['start']
ending=json.loads((out/'ending/words.json').read_text())
assert start+ending['duration']<end/fps
words.extend(dict(w,start=w['start']+start,end=w['end']+start) for w in ending['words'])
tail=json.loads((here/'words.json').read_text())
words.extend(dict(w,start=w['start']+end/fps,end=w['end']+end/fps) for w in tail['words'])
starts=[w['start'] for w in words]
indices=([2,5,7,10,12,15,16,19,21,24,27,29,32,36,39,41,44,46,49,52,56,59,61,63,65,68,70,73,76,79,81,83,86,89,92,94,97,99] if toe else
         [3,5,8,11,13,16,19,21,23,26,28,31,33,35,37,39,42,44,47,50,51,54,57,59,61,64,68,71,74,77,81,84,86,88,91,93,96,99,101,103])+[len(words)-2,len(words)]
assert len(words)==indices[-1]
(out/'words.json').write_text(json.dumps(dict(words=words,duration=total/fps),indent=2))
(out/'script.txt').write_text(' '.join(w['text'] for w in words)+'\n')
# Reuse the series caption renderer and closing toss; the body is a fresh camera take.
release=(here/'release.py').read_text()
exec(release[release.index('def stamp'):release.index('with wave.open')].replace('total/30','total/fps')+release[release.index('shade=Image.new'):release.index('@lru_cache(2)')])
orange='#ff8558'; ice='#76f5dd'
heads={'toe':'FOOT FAULT?', 'after':'AFTER THE SERVE','rewind':'REWIND','strike':'AT CONTACT','reveal':'AT CONTACT','plant':'ONE FOOT DOWN','line':'FAULT','space':'STEP BACK','clean':'HIT FIRST','step':'THEN STEP','legal':'LEGAL',
       'timing':'AT CONTACT','finish':'AFTER CONTACT','past':'WATCH THE SERVE',
       'sting':'YOUR FAULT?', 'boxes':'WHO RETURNS?', 'kitchen':'KITCHEN LINE','name':'NASTY NELSON','side':'NO BOUNCE','court':'WRONG BOX','focus':'EYES UP','clear':'MOVE ASIDE','land':'LET IT LAND','wrong':'WRONG BOX','theirs':'THEIR FAULT'}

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
        rear,front=p['feet']
        pulse=round(8*math.cos(2*math.pi*u))
        if j=='toe' and u<.69 or j=='line' or j=='reveal' and u>.51:
            a,b=front;r=(149 if j=='toe' else 116 if j=='line' else round(47+85*u))+pulse
            ring(front,r,orange)
            if b+r+125<1510:
                q=(a-r*.69,b+r*.8)
                path([(q[0]-104,q[1]+102),q],orange,10)
                path([(q[0]-49,q[1]+4),q,(q[0]-5,q[1]+48)],orange,10)
        if j in ('after','space','clean','timing'):
            for foot in p['feet']:ring(foot,64+pulse,ice if j=='after' else lime)
        if j=='plant':ring(rear,93+pulse,ice)
        if j=='step':ring(front,74,lime)
        if j=='strike':ring(front,56,orange)
        if j=='timing' or j=='past' and p['t']>.59:ring(ball,54,yellow)
        if j in ('strike','clean','sting','name','side','load','send','land','flight') or j=='clear' and p['t']>.65 or j=='reveal' and u<.31:
            ring(ball,(84 if j in ('sting','name') else 48)+pulse,yellow)
        if 'zones' in p:
            for zone,txt,c in zip(p['zones'],['NO','YES'] if j=='boxes' else ['WRONG','IN'],[orange,lime]):
                path(zone,c,8)
                a=(zone[0][0]+zone[2][0])/2;b=zone[2][1]+.26*(zone[0][1]-zone[2][1])
                d.text((a,b),txt,font=face(50),anchor='mm',stroke_width=5,fill=c,stroke_fill=ink)
            if j=='court':path(p['route'],yellow,6)
            if j!='boxes':
                ring(ball,38,yellow)
                if j=='wrong':ring(p['target'],55+pulse,orange)
        im.paste(shade,mask=shade)
        if j in heads:
            txt=heads[j];c=orange if j in ('line','wrong','court','theirs') else ice if j in ('rewind','after','plant','side','land') else lime
            if j=='reveal' and u>.48:txt='ON THE LINE';c=orange
            size=min(66,round(574*72/face(72).getlength(txt)))
            d.text((682,134),txt,font=face(size),anchor='mm',stroke_width=6,fill=c,stroke_fill=ink)
    k=max(0,bisect.bisect_right(starts,i/fps)-1);j=bisect.bisect_right(indices,k)
    bar=line(j,k-phrases[j][0]);im.paste(bar,(0,1547),bar)
    return im

def mix():
    rate=24000;samples=rate//fps;audio=np.zeros(total*samples);rng=np.random.default_rng(618)
    for folder,offset,count in [(original,0,round(splice*rate)),(out/'ending',round(start*rate),round(ending['duration']*rate)),(here,end*samples,len(outro)*samples)]:
        with wave.open(str(folder/'voice.wav'),'rb') as v:
            assert v.getparams()[:3]==(1,2,rate)
            sound=np.frombuffer(v.readframes(count),dtype='<i2')/32768
            audio[offset:offset+len(sound)]=sound
    def pop(at,pitch,amp):
        t=np.arange(4100)/rate;z=np.pi*2*t*pitch
        y=(np.sin(z)+.44*np.sin(2.26*z)+.38*rng.standard_normal(t.shape))*np.exp(-t*53)+.45*np.sin(.44*z)*np.exp(-t*31)
        begin=round(at*rate);audio[begin:begin+len(t)]+=amp*y*np.minimum(1,t*1500)
    for t in ([7.65,20.92,25.62] if toe else [7.72,19.59,26.71]):pop(t,787,.113)
    for t in ([1.8,19.58,22.08] if toe else [.01,9.12,13.36,20.55]):pop(t,145,.07)
    if not toe:pop(22.1,384,.072)
    for at,width,vol in ([(6.47,.92,.021)] if toe else [(7.72,1.4,.018)]):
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
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | '+('One Toe' if toe else 'The Nasty Nelson'),str(out/'video.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:write_frames(enc.stdin,draw,total)
    assert enc.returncode==0;print('Encoded',total,'frames')
