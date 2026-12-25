from pathlib import Path
import sys,math,json,subprocess as sp,uuid,bisect,wave
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
pd=Path(__file__).resolve().parents[1];here=pd/'follow-release';name=sys.argv[1];src=pd/(name+'-release')
sys.path.insert(0,str(pd.parents[1]/'blender'))
from frames import write_frames
if not (src/'id').exists():(src/'id').write_text(str(uuid.uuid4()))
out=pd.parent/(src/'id').read_text().strip();out.mkdir(exist_ok=True)
meta=json.loads((src/'words.json').read_text());tail=json.loads((here/'words.json').read_text());words=meta['words'];n=len(words);motion=json.loads((src/'motion.json').read_text());end=len(motion)+7;total=end+64
words.extend(dict(w,start=w['start']+end/30,end=w['end']+end/30) for w in tail['words']);starts=[w['start'] for w in words]
(out/'words.json').write_text(json.dumps(dict(words=words,duration=total/30),indent=2))
indices={'shoelaces':[3,6,9,12,16,19,22,24,27,28,32,35,38,40,43,47,49,52,55,57,60,64,67,70,73,76,79,82,85,88,91,94,97,99], 'one-toe':[2,4,7,10,12,16,19,21,24,27,29,32,36,39,41,44,46,50,53,56,59,61,65,68,70,73,76,79,81,83,85,89,90,93,95], 'nelson':[3,5,8,10,13,16,19,22,26,28,31,35,37,39,42,44,47,51,54,58,61,64,68,71,74,77,81,84,86,88,90,93,96,99]}[name]
assert indices[-1]==n and total>=900
indices=indices+[n+3,n+5];voice=src
# Same word highlighting, brand lockup and original signed-off Brian outro as the first three takes.
release=(here/'release.py').read_text();exec(release[release.index('def stamp'):release.index("reader=['ffmpeg'")])
ice='#76f5dd';orange='#ff8558';white='#fffbf1'
heads={'jam':'TOO EARLY?','go':'THE SERVE','steps':'TWO STEPS IN','back':'REWIND','deep':'LET IT BOUNCE','stuck':'NO ROOM','reset':'RUN IT BACK','hold':'STAY BACK','space':'ROOM TO SWING','third':'THIRD SHOT','toe':'FOOT FAULT?','after':'AFTER THE SERVE','rewind':'REWIND','contact':'AT CONTACT','strike':'AT CONTACT','zoom':'ON THE LINE','rear':'ONE FOOT DOWN','illegal':'FAULT','adjust':'STEP BACK','clean':'HIT FIRST','step':'THEN STEP','legal':'LEGAL','bam':'YOUR FAULT?','roles':'WHO RETURNS?','name':'NASTY NELSON','serve':'NO BOUNCE','fault':'YOUR FAULT','boxes':'WRONG BOX','focus':'EYES UP','dodge':'MOVE ASIDE','wrong':'WRONG BOX','rage':'THEIR FAULT'}
@lru_cache(4)
def frame(f):
    with Image.open(src/'frames'/f'shot_{f:04}.png') as im:return im.convert('RGB')
