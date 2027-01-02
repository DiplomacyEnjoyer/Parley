# Sheets for the fourth round (wheelfour.py).  python wheelfour_sheet.py <folder>
import sys
src=open('wheelpool_sheet.py').read();exec(src[:src.index("sheet('1-pool")])
sheet('1-night-pool-as-before','The night pool, as it was','Same pool, same window, same few candles. New: only the round door that locks.',[
 ('o_pool_r4f.png','As you walk up to it','The falling water stays as a plain wall of water. There is no room behind it any more.'),
 ('o_pback_r4f.png','Looking back','Bench, live map, and room to stand beside the water.'),
 ('o_pleft_r4f.png','The door, on the dark side of the room','It closes off the foot of the stair.'),
 ('o_pknock_r4f.png','Somebody knocks','Those inside see who it is through the round glass, and open or not.')],big=(0,),cols=3,W=1000)
sheet('2-map-while-outside','The map while you are outside, three ways','You are at the brass ring, looking out of your helmet. Rough drawings; the map is the one from the game.',[
 ('o_outmap_armf.png','A   On your sleeve (my pick)','Raise your arm like a watch and it is there. Lower it and nothing is in the way. Touch it to open the folder and write orders.'),
 ('o_outmap_helf.png','B   Inside the helmet','Always there, no hand needed. But it always covers part of the view, and it moves along with your head.'),
 ('o_outmap_folf.png','C   The ordinary folder','The same as indoors, with the order sheet beside the map. It takes both hands and covers the most.')],big=(0,))
