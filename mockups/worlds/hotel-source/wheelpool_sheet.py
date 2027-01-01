# Sheets for the second round (wheelpool.py).  python wheelpool_sheet.py <folder>
import sys
from PIL import Image,ImageDraw,ImageFont
O='/tmp/bld/out/';D=sys.argv[1];F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s);BG=(236,229,212);INK=(34,42,40);RED=(150,40,30);GR=(96,100,92)
def wrap(d,t,f,w):
    L=[''];
    for q in t.split():
        if d.textlength((L[-1]+' '+q).strip(),font=f)>w:L.append(q)
        else:L[-1]=(L[-1]+' '+q).strip()
    return L
def sheet(name,title,sub,cells,cols=2,W=1180,gap=40,big=()):
    H=round(W*9/16);TW=cols*W+(cols+1)*gap;y=190;pos=[];x=0
    for i,c in enumerate(cells):
        if i in big:
            if x:y+=H+190;x=0
            pos.append((gap,y,TW-2*gap));y+=round((TW-2*gap)*9/16)+190
        else:
            pos.append((gap+x*(W+gap),y,W));x+=1
            if x==cols:x=0;y+=H+190
    if x:y+=H+190
    im=Image.new('RGB',(TW,y),BG);d=ImageDraw.Draw(im);d.text((gap,34),title,font=F(66),fill=INK);d.text((gap,112),sub,font=F(38,'light'),fill=INK)
    for (f,t,s),(x,y,w) in zip(cells,pos):
        h=round(w*9/16);p=Image.open(O+f).convert('RGB');im.paste(p.resize((w,h),Image.LANCZOS),(x,y));d.text((x,y+h+14),t,font=F(42),fill=INK)
        for k,l in enumerate(wrap(d,s,F(31,'light'),w)):d.text((x,y+h+68+38*k),l,font=F(31,'light'),fill=INK)
    im.save(f'{D}/{name}.jpg',quality=88)
