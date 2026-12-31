# Puts the pictures of the light saloon, the dining room, the loft and the two ways to visit the sidecar into the project folder.
import os
from PIL import Image,ImageDraw,ImageFont
INK,PAPER=(38,44,42),(236,229,212);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
D='/mnt/project-files/airship/liner-grand-but-light/';O='/tmp/bld/out/';os.makedirs(D,exist_ok=True);I=lambda n:Image.open(O+n+'.png').convert('RGB')
for n,p in(('1-saloon-looking-forward','light_hall'),('2-saloon-map-on-the-back-wall','light_aft'),('3-dining-over-the-war','light_over'),('4-sailmakers-loft','light_loft')):I(p).save(D+n+'.jpg',quality=91)
w,h=1100,619;L=[('A  A second little car','a bell rings, the others see who it is, and the visitor steps across',['vis1_cvis','vis1_side2','vis1_peek'],
 ['Needs a hatch and a winch of its own.','The step across is a gap high in the air: in the game','that has to be a jump cut, not a walk.','One visitor at a time.']),
 ('B  An elevator','a cane cage on two wires stops above the rail until somebody opens the gate',['vislift_cvis','vislift_side2','vislift_peek'],
 ['Uses the hatch that is there anyway.','The visitor simply walks out into the car.','Its cage takes the after end of the car,','so there is a little less room to stand.'])]
m=Image.new('RGB',(2*w+60,3*(h+20)+330),PAPER);d=ImageDraw.Draw(m)
for i,(t,s,P,N) in enumerate(L):
    x=20+i*(w+20);d.text((x,16),t,font=F(42),fill=INK);d.text((x,70),s,font=F(25,'light'),fill=INK)
    for k,p in enumerate(P):m.paste(I(p).resize((w,h),1),(x,118+k*(h+20)))
    for k,n in enumerate(N):d.text((x,118+3*(h+20)+6+k*42),n,font=F(29,'light'),fill=INK)
m.save(D+'5-two-ways-to-visit-the-sidecar.jpg',quality=88)
