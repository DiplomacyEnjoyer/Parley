"""Every line of the reading spoken on its own, always in the voice of God:  python lines.py <the reading that voices.py made> <folder> [seed ...]
   The voice is taken from that reading (an invented voice), so it stays the same man, but no line can run into its neighbour any more."""
import json, os, sys, time
import librosa, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
HERE = os.path.dirname(os.path.abspath(__file__))
REF = json.load(open(f"{HERE}/ref.json"))  # which stretch of that reading, and its words
ODD = {"Tyrolia to Trieste.": "Tyrolia, to Trieste.", "France.": "France!", "Italy.": "Italy. Italy."}  # asked for "Italy." alone the model stays silent; asked twice it says it once
def spoken():
    L, last = ["Autumn, nineteen oh three. The orders will be read."], None
    for o in json.load(open(f"{HERE}/turn.json")):
        if o["p"] != last: last = o["p"]; L.append(last.capitalize() + ".")
        L.append(o["w"])
    return L + ["The orders have been read."]
if __name__ == "__main__":
    src, out = sys.argv[1:3]; seeds = [int(x) for x in sys.argv[3:]] or [1]
    only = [int(x) for x in os.environ.get("ONLY", "").split()]; torch.set_num_threads(4); os.makedirs(out, exist_ok=True)
    y, sr = librosa.load(src, sr=None); y = y[int(REF["from"] * sr): int(REF["to"] * sr)]
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", dtype=torch.bfloat16, device_map="cpu"); p = m.create_voice_clone_prompt(ref_audio=(y, sr), ref_text=REF["text"])
    for s in seeds:
        for i, t in enumerate(spoken()):
            f = f"{out}/{i:02d}_{s}.wav"
            if only and i not in only or os.path.exists(f): continue
            torch.manual_seed(s * 1000 + i); t0 = time.time(); w, r = m.generate_voice_clone(text=ODD.get(t, t), language="English", voice_clone_prompt=p, max_new_tokens=120); sf.write(f, w[0], r); print(i, s, t, round(len(w[0]) / r, 2), "s in", round(time.time() - t0), flush=True)
