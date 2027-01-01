# The whole ship with the picked balloon, after LUX=1 balloons.py with PRE=fin (near, aft), PRE=nos and PRE=str STRIPE=1 (three). python3 balloons_ship_sheet.py
from PIL import Image,ImageDraw,ImageFont
INK,PAPER=(38,44,42),(236,229,212);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s);D='/mnt/project-files/airship/balloons/';O='/tmp/bld/out/'
for a,b in(('fin_near','5-whole-ship-from-the-front'),('fin_aft','6-whole-ship-from-behind')):Image.open(O+a+'.png').convert('RGB').save(D+b+'.jpg',quality=91)
c=(150,230,1250,690);w=1650;h=round(w*(c[3]-c[1])/(c[2]-c[0]));m=Image.new('RGB',(w+80,2*(h+90)+60),PAPER);d=ImageDraw.Draw(m)
for i,(a,t) in enumerate((('nos','Without the stripe'),('str','With the stripe'))):y=30+i*(h+90);d.text((40,y),t,font=F(58),fill=INK);m.paste(Image.open(O+a+'_three.png').convert('RGB').crop(c).resize((w,h),1),(40,y+80))
m.save(D+'7-with-and-without-the-stripe.jpg',quality=91);print(m.size)
