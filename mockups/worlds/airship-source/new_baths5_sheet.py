# The sheets of 2 Jan 2027, evening: both rooms as saunas, and three creepier places. python3 new_baths5_sheet.py -> /mnt/project-files/airship/new-rooms/22 to 24
from PIL import Image,ImageDraw,ImageFont
P='/tmp/bld/out/nr_';F=lambda s:ImageFont.truetype('/tmp/bld/jost.ttf',s);BG,INK,DIM=(22,20,19),(236,226,204),(196,184,160);W,H=1200,675;O='/mnt/project-files/airship/new-rooms/'
def sheet(R,f):
    S=Image.new('RGB',(2*W+90,len(R)*(H+190)+20),BG);d=ImageDraw.Draw(S)
    for k,(n,t,u) in enumerate(R):
        y=24+k*(H+190);d.text((30,y),t,font=F(50),fill=INK);d.text((30,y+68),u,font=F(33),fill=DIM)
        for j,q in enumerate(('','2')):S.paste(Image.open(P+n+q+'.png').convert('RGB').resize((W,H)),(30+j*(W+30),y+126))
    S.save(O+f,quality=90);return S
a=sheet([('sun','A  The sun bath as a sauna','Hot stones in an open stove, mist on the glass, linen towels, no caps. The war burns behind them.'),
('pod','B  Under the balloon as a sauna','The stones lie on the stove that heats the balloon. Its pipe goes up through the ceiling.')],'22-both-rooms-as-saunas.jpg')
b=sheet([('shad','C  The shadows','The drying room, in the engines\' hot air. A man sits behind every sheet, and his shadow turns as you pass. One sheet is open and the bench is empty.'),
('lis','D  The listeners','Every speaking tube on the ship ends here, at the ears of seven men. They look at you and write things down.'),
('slee','E  The berths','A sleeping car. The men lie in rows, all awake, and their eyes follow you. One bed is made up and empty.')],'23-three-creepier-places.jpg')
Image.open(P+'stare.png').convert('RGB').save(O+'24-bartender-dressed.jpg',quality=90)
S=Image.new('RGB',(1245,2200));S.paste(a.resize((1245,875)),(0,0));S.paste(b.resize((1245,1307)),(0,880));S.save('/tmp/s5.png')