def draw(i):
    ii=min(i,len(motion)-1);p=motion[ii];j=p['shot'];a=p['a'];u=p['u'];ball=p['ball'];mark=p['mark'];feet=p['feet'];t=i/30
    if i>=end:im=closing((i-end)//2*2+1).copy()
    else:
        im=frame(p['frame']).copy();assert im.size==(1080,1920);d=ImageDraw.Draw(im)
        def path(points,color,w=7):
            pts=[tuple(q) for q in points]
            if len(pts)<2:return
            for width,c in [(w+7,ink),(w,color)]:d.line(pts,fill=c,width=width,joint='curve')
        def ring(pt,r,c):
            x,y=pt;r+=4*math.sin(9*t)
            if not 0<x<1080 or not 0<y<1870:return
            for w,col in [(15,ink),(8,c)]:
                h=r+w/2;d.ellipse((x-h,y-h,x+h,y+h),outline=col,width=w)
        def pointer(pt,c,delta=(-135,-166),rad=66):
            x,y=pt;dx,dy=delta;theta=math.atan2(dy,dx);tip=(x+rad*math.cos(theta),y+rad*math.sin(theta));path([(x+dx,y+dy+8*math.sin(9*t)),tip],c,9);path([(tip[0]+37*math.cos(theta+e),tip[1]+37*math.sin(theta+e)) for e in [-.59]]+[tip,(tip[0]+37*math.cos(theta+.59),tip[1]+37*math.sin(theta+.59))],c,9)
        def label(pos,txt,c,sz):d.text(pos,txt,font=face(sz),anchor='mm',stroke_width=6,fill=c,stroke_fill=ink)
        def track(color):
            q=[motion[k]['ball'] for k in range(max(0,ii-8),ii+1,2) if motion[k]['shot']==j and all(abs(z)<4500 for z in motion[k]['ball'])];path(q[:-1],color,6)
        if j in ('jam','panic','laces','stuck','track'):
            if a<2.14:ring(ball,56 if j not in ('stuck','laces') else 94,yellow)
            if j=='jam':pointer(ball,orange,(-149,-201),75)
        if j in ('back','steps','hold','safe'):
            for pt in feet:ring(pt,65 if j!='safe' else 73,orange if j in ('back','steps') else lime)
        if j in ('go','rush','opp','swing','incoming','dodge','land','line','hit','clean') and 42<ball[0]<1025 and 350<ball[1]<1490:
            track(lime);ring(ball,55,yellow)
        if j in ('third','deep','serve','boxes','wrong','roles'):
            if p['zones']:
                for q,c in zip(p['zones'],[orange,lime]):
                    path(q+[q[0]],c,6);x=sum(z[0] for z in q)/4;y=sum(z[1] for z in q)/4;label((x-67 if c==orange else x,y),'NO' if c==orange else 'YES',c,43)
            if j!='roles':
                frac={'third':(a-2.3)/.7,'deep':a-1,'serve':a/1.4,'boxes':u,'wrong':1}[j];path(p['path'][:max(0,round(frac*20)+1)],orange if j in ('deep','serve','boxes','wrong') else ice,7)
                ring(ball if j!='wrong' else mark,39,yellow)
            else:
                x,y=p['zones'][1][-1];pointer((x+117,y-48),lime,(178,75),39)
        if j=='space':ring(mark,57,ice)
        if j in ('toe','zoom','illegal','contact','clean','plant','adjust','step','legal'):
            c=orange if j in ('toe','zoom','illegal','contact','plant') or (j=='adjust' and u<.33) else lime
            rad=126 if j in ('toe','zoom') else 86 if j=='illegal' else 59;ring(mark,rad,c)
            if j in ('toe','zoom','illegal'):pointer(mark,c,(-220,206),rad+11)
        if j in ('rear','after'):
            for pt in feet[1 if j=='rear' else 0:]:ring(pt,88,ice)
        if j in ('contact','strike'):ring(ball,69 if j=='contact' else 94,yellow)
        if j in ('bam','fault','name') and a<1.13:
            ring(ball,91 if j=='bam' else 66,yellow)
            if j=='bam':pointer(ball,orange,(-205,152),105)
        im.paste(shade,mask=shade)
        if j in heads:
            txt=heads[j];sz=min(105 if j in ('jam','toe','bam') else 74,round(854*86/face(86).getlength(txt)));c=orange if j in ('steps','stuck','zoom','illegal','fault','boxes','wrong') else ice if j in ('rewind','back','reset','after') else lime
            if j in ('go','hold','steps','deep','third','clean','contact','legal','roles','boxes','serve','wrong','space','dodge','rage','focus','name','fault','plant','rewind','after','adjust','step'):
                label((682,134),txt,c,min(60,round(550*72/face(72).getlength(txt))))
            else:label((525,270),txt,c,sz)
    k=max(0,bisect.bisect_right(starts,i/30)-1);idx=bisect.bisect_right(indices,k);bar=line(idx,k-phrases[idx][0]);im.paste(bar,(0,1547),bar);return im
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(out/'voice.wav'),'-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | '+name,str(out/'video.mp4')]
with sp.Popen(cmd,stdin=sp.PIPE) as enc:write_frames(enc.stdin,draw,total)
assert enc.returncode==0;print(name,out,total,total/30)
