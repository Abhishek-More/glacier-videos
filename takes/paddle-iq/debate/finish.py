"""python finish.py <take> proof|encode   Captions, headings, ball trail and sound for the debate takes. No spoken sign-off."""
from pathlib import Path
from functools import lru_cache
import json,sys,math,subprocess,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont
kind=sys.argv[1];proof='proof' in sys.argv;ROOT=Path(__file__).resolve().parent;out=ROOT/kind
load=lambda n:json.loads((out/(n+'.json')).read_text())
sys.path.insert(0,str(ROOT.parents[2]/'blender'))
from frames import write_frames
meta=load('words');words=meta['words'];rows={r['frame']:r for r in load('tracks')};script=load('script');fps=24;N=math.ceil((meta['duration']+.65)*fps)
assert ' '.join(w['text'] for w in words)==' '.join(b['narration'] for b in script['beats'])
assert proof or list(rows)==list(range(1,N+1))
endpoints=[];size=0  # Up to three words, never across a pause.
for i,w in enumerate(words,1):
    size+=1
    if size==3 or w['text'][-1] in '.,?!' or i==len(words):endpoints.append(i);size=0
(out/'phrases.json').write_text(json.dumps([b-a for a,b in zip([0]+endpoints,endpoints)]))
ink='#081327';lime='#deff38';yellow='#ffe183';ice='#76f5dd';red='#ff6b5e'
@lru_cache(None)
def face(size):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=8)
@lru_cache(None)
def line(a,b,now):
    text=' '.join(w['text'] for w in words[a:b]);font=face(min(75,int(75*740/face(75).getlength(text))));x=(1040-font.getlength(text))/2
    strip=Image.new('RGBA',(1080,122));d=ImageDraw.Draw(strip)
    for k in range(a,b):
        d.text((x,84),words[k]['text'],font=font,anchor='ls',fill=yellow if k==now else 'white',stroke_width=6,stroke_fill=ink);x+=font.getlength(words[k]['text']+' ')
    assert x<1050;return strip
