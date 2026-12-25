import sys, math, json, bisect, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
from functools import lru_cache
out=Path(__file__).resolve().parent
src=out.parent/'erne-silent'
voice=out.parent/'erne-voices-115'/'Brian-1.15x'
sys.path.insert(0,str(src))
import finish as art
from finish import line, face, ink, white, lime, orange, stamp, write_frames
track=json.loads((voice/'words.json').read_text());words=track['words'];fps=30
ends=[];events=[];starts=[w['start'] for w in words];n=0
for _,text in art.cues[:-1]:
    stop=n+len(text.split());assert ' '.join(w['text'] for w in words[n:stop])==text.replace('’',"'"),text
    events.append((starts[n],text,n));ends.append(stop);n=stop
assert n==len(words)==94
N=math.ceil((track['duration']+.28)*fps)
with (out/'Erne.srt').open('w') as sub:
    for j,(a,text,k) in enumerate(events):
        b=events[j+1][0] if j+1<len(events) else N/fps
        print(j+1,stamp(a)+' --> '+stamp(b),text,'',sep='\n',file=sub)
# Pin the reveal, the ball crossing and the impact to the spoken actions.
segments=[(0,0),(1.13,1.17),(1.65,2),(2.69,3.06),(4.17,4.2),(5.88,6.4),(7.2,8.4),(8.59,10.6),(10.23,12.4),(12.1,14.6),(13.5,16.6),(15.3,18.6),(15.97,19.26),(17.32,21.4),(18.8,23.6),(20.66,25.6),(22.47,27.8),(23.62,29.39),(24.58,30.4),(26.58,32),(28.94,33.8),(30.06,36.4),(N/fps,38.6)]
def source(t):
    (a,x),(b,y)=next((a,b) for a,b in zip(segments,segments[1:]) if a[0]<=t<b[0]);return min(len(art.motion)-1,int((x+(y-x)*(t-a)/(b-a))*30+1e-6))
# The original pass already draws all camera-tracked teaching marks. Replace only its silent-read captions.
blank=Image.new('RGBA',(1,1));art.line=lambda *_:blank
exec((out/'title.py').read_text())
def draw(i):
    t=i/fps;idx=source(t);image=opening(idx,t) if idx<60 else art.draw(idx)
    w=max(0,bisect.bisect_right(starts,t)-1);_,text,first=events[bisect.bisect_right(ends,w)]
    strip=line(text,w-first);image.paste(strip,(0,1547),strip);return image
if 'proof' in sys.argv:
    samples=[0,.6,1.13,1.51,1.83,2.85,5.2,6.4,9.4,12.71,14.63,16.36,17.94,19.85,21.55,23.67,24.67,28.1,29.42,31.45]
    img=Image.new('RGB',(5*208,4*370))
    for k,t in enumerate(samples):img.paste(draw(round(t*30)).resize((208,370)),(k%5*208,k//5*370))
    img.save(out/'check.jpg',quality=94)
else:
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(voice/'voice.wav'),'-af','apad','-shortest','-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','81','-profile:v','high','-movflags','+faststart','-metadata','title=Paddle IQ | The Erne | Brian 1.15x',str(out/'Erne.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:write_frames(enc.stdin,draw,N)
    if enc.returncode:raise SystemExit(enc.returncode)
    print('Mapped',n,'words,',N,'frames')
