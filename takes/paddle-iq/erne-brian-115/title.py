marks=json.loads((out/'hook.json').read_text())
@lru_cache(5)
def clean(j):
    with Image.open(out/f'hook/{2*j+1:02}.png') as img:return img.convert('RGB')
headline=Image.new('RGBA',(1080,200));drawTitle=ImageDraw.Draw(headline)
items=[('LEGAL',lime,111),('OR',white,57),('FAULT?',orange,111)]
x=(1048-sum(face(size).getlength(label) for label,_,size in items)-56)/2
for label,color,size in items:
    font=face(size);drawTitle.text((x,103),label,font=font,fill=color,anchor='lm',stroke_width=8,stroke_fill=ink);x+=font.getlength(label)+28
def opening(idx,t):
    j=idx//2;frame=clean(j).copy();d=ImageDraw.Draw(frame);x,y=marks[j]['shoe'];bx,by=marks[j]['ball']
    def trace(pts,color,width):
        for col,w in ((ink,width+9),(color,width)):d.line(pts,fill=col,width=w,joint='curve')
    if t<1.17:
        radius=117+7*math.sin(t*10)
        for c,w in ((ink,19),(orange,10)):
            r0=radius+w/2;d.ellipse((x-r0,y-r0,x+r0,y+r0),outline=c,width=w)
        end=(x+106,y+101);tail=(x+286,y+188);control=(x+174,y+222)
        curve=[tuple((1-a)**2*v+2*a*(1-a)*b+a*a*z for v,b,z in zip(tail,control,end)) for a in [k/25 for k in range(26)]]
        trace(curve,orange,12);trace([(end[0]+2,end[1]+53),end,(end[0]+49,end[1]+22)],orange,12)
    if 1.08<t<1.38:
        for i in range(8):
            angle=i*math.pi/4+.17;trace([(bx+math.cos(angle)*r,by+math.sin(angle)*r) for r in (63+130*(t-1.08),112)],lime,9)
    frame.paste(art.shade,mask=art.shade)
    if t<1.55:frame.paste(headline,(0,171),headline)
    return frame