def stamp(t):
    ms=round(t*1000);return '00:00:%02d,%03d'%(ms//1000,ms%1000)
with (out/'captions.srt').open('w') as srt:
    for j,(a,b) in enumerate(zip([0]+endpoints,endpoints),1):
        end=words[b]['start'] if b<len(words) else words[b-1]['end']+.22
        print(j,stamp(words[a]['start'])+' --> '+stamp(end),' '.join(w['text'] for w in words[a:b]),'',sep='\n',file=srt)
shade=Image.new('RGBA',(1,1920));shade.putdata([(5,12,25,round(222*max(0,1-y/495,(y-1330)/590)**1.24)) for y in range(1920)]);shade=shade.resize((1080,1920));d=ImageDraw.Draw(shade)
for x in (73,94):d.polygon([(x,150),(x+15,150),(x+30,117),(x+15,117)],fill=lime)
d.text((137,134),'PADDLE IQ',font=face(35),anchor='lm',fill='#FFFBF1')
glow=Image.new('RGB',(1080,1920),lime)
HEADS={'stay':dict(ahead='TOO EARLY',served='TOO EARLY',landing='BEHIND YOU',gone='BEHIND YOU',bounce='IT HAS TO BOUNCE',before='THEN HIT IT',two='TWO-BOUNCE RULE',over='INSIDE THE COURT',inside='INSIDE THE COURT',deep='DEEP RETURN',feet='AT YOUR FEET',jam='AT YOUR FEET',serve='AFTER YOU SERVE',stay='STAY BACK',partner='PARTNER STAYS BACK',both='BOTH STAY BACK',let='LET IT BOUNCE',front='IN FRONT OF YOU',step='STEP FORWARD',hit='THEN HIT IT',soft='THIRD SHOT',low='SOFT AND LOW',up='MOVE UP TOGETHER',air='BALL IN THE AIR',short='SHORT RETURN',reach='REACH IT',**{'in':'STEP IN'}),
 'aces':dict(long='OUT',cost='BIG SERVE',miss='LONG',lose='RALLY OVER',**{'else':'NOBODY MOVED'},pace='LESS PACE',deep='AIM DEEP',spare='LEAVE ROOM',back='PUSHED BACK',set='SHORT RETURN',third='EASIER THIRD',aces='BE HONEST',really='BE HONEST'),
 'poach':dict(steal='YOUR BALL?',stare='YOUR BALL?',letthem='LET THEM',moving='ALREADY MOVING',better='BETTER SHOT',space='OPEN SIDE',slide='SLIDE BEHIND',sulk='DON\'T SULK',next='UH OH',gap='WIDE OPEN',hog='POACHER?',end='OR BALL HOG?'),
 'chase':dict(miss='OVER YOUR HEAD',over='OVER YOUR HEAD',let='PARTNER TAKES IT',take='PARTNER TAKES IT',turn='TURN AND RUN',straight='STRAIGHT BACK',see='CLEAR VIEW',side='CLEAR VIEW',job='YOUR JOB',left='OPEN SIDE',switch='CALL SWITCH',slide='SLIDE OVER',cover='BOTH SIDES COVERED',both='BOTH CHASE IT',next='NEXT BALL',empty='EMPTY HALF',reach='SHORTER LOB',step='ONE STEP BACK',smash='TAKE IT YOURSELF',who='WHO COVERS LOBS?',end='WHO COVERS LOBS?'),
 'lob':dict(over='CHEAP SHOT?',more='LOB MORE',lean='LEANING IN',weight='WRONG WAY',setup='LOOKS LIKE A DINK',lift='NOW LIFT',shoulder='BACKHAND SIDE',chase='THEY\'RE CHASING',line='YOUR KITCHEN',cheap='CHEAP SHOT?',end='OR JUST MAD?'),
 'stop':dict(sprint='STILL RUNNING',kitchen='TO THE KITCHEN',went='UH OH',shoes='AT YOUR SHOES',course='OF COURSE',cant='MISSED IT',running='STILL RUNNING',watch='WATCH THE PADDLE',swing='PADDLE GOES BACK',stop='STOP HERE',feet='FEET WIDE',paddle='PADDLE IN FRONT',hit='SOFT BLOCK',again='GO AGAIN',stops='2 OR 3 STOPS',there='KITCHEN LINE',fine='THAT\'S FINE',ask='DO YOU STOP?',runin='OR RUN IN?',pray='AND PRAY?'),
 'weak':dict(nine='NINE IN A ROW',row='NINE IN A ROW',every='EVERY ONE',same='SAME GUY',weaker='WEAKER PLAYER',know='YOU KNOW IT',he='HE KNOWS IT',partner='OH, HE KNOWS',tour='TOURNAMENT',smart='JUST SMART',again='ALL DAY',tuesday='TUESDAY',nothing='FOR NOTHING',spread='SPREAD IT AROUND',around='SPREAD IT AROUND',some='THE GOOD ONE',good='THE GOOD ONE',better='YOU GET BETTER',keep='PICK ON HIM?',pick='PICK ON HIM?',let='LET HIM PLAY?',end='LET HIM PLAY?'),
 'low':dict(swing='HUGE SWING',ankles='ANKLE HIGH',up='IT GOES UP',over='WAY UP',smash='UH OH',back='COMING BACK',face='AT YOUR FACE',rule='THE RULE',lower='TOO LOW',nice='BE NICE',dink='DINK IT',wait='WAIT',higher='HIGH ENOUGH',then='HERE IT COMES',down='HIT DOWN',that='THIS ONE',beat='SMASH IT',feet='AT THEIR FEET',many='HOW MANY?',last='LAST GAME?'),
 'cross':dict(clip='INTO THE NET',straight='STRAIGHT AHEAD',into='STRAIGHT AHEAD',drop='INTO THE NET',whole='NOT LEVEL',edge='SIDELINE',sides='SIDELINES',middle='MIDDLE',mid='LOWER IN THE MIDDLE',cross='CROSSCOURT',over='OVER THE MIDDLE',part='LOWER PART',longer='LONGER PATH',room='MORE ROOM',inside='IN THE KITCHEN',aim='OPPOSITE SIDE',side='OPPOSITE SIDE',low='KEEP IT LOW',go='STRAIGHT AHEAD',moves='PLAYER MOVED',space='OPEN SPACE',land='OPEN SPACE'),
 'leave':dict(swat='GOING OUT',long='WAY OUT',anyway='YOU HIT IT',saved='FREE SMASH',kitchen='AT THE KITCHEN',hard='COMING IN HARD',rising='STILL RISING',shoulder='SHOULDER HIGH',go='LET IT GO',turn='TURN',tuck='PADDLE AWAY',watch='WATCH IT LAND',**{'in':'DROPPED IN'},live='OH WELL',again='BE HONEST',stare='BE HONEST'),
 'drive':dict(hammer='THIRD SHOT',skim='NOT A DROP',sometimes='SOMETIMES',smash='HIT IT HARD',back='THEIR RETURN',short='LANDS SHORT',knees='ABOVE YOUR KNEES',now='DRIVE IT',low='KEEP IT LOW',player='AT THEM',runner='STILL RUNNING',deep='DEEP AND LOW',fine='DROP IT',drop='DROP IT',smart='DRIVE OR DROP?',told='DRIVE OR DROP?'),
 'gap':dict(wide='OPEN MIDDLE',reach='PARTNER GOES WIDE',stayed='YOU STAYED',gap='GAP IN THE MIDDLE',next='NEXT SHOT',through='THROUGH THE GAP',rope='PICTURE A ROPE',tied='SAME DISTANCE',left='BOTH MOVE LEFT',youleft='BOTH MOVE LEFT',back='BOTH MOVE BACK',youback='BOTH MOVE BACK',leaves='FAR SIDELINE OPEN',open='FAR SIDELINE OPEN',harder='SMALL TARGET',team='HARDER SHOT',after='AFTER EVERY SHOT',check='CHECK YOUR PARTNER',partner='CHECK YOUR PARTNER',close='CLOSE THE SPACE',end='CLOSE THE SPACE'),
 'stuck':dict(straight='TO THE NET PLAYER',player='PADDLE IS READY',other='THE OTHER PLAYER',set='AT THE NET',punch='THEY HIT DOWN',feet='AT YOUR FEET',partner='STILL BACK',base='BY THE BASELINE',aim='AIM LOW',fly='PAST THE NET PLAYER',land='AT THEIR FEET',bend='THEY HIT IT UP',forward='HARD TO MOVE UP',again='AT THEIR FEET AGAIN',keep='YOU KEEP THE NET',dont='THEY STAY BACK',choice='WHO DO YOU HIT TO?',near='WHO DO YOU HIT TO?',end='WHO DO YOU HIT TO?'),
 'deep':dict(blast='RETURN OF SERVE',skim='LOW OR HIGH',slower='SLOWER RETURN',better='DEEPER RETURN',hard='HARD RETURN',back='COMES BACK FAST',fast='STILL RUNNING',feet='AT YOUR FEET',high='SEND IT HIGH',deep='SEND IT DEEP',close='NEAR THE BASELINE',air='BALL IN THE AIR',time='TIME TO MOVE UP',line='KITCHEN LINE',backup='PUSHED BACK',**{'from':'FAR FROM THE NET'},there='YOU ARE READY',choice='HARD OR DEEP?',ask='HARD OR DEEP?'),
 'body':dict(open='WIDE OPEN',swing='RIGHT AT THEM',hip='THE HIP',good='GOOD',legal='LEGAL',shot='GREAT SHOT',aim='PADDLE-SIDE HIP',stuck='ELBOW STUCK',cant='CAN\'T SWING',low='KEEP IT LOW',target='HIP',face='NOT THE FACE',smart='SMART?',end='OR RUDE?')}[kind]
def draw(i):
    t=i/fps;p=rows[i+1];j=p['shot'];u=p['u'];k=p['marks']
    with Image.open(out/'frames'/f'shot_{i+1:04}.png') as png:im=png.convert('RGB').resize((1080,1920)) if proof else png.convert('RGB')
    if p.get('trail'):
        tail=Image.new('L',im.size);d=ImageDraw.Draw(tail);pts=[q for q in p['trail'] if q[2]>.4];n=len(pts);size=max(11,min(24,95/max(1,p['ball'][2])))
        for a in range(n-1,0,-1):
            f=1-a/n;w=max(2,round(size*f));q,r=pts[a][:2],pts[a-1][:2];tone=round(170*f);d.line([*q,*r],fill=tone,width=w);d.ellipse((r[0]-w/2,r[1]-w/2,r[0]+w/2,r[1]+w/2),fill=tone)
        x,y,_=p['ball'];r=size*.6;d.ellipse((x-r,y-r,x+r,y+r),fill=0);im.paste(glow,(0,0),tail)
    d=ImageDraw.Draw(im)
    def path(pts,c,w=9):
        for width,col in ((w+7,ink),(w,c)):d.line(pts,fill=col,width=width,joint='curve')
    def arrow(seg,c,g=1,both=False):
        (ax,ay),(bx,by)=[q[:2] for q in seg];bx=ax+(bx-ax)*g;by=ay+(by-ay)*g;a=math.atan2(by-ay,bx-ax);path([(ax,ay),(bx,by)],c)
        for x,y,b in [(bx,by,a)]+([(ax,ay,a+math.pi)] if both else []):path([(x-32*math.cos(b-.55),y-32*math.sin(b-.55)),(x,y),(x-32*math.cos(b+.55),y-32*math.sin(b+.55))],c)
    def ring(q,r,c):
        for col,w in ((ink,14),(c,8)):
            a=r+w//2;d.ellipse((q[0]-a,q[1]-a,q[0]+a,q[1]+a),outline=col,width=w)
    def label(q,txt,c,size=66):d.text(q,txt,font=face(size),anchor='mm',fill=c,stroke_width=8,stroke_fill=ink)
    after=lambda at:max(0,min(1,(u-at)*5))
    if kind=='stay':
        if 'land' in k:x,y,_=k['land'][0];label((x,y+95),'BOUNCE',yellow,72)
        for q,txt in (('first','1 SERVE'),('second','2 RETURN')):
            if q in k:x,y,_=k[q][0];label((x,y+72),txt,yellow,64)
        if j=='front':arrow(k['gap'],yellow,after(.1))
        if j=='low' and u>.3:arrow(k['gap'],yellow,after(.3),True)
        if j=='up':arrow(k['mine'],yellow,after(-.02));arrow(k['theirs'],yellow,after(-.02))
        if j=='air':x,y,_=p['ball'];label((x,y-62),'BALL',yellow,54)
    if kind=='aces':
        if j=='long' and u>.45:x,y,_=p['ball'];label((x-10,y-105),'OUT!',red,round(80+22*max(0,1-(u-.45)*7)))
        if j=='miss' and u>.86:x,y,_=p['ball'];label((x+40,y-70),'OUT',red,58)
        if j=='spare' and u>.35:
            seg=k['gap'];arrow(seg,yellow,after(.35),True)
        if j in('aces','really'):x,y,_=p['heads'][0];label((x+(265 if j=='aces' else 290),y+(20 if j=='aces' else 90)),'0?',yellow,150)
    if kind=='poach':
        if j in('moving','space') and u>(.06 if j=='moving' else .3):arrow(k['go'],yellow if j=='moving' else ice,after(.06 if j=='moving' else .3))
    if kind=='chase':
        if j in('straight','both'):
            for who,c,at in (('you',red if j=='straight' else 'white',.04),('mate',ice if j=='straight' else 'white',.18)):
                if u>at:arrow(k[who],c,after(at))
            for who,h in (('YOU',0),('PARTNER',1)):
                if j=='straight':x,y,_=p['heads'][h];label((x,y-72) if h else (x+112,y+4),who,'white',46)
        if j=='see':
            (ax,ay,_),(bx,by,_)=k['sight'];n=max(2,round(math.hypot(bx-ax,by-ay)/44))
            for a in range(2,n):x=ax+(bx-ax)*a/n;y=ay+(by-ay)*a/n;d.ellipse((x-10,y-10,x+10,y+10),fill=yellow,outline=ink,width=3)
        if j=='job' and u>.25:arrow(k['go'],ice,after(.25))
        if j=='left':label(k['open'][0][:2],'OPEN',lime,92)
        if j=='switch' and t>=words[37]['start']-.04:
            x,y,_=k['mouth'][0];g=min(1,.7+(t-words[37]['start']+.04)*3.2);cx,cy=265,440;w,h=215*g,78*g
            for q,c in ((9,ink),(0,'#FFFBF1')):
                d.polygon([(cx+30-q,cy+h-20),(cx+150+q,cy+h-20),(x-50+q,y-15+q)],fill=c);d.rounded_rectangle((cx-w-q,cy-h-q,cx+w+q,cy+h+q),46,fill=c)
            d.text((cx,cy),'SWITCH!',font=face(round(88*g)),anchor='mm',fill=ink)
        if j=='empty':label(k['empty'][0][:2],'EMPTY',yellow,92)
        if j=='step' and u>.08:arrow(k['back'],ice,after(.08))
    if kind=='lob':
        if j=='weight':x,y,_=p['heads'][2];arrow([(x+10,y+600),(x+390,y+530)],red,after(.05))
        if j=='shoulder' and u<.75:ring(k['shoulder'][0],46,yellow)
    if kind=='stop':
        if j=='shoes' and u>.55:ring(k['land'][0],round(60+50*(u-.55)),red)
        if j in('watch','swing'):ring(k['paddle'][0],{'watch':105,'swing':46}[j],yellow)
        if j=='feet' and u>.12:arrow(k['feet'],yellow,after(-.02),True)
        if j=='paddle' and u>.1:arrow(k['front'],yellow,after(.1))
        if j=='stops':
            for n,(x,y,_) in enumerate(k['sign']):
                if u>=(0,.49,.67)[n]:label((x,y),str(n+1),yellow,92)
    if kind=='weak':
        if j in('nine','row','again'):
            x,y,_=p['heads'][3];top=words[2]['start'];c=min(9,5+int(4*t/top)) if j!='again' else 10+int(9*u)
            label((540,370) if j=='again' else (x,y-(150 if j=='row' else 125)),str(c),yellow,220 if j=='again' else 150)
        if j=='tuesday':
            d.rounded_rectangle((560,235,860,515),34,fill='#FFFBF1',outline=ink,width=9);d.rounded_rectangle((560,235,860,325),34,fill=red,outline=ink,width=9)
            d.text((710,281),'TUESDAY',font=face(46),anchor='mm',fill='#FFFBF1');d.text((710,420),'9 AM',font=face(92),anchor='mm',fill=ink)
        if j=='nothing' and u>.25:label((760,470),'$0',yellow,round(150+40*max(0,1-(u-.25)*7)))
        if j in('spread','around'):
            for n,q in enumerate(('amber','coral')[:1+(j=='around')],1):x,y,_=k[q][0];label((x,y-115),str(n),lime,110)
    if kind=='low':
        if 'level' in k:  # The camera sits at net height, so everything at that height is on this one row.
            y=k['level'][0][1];w=1080*(after(0) if j=='rule' else 1);low_,high_={'rule':(62,46),'lower':(88,18),'dink':(70,18),'higher':(24,70),'down':(24,58)}[j]
            for c,a,y0,y1 in (('#ff2a2a',low_,y,1920),('#2bff5a',high_,0,y)):im.paste(Image.new('RGB',(1080,y1-y0),c),(0,y0),Image.new('L',(1080,y1-y0),a))
            path([(0,y),(w,y)],yellow,10)
            if j=='rule':label((275,y-60),'NET HEIGHT',yellow,64)
        if j in('ankles','higher','that') or j=='lower' and p['ball'][1]>y+20:x,y,z=p['ball'];ring((x,y),round(75/z+30),{'ankles':yellow,'lower':yellow}.get(j,lime))
    if kind=='cross':
        if 'level' in k:  # The level line is straight; the tape sags under it.
            a,b=[q[:2] for q in k['level']];g=after(0) if j=='whole' else 1;b=(a[0]+(b[0]-a[0])*g,a[1]+(b[1]-a[1])*g)
            if g==1 and j!='edge':d.polygon([a,b]+[tuple(q[:2]) for q in reversed(k['sag'])],fill=red)
            d.line([a,b],fill=yellow,width=5 if j in('sides','mid') else 7)
            if j=='whole' and u>.25:label((810,k['right'][1][1]-85),'LEVEL LINE',yellow,54)
        if j in('edge','sides','mid'):
            for side in ('left','right'):
                x,y,_=k[side][1]
                if 0<x<1080:arrow(k[side],yellow,1 if j!='edge' else after(.05),True);label((max(95,min(985,x)),y-75),'36"',yellow,110 if j=='edge' else 76)
        if j in('middle','mid','over','part'):
            x,y,_=k['mid'][1]
            if j in('middle','mid'):arrow(k['mid'],ice,1,True)
            else:path([q[:2] for q in k['sag']],ice,8)
            label((x,y+(210 if j in('over','part') else -85)),'34"',ice,{'middle':120,'part':120}.get(j,84))
        if j in('longer','room'):
            for n,(at,c,txt) in dict(s=(.2,'#ffb23e',('STRAIGHT','14 FT') if j=='longer' else ('','7 FT')),d=(.62,'#ff8ccb',('CROSSCOURT','23 FT') if j=='longer' else ('','11 FT'))).items():
                if u<at:continue
                x,y,_=k[n][0]
                for q,row in enumerate(txt):
                    if row:label((x+(190 if n=='s' else 0),y+(62*q-30 if n=='s' else 62*q+110)),row,c,54 if j=='longer' else 84)
        if j=='low':x,y,_=k['lo'][0];label((x,y-62),'LOW',lime,66);x,y,_=k['hi'][0];label((x,y-90),'TOO HIGH',red,66)
        if j=='moves' and u>.6:x,y,_=k['gap'][0];label((x,y),'OPEN',lime,84)
    if kind=='leave':
        if j in('swat','long') or j=='watch' and u>.6:x,y,_=k['long'][0];label((x-25*(j=='swat'),y-95),'OUT!',red,64 if j=='swat' else round(84+22*max(0,1-(u-.6)*7)) if j=='watch' else 84)
        if j=='rising' and u>.25:arrow(k['up'],yellow,after(.25))
        if j=='shoulder':path([q[:2] for q in k['shoulder']],yellow)
        if j=='in' and u>.58:x,y,_=k['in'][0];label((x,y-95),'IN',lime,round(84+22*max(0,1-(u-.58)*7)))
    if kind=='drive':
        if j=='skim':x,y,_=k['drop'][0];label((x,y-70),'DROP',yellow,62)
        if j=='knees':
            path([q[:2] for q in k['knee']],yellow)
            x,y,_=p['ball'];y0=k['under'][0][1]
            if y0-y>100:arrow([(x,y0-12),(x,y+34)],lime)
        if j=='low' and u>.42:arrow(k['gap'],yellow,after(.42),True)
        if j=='smart':
            x,y,_=k['fast'][0];label((x-125,y-10),'DRIVE',lime,58);x,y,_=k['soft'][0];label((x+62,y-45),'DROP',yellow,50)
    if kind=='deep':
        if j=='skim':x,y,_=k['low'][0];label((x+150,y-62),'HARD',red,62);x,y,_=k['high'][0];label((x,y+88),'HIGH',ice,72)
        if j in('air','line','fast') and p['ball'][0]<1080:x,y,_=p['ball'];label((min(x,970),y+(78 if j=='air' else -62)),'BALL',yellow,60 if j=='air' else 52)
        if j=='from' and u>.08:(ax,ay,_),(bx,by,_)=k['gap'];arrow(k['gap'],yellow,after(.02),True);label((bx+175,(ay+by)/2-60),'28 FT',yellow,96)
        if j=='backup' and u>.1:arrow(k['go'],yellow,after(.1))
        if j in('choice','ask'):
            x,y,_=k['low'][0];label((x+185,y+75) if j=='choice' else (min(x,940),y+80),'HARD',red,62);x,y,_=k['high'][0];label((x,y-70) if j=='choice' else (min(x+130,950),y+10),'DEEP',ice,66)
    if kind=='body':
        if j=='open':label(k['open'][0][:2],'OPEN',lime,92)
        if j in('open','hip','aim','target'):ring(k['hip'][0],{'open':44,'hip':88,'aim':round(58+26*u),'target':62}[j],lime)
        if j=='stuck':ring(k['elbow'][0],70,yellow)
        if j=='face':
            x,y,_=p['heads'][2];r=118
            for a in ((-1,1),(1,-1)):path([(x-r,y-r*a[0]),(x+r,y-r*a[1])],red,16)
    if kind=='stuck':
        if j in('other','base','near'):
            for n,c,txt in((2,'#FFFBF1','AT THE NET'),(3,lime,'STILL BACK')):x,y,_=p['heads'][n];label((x+200,y+40) if j=='near' and n==2 else (x,y-(125 if j=='base' else 70)),txt,c,50)
        if j in('straight','other','fly'):
            for c,w in ((ink,8),(lime,0)):
                for a,(q,r) in enumerate(zip(p['trail'],p['trail'][1:])):d.line([*q[:2],*r[:2]],fill=c,width=22-2*a+w)
        if j=='aim' and u>.8:arrow(k['gap'],yellow,1,True)
        if j=='end':
            for q,c,txt,dy in(('red',red,'CLOSEST',-190),('green',lime,'STILL BACK',95)):x,y,_=k[q][0];label((min(x,790),y+dy),txt,c,54)
        if j=='forward' and u>.1:arrow(k['go'],yellow,after(.1))
    if kind=='gap':
        if j=='wide':
            for c,w in ((ink,8),(lime,0)):
                for a,(q,r) in enumerate(zip(p['trail'][1:],p['trail'][2:])):d.line([*q[:2],*r[:2]],fill=c,width=22-2*a+w)
        if j=='gap' and u>.08:
            g=after(.05);(ax,ay,_),(bx,by,_)=k['gap'];cx,cy=(ax+bx)/2,(ay+by)/2;arrow([(cx+(ax-cx)*g,cy),(cx+(bx-cx)*g,cy)],yellow,1,True);label((cx,cy-62),'GAP',yellow,92)
        if j in('left','youleft','back','youback') and u>.06:
            for who in('mate','you'):arrow(k[who],yellow if who=='mate' else lime,after(.02))
        if j=='harder':
            x,y,_=k['held'][0];label((x,y),'COVERED',lime,72)
            if u>.2:x,y,_=k['strip'][0];label((min(x,930),y),'NARROW',yellow,46)
        if j=='team' and u>.86:x,y,_=k['out'][0];label((x,y-95),'OUT',red,84)
        if j=='close':(ax,ay,_),(bx,by,_)=k['space'];arrow([(ax,ay),(bx,by)],yellow if u<.9 else lime,1,True)
    im.paste(shade,mask=shade);d=ImageDraw.Draw(im);title=HEADS[j];d.text((686,134),title,font=face(min(65,round(579*72/face(72).getlength(title)))),anchor='mm',fill=lime,stroke_width=7,stroke_fill=ink)
    now=max(a for a,w in enumerate(words) if w['start']<=t);g=next(a for a,b in enumerate(endpoints) if b>now)
    if t<words[now]['end']+.43 or now==len(words)-1:bar=line(endpoints[g-1] if g else 0,endpoints[g],now);im.paste(bar,(0,1256),bar)
    return im
def mix():
    rate=24000;audio=np.zeros(N*rate//fps);rng=np.random.default_rng(618)
    with wave.open(str(out/'voice.wav')) as v:
        assert v.getparams()[:3]==(1,2,rate);x=np.frombuffer(v.readframes(v.getnframes()),dtype='<i2')/32768;audio[:len(x)]=x
    def pop(at,pitch,amp):
        t=np.arange(4100)/rate;z=2*np.pi*t*pitch;y=(np.sin(z)+.44*np.sin(2.26*z)+.38*rng.standard_normal(t.shape))*np.exp(-t*53)+.45*np.sin(.44*z)*np.exp(-t*31)
        a=round(at*rate);audio[a:a+len(t)]+=(amp*y*np.minimum(1,t*1500))[:len(audio)-a]
    was=None
    for r in rows.values():
        at=(r['frame']-1)/fps
        if r['hit']:strokes=any(kind_ in('serve','drive','drop','dink','volley') and t==0 for kind_,t,_ in r['motion']['players'].values());pop(at,785 if strokes else 386,.10 if strokes else .085)
        if kind=='cross' and r['shot'] in('clip','drop') and r['shot']!=was:pop(at,386,.085)  # The tape.
        if kind=='chase' and r['hit'] and r['shot']=='smash':pop(at,785,.10)  # mix() only knows the other strokes.
        if r['shot']!=was and was:
            a=round(max(0,at-.12)*rate);n=round(.3*rate);noise=np.convolve(rng.normal(size=n),np.ones(14)/14**.5,'same');audio[a:a+n]+=.012*noise*np.sin(np.pi*np.arange(n)/n)**2
        was=r['shot']
    with wave.open(str(out/'mix.wav'),'wb') as dst:dst.setparams((1,2,rate,0,'NONE',''));dst.writeframes((audio.clip(-1,1)*32767).astype('<i2').tobytes())
if proof:
    ids=[f-1 for f in rows];sheet=Image.new('RGB',(9*192,math.ceil(len(ids)/9)*341))
    for n,i in enumerate(ids):sheet.paste(draw(i).resize((192,341)),(n%9*192,n//9*341))
    sheet.save(out/'storyboard.jpg',quality=94)
else:
    mix();cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-af','loudnorm=I=-14:TP=-1.5:LRA=8','-c:a','aac','-ar','48000','-b:a','160k','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-q:v','82','-profile:v','high','-movflags','+faststart','-metadata','title='+script['title'],str(out/'video.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:write_frames(enc.stdin,draw,N)
    if enc.returncode:raise SystemExit(enc.returncode)
