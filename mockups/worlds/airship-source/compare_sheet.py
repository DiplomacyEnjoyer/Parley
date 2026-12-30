# Puts names on the side views of compare.py and liner3.py, and sets the pairs side by side. python compare_sheet.py side|pairs|v3
import sys
from PIL import Image,ImageDraw,ImageFont
INK,PAPER,HI=(38,44,42),(236,229,212),(150,40,30);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
O='/tmp/bld/out/';D='/mnt/project-files/airship/compare/';s=1900/226
def ship(bg,d,y0,pic,title,sub,at,labels):  # labels: name, job, place on the ship (y,z), words at (x,y) in the picture, anchor
    im=Image.open(O+pic).convert('RGBA').resize((1900,620));bg.alpha_composite(im,(50,y0+150));d.text((50,y0),title,font=F(46),fill=INK);d.text((50,y0+58),sub,font=F(27,'light'),fill=INK)
    for n,j,p,(tx,ty),red in labels:
        x,y=at(*p);x+=50;y+=y0+150;ty+=y0;c=HI if red else INK;up=ty<y
        d.line([(tx+10,ty+(66 if up else -2)),(x,y)],fill=c,width=2);d.ellipse((x-6,y-6,x+6,y+6),fill=c,outline=PAPER,width=2);d.text((tx,ty),n,font=F(27),fill=c);d.text((tx,ty+32),j,font=F(21,'light'),fill=c)
if sys.argv[1]=='side':
    bg=Image.new('RGBA',(2000,1980),PAPER+(255,));d=ImageDraw.Draw(bg);K=206/120
    g=lambda y,z:(950-((-52+(y+38)*K)+52)*s,310-((22+(z-12.2)*K)-17)*s);l=lambda y,z:(950-(y+52)*s,310-(z-17)*s)
    ship(bg,d,40,'cmp_side_game.png','The airship in the game now','120 m long, drawn larger so both ships have the same length on paper',g,[
        ('Hull','gas bags inside',(-52,19),(1120,120),0),('Roof terrace','up by the lift',(-15.5,21.5),(560,118),0),('Walkway inside the hull','from the balcony to the bath',(-12,6),(130,118),0),
        ('War room','in the glass nose of the cabin',(2.5,2.6),(60,690),0),('Lounge and open deck','behind the war room',(-13.5,1.6),(400,780),0),('Engine car','a private room',(-19.4,1.2),(760,780),0),('Ballast bath','the ship’s spare water',(-25,5.0),(1010,720),0),
        ('Four engines','on struts',(-43,5.2),(1290,740),0),('Fins and rudders','steer the ship',(-88,5),(1620,740),0)])
    ship(bg,d,1010,'cmp_side_liner.png','Second version, with the Iron Wheel’s rooms','206 m long. Red: what makes it look wrong',l,[
        ('Hull','almost the same shape as above',(-60,34),(1120,120),0),('Gold nose and green stripe','decoration only',(46,24),(130,140),1),('Flat deck and telescope','no job on an airship',(22,.6),(60,700),1),('Tall canvas skirt','rooms hang far below the hull',(-4,7.2),(395,790),1),
        ('Great hall','war table',(3,2.6),(745,790),0),('Dining room','',(-21.5,2),(960,790),0),('Garden and bathhouse','',(-39,2),(1150,800),0),('Four engines','far back, high up',(-76,13.5),(1400,690),0),('Fins and rudders','steer the ship',(-128,8),(1660,740),0)])
    bg.convert('RGB').save(D+'2-how-the-ships-work.jpg',quality=90)
if sys.argv[1]=='pairs':
    for n,v,a in(('3-whole-ships-from-below','low',''),('4-whole-ships-from-the-front','front',''),('5-hulls-only','hull','')):
        m=Image.new('RGB',(2420,760),PAPER);d=ImageDraw.Draw(m)
        for i,(p,t) in enumerate((('game','The airship in the game now'),('liner','Second version'))):im=Image.open(O+'cmp_%s_%s.png'%(v,p)).convert('RGB');v=='hull' and im.paste(im.crop((735,645,785,695)),(668,645));m.paste(im.resize((1200,675)),(i*1220,85));d.text((i*1220+20,18),t+(', rooms taken off' if v=='hull' else ''),font=F(38),fill=INK)
        m.save(D+n+'.jpg',quality=88)
if sys.argv[1]=='v3':
    bg=Image.new('RGBA',(2000,1840),PAPER+(255,));d=ImageDraw.Draw(bg);k=1900/128
    a=lambda y,z:(950-(y+44)*s,310-(z-12.2)*s);b=lambda y,z:(950-(y+44)*k,310-(z-4.2)*k)
    ship(bg,d,40,'v3_oside.png','Third version, as a ship of 1901','206 m long, with the shape of the airship in the game. Every part outside has a job',a,[
        ('Bow piece','wood, with the ring for the mooring rope',(59,17.2),(60,120),0),('Hull','gas bags inside, plain cotton over light rings',(-20,30),(760,110),0),('Fins and rudders','keep it straight and steer it',(-128,28),(1480,110),0),
        ('Cabin','closed, tight against the belly',(-8,1.5),(420,740),0),('Keel','a covered walkway from the cabin to the tail',(-79,2.2),(1180,740),0),('Four propellers','turned by shafts from the keel',(-93,7.6),(1500,660),0),
        ('Sidecar','on a winch, stows in the keel',(-50,-11),(800,790),0)])
    ship(bg,d,960,'v3_ocab.png','What lies under the hull, bow to stern','Only the sidecar ever hangs free, and it stows away',b,[
        ('Bridge','wheels, chart table',(15,1.6),(50,700),0),('Main hall','war table, gallery',(0,1.2),(270,760),0),('Vault and pantry','private',(-13,1.6),(440,680),0),('Dining room','over the war',(-22,1.6),(660,760),0),('Bathhouse','private, water is ballast',(-34,1.5),(740,680),0),
        ('Sidecar berth','private, on its winch',(-50,-.2),(1010,760),0),('Engine room','slats let in air',(-65,.9),(1090,150),0),('Engineers’ cabin','private, engines drown out talk',(-74.4,1.2),(1270,730),0),('Second engine room','',(-92,2.2),(1480,150),0),('Walkway to the fins','',(-101,2.6),(1660,700),0)])
    bg.convert('RGB').save('/mnt/project-files/airship/liner-third-version/2-what-each-part-does.jpg',quality=90)
if sys.argv[1]=='dock':  # the sidecar down and stowed, same camera
    m=Image.new('RGB',(2420,760),PAPER);d=ImageDraw.Draw(m)
    for i,(p,t) in enumerate((('v3s_dock','Sidecar stowed in the keel'),('v3_dock','Sidecar let down on its winch'))):m.paste(Image.open(O+p+'.png').convert('RGB').resize((1200,675)),(i*1220,85));d.text((i*1220+20,18),t,font=F(38),fill=INK)
    m.save('/mnt/project-files/airship/liner-third-version/3-the-sidecar.jpg',quality=88)
