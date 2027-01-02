# Seven real state portraits for the saloon, as a stand-in until painted ones in the players' own clothes exist. Puts them on one sheet, in the order the page expects (liner.js, `rulers`).
#   python3 portraits_real.py <folder with england.jpg france.jpg ...> ../liner_rulers_real.jpg       To swap them: put other pictures in the folder, or other names and heads below
# Edward VII by Edward Poynter, 1909; Sadi Carnot by Theobald Chartran, 1894; Wilhelm II by Robert Warthmueller, about 1888; Nicholas II by Nikolai Bogdanov-Belsky, 1908; Umberto I by Luigi Da Rios, 1878;
# Franz Joseph by Janos Stein, 1910; Abdulaziz, painter unknown, 1869. Listed as public domain; the owners of the British and the Russian one ask for permission before commercial use of their photographs.
import sys,os
from PIL import Image,ImageEnhance
W,H=448,564;TOP=dict(england=.05,france=.10,germany=.05,russia=.11,italy=.05,austria=.05,turkey=.02)   # where the cut begins: the frames are a little less tall than the paintings
LIFT=dict(england=1.5,france=1.15,germany=1.05,russia=1.,italy=1.1,austria=1.1,turkey=1.2)   # dark old varnish would be black on the wall
sheet=Image.new('RGB',(4*W,2*H))
for k,(n,t) in enumerate(TOP.items()):
    im=Image.open(os.path.join(sys.argv[1],n+'.jpg')).convert('RGB');h=im.width*H/W;y=min(t*im.height,im.height-h);sheet.paste(ImageEnhance.Brightness(im.crop((0,int(y),im.width,int(y+h))).resize((W,H),Image.LANCZOS)).enhance(LIFT[n]),(k%4*W,k//4*H))
sheet.save(sys.argv[2],quality=90)
