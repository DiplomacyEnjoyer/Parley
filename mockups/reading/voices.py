"""Both readers, each in one breath so that a voice stays the same man; cut into single lines afterwards (cut.py)."""
import json,sys,torch,soundfile as sf,numpy as np,time,librosa
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
T=json.load(open("turn.json"))
D={"god":"A very old man with an extremely deep, dark, rumbling bass voice, very low pitch. British accent. Slow, calm, grave and merciless, like fate itself pronouncing judgement. Restrained, no theatrics, absolute authority. Every sentence falls at its end.",
"registrar":"An elderly British man, a court herald and master of ceremonies in 1901. Dry, thin, precise and slightly nasal voice, crisp upper-class diction, formal and brisk, with a faint hint of malicious amusement. Natural human speech."}
who=sys.argv[1]; seeds=[int(x) for x in sys.argv[2:]]
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",dtype=torch.bfloat16,device_map="cpu")
L=["Autumn, nineteen oh three. The orders will be read."]; last=None
for o in T:
  if o["p"]!=last: last=o["p"]; L.append(last.capitalize()+".")
  L.append(o["w"])
L.append("The orders have been read."); text="\n".join(L)
for s in seeds:
  torch.manual_seed(s); t=time.time(); w,sr=m.generate_voice_design(text=text,language="English",instruct=D[who]); y=w[0]
  sf.write(f"{who}_{s}.wav",y,sr); p=librosa.pyin(librosa.resample(y[:sr*30],orig_sr=sr,target_sr=16000),fmin=45,fmax=400,sr=16000)[0]
  print(who,s,round(len(y)/sr,1),"s audio",round(time.time()-t),"s f0",np.nanpercentile(p,[10,50,90]).round(),flush=True)
