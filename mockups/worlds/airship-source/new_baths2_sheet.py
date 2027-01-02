# The sheets of the larger bath: three looks, and the plan next to the cedar room. python3 new_baths2_sheet.py  -> /mnt/project-files/airship/new-rooms/10-bath-three-looks.jpg, 11-bath-plan.jpg
from PIL import Image,ImageDraw,ImageFont
import math
O='/mnt/project-files/airship/new-rooms/';P='/tmp/bld/out/nr_';F=lambda s:ImageFont.truetype('/tmp/bld/jost.ttf',s);BG,INK=(236,230,212),(25,35,35);W=1300
R=[('sal','1  White and gold, like the saloon'),('pal','2  Green tiles and mahogany arches'),('noc','3  Black marble and one round window')]
H=int(Image.open(P+'sal.png').height*W/Image.open(P+'sal.png').width);S=Image.new('RGB',(2*W+90,3*(H+95)+150),BG);d=ImageDraw.Draw(S);d.text((30,24),'The bath, larger: three looks',font=F(68),fill=INK)
for k,(n,t) in enumerate(R):
    y=130+k*(H+95);d.text((30,y),t,font=F(46),fill=INK)
    for j,q in enumerate(('','back')):S.paste(Image.open(P+n+q+'.png').convert('RGB').resize((W,H)),(30+j*(W+30),y+68))
S.save(O+'10-bath-three-looks.jpg',quality=90)
s=150;pw,ph=1180,1180;S=Image.new('RGB',(2*pw+60,ph+60),BG);d=ImageDraw.Draw(S);d.text((40,24),'The same place on the ship, with more room',font=F(60),fill=INK);wall,wat,fur,st=(70,60,50),(96,160,160),(196,150,104),(160,200,198)
bd=lambda x:1.25*max(0,1-abs(x/3.4)**2.2)
def plan(ox,title,new):
    T=lambda x,y:(ox+pw/2-20+x*s,ph-110-y*s);A=3.4 if new else 3.3;X=[-A+2*A*i/60 for i in range(61)];out=[(x,(4.05+bd(x)) if new else 4.14) for x in X]
    d.polygon([T(-A,0)]+[T(*p) for p in out]+[T(A,0)],fill=(250,247,236),outline=wall);d.line([T(-A,0)]+[T(*p) for p in out]+[T(A,0)],fill=wall,width=8);d.line([T(-A,0),T(-.5,0)],fill=wall,width=8);d.line([T(.5,0),T(A,0)],fill=wall,width=8);d.line([T(*p) for p in out[6:-6]],fill=(60,130,180),width=10)
    def box(x0,x1,y0,y1,c):a,b=T(x0,y1),T(x1,y0);d.rectangle((*a,*b),fill=c,outline=wall,width=3)
    def lab(x,y,t,z=34):d.text(T(x,y),t,font=F(z),fill=INK,anchor='mm')
    sup=lambda cx,cy,rx,ry,p:[T(cx+rx*math.copysign(abs(math.cos(t))**(2/p),math.cos(t)),cy+ry*math.copysign(abs(math.sin(t))**(2/p),math.sin(t))) for t in [2*math.pi*i/60 for i in range(60)]]
    if new:
        d.polygon(sup(-.05,3.02,2.31,1.68,2.3),fill=(214,210,200),outline=wall);d.polygon(sup(-.05,3.02,2.05,1.42,2.3),fill=wat,outline=wall)
        for i in range(4):y=1.6+.29*(i+1)+.02;w=2.05*(max(0,1-abs((y-3.02)/1.42)**2.3))**(1/2.3);d.line([T(-.05-w,y),T(-.05+w,y)],fill=(240,250,248),width=4)
        box(2.86,3.34,1.05,3.25,fur);d.ellipse((*T(-3.25,3.9),*T(-2.25,2.9)),fill=st,outline=wall,width=3);lab(-2.75,3.4,'shower',28);lab(2.50,.72,'bench',28);lab(-.05,3.5,'pool, 1.1 m deep');lab(-.05,2.05,'steps down',28);lab(0,.75,'free floor')
    else:
        d.polygon(sup(.86,2.9,1.67,1.17,2.6),fill=(160,110,80),outline=wall);d.polygon(sup(.86,2.9,1.5,1.0,2.6),fill=wat,outline=wall);box(-1.52,-.9,2.3,3.1,fur);box(-3.28,-.78,.02,1.42,fur);box(.86,3.25,.02,.44,fur);box(1.25,3.05,.86,1.18,fur);box(-1.72,-1.1,3.13,4.08,(150,90,80));d.ellipse((*T(-3.15,4.0),*T(-2.05,2.9)),fill=st,outline=wall,width=3);lab(-2.6,3.42,'shower',28);lab(-1.4,3.6,'horse',26);lab(-1.21,2.7,'steps',26);lab(.86,2.9,'pool');lab(-2.0,.7,'benches',28);lab(2.1,.23,'lockers',26)
    d.text(T(0,-.35),'door',font=F(32),fill=INK,anchor='mm');d.text((ox+pw/2-20,130),title,font=F(42),fill=INK,anchor='mm')
plan(30,'Cedar room: 6.6 x 4.1 m',False);plan(30+pw,'New bath: 6.8 m, up to 5.3 m deep',True);S.save(O+'11-bath-plan.jpg',quality=92);S.save('/tmp/c5.png')
