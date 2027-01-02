from PIL import Image,ImageDraw,ImageFont
INK,PAPER=(38,44,42),(236,229,212);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
D='/mnt/project-files/airship/liner-grand-hall/';O='/tmp/bld/out/'
L=[('A','Painted star ceiling','painted canvas, ivory and gold, red velvet',O+'stars_day_hall.png'),('B','Stained-glass skylight','dark wood, green velvet, lamps behind the glass',O+'glass_day_hall.png'),('C','Art Nouveau','ribs that grow like branches, silk with ginkgo leaves',O+'nouveau_day_hall.png'),('D','Ocean liner saloon','gallery all round, slim columns, painted sky',O+'saloon_day_hall.png'),
 ('','The airship’s hall as it was','plain white canvas and rafters','/mnt/project-files/airship/liner-third-version/9-main-hall.jpg'),('','The Iron Wheel','the mood to match','/mnt/project-files/space-station/iron-wheel-playable/1-war-table.jpg')]
w,h=1240,698;m=Image.new('RGB',(2*w+60,3*(h+110)+20),PAPER);d=ImageDraw.Draw(m)
for i,(k,t,s,p) in enumerate(L):
    x,y=20+i%2*(w+20),i//2*(h+110)+14;d.text((x,y),(k+'  ' if k else '')+t,font=F(38),fill=INK);d.text((x,y+48),s,font=F(25,'light'),fill=INK);m.paste(Image.open(p).convert('RGB').resize((w,h),1),(x,y+86))
m.save(D+'1-side-by-side.jpg',quality=88)
for n,p in(('2-A-star-ceiling','stars_day_hall'),('3-B-stained-glass','glass_day_hall'),('4-C-art-nouveau','nouveau_day_hall'),('5-D-liner-saloon','saloon_day_hall'),('6-A-at-dusk','stars_dusk_hall'),('7-in-the-sidecar','stars_day_ride')):Image.open(O+p+'.png').convert('RGB').save(D+n+'.jpg',quality=91)
