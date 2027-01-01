# Every area of the airship in the game today on one sheet, with what the new one does with it.
import os
from PIL import Image,ImageDraw,ImageFont
INK,PAPER,C=(38,44,42),(236,229,212),{'kept':(40,104,96),'changed':(150,102,16),'missing':(160,40,34)};F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
D='/mnt/project-files/airship/open-airship/';os.makedirs(D,exist_ok=True);O='/tmp/bld/out/now_'
L=[('The whole ship','whole','changed','longer hull, closed cabin under it'),('Map room in its glass cage','table','missing','the round cage is gone so far'),('From the balcony','gallery','changed','now two long balconies'),
 ('Stairs to the balcony','stair','changed','now behind the map wall'),('Lounge with piano','lounge','missing','became the dining room'),('Opening in the lounge floor','well','missing','the war straight below your feet'),
 ('Open deck','aft','missing','air, plants, deck chairs'),('Inside the engine car','car','changed','now an engine room in the keel'),('Basket, for private talks','basket','changed','now the sidecar on its cable'),
 ('View from the basket','inbasket','missing','looking back at the others'),('Walkway in the hull','hall','changed','now the passage in the keel'),('Ballast bath','/mnt/project-files/airship/playable/1900s-ballast-bath.jpg','kept','bigger, with a lighter tub'),('Roof terrace','top','missing','open sky, on top of the hull')]
w,h=880,495;m=Image.new('RGB',(3*w+80,110+5*(h+92)),PAPER);d=ImageDraw.Draw(m);d.text((20,22),"Every area of today's airship",font=F(58),fill=INK)
for i,(t,p,k,s) in enumerate(L):
    x,y=20+i%3*(w+20),105+i//3*(h+92);d.text((x,y+34),t,font=F(38),fill=INK,anchor='lm');m.paste(Image.open(p if p[0]=='/' else O+p+'.png').convert('RGB').resize((w,h),1),(x,y+66))
x,y=20+(w+20)+30,105+4*(h+92)+70;d.text((x,y),'What last night\'s new airship did with each',font=F(44),fill=INK)
for j,k in enumerate(C):
    yy=y+80+j*150;d.rounded_rectangle((x,yy,x+190,yy+50),8,fill=C[k]);d.text((x+95,yy+25),k,font=F(31),fill=PAPER,anchor='mm')
    T=[dict([('From the balcony','balcony'),('The whole ship','hull'),('Map room in its glass cage','glass cage of the map room'),('Inside the engine car','engine car'),('Basket, for private talks','basket'),('Stairs to the balcony','stairs'),('Opening in the lounge floor','opening in its floor')]).get(t,t[0].lower()+t[1:]) for t,p,q,s in L if q==k];t='';ln=0
    for a in T:
        z=(t+', ' if t else '')+a
        if d.textlength(z,font=F(32,'light'))>1480:d.text((x+215,yy+25+ln*44),t+',',font=F(32,'light'),fill=INK,anchor='lm');t=a;ln+=1
        else:t=z
    d.text((x+215,yy+25+ln*44),t,font=F(32,'light'),fill=INK,anchor='lm')
for i,(t,p,k,s) in enumerate(L):
    x,y=20+i%3*(w+20),105+i//3*(h+92)+66+h-50;q=d.textlength(k,font=F(26))+30;r=d.textlength(s,font=F(26,'light'))+30;d.rounded_rectangle((x+10,y,x+10+q+r,y+40),8,fill=PAPER);d.rounded_rectangle((x+10,y,x+10+q,y+40),8,fill=C[k]);d.text((x+10+q/2,y+20),k,font=F(26),fill=PAPER,anchor='mm');d.text((x+10+q+14,y+20),s,font=F(26,'light'),fill=INK,anchor='lm')
m.save(D+'1-every-area-of-todays-airship.jpg',quality=88);m.resize((m.width*2//3,m.height*2//3)).save('/tmp/x/q.png')
