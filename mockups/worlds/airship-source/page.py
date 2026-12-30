# Gathers the files for the airship's own page (both maps, nothing from the villa).    python page.py <empty or old output folder>
# The pictures of the tour, shown where live 3D cannot run, are taken from <folder>/../tour (still pictures of the page itself, named after the places).
import os,re,shutil,sys
from PIL import Image
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');O=sys.argv[1];os.makedirs(O,exist_ok=True)
TOUR=[('home','The war room, with the war outside'),('bow','At the bow windows: the real Italy, and the fighting on it'),('table','The war table'),('balcony','The balcony over the table'),('lounge','The lounge round the opening in the floor'),('deck','The open deck'),('roof','On the roof'),('outside','The whole ship')]
code=['boot.js','three.js','core.js','board.js','italy.js','house.js','cast.js','pieces.js','men.js','airship.js','app.js','fonts.css']
data=['t_oak.jpg','airship_model.json','airship_inside.jpg','airship_outside.jpg','airship_table.jpg','airship_smoke.png','airship_veil.webp','airship_cells_italy.png','airship_cells_europe.png','airship_far.jpg','airship_far_eu.jpg','airship_italy.json','airship_europe.json','airship_map_it.jpg','airship_map_eu.jpg','airship_clouds.webp','airship_italy.jpg','airship_europe.jpg']+[f'{m}{x}' for m in('calm','calm_italy') for x in('.json','_mesh.json','_data.png','_height.png','_shade.png')]+[f'cast_{c}.json' for c in('austria','england','france','germany','italy','russia','turkey')]
for f in code+data:shutil.copy(f'{S}/{f}',O)
h=open(S+'/index.html').read()
def swap(a,b,rx=False):
    global h;n=re.sub(a,lambda m:b,h,flags=re.S) if rx else h.replace(a,b);assert n!=h,a;h=n
swap('<title>Diplomacy</title>','<title>Diplomacy: the airship</title>')
swap(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="A 3D airship to walk around in, a setting for playing Diplomacy, the negotiation board game. Visitors stroll from the glass war room to a balcony, a lounge with an opening in the floor, an open deck and the roof, while the real country passes below with fires and smoke where the sample game has fighting. It flies over Italy in 1454 or over all of Europe. Where live 3D cannot run it shows pictures.">',True)
swap('A villa for a VR game of Diplomacy, with a sample game to play through.','An airship over the war you are planning. Play the sample game and watch the fires below move with it.')
for f in('rooms.js','villa.js','station.js','palazzo.js','house_rooms.js'):swap(f'<script src="{f}"></script>','')
swap('<script src="boot.js"></script>','<script src="boot.js"></script><script>var Only = [\'airship_italy\', \'airship\']; Fail.place = \'the airship\'; Fail.pictures = '+repr([[f'tour_{k}.jpg',t] for k,t in TOUR])+';</script>')
open(O+'/index.html','w').write(h)
for k,_ in TOUR:Image.open(f'{O}/../tour/{k}.jpg').convert('RGB').resize((1280,720),Image.LANCZOS).save(f'{O}/tour_{k}.jpg',quality=84)
print(len(os.listdir(O)),'files',sum(os.path.getsize(O+'/'+f) for f in os.listdir(O))//1048576,'MB')
