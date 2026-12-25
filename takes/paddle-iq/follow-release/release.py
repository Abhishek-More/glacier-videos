from pathlib import Path
import sys,json,bisect,subprocess as sp,math,wave,uuid,os
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
here=Path(__file__).resolve().parent;pd=here.parent
name=sys.argv[1];erne=name=='erne';src=pd/(name+'-release');src.mkdir(exist_ok=True)
voice=pd/'erne-voices-115/Brian-1.15x' if erne else src
video=pd/'erne-brian-115/Erne.mp4' if erne else src/'body.mp4'
if not (src/'id').exists():(src/'id').write_text(str(uuid.uuid4()))
out=pd.parent/(src/'id').read_text().strip();out.mkdir(exist_ok=True)
meta=json.loads((voice/'words.json').read_text());tail=json.loads((here/'words.json').read_text());words=meta['words'];n=len(words)
probe=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,width,height,r_frame_rate','-of','json',str(video)]))['streams'][0]
assert (probe['width'],probe['height'],probe['r_frame_rate'])==(1080,1920,'30/1')
body=int(probe['nb_frames']);assert abs(body/30-meta['duration'])<.5
end=max(body,math.ceil((meta['duration']+.23)*30));total=end+64
words.extend(dict(w,start=w['start']+end/30,end=w['end']+end/30) for w in tail['words']);starts=[w['start'] for w in words]
assert ' '.join(w['text'] for w in words[n:])=='Follow for more pickleball tips.'
(out/'words.json').write_text(json.dumps(dict(words=words,duration=total/30),indent=2))
ends={'partner':[3,6,9,13,16,18,20,23,26,28,30,34,36,38,41,45,46,49,52,55,57,60,63,67,70,74,76,78,81,83,87,90,92,95,97], 'atp':[3,5,7,9,12,15,18,21,24,27,29,32,36,41,44,47,50,52,56,60,63,65,68,71,74,77,81,84,88,91,94,98,101,103,107,109,112,115]}
if erne:
    import itertools
    sizes=[len(k.splitlines()[-1].split()) for k in (pd/'erne-brian-115/Erne.srt').read_text().strip().split('\n\n')];ends[name]=list(itertools.accumulate(sizes))
indices=ends[name];assert indices[-1]==n
indices=indices+[n+3,n+5]
def stamp(t):
    ms=round(t*1000);return '00:00:%02d,%03d'%(ms//1000,ms%1000)
@lru_cache(None)
def face(size):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=8)
ink='#081327';lime='#deff38';yellow='#ffe183'
phrases=[]
with (out/'captions.srt').open('w') as srt:
    for j,(a,b) in enumerate(zip([0]+indices,indices)):
        text=' '.join(w['text'] for w in words[a:b]).replace("'",'’').replace('A T P.', 'ATP.');phrases.append((a,text))
        print(j+1,stamp(starts[a])+' --> '+stamp(starts[b] if b<len(starts) else total/30),text,'',sep='\n',file=srt)
@lru_cache(14)
def line(j,now):
    a,text=phrases[j];font=face(min(75,int(75*740/face(75).getlength(text))));x=(1040-font.getlength(text))/2
    strip=Image.new('RGBA',(1080,122));d=ImageDraw.Draw(strip)
    for k,w in enumerate(text.split()):
        color=yellow if k==now or (w=='ATP.' and now>=k) else 'white'
        d.text((x,84),w,font=font,anchor='ls',fill=color,stroke_width=6,stroke_fill=ink);x+=font.getlength(w+' ')
    assert x<1050;return strip
with wave.open(str(out/'voice.wav'),'wb') as mix:
    mix.setparams((1,2,24000,0,'NONE',''))
    for folder,limit in [(voice,end),(here,total)]:
        with wave.open(str(folder/'voice.wav'),'rb') as f:
            assert f.getparams()[:3]==(1,2,24000);mix.writeframes(f.readframes(f.getnframes()))
        assert mix.getnframes()<=limit*800;mix.writeframes(bytes(2*(limit*800-mix.getnframes())))
shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(222*max(0,1-y/495,(y-1330)/590)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920))
d=ImageDraw.Draw(shade)
for x in (73,94):d.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=lime)
d.text((137,134),'PADDLE IQ',font=face(35),anchor='lm',fill='#FFFBF1')
@lru_cache(2)
def closing(frame):
    with Image.open(here/'frames'/f'shot_{frame:04}.png') as png:img=png.convert('RGB')
    img.paste(shade,mask=shade);return img
reader=['ffmpeg','-nostdin','-v','error','-xerror','-i',str(video),'-map','0:v','-f','rawvideo','-pix_fmt','rgb24','-']
encoder=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(out/'voice.wav'),'-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | '+{'erne':'The Erne','partner':'Kitchen fault','atp':'Around the post'}[name],str(out/'video.mp4')]
with sp.Popen(reader,stdout=sp.PIPE,bufsize=1080*1920*3) as dec,sp.Popen(encoder,stdin=sp.PIPE) as enc:
    for i in range(total):
        if i<body:
            pixels=dec.stdout.read(1080*1920*3);assert len(pixels)==1080*1920*3
        if i<end and erne:
            enc.stdin.write(pixels);continue
        img=Image.frombytes('RGB',(1080,1920),pixels) if i<end else closing((i-end)//2*2+1).copy()
        k=max(0,bisect.bisect_right(starts,i/30)-1);j=bisect.bisect_right(indices,k)
        strip=line(j,k-phrases[j][0]);img.paste(strip,(0,1547),strip);enc.stdin.write(img.tobytes())
    assert not dec.stdout.read(1)
assert dec.returncode==enc.returncode==0
print(out,body,total,total/30,len(words))
