from pathlib import Path
import json, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
out=Path(__file__).parent
load=lambda name: json.loads((out/(name+'.json')).read_text())
words=load('words')['words']; shots=load('shots'); frames=load('tracks'); script=load('script')
assert ' '.join(w['text'] for w in words)==' '.join(b['narration'] for b in script['beats'])
assert len(shots)==len(script['beats'])==8
fps=30; length=len(frames)/fps
endpoints=[3,6,8,11,14,16,19,21,24,27,30,33,37,41,43,47,51,56,60,63,66,70,74,79,82,86,90,92,95,98,101,105,109,111,115,119,123,127,131,133,135,139]
# Extend the outgoing angles to the exact cut instead of flashing a two-frame wide shot.
for i in range(658,660):frames[i]=frames[657]
frames[1196:1198]=[frames[1195]]*2
assert endpoints[-1]==len(words)
orange='#ff8558';ice='#76f5dd';yellow='#ffe183';ivory='#fffbef';ink='#081327'
@lru_cache(None)
def face(size,index=8):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=index)
@lru_cache(None)
def line(first,last,now):
    texts=[w['text'] for w in words[first:last]]
    font=face(min(75,int(75*870/face(75).getlength(' '.join(texts)))))
    strip=Image.new('RGBA',(1080,122));d=ImageDraw.Draw(strip)
    x=(1040-font.getlength(' '.join(texts)))/2
    for i,v in enumerate(texts,first):
        d.text((x,84),v,font=font,anchor='ls',fill=yellow if i==now else 'white',stroke_width=6,stroke_fill=ink)
        x+=font.getlength(v+' ')
    assert x<1050
    return strip

def stamp(t):
    ms=round(t*1000);return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
with (out/'back-flag.srt').open('w') as sub:
    for j,(a,b) in enumerate(zip([0]+endpoints,endpoints),1):
        start=words[a]['start'];end=words[b]['start'] if b<len(words) else words[b-1]['end']+.22
        text=' '.join(x['text'] for x in words[a:b]);print(j,stamp(start)+' --> '+stamp(end),text,'',sep='\n',file=sub)
        for k in range(a,b):line(a,b,k)

shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(219*max(0,1-y/480,(y-1360)/560)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920))
brand=ImageDraw.Draw(shade)
for x in (73,94):brand.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=orange)
brand.text((137,134),'CRUX LAB',font=face(35),anchor='lm',fill=ivory)
brand.text((971,134),'TECHNIQUE    /    BACK FLAG',font=face(29,6),anchor='rm',fill=ivory)
brand.text((520,1690),'AI-generated voice   ·   3D illustration',font=face(28,4),anchor='mm',fill='#d7e2ec')
@lru_cache(6)
def source(num):
    with Image.open(out/'frames'/f'shot_{num:04}.png') as frame:return frame.convert('RGB')

def draw(i):
    t=i/fps;p=frames[i];beat=p['beat'];shot=shots[beat];color=orange if beat<2 else ice
    img=source(p['frame']).copy();d=ImageDraw.Draw(img)
    def ring(pt,r,c,phase=0):
        x,y=pt;r+=round(12*max(0,1-phase*4)**2)
        for stroke,w in ((ink,13),(c,7)):
            a=r+w//2;d.ellipse((x-a,y-a,x+a,y+a),outline=stroke,width=w)
    def path(pts,c):
        for w,col in ((12,ink),(6,c)):d.line(pts,fill=col,width=w,joint='curve')
    def arrow(a,b,c):
        x,y=b;ang=math.atan2(y-a[1],x-a[0]);path([a,b],c)
        path([(x-28*math.cos(ang-.6),y-28*math.sin(ang-.6)),b,(x-28*math.cos(ang+.6),y-28*math.sin(ang+.6))],c)
    def hinge(progress):
        x,y=p['right'];u,v=p['foot']
        for j in range(int(progress*24)):
            path([(x+(u-x)*h/24,y+(v-y)*h/24) for h in [j,j+.52]],color)
        ring((x,y+14),51,color,.4)
        if progress>.96:ring((u,v-16),51,color,.4)
    def trail(start,k,c,dy):
        pts=[(f[k][0],f[k][1]+dy) for f in frames[round(start*fps):i+1:2]]
        if len(pts)>1:path(pts,c)
    if p['view']=='target' and t<3:
        ring((p['goal'][0]-9,p['goal'][1]+57),131,yellow,t+.2)
    elif t<8.4:
        if t<3.81:ring((p['hand'][0]+27,p['hand'][1]+18),53,yellow,t-2.5)
        else:
            x,y=p['hips'];ring((x,y),84,orange,t-3.81);arrow((x-213,y),(x-105,y),orange)
    elif t<12:
        hinge(min(1,(t-8.4)/1.45))
    elif t<15:
        ring((p['shoe'][0],p['shoe'][1]-39),63,ice,.5)
    elif t<18.33:
        if t>16.96:
            for k in ['right','hand']:ring((p[k][0],p[k][1]+18),52,ice,t-17)
    elif p['view']=='plant': ring((p['foot'][0],p['foot'][1]-61),129,ice,t-18.33)
    elif p['view']=='sink':
        x,y=p['hips'];arrow((x-201,y-254),(x-201,y-57),ice)
    elif p['view']=='hands':ring((p['hand'][0],p['hand'][1]+30),77,ice,t-22)
    elif 23.93<=t<28.23:
        trail(23.94,'shoe',ice,-50);ring((p['shoe'][0],p['shoe'][1]-45),64,ice,t-24)
    elif 28.27<=t<30.6 or 42.4<=t<45.2:
        trail(28.28 if t<31 else 42.42,'shoe',ice,-61);ring((p['shoe'][0],p['shoe'][1]-55),72,ice,.4)
    elif 30.6<=t<34.96:
        hinge(min(1,(t-30.6)*1.67));x,y=p['hips'];ring((x,y),61,yellow,.5)
    elif 36.4<=t<39.9:
        x,y=p['hand'];ring((x+79,y+39),87,ice,t-36.4)
    elif 39.94<=t<42.4:
        ring((p['hand'][0],p['hand'][1]+20),52,orange,t-39.94)
    elif 45.2<=t<48.13:
        ring((p['goal'][0]-1,p['goal'][1]+25),64,ice,t-45.2)
    elif t>=48.55:ring((p['goal'][0]+4,p['goal'][1]+53),121,ice,t-48.55)
    # Subtle linear push on the locked-off instructional shots; keep the overlays pinned to their targets.
    start=next(j for j in range(i,-1,-1) if j==0 or frames[j-1]['view']!=p['view'])
    scale=1+.048*min(1,(i-start)/170)
    if scale>1:
        w,h=1080/scale,1920/scale;x=(1080-w)/2;y=(1920-h)/2
        img=img.resize((1080,1920),Image.Resampling.BILINEAR,box=(x,y,x+w,y+h))
    img.paste(shade,mask=shade);d=ImageDraw.Draw(img)
    title='Try a back flag' if 12<=t<15 else shot['label']
    size=min(73,int(73*885/face(73).getlength(title)))
    d.text((73,231),title,font=face(size),fill=ivory,stroke_width=3,stroke_fill=ink,anchor='lm')
    for j in range(8):
        x=76+j*111;d.rounded_rectangle((x,300,x+99,306),3,fill=color if j<=beat else '#5f7285')
    now=max(k for k,w in enumerate(words) if w['start']<=t);g=next(j for j,b in enumerate(endpoints) if b>now)
    if t<words[now]['end']+.43 or now==138:
        strip=line(endpoints[g-1] if g else 0,endpoints[g],now);img.paste(strip,(0,1547),strip)
    return img

