import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from climbing import Dyno
panels();slate()
start={'Grip.L':V((.29,.093,1.845)),'Grip.R':V((-.30,.086,1.87)),'Pivot.L':V((.26,.054,.34)),'Pivot.R':V((-.26,.045,.34))}
target=V((0,.126,2.94));tiny=V((.33,.04,2.36))
for i,name,offset in [(1,'Grip.L',(.011,.093,.049)),(2,'Grip.R',(.024,.086,.081)),(3,'Pivot.L',(.008,.045,.048)),(4,'Pivot.R',(.002,.054,.047)),(7,None,(.011,.126,.094))]:
    h=next(o for o in p if o.name.startswith(f'Hold {i:02} '));h.location=(start[name] if name else target)-V(offset);h.hide_render=h.hide_viewport=False
two=next(o for o in p if o.name.startswith('Hold 02'));h=next(o for o in p if o.name.startswith('Hold 01'));h.instance_collection=two.instance_collection;h.scale=two.scale;h.location=start['Grip.L']-V((.024,.086,.081))
q=next(o for o in p if o.name.startswith('Hold 03')).copy();s.collection.objects.link(q);q.location=(tiny.x,0,tiny.z);q.scale=V(q.scale)*.85
bpy.context.view_layer.update();
class Lifted(Pip):
    lift=0
    def pose(self,hips,contacts,free,**k):
        up=V((0,0,self.lift));super().pose(hips+up,contacts,{n:v+up if n in FEET else v for n,v in free.items()},**k)
class Jump(Dyno):
    def _pose(self,t):  # Hang slightly higher so the left arm keeps a soft elbow.
        self.climber.lift=.06*ease(t/.2);super()._pose(t)
c=Lifted(p);dyno=Jump(c,start,target)
span=lambda a,b,u:a+(b-a)*u
def pose(j,t,u,f):
    k={'fly':lambda:span(.05,.225,u),'past':lambda:span(.0,.2,u),'friend':lambda:.26+.75*(t-2.98),
       'wrong':lambda:-.60+.06*sin(3*t),'color':lambda:-.61+.06*sin(2.6*t),'tiny':lambda:-.6+.07*sin(2.8*t),'damn':lambda:.40+.9*(t-9.75),
       'sink':lambda:span(-.72,-.325,u),'push':lambda:span(-.31,-.04,u),'hips':lambda:span(-.24,-.01,u),'grab':lambda:span(.06,.42,u),
       'replay':lambda:span(-.735,-.32,(t-17.09)/.66) if t<17.75 else t-18.07,'less':lambda:.32+.7*(t-18.98),'end':lambda:.36+.5*(t-20.65)}[j]()
    return dyno.sample(k,f)
shots=[(0,'fly',(-.05,.38,1.5),5.4,1.0,.02),
 (1.236,'past',(-.02,.22,2.35),2.0,1.15,.05),
 (2.98,'friend',(0,.3,1.71),5.0,-.4,.03),
 (4.87,'wrong',(0,.35,1.2),4.4,.55,.03),
 (6.25,'color',(0,.1,1.45),5.8,.12,.03),
 (8.73,'tiny',(.31,.05,2.33),1.35,.6,.12),
 (9.75,'damn',(0,.25,2.5),2.9,.5,.03),
 (11.49,'sink',(0,.29,1.15),4.2,.35,.05),
 (12.65,'push',(0,.18,.66),2.6,.3,.06),
 (13.89,'hips',(0,.36,1.25),4.7,1.1,.05),
 (15.78,'grab',(0,.2,2.62),2.7,-.25,.1),
 (17.09,'replay',(0,.3,1.36),5.3,.32,.04),
 (18.98,'less',(-.02,.15,2.42),2.7,.95,.04),
 (20.65,'end',(0,.25,1.78),5.4,.42,.03)]
shots=[(min(starts,key=lambda w:abs(w-a[0])),*a[1:]) for a in shots]
shoot(shots,'hips',pose,{'target':target,'tiny':tiny,**{'s'+str(i):v for i,v in enumerate(start.values())}},lambda at,d,a,v:(at,d-.35*v,a+.12*v),also=(18.17,))
