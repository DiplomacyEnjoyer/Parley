# Labelled sheets of the pictures from new_rooms_run.py -> project files, airship/new-rooms/
import os
from PIL import Image,ImageDraw,ImageFont
D='/mnt/project-files/airship/new-rooms/';os.makedirs(D,exist_ok=True);BG,INK=(237,230,211),(34,42,40);F=lambda s:ImageFont.truetype('/tmp/bld/jost.ttf',s)
P=lambda v:Image.open('/tmp/bld/out/nr_%s.png'%v).convert('RGB')
def sheet(name,title,rows,W=2600,m=30):  # rows: lists of (view, heading)
    H=m+90;hs=[]
    for r in rows:w=(W-m*(len(r)+1))//len(r);h=round(w*9/16);hs.append((w,h));H+=h+70+m
    S=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(S);d.text((m,m-6),title,font=F(62),fill=INK);y=m+90
    for r,(w,h) in zip(rows,hs):
        for i,(v,t) in enumerate(r):
            x=m+i*(w+m);assert d.textlength(t,font=F(38))<=w,t;d.text((x,y),t,font=F(38),fill=INK);S.paste(P(v).resize((w,h),Image.LANCZOS),(x,y+58))
        y+=h+70+m
    S.save(D+name,quality=90);print(name,S.size)
sheet('1-bar.jpg','The bar, one door off the saloon',[[('bar','At the counter')],[('barback','From behind the counter'),('knock','Somebody knocks: you see who it is')]])
sheet('2-bathhouse.jpg','The bathhouse, small or large',[[('sbath','Small: a side room, 5.4 by 4.6 metres'),('sbathback','Small: looking back to the door')],[('bath','Large: the whole rounded stern, 9.8 metres wide'),('bathback','Large: looking back to the door')],[('gags','In both: spring saddle and steam cabinet'),('bathout','In both: pull the cord, and it rains on the war')]])
sheet('3-new-ideas.jpg','Three ideas for new places',[[('pigeon','Pigeon post: letters by air'),('pigeonback','The pigeon loft on its back wall')],[('harp','Roof terrace with a wind harp'),('harpout','The terrace, on top of the hull')],[('kiteout','Kite basket, flown from the roof'),('kite','In the kite basket')]])
sheet('4-roof-terrace.jpg','The roof terrace, set into the top of the balloon',[[('topout','The cloth is laced to its rim, like a sail')],[('top','At the map, with the wind harp in front'),('dock','The kite basket waits at the rail')],[('aloft','The basket goes up on its kites. In front: the lift, under a canvas hood')]])
sheet('5-bath-sauna.jpg','Bath 1: the sauna',[[('sau','A closed cedar room with one great window')],[('sauback','Old generals in two rows, watching the war like a play')]])
sheet('6-bath-turkish.jpg','Bath 2: the Turkish bath of an ocean liner',[[('tur','Colored glass above, clear panes below')],[('turback','They get weighed, then sit where the ship needs weight')]])
sheet('7-bath-gymnasium.jpg','Bath 3: the gymnasium bath',[[('gym','Three spring horses turn the propeller, outside the round window')],[('gymback','Painted sky, steam cabinets and the door')]])
sheet('8-bath-cedar.jpg','The bath: cedar, a hot pool and some old men',[[('loc','What you see as you come in')],[('locback','Looking back from the pool, with the sign on the side wall')],[('shk0','He stares at you'),('shk1','and slowly'),('shk2','shakes his head')]])
