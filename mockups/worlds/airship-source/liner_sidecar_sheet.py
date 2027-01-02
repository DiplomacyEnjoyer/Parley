# Puts the pictures of the saloon and the sidecar on sheets and into the project folder.
import os
from PIL import Image,ImageDraw,ImageFont
INK,PAPER=(38,44,42),(236,229,212);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
D='/mnt/project-files/airship/liner-saloon-and-sidecar/';O='/tmp/bld/out/';os.makedirs(D,exist_ok=True);I=lambda n:Image.open(O+n+'.png').convert('RGB')
def sheet(out,L,cols,w,q=88):
    h=round(w*9/16);rows=-(-len(L)//cols);m=Image.new('RGB',(cols*w+20*(cols+1),rows*(h+104)+20),PAPER);d=ImageDraw.Draw(m)
    for i,(t,s,n) in enumerate(L):x,y=20+i%cols*(w+20),i//cols*(h+104)+14;d.text((x,y),t,font=F(34),fill=INK);d.text((x,y+44),s,font=F(23,'light'),fill=INK);m.paste(I(n).resize((w,h),1),(x,y+80))
    m.save(D+out,quality=q)
sheet('3-sidecar-three-ways.jpg',[('A  Standing round a map','everyone leans on the padded side or over the map','car_table_cin'),('A  from above','','car_table_cabove'),
 ('B  Seated','each map is set into the seat in front, the front row has its own','car_seats_cin'),('B  from above','','car_seats_cabove'),
 ('C  Standing, nothing in the middle','one upright map at each end, so there is one in view behind whoever is talking','car_ends_cin'),('C  from above','','car_ends_cabove')],2,1100)
sheet('7-the-ride-down.jpg',[('1  The berth in the keel','the car waits over an open hatch','car_table_berth'),('2  Bolt the door','from then on others can only knock','car_table_door'),('3  Step in','ride down slowly, or be there at once','car_table_d1'),
 ('4  Through the hatch','','car_table_d2'),('5  Halfway','','car_table_d3'),('6  Above the clouds','','car_table_cout')],2,1100)
for n,p in(('1-saloon-with-live-map','saloon_day_hall'),('2-saloon-looking-back','saloon_day_aft'),('4-sidecar-A-standing-round-a-map','car_table_cin'),('5-sidecar-B-seated','car_seats_cin'),('6-sidecar-C-standing-two-maps','car_ends_cin')):I(p).save(D+n+'.jpg',quality=91)
