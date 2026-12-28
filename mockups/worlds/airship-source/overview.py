# Numbered overview pictures of the airship (1 to 12) and the Iron Wheel (21 to 32), put together from the first concept pictures in the project files.
from PIL import Image,ImageDraw,ImageFont
P='/mnt/project-files/';A=P+'airship/';I=P+'space-station/iron-wheel-world/'
BG=(238,231,216);INK=(35,45,48);RED=(178,62,34)
F=lambda s,b=True:ImageFont.truetype('/tmp/bld/'+('sign' if b else 'light')+'.ttf',s)
def badge(d,x,y,n,r=40):d.ellipse((x-r,y-r,x+r,y+r),fill=RED,outline=(255,255,255),width=4);d.text((x,y),str(n),font=F(int(r*1.15)),fill='white',anchor='mm')
def board(out,title,sub,plan,pw,marks,items):
    W=2400;g=40;cw=(W-4*g)//3;ch=cw*9//16;cap=130
    k=pw/plan.width;pl=plan.resize((pw,int(plan.height*k)),3);top=230;H=top+pl.height+50+((len(items)+2)//3)*(ch+cap)+20
    m=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(m);d.text((g+10,40),title,font=F(96),fill=INK);d.text((g+14,155),sub,font=F(42,False),fill=INK)
    x0=(W-pw)//2;m.paste(pl,(x0,top))
    for n,x,y in marks:badge(d,x0+x*k,top+y*k,n,36)
    y0=top+pl.height+50
    for i,(n,im,a,b) in enumerate(items):
        x=g+(i%3)*(cw+g);y=y0+(i//3)*(ch+cap);m.paste(im.convert('RGB').resize((cw,ch),3),(x,y));badge(d,x+52,y+52,n,42);d.text((x+4,y+ch+8),a,font=F(42),fill=INK);d.text((x+4,y+ch+60),b,font=F(32,False),fill=INK)
        for t,f in((a,F(42)),(b,F(32,False))):assert d.textlength(t,font=f)<=cw,(t,d.textlength(t,font=f),cw)
    m.save(out,quality=88);print(out,m.size)
o=lambda n:Image.open(A+n+'.jpg');pl=o('1-floor-plan').convert('RGB');d=ImageDraw.Draw(pl)
for x0,y0,x1,y1 in((638,155,664,192),(1558,812,1584,848),(58,1798,84,1834)):d.rectangle((x0,y0,x1,y1),fill=pl.getpixel((x0-4,y0-4)))
d.rectangle((40,40,340,125),fill=pl.getpixel((20,20)))
import os;os.makedirs(P+'airship/overview',exist_ok=True)
board(A+'overview/airship-overview.jpg','The airship','The earlier version. Say a number and what you would change: "2, but bigger".',pl,1700,
 [(2,1284,172),(3,1067,1684),(4,890,650),(5,424,928),(6,1524,832),(7,84,928),(8,602,172),(9,354,1280),(10,24,1812),(11,1194,1293)],
 [(1,o('2-from-outside'),'From outside','deck and rooms hung under the hull'),(2,o('3-war-table'),'War table','the nose, all glass'),(3,o('4-from-the-balcony'),'Balcony','looks down on the table'),
 (4,o('5-lounge-and-well'),'Lounge','sofas, bar and piano'),(5,o('6-looking-down-the-well'),'The well','an opening in the lounge floor'),(6,o('7-the-basket'),'The basket','can be locked; everyone sees who is in it'),
 (7,o('8-open-deck-and-engine-car'),'Open deck','at the back, in the open air'),(8,o('9-inside-the-engine-car'),'Engine car','can be locked; the noise hides voices'),(9,o('10-silk-hall'),'Silk hall','a walkway inside the hull'),
 (10,o('11-ballast-bath'),'Bath','can be locked; the old men; inside the hull'),(11,o('12-roof-terrace'),'Roof terrace','on top of the hull, by lift'),(12,o('13-over-italy-for-machiavelli'),'Over Italy','the same ship for Machiavelli')])
s=lambda n,i:Image.open(I+n+'.jpg').crop((0,i*730,1280,i*730+720))
w=Image.open(I+'6-war-seen-with-the-naked-eye.jpg').crop((0,784+66,1280,784+784-2)) # dusk
board(A+'overview/iron-wheel-overview.jpg','The Iron Wheel','Numbers start at 21, so they never mix with the airship. Say "23, but bigger".',Image.open(I+'1-layout.jpg').convert('RGB'),2100,
 [(22,1526,524),(23,1526,1412),(24,342,1204),(25,486,324),(26,1336,196),(27,1830,660),(28,1630,1252),(29,75,500) if 0 else (29,250,562),(30,2355,1162) if 0 else (30,2053,1162),(31,1470,1548) if 0 else (31,1190,1548)],
 [(21,s('2-outside-and-great-hall',0),'From outside','a wheel in space, gardens round the rim'),(22,s('2-outside-and-great-hall',1),'Great hall','war table and the big map'),(23,s('2-outside-and-great-hall',2),'Gallery','up the spiral stair, over the table'),
 (24,s('3-garden-ball-and-lookout',0),'Winter garden','path, stream and hanging bench'),(25,s('3-garden-ball-and-lookout',1),'Bathing ball','open to everyone\'s eyes'),(26,s('3-garden-ball-and-lookout',2),'Lookout','the great telescope'),
 (27,s('4-long-table-and-fire',0),'Long table','seven places facing the war'),(28,s('4-long-table-and-fire',1),'Fire circle','velvet sofa and gramophone'),(29,s('5-lockable-rooms',0),'Hammam','can be locked; the old men'),
 (30,s('5-lockable-rooms',1),'Docked shell','can be locked; padded red leather'),(31,s('5-lockable-rooms',2),'Treaty vault','can be locked; round safe door'),(32,w,'Closer, at dusk','the war seen with the naked eye')])