sheet('1-pool-three-looks','A large pool under the hall: three looks','Same place each time: one floor down, under the front of the hall. Steps lead into chest-deep water.',[('o_pool_glass.png','A   Under glass (my pick)','The iron and glass of the hall simply go on below. The pool runs along a wide curved window with the Earth in front of you.'),('o_pool_night.png','B   Night','Almost dark: dark blue and gold tiles, candles, small stars in the ceiling, light from the water, one wide window.'),('o_pool_hotel.png','C   Grand hotel','Green tiles, white iron columns, a low vault and a row of big round copper windows.')],cols=1,W=1700)
sheet('2-pool-under-glass','Look A from other sides','',[('o_pwater_glass.png','Standing in the water','The Earth fills the window. The round belly above is the lookout; it leaves when somebody casts off.'),('o_pstair_glass.png','Coming down the stair','You see the pool and space at once.'),('o_pback_glass.png','Looking back','Live map on the far wall. Left of the stair, water runs down a wall.'),('o_pshow_glass.png','The corner with the showers','One man always showers, one sits there. The sign hangs on the side wall.')])
sheet('3-secret-room','A secret room behind the falling water','Nothing looks like a door. You have to know that you can walk through the water.',[('o_sec1_glass.png','From the pool','A wall with water running down it, as a spa would have.'),('o_sec2_glass.png','Behind it','A small golden room with a live map. From in here one sees through the water, so you notice who is standing outside and knocks.')])
sheet('4-from-outside','The ship without the bathing ball','',[('o_out1_r2.png','From behind','The ball and its bridge are gone, the garden wall is closed.'),('o_out3_r2.png','From the front and below','The pool is the curved glass under the hall. I made the belly of the lookout flatter, so it hangs less into the view.')])
sheet('5-going-outside','The shell is the door to space','The lookout: open, everyone at the table sees who is there. The shell: closed, nobody sees in, and the way out.',[('o_suitsg_s.png','Space suits beside the shell','Up on the gallery, away from the dining table and from the view of the Earth. One for each power.'),('o_outfloat_r2.png','Floating outside','Seen from inside the helmet. Slowly, in a straight line, never turning by itself. The fixed rim of the helmet is there against feeling sick. People in the pool see you drift past.')],cols=2)
sheet('6-lighter-devices','The devices that stay, made lighter','Triangles before and now. For a whole VRChat world on the Quest, about 250,000 are advised.',[('o_organ_s.png','Electric organ: 34,400, now 10,000','It plays the music and changes the station.'),('o_voice_s.png','Voice recorder: 13,300, now 2,900','On the desk in the treaty vault.'),('o_scrub_s.png','Scrubbing machine: 5,300, now 2,100','Comes by once in a long while.'),('o_mirror_s.png','Mirror that shows who knocks: 3,800, now 2,000','In the shell.')])
# ---- the plan
P=50;ox,oy=100,300;main=Image.open(O+'pl_main.png');dn=Image.open(O+'pl_down.png');im=Image.new('RGB',(main.width+200,main.height+1420),BG);d=ImageDraw.Draw(im);im.paste(main,(ox,oy),main)
d.text((100,40),'The rooms after your notes',font=F(76),fill=INK);d.text((100,135),'Numbers in red: rooms that lock. The Earth is at the top.',font=F(42,'light'),fill=INK)
def tag(x,y,t,s='',c=INK,to=None,n=None,X=None,Y=None):
    X=X or(lambda x:ox+main.width/2+x*P);Y=Y or(lambda y:oy+main.height/2-(y-1.7)*P);px,py=X(x),Y(y);f,g=F(40),F(30,'light');L=s.split('\n') if s else [];w=max([d.textlength(t,font=f)]+[d.textlength(l,font=g) for l in L])+(64 if n else 0);h=54+36*len(L)
    if to:d.line([(px+w/2,py+h/2),(X(to[0]),Y(to[1]))],fill=c,width=5);d.ellipse((X(to[0])-9,Y(to[1])-9,X(to[0])+9,Y(to[1])+9),fill=c)
    d.rounded_rectangle((px-16,py-8,px+w+16,py+h+8),14,fill=(252,248,236),outline=c,width=4);q=px
    if n:d.ellipse((px-4,py+2,px+48,py+54),fill=c);d.text((px+22,py+28),n,font=F(36),fill=(255,255,255),anchor='mm');q=px+64
    d.text((q,py),t,font=f,fill=c)
    for i,l in enumerate(L):d.text((q,py+52+36*i),l,font=g,fill=INK)
tag(4.2,20.0,'Ahead: lookout','casts off, in full view',RED,(1.6,17.2),'1');tag(-19.5,14.5,'Down: the pool','stair at the front left',RED,(-6.5,7.2),'2')
tag(-21.5,-10.4,'Back: treaty vault','as today',RED,(-5.2,-12.0),'4');tag(-21.5,-6.6,'Up: the shell','closed, and the way\nout into space',RED,(-5.3,-5.0),'5');tag(8.8,9.9,'Long table','without the suits',INK,(13.5,3.6))
y0=oy+main.height+110;im.paste(dn,(100,y0),dn);d.text((100,y0-75),'One floor down',font=F(50),fill=INK);X2=lambda x:100+dn.width/2+x*P;Y2=lambda y:y0+dn.height/2-(y-4)*P
tag(12,11.5,'The pool','walk down the steps',RED,(1.5,9.5),'2',X2,Y2);tag(12,6.9,'Falling water','hides the door',RED,(-3.1,1.3),'3',X2,Y2);tag(12,2.8,'Showers, old men, sign','',INK,(-5.5,-3.3),None,X2,Y2)
tx=100+dn.width/2+12*P;f=F(36,'light');ty=y0+690;d.text((tx,ty-10),'Walk from the war table',font=F(46),fill=INK)
for i,(a,b) in enumerate((('Treaty vault','7 m'),('Lookout','11 m'),('Pool','13 m'),('Shell','13 m'),('Secret room','23 m'))):d.text((tx,ty+60+50*i),a,font=f,fill=INK);d.text((tx+420,ty+60+50*i),b,font=f,fill=INK,anchor='ra')
d.text((tx+480,ty+66),'Estimated on the drawing,\nstairs included.',font=F(30,'light'),fill=GR)
im.save(D+'/7-floor-plan.jpg',quality=88)
