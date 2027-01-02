# The sheets for balloons.py (three, aft, near at SIZE 1600, side): python3 balloons_sheet.py
import os
from PIL import Image,ImageDraw,ImageFont
INK,PAPER=(38,44,42),(236,229,212);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s);D='/mnt/project-files/airship/balloons/';os.makedirs(D,exist_ok=True);O='/tmp/bld/out/bal_'
R=[('santos','1  Santos-Dumont, grown up','After his airship of 1901: varnished silk, pointed at both ends. 74 m.','One silk rudder and one propeller at the stern. No fins.'),
 ('zep','2  Zeppelin of 1900, cut short','Cotton over a frame with flat sides, blunt at both ends. 88 m.','Small canvas rudders, as on the first one. No fins.'),
 ('deutsch','3  First passenger Zeppelins','After the ships that carried paying guests from 1910 on. 94 m.','A wooden keel runs to the tail, steered by canvas shelves.'),
 ('paris','4  Ville de Paris','After the French airship of 1906: fat in front, thin behind. 68 m.','Gas-filled cushions keep it straight, as on the real one.'),
 ('umbrella','5  The silk yacht (invented)','Ivory silk stretched on gilded ribs, wine-red below. 78 m.','Steered by a tail of silk that spreads like a bird\'s.'),
 ('planked','6  The mahogany yacht (invented)','Planked and varnished like the hull of a racing yacht. 80 m.','A ship\'s rudder at the stern, brass bands all round.')]
def sheet(v,title,sub,n,cap=True):
    w,h,g=1600,900,40;t=190 if cap else 90;m=Image.new('RGB',(2*w+3*g,210+3*(h+t)+10),PAPER);d=ImageDraw.Draw(m);d.text((g,26),title,font=F(84),fill=INK);d.text((g,126),sub,font=F(46,'light'),fill=INK)
    for i,(b,a,c,e) in enumerate(R):
        x,y=g+(i%2)*(w+g),210+(i//2)*(h+t);d.text((x,y),a,font=F(56),fill=INK)
        if cap:d.text((x,y+70),c,font=F(40,'light'),fill=INK);d.text((x,y+116),e,font=F(40,'light'),fill=INK)
        m.paste(Image.open(O+b+'_%s.png'%v).convert('RGB'),(x,y+t-14))
    m=m.resize((m.width*3//4,m.height*3//4),1);m.save(D+n,quality=90);print(n,m.size)
sheet('three','Six balloons for the same ship','Same cabin, same distance, same angle in all six. Two levels for the saloon, closed bedrooms and kitchen behind it.','1-six-balloons.jpg')
sheet('aft','The same six from behind','Here one sees what steers each ship, and the row of bedroom windows.','2-from-behind.jpg',False)
sheet('near','The same six from close by','Only the balloon and the color of the roof change. The rooms are stand-ins until the new saloon is drawn.','3-close-by.jpg',False)
# all from the side at one scale
W=2600;k=W/170.;rows=[('old','The balloon from last night, 150 m',None,None)]+R;H=330;m=Image.new('RGB',(W+80,250+len(rows)*(H+40)+20),PAPER);d=ImageDraw.Draw(m);d.text((40,26),'How much smaller they are',font=F(84),fill=INK);d.text((40,126),'All from the side at the same scale. The bow is on the left.',font=F(46,'light'),fill=INK)
for i,(b,a,_,_) in enumerate(rows):
    im=Image.open(O+b+'_side.png').convert('RGBA');im=im.resize((W,round(im.height*W/im.width)),1);bb=im.getbbox();im=im.crop((0,bb[1],W,bb[3]));y=(235 if i==0 else 250)+i*(H+40);m.paste(im,(40,y+(H-im.height)//2),im);d.text((40+(1700 if i else 1050),y+(H//2-40 if i else H-45)),a.replace(' (invented)','')+('' if not i else ''),font=F(50),fill=INK)
    if i:d.text((40+1700,y+H//2+22),dict(santos='74 m',zep='88 m',deutsch='94 m',paris='68 m',umbrella='78 m',planked='80 m')[b],font=F(42,'light'),fill=INK)
m.save(D+'4-sizes.jpg',quality=90);print(m.size)
