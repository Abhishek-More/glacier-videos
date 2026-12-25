from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import json,sys,bisect,math,subprocess as sp,wave
import numpy as np
root=Path(__file__).resolve().parent
name=sys.argv[1];out=root/name;pd=root.parent;here=pd/'follow-release';closing=pd/'rules-24/outro'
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
heads={
'quiz1':'WHICH IS OUT?', 'quiz2':'WHICH IS OUT?', 'quiz3':'WHICH IS OUT?', 'windup':'SERVE 1', 'smoke':'SERVE 1', 'deep':'SERVE 1','call':'CALLED OUT','back':'IN OR OUT?', 'review':'REWIND', 'base':'BASELINE','second':'SERVE 2','follow':'SERVE 2','split':'WRONG BOX?', 'point':'CENTERLINE','box':'CENTERLINE','third':'SERVE 3','shallow':'SERVE 3','edge':'IN OR OUT?', 'fault':'FAULT','kitchen':'KITCHEN LINE','target':'PAST THE LINE','answer':'THE CALLS',
'outside':'OFF THE COURT?', 'wide':'BOTH ON ONE SIDE','shoes':'OUTSIDE','pointing':'EMPTY HALF','partner':'ON PURPOSE','empty':'EMPTY HALF','stack':'STACKING','left':'YOUR TARGET','right':'YOUR RETURN','return':'YOU RECEIVE','sideline':'PARTNER WAITS','end':'SAME END','signal':'AGREE FIRST','send':'THE SERVE','hit':'RETURN DEEP','depth':'BUY TIME','switch':'CROSS LEFT','inside':'PARTNER IN','pair':'AT THE KITCHEN','cover':'BOTH COVERED',
'puzzle':'SERVER TWO?', 'puzzled':'FIRST SERVE','count':'OPENING CALL','who':'SERVER ONE?', 'nobody':'NOT YET','four':'SIDE-OUT SCORING','ours':'YOUR SCORE','theirs':'THEIR SCORE','number':'SERVER NUMBER','two':'NORMAL TURN','start':'OPENING TURN','only':'ONE SERVER','onTwo':'START ON TWO','first':'FIRST SERVE','long':'FIRST SERVE','miss':'LONG','grab':'YOUR PARTNER?', 'no':'NO TURN','change':'SIDE OUT','new':'THEIR SERVE','still':'NO POINTS','one':'SERVER ONE','lost':'THEIR SERVE','wideMiss':'LONG','next':'THEIR PARTNER','last':'SERVER TWO'}
quiz=[]
if name=='paint':
    for num in range(1,4):
        r=next(row for row in tracks if row['shot']=='quiz'+str(num) and row['dt']==0)
        with Image.open(out/'frames'/f"shot_{r['frame']:04}.png") as frame:
            y=r['land'][1];quiz.append(frame.crop((0,y-217,1080,y+217)).convert('RGB'))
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
        now=i/fps;col=lime;title=heads[j]
        def arrow(seg,c,progress=1):
            (ax,ay),(bx,by)=seg;dx=bx-ax;dy=by-ay;a=math.atan2(dy,dx)
            q=(ax+dx*progress,ay+dy*progress);path([(ax,ay),q],c,11)
            path([(q[0]-41*math.cos(a-.53),q[1]-41*math.sin(a-.53)),q,(q[0]-41*math.cos(a+.53),q[1]-41*math.sin(a+.53))],c,10)
        if 'route' in p:
            path(p['route'],yellow,7);ring(ball,37,yellow)
        if name=='paint':
            if j.startswith('quiz') or j=='answer':
                im.paste(ink,(0,0,1080,1920));answer=j=='answer'
                for n,(band,txt) in enumerate(zip(quiz,['BASELINE','CENTER','KITCHEN'])):
                    y=214+445*n;im.paste(band,(0,y));active=n==int(j[-1])-1 if not answer else True
                    c=(lime if n!=2 else orange) if answer else yellow if active else 'white'
                    label(149,y+217,str(n+1),c,105);ring((540,y+217),94+int(14*math.sin(now*5+n)),c)
                    if answer:label(820,y+217,'IN' if n<2 else 'OUT',c,86)
                    if active:path([(0,y+425),(max(3,1080*u),y+425)],c,11)
            if j in ('back','review','base','split','point','edge','fault'):
                col=orange if j=='fault' else ice;ring(ball,80+pulse,yellow)
                if abs(p['dt'])<.016:ring(p['land'],108+pulse,col)
            if j in ('second','third','smoke','follow','windup'):ring(ball,57+pulse,yellow)
            if j=='call':label(530,363,'OUT!',orange,109)
            if j=='base' and now>=11.79 or j=='box' and now>=20.03:label(540,364,'IN',lime,128)
            if j in ('box','target','kitchen'):
                zone='kitchen' if j=='kitchen' else 'box';col=orange if zone=='kitchen' else lime
                path(p[zone],col,11);ring(p['land'],53+pulse,col)
            if j=='fault':label(540,388,'OUT',orange,119)
        elif name=='stack':
            blue=p['hips'][1];green=p['hips'][3]
            if j in ('wide','stack','empty','left','right','end'):
                if j in ('empty','wide','left'):path(p['left'],orange if j!='left' else ice,9)
                if j in ('right','end'):path(p['right'],yellow,9)
                if j in ('wide','empty','stack'):label(324,926,'EMPTY',orange,64)
                if j in ('left','right'):label(321 if j=='left' else 731,917,'LEFT' if j=='left' else 'RIGHT',ice if j=='left' else yellow,75)
                ring(blue,65+pulse,yellow);ring(green,62+pulse,ice)
            if j in ('outside','sideline'):ring((green[0],green[1]+349),155+pulse,ice)
            if j in ('return','hit','send','right'):ring(ball,49,yellow)
            if j=='switch':
                for k,spot,c in [(0,blue,yellow),(1,green,ice)]:
                    arrow(p['arrows'][k],c,min(1,.16+u*1.53));ring(spot,56,c)
            if j=='inside':ring((green[0],green[1]+245),138+pulse,ice)
            if j=='cover':
                for pt,txt,c in [(blue,'YOU',yellow),(green,'PARTNER',ice)]:
                    ring(pt,74+pulse,c);label(pt[0]-42,pt[1]+192,txt,c,53)
        else:
            if j in ('puzzle','puzzled','count','ours','theirs','number','onTwo','new','one','still','next','last'):
                digit=1 if p['key']=='red' else 2
                active={'ours':0,'theirs':1}.get(j,2)
                if j in ('count','one','last'):active=int(now>=dict(count=4.59,one=32.49,last=37.08)[j])+int(now>=dict(count=5.08,one=32.97,last=37.5)[j])
                y=340 if j in ('ours','theirs','still') else 315
                for k,n in enumerate([0,0,digit]):
                    c=yellow if k==active else 'white';x=346+194*k
                    d.rounded_rectangle((x-87,y-92,x+87,y+92),19,fill=ink,outline=c,width=6 if k==active else 2)
                    label(x,y-4,str(n),c,134+int(6*math.sin(now*6)) if k==active else 124)
            if j in ('ours','theirs','two','start','still'):
                pair=[0,2] if j in ('ours','two','start') else [1,3]
                for n,k in enumerate(pair):
                    pos=p['hips'][k];c=ice if k in (0,2) else orange
                    txt={'two':['1','2'],'start':['2','NO TURN'],'still':['1','2']}.get(j,['',''])[n]
                    if txt:label(pos[0],pos[1]+332,txt,orange if txt=='NO TURN' else c,63)
                    else:ring(pos,(151 if j=='theirs' else 179)+pulse,c)
            if j in ('first','only','one','last','new','onTwo'):ring(ball,51+pulse,yellow)
            if j in ('miss','wideMiss'):
                col=orange;ring(ball,71+pulse,yellow);ring(p['land'],94,orange)
                if j=='miss' and u>.35:label(521,395,'6 IN LONG',orange,83)
            if j=='change':label(540,915,'SIDE OUT',yellow,104)
            if j=='no':col=orange
        im.paste(shade,mask=shade)
        size=min(65,round(579*72/face(72).getlength(title)));label(686,134,title,col,size)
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
        if (r['t']==0 and (name!='stack' or j=='send')) or r.get('rt')==0:pop(t,785,.104)
        if r.get('dt')==0 and j!='review' and not j.startswith('quiz') and j!='answer':pop(t,386,.069)
    for at in {'paint':[0,1.33,2.66,11.79,20.03,25.74,30.23],'stack':[.02,3.06,8.58,13.36,26.43],'score':[.02,4,4.59,5.08,24.93,27.34,29.22,32.97,37.5]}[name]:pop(at,178,.072)
    if name=='stack':
        for at in (12.7,21.9):pop(at,386,.07)
    for at,width,vol in [{'paint':(14.23,1.44,.018),'stack':(22.74,1.89,.018),'score':(28,1.19,.022)}[name]]:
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
