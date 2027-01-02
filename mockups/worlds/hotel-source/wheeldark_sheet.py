# Sheets for the fifth round (wheeldark.py): python wheeldark_sheet.py <folder>.  First the pictures: VIEW=... TAG=_rest|_columns|_club, and VIEW=plan on its own.
import sys
from PIL import Image,ImageDraw,ImageFont
O='/tmp/bld/out/';D=sys.argv[1];F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s);BG=(236,229,212);INK=(34,42,40);RED=(150,40,30);WAY=(200,70,30)
def wrap(d,t,f,w):
    L=['']
    for q in t.split():
        if d.textlength((L[-1]+' '+q).strip(),font=f)>w:L.append(q)
        else:L[-1]=(L[-1]+' '+q).strip()
    return L
def sheet(name,title,sub,cells):  # the first picture large, the others in two columns
    G=40;W=1180;H=664;TW=2*W+3*G;B=round((TW-2*G)*9/16);rows=(len(cells)-1+1)//2;im=Image.new('RGB',(TW,190+B+170+rows*(H+170)),BG);d=ImageDraw.Draw(im);d.text((G,30),title,font=F(66),fill=INK);d.text((G,112),sub,font=F(38,'light'),fill=INK)
    for i,(f,t,s) in enumerate(cells):
        x,y,w=(G,190,TW-2*G) if i==0 else (G+((i-1)%2)*(W+G),190+B+170+((i-1)//2)*(H+170),W);h=round(w*9/16);im.paste(Image.open(O+f+'.png').convert('RGB').resize((w,h),Image.LANCZOS),(x,y));d.text((x,y+h+12),t,font=F(40),fill=INK)
        for k,l in enumerate(wrap(d,s,F(30,'light'),w)):d.text((x,y+h+64+36*k),l,font=F(30,'light'),fill=INK)
    im.save(f'{D}/{name}.jpg',quality=88)
def plans(name,title,cols):
    K=44;CW=900;im=Image.new('RGB',(3*CW+60,3120),BG);d=ImageDraw.Draw(im);d.text((40,30),title,font=F(66),fill=INK);d.text((40,112),'Seen from above, the Earth is at the top. Red line: the walk from the war table down to the first place to talk.',font=F(36,'light'),fill=INK)
    for c,(tag,t,walk,way,lab) in enumerate(cols):
        X=30+c*CW;d.text((X+10,185),t,font=F(44),fill=INK)
        for k,l in enumerate(walk):d.text((X+10,242+38*k),l,font=F(30,'light'),fill=INK)
        for (n,w,h,cy,top,y0,y1) in(('main',24,36,0,400,12.5,-16.6),('down',17,31,-1.7,1770,13.2,-16.6)):
            p=Image.open(O+f'pl_{n}_{tag}.png').convert('RGBA');q=p.size[0]/w;p=p.crop((round((w/2-8.5)*q),round((h/2-(y0-cy))*q),round((w/2+8.5)*q),round((h/2-(y1-cy))*q))).resize((17*K,round((y0-y1)*K*.93/.93)),Image.LANCZOS);im.paste(p,(X+60,top),p)
            P=lambda x,y:(X+60+(x+8.5)*K,top+(y0-y)*K);d.text((X+10,top-44),'The hall' if n=='main' else 'One floor down',font=F(30,'light'),fill=INK)
            for L in way[n]:d.line([P(*a) for a in L],fill=(220,40,30),width=9,joint='curve');[d.ellipse((P(*a)[0]-r,P(*a)[1]-r,P(*a)[0]+r,P(*a)[1]+r),fill=(220,40,30)) for a,r in((L[0],8),(L[-1],13))]
            for x,y,s in lab[n]:
                u=P(x,y);f=F(26);w_=d.textlength(s,font=f);d.rounded_rectangle((u[0]-w_/2-10,u[1]-20,u[0]+w_/2+10,u[1]+20),8,fill=(252,248,236));d.text(u,s,font=f,fill=INK,anchor='mm')
    im.save(f'{D}/{name}.jpg',quality=88)
sheet('A-resting-hall','A   The resting hall','Down through the safe door. Rows of old men lie wrapped in sheets in the dark, all turned towards the Earth, and nobody speaks.',[
 ('o_first_rest','What you see at the foot of the stair','They lie with their backs to you. The heads turn as you pass. The front row by the water is always free: seven places.'),
 ('o_hall_rest','In the hall','The safe door stays where it is, but the vault is gone. It is now the way down, and it locks the whole lower floor.'),
 ('o_head_rest','Behind the safe door','A small robing room with seven white robes, one for each of you. The stair goes down to the left.'),
 ('o_side_rest','Where one washes','Three open showers on the wall under a gas lamp. No frame, no candles. He washes, then he lies down like the others.'),
 ('o_cab_rest','Changing cabins','Somebody stands behind one of the curtains. He never comes out.')])
sheet('B-flooded-hall','B   The flooded hall','Down by the iron stair that already goes up to the gallery. Most of the lower floor is under dark water.',[
 ('o_first_columns','What you see when you step out','Wide steps lead into the water. A path crosses it to a round island with a bench for seven and a live map.'),
 ('o_mid_columns','The path to the island','The men belong to the water: they stand between the columns, half in the dark. One floats on his back.'),
 ('o_isle_columns','On the island','You talk in the middle of the water, in front of the Earth. Everyone who comes must cross the path in plain view.'),
 ('o_low_columns','In the water','Two play chess in the pool, as old men do in the baths of Budapest.'),
 ('o_hall_columns','In the hall','The same spiral stair simply goes on downwards. Nothing new stands in the hall. The treaty vault stays.')])
sheet('C-club-in-the-dark','C   The club in the dark','Down by a stair in the far corner, along the walls. A gentlemen’s club around the pool, in bathrobes. Each lamp shows one man.',[
 ('o_first_club','What you see at the foot of the stair','The seven green armchairs around the live map are yours. Everything else belongs to them.'),
 ('o_seat_club','Your table','It looks over the pool to the window.'),
 ('o_left_club','Across from you','One has been reading the same page for hours. Two play chess and never move a piece.'),
 ('o_right_club','At the barber’s','One is being looked after in front of the mirror. He holds still.'),
 ('o_hall_club','In the hall','The stair lies in the far corner beside the vault, out of everyone’s way. The treaty vault stays.')])
plans('D-plans','The three ways down',[
 ('rest','A   Resting hall',['About 16 m to the foot of the stair,','then 13 m to the front row: the longest way'],dict(main=[[(-1.5,-3.6),(-3.7,-9.4),(-3.7,-11.3),(-2.6,-11.3),(2.6,-11.3)]],down=[[(2.7,-11.3),(3.6,-11.2),(.6,-9.6),(.6,-2.6),(-1.6,-2.1)]]),dict(main=[(-4.3,-12.5,'robing room'),(-.2,-12.7,'stair down')],down=[(.6,4.2,'pool'),(-3.3,-9.9,'the men'),(4.3,-9.9,'the men'),(-6.1,-3.3,'cabins'),(6.3,-4.4,'showers'),(4.4,0.1,'your places')])),
 ('columns','B   Flooded hall',['About 8 m to the foot of the stair,','then 9 m to the island'],dict(main=[[(3.2,-3.4),(4.4,-4.3)]],down=[[(4.1,-4.3),(3.0,-4.0),(.6,-3.6),(.6,1.6)]]),dict(main=[(5.4,-6.9,'stair up and down'),(-3.7,-13.0,'treaty vault')],down=[(.6,5.9,'your island'),(-4.6,-2.1,'steps into the water'),(-3.9,5.9,'chess'),(5.4,-7.0,'round door')])),
 ('club','C   Club in the dark',['About 12 m to the foot of the stair,','then 6 m to your table'],dict(main=[[(-2.6,-3.4),(-6.2,-6.3),(-6.25,-9.3),(-4.9,-9.35)]],down=[[(-6.25,-7.0),(-6.25,-9.35),(-2.4,-9.35),(.2,-4.6)]]),dict(main=[(-5.6,-5.7,'stair down'),(-3.7,-13.0,'treaty vault')],down=[(.6,4.2,'pool'),(1.9,-1.4,'your table'),(-3.6,-.2,'chess'),(-5.7,-5.6,'the reader'),(5.5,-5.3,'barber'),(2.6,-8.3,'bar')]))])
