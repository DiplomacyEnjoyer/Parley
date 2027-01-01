# Puts the pictures of wheeldrift.py into the project folder, with names.
import os
from PIL import Image,ImageDraw,ImageFont
INK,RED,PAPER=(38,44,42),(150,44,30),(236,229,212);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
D='/mnt/project-files/space-station/drift-and-hidden-room/';O='/tmp/bld/out/d_';os.makedirs(D,exist_ok=True);I=lambda n:Image.open(O+n+'.png').convert('RGB')
def sheet(f,title,cols,rows,w=1200):
    h=w*9//16;g=24;top=150;cap=52;m=Image.new('RGB',(2*w+3*g,top+(h+cap+10)*rows+10),PAPER);d=ImageDraw.Draw(m)
    for i,(t,s,P) in enumerate(cols):
        x=g+i*(w+g);d.text((x,18),t,font=F(50),fill=INK);d.text((x,84),s,font=F(31,'light'),fill=INK)
        for k,(p,c) in enumerate(P):y=top+k*(h+cap+10);m.paste(I(p).resize((w,h),1),(x,y));d.text((x,y+h+5),c,font=F(31,'light'),fill=INK)
    m.save(D+f,quality=89)
sheet('1-two-ways-to-drift-off.jpg','',[('A  The shell casts off','from the far end of the dining room; few people notice',[('ain','Inside: standing round one live map'),('afar','Out on its cable, beside the ship'),('aback','A visitor arrives at the gate'),('aout','The same from outside')]),
 ('B  The lookout casts off','straight ahead of the hall; everyone at the table can watch',[('bin','Inside: standing round one live map'),('bhall','Seen from the war table'),('bback','A visitor arrives at the gate'),('bout','The same from outside')])],4)
sheet('2-hidden-room-behind-the-map.jpg','',[('The room behind the map','nobody in the hall can see who is inside',[('hclosed','Shut: just the large map'),('hopen','Open: the whole map swings out')]),
 ('','',[('hin','Inside, looking back through the map at somebody who knocks'),('hstars','Inside, looking the other way: only stars')])],2)
m=Image.open('/mnt/project-files/space-station/iron-wheel-now/1-floor-plan.jpg').convert('RGB');k=m.width/2000;d=ImageDraw.Draw(m);p=lambda x,y:((1035+35.7*x)*k,(872-35.7*y)*k)
BG=m.getpixel((20,20));d.rectangle((0,0,m.width,150*k),fill=BG);d.rectangle((1004*k,1246*k,1186*k,1296*k),fill=BG);d.text((64*k,34*k),'Where the new places would be',font=F(round(52*k)),fill=INK);d.text((64*k,100*k),'Today\'s floor plan, new things in red. The Earth is at the top. The war table is still drawn in its old size.',font=F(round(27*k),'light'),fill=INK)
def arrow(a,b):
    d.line((a,b),fill=RED,width=round(6*k));import math;t=math.atan2(b[1]-a[1],b[0]-a[0]);q=24*k;d.polygon([b]+[(b[0]-q*math.cos(t+s),b[1]-q*math.sin(t+s)) for s in(-.5,.5)],fill=RED)
def tag(x,y,t):
    f=F(round(27*k));b=d.multiline_textbbox((x*k,y*k),t,font=f);d.rounded_rectangle((b[0]-12*k,b[1]-10*k,b[2]+12*k,b[3]+12*k),8*k,fill=(252,246,232),outline=RED,width=round(3*k));d.multiline_text((x*k,y*k),t,font=f,fill=RED)
arrow((1035*k,262*k),(1035*k,158*k));tag(1075,160,'B  The lookout casts off');arrow((1900*k,856*k),(1992*k,915*k));tag(1700,668,'A  The shell casts off')
d.rectangle((*p(-.58,-10.5),*p(4.3,-15.5)),fill=(214,176,160),outline=RED,width=round(5*k));tag(1030,1322,'Hidden room');arrow(p(1.0,-12.9),p(1.0,-10.9))
m.save(D+'3-where-they-are.jpg',quality=90)
