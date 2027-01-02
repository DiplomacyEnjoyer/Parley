# The two numbered sheets of new_baths6.py: python3 new_baths6_sheet.py <folder>
import sys;from PIL import Image,ImageDraw,ImageFont
T=[('The theatre','You walk in through the curtain, onto the stage. Every seat is taken.'),("The gentlemen's",'Six backs at the wall. Six faces looking at you.'),('The trophy room','What hangs above the fire is still watching. One plate is empty.'),("The barber's",'Three men wait, lathered. The free chair is turned to you.'),('The chapel','They face the map on the altar. Their heads face the door.'),('The tubs','Old men in copper baths, in the dark. One bath is free.'),('The private dinner','Twelve men, no food. One more plate, at your end of the table.'),('The nursery','There are no children on board.'),('The ballroom','No music. They dance with each other and look at you.'),('The wine cellar','A long way down, under the only lamp, somebody is sitting.'),('The cold store','Not everything in here hangs on a hook.'),('The deck chairs','Tucked in up to the chin, all day, all of them.')]
f=lambda s:ImageFont.truetype('/tmp/bld/jost.ttf',s);W,H,G=1000,562,40
for p in(0,1):
    S=Image.new('RGB',(2*W+3*G,3*(H+130)+G),(20,18,17));d=ImageDraw.Draw(S)
    for i in range(6):
        k=p*6+i;x=G+(i%2)*(W+G);y=G+(i//2)*(H+130);S.paste(Image.open('/tmp/bld/out/nr_k%d.png'%(k+1)).convert('RGB').resize((W,H)),(x,y));d.text((x,y+H+8),'%d  %s'%(k+1,T[k][0]),font=f(40),fill=(236,214,170));d.text((x,y+H+60),T[k][1],font=f(28),fill=(205,200,192))
    S.save('%s/%d-twelve-stabs-%s.jpg'%(sys.argv[1],27+p,('1-to-6','7-to-12')[p]),quality=88)
