# Puts the pictures of wheelone.py on sheets for the owner.  python wheelone_sheet.py <folder>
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
sheet('1-from-outside','The Iron Wheel as one ship','The part you walk in is now built like the rest of the wheel.',[('o_out1_old.png','Today','Black boxes, loose balls and a gap on both sides.'),('o_out1.png','New','One hull all the way round: dark iron, a cream belt with lit round windows, white ribs, gardens that run straight on.'),('o_out2.png','From behind','The copper shell stands on the stern. Beside it, the sun engine. Behind, two of the seven other halls, one for each power, each with its own colored lamp.'),('o_out3.png','From the front and below','The round copper window in the hull is the bathhouse. At the left above it the lookout, to its right the bathing ball.')])
sheet('3-rooms','The same hall, with the private rooms around it','The checker floor, war table, gallery and long table stay.',[('o_hall.png','From the gallery','The view stays free. The stair down to the bathhouse is at the left front, between the two lamps.'),('o_back.png','Looking back','Up on the gallery the shell, below it the treaty vault, beside it the large live map.'),('o_stair.png','The stair down','To the bathhouse in the hull.'),('o_gal.png','Up: the shell','Same red padded room as today, now entered from the gallery.'),('o_shell.png','Inside the shell','Live map on the wall; the round window looks along the wheel.'),('o_gate.png','End of the dining room','No more wooden wall: a locked gate, and the wheel goes on behind it. The same at the end of the garden.')])
sheet('4-bathhouse','The bathhouse: a plain locker room','No medals, no extra joke. Some old men who happen to be there and look at you.',[('o_bath_plain.png','Hot pool, window on the war, one man showering','They follow you with their eyes and now and then one shakes his head. The box of lamps at the left is the electric light bath you called a maybe; a cedar sauna would fit there as well.'),('o_bath2.png','From the door','Cedar bench, hats and gowns on the hooks, live map and the sign on the side walls.')],cols=1,W=1700)
sheet('5-hidden-room','A less obvious hidden room','Under the hall floor, partly below the war table, instead of behind the map.',[('o_flyshut.png','What everyone sees','On the way to the bath, a great wheel turns in an iron room. The wall behind it looks like any other.'),('o_hid.png','What a few people know','One iron panel opens. A narrow slot in it shows those inside who is knocking.'),('o_hidin.png','Inside','Right under the hall floor, with a live map. The columns are cannons, as in the Gun Club of Jules Verne\'s "From the Earth to the Moon" (1865).'),('o_guns.png','Its lamp','From the same hall in the book: a lamp made of revolvers.')])
sheet('6-devices-you-liked','Devices: the ones you liked','Triangles as drawn here. They can be cut down a lot for the Quest.',[('o_organ.png','Electric organ, 34,400 triangles','It plays the ship\'s music. In 1906 such a machine really sent music by telephone line to restaurants and hotels, so every room could have a horn you turn on or off.'),('o_voice.png','Voice recorder, 13,300 triangles','On the desk in the treaty vault: leave a message that only one player can hear.'),('o_scrub.png','Scrubbing machine, 5,300 triangles','Comes by once in a long while, does a strip of floor and leaves.'),('o_mirror.png','New: the mirror that shows who knocks, 3,800 triangles','From "In the Year 2889", a story of 1889 by Jules Verne and his son Michel. The face appears in the glass.')])
sheet('7-devices-new','Devices: more Jules Verne and his time','Triangles as drawn here. What each does in the game is my idea.',[('o_hens.png','1   Verne\'s hens, 2,400 for six','In "Round the Moon" chickens get loose inside the shell. Here they live in the winter garden.'),('o_cavor.png','2   The ball that gravity cannot touch, 1,200','H. G. Wells, 1901. It tugs at its chain. Open a blind and it pulls that way.'),('o_suits.png','3   Seven suits for space, 42,800 for all','From "Edison\'s Conquest of Mars", 1898. One per power. Needs slimming the most.'),('o_flyshut.png','4   The turning wheel, 2,800','Tsiolkovsky, 1883: spin a heavy wheel inside and the ship turns. It hides the door.'),('o_sun.png','5   The sun engine, 4,500','Really ran in California in 1901, pumping water. Here it heats the bath.'),('o_post.png','6   Receiver for other worlds, 2,900','In 1900 a French prize was offered for talking to another planet. Mars did not count: too easy.'),('o_mars.png','7   Mars with its canals, 9,200','Globes like this were painted from 1905 to 1909.'),('o_moon.png','8   The Moon from the film, 32,700','Georges Méliès, 1902. Small and far off, only from the gallery. As a flat painted picture it costs almost nothing.')])
# ---- the plan
S=1.;P=50;ox,oy=100,330;main=Image.open(O+'pl_main.png');up=Image.open(O+'pl_up.png');dn=Image.open(O+'pl_down.png');W_=main.width+200;H_=main.height+1340
im=Image.new('RGB',(W_,H_),BG);d=ImageDraw.Draw(im);im.paste(main,(ox,oy),main);X=lambda x:ox+main.width/2+x*P;Y=lambda y:oy+main.height/2-(y-1.7)*P
d.text((100,40),'Private rooms in every direction',font=F(76),fill=INK);d.text((100,135),'Numbers in red: rooms that lock. The Earth is at the top.',font=F(42,'light'),fill=INK)
def tag(x,y,t,s='',c=INK,to=None,n=None,X=X,Y=Y):
    px,py=X(x),Y(y);f,g=F(40),F(30,'light');L=s.split('\n') if s else [];w=max([d.textlength(t,font=f)]+[d.textlength(l,font=g) for l in L])+(64 if n else 0);h=54+36*len(L)
    if to:d.line([(px+w/2,py+h/2),(X(to[0]),Y(to[1]))],fill=c,width=5);d.ellipse((X(to[0])-9,Y(to[1])-9,X(to[0])+9,Y(to[1])+9),fill=c)
    d.rounded_rectangle((px-16,py-8,px+w+16,py+h+8),14,fill=(252,248,236),outline=c,width=4);q=px
    if n:d.ellipse((px-4,py+2,px+48,py+54),fill=c);d.text((px+22,py+28),n,font=F(36),fill=(255,255,255),anchor='mm');q=px+64
    d.text((q,py),t,font=f,fill=c)
    for i,l in enumerate(L):d.text((q,py+52+36*i),l,font=g,fill=INK)
