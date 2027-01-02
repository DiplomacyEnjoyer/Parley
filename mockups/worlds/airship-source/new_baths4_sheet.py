# The sheet of the two looks for one creepy room, and the bartender. python3 new_baths4_sheet.py -> /mnt/project-files/airship/new-rooms/18 and 19
from PIL import Image,ImageDraw,ImageFont
P='/tmp/bld/out/nr_';F=lambda s:ImageFont.truetype('/tmp/bld/jost.ttf',s);BG,INK,DIM=(22,20,19),(236,226,204),(196,184,160);W=1200;O='/mnt/project-files/airship/new-rooms/'
R=[('sun','A  The sun bath, beside the back deck','Seven men, all alike, in a room that is too clean and too bright. The war burns behind them and nobody turns round.'),
('pod','B  Under the balloon, upstairs','Seven men round the warm pipe that heats the balloon above. Low light, round windows, cloth on thin gilt ribs.')]
H=675;S=Image.new('RGB',(2*W+90,2*(H+190)+20),BG);d=ImageDraw.Draw(S)
for k,(n,t,u) in enumerate(R):
    y=24+k*(H+190);d.text((30,y),t,font=F(50),fill=INK);d.text((30,y+68),u,font=F(33),fill=DIM)
    for j,q in enumerate(('','2')):S.paste(Image.open(P+n+q+'.png').convert('RGB').resize((W,H)),(30+j*(W+30),y+126))
S.save(O+'18-one-creepy-room-two-looks.jpg',quality=90);S.resize((S.width//2,S.height//2)).save('/tmp/s18.png');Image.open(P+'stare.png').convert('RGB').save(O+'19-staring-man-as-bartender.jpg',quality=90)
