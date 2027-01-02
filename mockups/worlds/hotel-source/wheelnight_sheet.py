# Sheets for the third round (wheelnight.py).  python wheelnight_sheet.py <folder>
import sys
src=open('wheelpool_sheet.py').read();exec(src[:src.index("sheet('1-pool")])
sheet('1-night-pool','The night pool, larger','One floor down, under the front of the hall. Nine metres across, chest-deep, steps lead in.',[
 ('o_pool_f.png','As you walk up to it','A long window across the whole front, a round one to the side, and candles everywhere.'),
 ('o_pdown_f.png','A window in the floor of the pool','You stand in the water with the stars under your feet.'),
 ('o_pback_f.png','Looking back','Four old men stand in the water and stare. One showers, one sits by the wall under the towels. Live map on the back wall.')],big=(0,))
P=50;dn=Image.open(O+'pl_down.png');im=Image.new('RGB',(2480,2110),BG);d=ImageDraw.Draw(im)
d.text((40,34),'A door that locks',font=F(66),fill=INK);d.text((40,112),'The pool is now a private room. The room behind the falling water is gone.',font=F(38,'light'),fill=INK)
for i,(f,t,s) in enumerate((('o_pknock_f.png','From inside','Somebody knocks. You see who it is through the round glass and open, or you do not.'),('o_pdoor_f.png','From the foot of the stair','The round door stands open here. Nobody can look in from the stair when it is shut, except through the glass.'))):
    x=40+i*1220;im.paste(Image.open(O+f).convert('RGB').resize((1180,664),Image.LANCZOS),(x,190));d.text((x,868),t,font=F(42),fill=INK);[d.text((x,922+38*k),l,font=F(31,'light'),fill=INK) for k,l in enumerate(wrap(d,s,F(31,'light'),1180))]
ox,oy=720,1110;im.paste(dn,(ox,oy),dn)
def tag(x,y,t,to,c=INK):
    f=F(38);w=d.textlength(t,font=f);X=ox+dn.width/2+to[0]*P;Y=oy+dn.height/2-(to[1]-4)*P;d.line([(x+(w if x<X else 0),y+24),(X,Y)],fill=c,width=5);d.ellipse((X-9,Y-9,X+9,Y+9),fill=c);d.rounded_rectangle((x-16,y-8,x+w+16,y+56),14,fill=(252,248,236),outline=c,width=4);d.text((x,y),t,font=f,fill=c)
tag(60,1150,'Round door, locks',(-5.7,10.15),RED);tag(60,1330,'Stair down from the hall',(-6.5,7.0));tag(60,1620,'Bench and towels',(-6.85,1.2));tag(60,1880,'Showers, sign on the wall',(-6.4,-3.3))
tag(1700,1130,'Long window',(4,11.6));tag(1700,1340,'Round window',(7.3,6.6));tag(1700,1560,'Steps into the water',(1.6,1.1));tag(1700,1880,'Live map, small clock',(2.0,-4.9))
im.save(D+'/2-door-and-plan.jpg',quality=88)
up=Image.open(O+'pl_out.png');W=2440;im=Image.new('RGB',(W,2200),BG);d=ImageDraw.Draw(im);d.text((40,34),'Going outside, step by step',font=F(66),fill=INK);d.text((40,112),'My recommended version. The shell is the airlock: two doors, and only one opens at a time.',font=F(38,'light'),fill=INK)
im.paste(up,(0,200),up);X=lambda x:650+(x+3.5)*P;Y=lambda y:200+1050-(y+25.5)*P
def num(x,y,n,r=34):d.ellipse((x-r,y-r,x+r,y+r),fill=RED);d.text((x,y),str(n),font=F(46),fill=(255,255,255),anchor='mm')
for a,b in(((-3.7,-7.2),(-3.7,-10.6)),((-3.7,-16.6),(-3.7,-37.4))):
    d.line([(X(a[0])+40,Y(a[1])),(X(b[0])+40,Y(b[1]))],fill=RED,width=7);x,y=X(b[0])+40,Y(b[1]);d.polygon([(x-18,y-26),(x+18,y-26),(x,y+6)],fill=RED)
for n,x,y in((1,-1.6,-9.0),(2,-7.2,-13.2),(3,-1.6,-16.9),(4,-1.5,-27),(5,-7.4,-40),(6,-5.4,-27)):num(X(x),Y(y),n)
d.line([(X(-3.7)-40,Y(-37.0)),(X(-3.7)-40,Y(-17.2))],fill=RED,width=7);x,y=X(-3.7)-40,Y(-16.9);d.polygon([(x-18,y+26),(x+18,y+26),(x,y-6)],fill=RED)
S=(('Go in from the gallery.','Up the stair from the hall, past the space suits, through the round door. Lock it, or leave it open for others.'),('Pull the lever. Helmets on.','The inner door shuts. Everyone inside now wears a suit, and you see the rim of your own helmet round your view.'),('The outer door opens.','It is a second round door, opposite the first. This is the one you come out of, onto a small step at the back of the ship.'),('Glide out along the cable.','About 24 metres, slow, in a straight line, without turning. Whoever prefers it is there at once.'),('Meet at the brass ring.','Room for all seven. You hold on and talk, and nobody on board hears you. The ship and the Earth lie in front of you.'),('Come back the same way.','Let go and glide home, or press a button on your sleeve and stand in the shell at once.'))
y=230
for n,(t,s) in enumerate(S,1):
    num(1380,y+30,n);d.text((1436,y),t,font=F(46),fill=INK);L=wrap(d,s,F(34,'light'),950);[d.text((1436,y+62+42*k),l,font=F(34,'light'),fill=INK) for k,l in enumerate(L)];y+=62+42*len(L)+52
d.line([(1380,y),(2400,y)],fill=GR,width=3);y+=34
for t,s in(('Someone wants to join','They knock at the shell. A lamp by the door shows how many are outside. Those at the ring see who it is and let them come, or not.'),('The turn is ending','Everyone outside is told, and is brought back to the war table like everybody else.'),('Not tried yet','Floating makes some people queasy. Slow, straight and a fixed helmet rim should help, but only a test in a headset will tell.')):
    d.text((1380,y),t,font=F(42),fill=INK);L=wrap(d,s,F(34,'light'),1010);[d.text((1380,y+56+42*k),l,font=F(34,'light'),fill=INK) for k,l in enumerate(L)];y+=56+42*len(L)+40
print(y);im.save(D+'/3-going-outside-steps.jpg',quality=88)
sheet('4-going-outside-pictures','What you would see','',[('o_suitsg_f.png','1   The door on the gallery','The suits stand on both sides of it.'),('o_lock_f.png','2 and 3   In the shell','Helmets on, the outer door is open. The live map stays in the middle.'),('o_deckv_f.png','4   Along the cable','One is on the way, four are already at the ring.'),('o_ringv_f.png','5   At the ring','The ship, the gardens and Europe in front of you.')])