tag(4.2,20.0,'Ahead: lookout','casts off, as you picked;\nits own thread draws it',RED,(1.6,17.2),'1')
tag(-21.5,13.6,'Front left: bathing ball','seen by everyone, as today',RED,(-12.6,9.6),'2')
tag(-14.0,17.6,'Down: bathhouse','in the hull, under the front\nof the hall; stair at the left',RED,(-6.5,7.2),'3')
tag(-21.5,-10.4,'Back: treaty vault','as today',RED,(-5.2,-12.0),'4');tag(-21.5,-6.6,'Up: the shell','stands on the vault;\nenter from the gallery',RED,(-5.3,-5.0),'5')
tag(8.8,9.9,'Long table','seven places, as today',INK,(13.5,3.6));tag(9.6,-6.4,'Fire circle','',INK,(13.6,-2.9));tag(-16.6,-4.6,'Winter garden','',INK,(-13.5,-2.0)) if 0 else None
tag(8.8,-15.2,'Down: hidden room','under the hall floor, behind\nthe turning wheel',RED,(-1.0,-1.3),'6')
y0=oy+main.height+120;ux=100;im.paste(up,(ux,y0),up);d.text((ux,y0-70),'Upstairs: gallery and shell',font=F(46),fill=INK)
dx=ux+up.width+130;im.paste(dn,(dx,y0),dn);d.text((dx,y0-70),'Below: bath, hidden room',font=F(46),fill=INK)
def lab(x,y,t,c=INK):w=d.textlength(t,font=F(32));d.rounded_rectangle((x-10,y-4,x+w+10,y+44),10,fill=(252,248,236),outline=c,width=3);d.text((x,y),t,font=F(32),fill=c)
lab(ux+150,y0+560,'Shell',RED);lab(ux+500,y0+560,'Stern deck');lab(ux+330,y0+200,'Gallery');lab(dx+290,y0+15,'Bathhouse',RED);lab(dx+40,y0+300,'Stair');lab(dx+40,y0+395,'Turning wheel');lab(dx+150,y0+640,'Hidden room',RED)
tx=dx+dn.width+70;d.text((tx,y0-70),'Walk from the war table',font=F(46),fill=INK);f=F(36,'light')
for i,(a,b) in enumerate((('','today    new'),('Treaty vault','7 m    7 m'),('Bathhouse','16 m    12 m'),('Shell','18 m    13 m'),('Hidden room','none    18 m'),('Lookout','11 m    11 m'),('Bathing ball','14 m    14 m'))):d.text((tx,y0+10+62*i),a,font=f,fill=INK);d.text((tx+520,y0+10+62*i),b,font=f,fill=INK,anchor='ra')
d.text((tx,y0+470),'Estimated on the drawing, from\nthe edge of the large table to\nthe door, stairs included.',font=F(30,'light'),fill=GR)
d.line([(tx,y0+640),(tx+10*P,y0+640)],fill=INK,width=6);d.text((tx,y0+652),'10 metres',font=F(32,'light'),fill=INK)
im.save(D+'/2-floor-plan.jpg',quality=88)
