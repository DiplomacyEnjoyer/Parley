# Cuts the battle sounds out of the field recordings, one file for all: battle.mp3 and its table battle_cuts.json.   python sounds.py <folder with the recordings> <out folder>
# Recordings and licences: SOUNDS.md. Nothing is made up here: only cutting, fading, taking the birds off the top and setting the level.
import json,subprocess,sys
import numpy as np
from scipy.signal import butter,sosfiltfilt
from scipy.io import wavfile
raw,out=sys.argv[1:3];R=44100
def load(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{raw}/{f}','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout;return np.frombuffer(b,np.float32).astype(float)
gun,mort=load('aporee_66300_76660.flac'),load('aporee_7601_9348.mp3')
band=lambda a,lo,hi:sosfiltfilt(butter(3,[lo,hi],'band',fs=R,output='sos'),a)
gun,mort=band(gun,32,2300),band(mort,28,5200) # the finches sing above 3 kHz
def cut(a,t,sec,fade,peak):
    x=a[int((t-.06)*R):int((t-.06+sec)*R)].copy();n=int(.03*R);x[:n]*=np.linspace(0,1,n);m=int(fade*R);x[-m:]*=np.cos(np.linspace(0,np.pi/2,m))**2;return x*peak/np.abs(x).max()
L=[('gun',gun,t,s,s*.6,.7) for t,s in[(39.2,2.6),(42.5,2.8),(52.2,2.8),(65.7,1.9),(67.7,3.2),(85.6,2.9),(89.8,3.0),(111.7,3.0)]]+[('roll',gun,73.95,11.2,3.0,.8)]+[('blow',mort,t,s,s*.6,.9) for t,s in[(7.1,2.6),(15.3,1.5),(18.3,2.6),(26.6,2.6),(30.1,2.8)]]
at,buf,cuts=0.,[],{}
for k,a,t,s,f,p in L:
    x=cut(a,t,s,f,p);buf+=[x,np.zeros(int(.15*R))];cuts.setdefault(k,[]).append([round(at,3),round(len(x)/R,3)]);at+=len(x)/R+.15
x=np.concatenate(buf);wavfile.write('/tmp/battle.wav',R,(x*32000).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/battle.wav','-b:a','96k','-ac','1',f'{out}/battle.mp3'],check=True);json.dump(cuts,open(f'{out}/battle_cuts.json','w'));print(cuts,round(at,1),'s')
