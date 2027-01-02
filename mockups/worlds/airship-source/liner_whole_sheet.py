# Old next to new, every place on the new ship on one numbered sheet (numbers as on the floor plan), and the floors to choose from.
import os
from PIL import Image,ImageDraw,ImageFont
INK,PAPER,RED,GOLD=(38,44,42),(236,229,212),(160,40,34),(150,102,16);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
A='/mnt/project-files/airship/';D=A+'liner-whole-ship/';O='/tmp/bld/out/';os.makedirs(D,exist_ok=True)
def I(p,w,h,box=None):
    a=Image.open(p if p[0]=='/' else O+p+'.png').convert('RGB');a=a.crop(box) if box else a;k=max(w/a.width,h/a.height);a=a.resize((round(a.width*k),round(a.height*k)),1);x,y=(a.width-w)//2,(a.height-h)//2;return a.crop((x,y,x+w,y+h))
# 1: old and new
w,h=1150,647;R=[('From outside','cmp_low_game',None,A+'liner-third-version/1-whole-ship.jpg'),('The room with the map',A+'playable/1900s-war-room.jpg',None,'light_hall'),('The second big room: a lounge, now a dining room over the war',A+'roomier/3-airship-pictures.jpg',(1112,766,2206,1464),'light_over'),('The bathhouse of the deaf old men',A+'playable/1900s-ballast-bath.jpg',None,'ff_bath')]
m=Image.new('RGB',(2*w+60,110+4*(h+70)),PAPER);d=ImageDraw.Draw(m)
for x,t in((20,"Today's airship, in the game"),(w+40,'The new airship, pictures only')):d.text((x,30),t,font=F(46),fill=INK)
for i,(t,a,b,n) in enumerate(R):
    y=105+i*(h+70);d.text((20,y+8),t,font=F(31,'light'),fill=INK);m.paste(I(a,w,h,b),(20,y+55));m.paste(I(n,w,h),(w+40,y+55))
m.save(D+'1-old-and-new-side-by-side.jpg',quality=89)
# 3: all places
L=[(1,'Bridge','ff_bridge',''),(2,'Saloon','light_hall',''),(3,'Gallery','ff_gal',''),(4,'Stair hall','rooms_stair','n'),(5,'The painting that is a door','rooms_secret','ns'),(5,"Sailmaker's loft",'light_loft','s'),(6,'Writing cabin','rooms_write','nl'),(7,'Pantry','rooms_pantry','n'),
 (8,'Dining room','light_over',''),(9,'Lobby','rooms_lobby','n'),(10,'Bathhouse','ff_bath','l'),(11,'Sidecar in its berth','car_table_berth',''),(12,'Sidecar, lowered','car_table_cin','l'),(13,'Passage in the keel','rooms_pass','n'),(14,'Engine room','rooms_engine','n'),(15,"Engineers' cabin",'rooms_cabin','nl')]
w,h=880,495;m=Image.new('RGB',(4*w+100,130+4*(h+92)),PAPER);d=ImageDraw.Draw(m);d.text((20,24),'Every place on the new airship',font=F(58),fill=INK);x=1040
for c,t in((RED,'can be locked'),(GOLD,'hidden, only a suggestion')):d.ellipse((x,42,x+34,76),fill=c);d.text((x+46,59),t,font=F(34,'light'),fill=INK,anchor='lm');x+=330 if c==RED else 500
d.rounded_rectangle((x,38,x+215,80),8,fill=INK);d.text((x+107,59),'first rough idea',font=F(27),fill=PAPER,anchor='mm');d.text((x+230,59),'only an outside or a name until tonight',font=F(34,'light'),fill=INK,anchor='lm')
for i,(n,t,p,f) in enumerate(L):
    x,y=20+i%4*(w+20),115+i//4*(h+92);m.paste(I(p,w,h),(x,y+66));c=GOLD if 's' in f else RED if 'l' in f else INK
    d.ellipse((x,y+8,x+48,y+56),fill=c);d.text((x+24,y+32),str(n),font=F(27),fill=PAPER,anchor='mm');d.text((x+62,y+32),t,font=F(38),fill=INK if c==INK else c,anchor='lm')
    if 'n' in f:d.rounded_rectangle((x+w-215,y+66+h-52,x+w-10,y+66+h-10),8,fill=INK);d.text((x+w-112,y+66+h-31),'first rough idea',font=F(26),fill=PAPER,anchor='mm')
m.save(D+'3-every-place-on-the-new-airship.jpg',quality=88)
# 4: floors
w,h=1150,647;L=[('0  Checkers',"as in the Iron Wheel's hall, for comparison",'ff_f0'),('1  Inlaid wood','a great compass star in thin veneers','ff_f1'),('2  Wind chart','painted canvas, deep blue with ivory lines','ff_f2'),('3  Clouds','inlaid linoleum in cream and sea green','ff_f3'),('4  Wooden checkers',"the checker idea in the ship's own woods",'ff_f4')]
m=Image.new('RGB',(2*w+60,3*(h+90)+20),PAPER);d=ImageDraw.Draw(m)
for i,(t,s,p) in enumerate(L):
    k=i+(1 if i else 0);x,y=20+k%2*(w+20),10+k//2*(h+90);d.text((x,y+38),t,font=F(42),fill=INK,anchor='lm');d.text((x+d.textlength(t,font=F(42))+24,y+40),s,font=F(28,'light'),fill=INK,anchor='lm');m.paste(I(p,w,h),(x,y+75))
x,y=w+80,120
for k,t in enumerate(('Four ideas for the floor of the saloon.','All thin and light enough for an airship:','veneer, canvas or linoleum, no stone.','','Same room, same view, same daylight.')):d.text((x,y+k*62),t,font=F(42 if not k else 36,'sign' if not k else 'light'),fill=INK)
m.save(D+'4-floors-for-the-saloon.jpg',quality=89)