def mix():
    with wave.open(str(out/'voice.wav')) as f:
        rate=f.getframerate();voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')/32768
    body=np.zeros(round(rate*length));body[:len(voice)]=voice; pad=np.zeros_like(body);rng=np.random.default_rng(700)
    def hit(at,freq,amp,decay,noise=0,attack=.006):
        start=round(at*rate);chunk=pad[start:start+int(rate*1.3)];t=np.arange(len(chunk))/rate
        tone=np.sin(2*math.pi*freq*t)+.2*np.sin(2*math.pi*2.002*freq*t)
        if noise:tone=(1-noise)*tone+noise*np.convolve(rng.standard_normal(len(t)),[.25,.5,.25],'same')
        chunk+=amp*tone*np.exp(-t*decay)*np.minimum(1,t/attack)*np.minimum(1,(1.3-t)*20)
    for j in range(82):
        at=.12+j*.6
        if 5.6<at<7.2 or 37.7<at<40 or at>47.9: continue
        root=[146.83,130.81,110,98][j//8%4]
        if j%2==0:hit(at,root/2,.024,4);hit(at,58,.051,17)
        if j%8 in (0,3,4,6):hit(at,root*[2,3,3,3,4,6,3,4][j%8],.014,4.6)
        hit(at+.3,0,.012,39,1)
    for t in (2.38,4.39,12.94,24.76,26.03,29.38,42.49,47.46):hit(t,0,.022,5,1,.14)
    for t in (6.53,8.94,9.95,18.76,21.1,32.34,37.8,41.87,48.55):
        hit(t,134,.079,22,.22);hit(t,0,.045,29,1)
    for i,n in enumerate([293.66,440,587.33]):hit(48.53+i*.103,n,.038,5)
    pad[-rate//2:]*=np.linspace(1,0,rate//2);body+=pad
    with wave.open(str(out/'mix.wav'),'wb') as f:
        f.setparams((1,2,rate,0,'NONE',''));f.writeframes((body*30000/max(abs(body))).astype('<i2').tobytes())

if 'proof' in sys.argv:
    sheet=Image.new('RGB',(4*270,4*480))
    for j,t in enumerate([.94,3.1,5.4,7.9,13.95,17.45,19,20.95,25.85,27.9,32.3,37.94,41.39,44.51,47.68,48.96]):
        idx=round(t*30)
        if (out/'frames'/('shot_%04d.png'%frames[idx]['frame'])).exists():sheet.paste(draw(idx).resize((270,480)),(j%4*270,j//4*480))
    sheet.save(out/'storyboard.jpg',quality=94)
else:
    mix();cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(out/'mix.wav'),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','160k','-c:v','h264_videotoolbox','-q:v','80','-profile:v','high','-movflags','+faststart','-metadata','title='+script['title'],str(out/'video.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for i in range(len(frames)):enc.stdin.write(draw(i).tobytes())
    if enc.returncode:raise SystemExit(enc.returncode)
