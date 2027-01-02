# The sheet of the four creepier rooms. python3 new_baths3_sheet.py -> /mnt/project-files/airship/new-rooms/12-four-creepier-rooms.jpg
from PIL import Image,ImageDraw,ImageFont
P='/tmp/bld/out/nr_';F=lambda s:ImageFont.truetype('/tmp/bld/jost.ttf',s);BG,INK=(22,20,19),(236,226,204);W=1200
R=[('sho','1  The shower room','Nine old men under running water, you in the middle. Hot water comes from cooling the engines. 7.5 m across, 3.4 m high. A 5.5 m version fits today.'),
('cab','2  The steam boxes (my pick)','Fifteen heads, two rows, no water at all. The boxes run on the engines\' waste heat. 5.1 x 9.2 m. A shorter one with about ten boxes fits today.'),
('tri','3  The court','Fourteen men on steps around a glowing grate, looking down at you. Heated from below by the engines. 8.6 x 5.2 m, 5.4 m high. Needs a bigger ship.'),
('war','4  The pool over the war','The ship\'s ballast water, with a glass floor and the war underneath. 9.2 x 7.4 m, water 1.1 m deep. Needs a bigger ship.')]
H=int(Image.open(P+'sho.png').height*W/Image.open(P+'sho.png').width);S=Image.new('RGB',(2*W+90,4*(H+170)+40),BG);d=ImageDraw.Draw(S)
for k,(n,t,u) in enumerate(R):
    y=24+k*(H+170);d.text((30,y),t,font=F(50),fill=INK);d.text((30,y+66),u,font=F(31),fill=(196,184,160))
    for j,q in enumerate(('','2')):S.paste(Image.open(P+n+q+'.png').convert('RGB').resize((W,H)),(30+j*(W+30),y+118))
S.save('/mnt/project-files/airship/new-rooms/12-four-creepier-rooms.jpg',quality=90);S.resize((S.width//2,S.height//2)).save('/tmp/s12.png')
