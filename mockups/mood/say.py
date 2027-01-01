"""Speaks lines.json in the voice of God, copied from its own dry recordings in the game (villa/reader):  python say.py <villa/reader> <out folder> [seed ...]"""
import json, os, sys, time
import librosa, numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
HERE = os.path.dirname(os.path.abspath(__file__)); R, out = sys.argv[1:3]; seeds = [int(x) for x in sys.argv[3:]] or [1]; V = json.load(open(R + "/voice.json"))["packs"]
REF = ["the orders will be read.", "spring, nineteen oh two.", "vienna to galicia.", "the retreats will be read.", "the orders have been read."]; clip = []
for t in REF:
    k, (_, a, d) = next((k, c) for k, l in V.items() for c in l if c[0] == t); y, sr = librosa.load(f"{R}/{k}.mp3", sr=24000); clip += [y[int(a * sr): int((a + d) * sr)], np.zeros(int(.35 * sr), np.float32)]
ref = np.concatenate(clip); os.makedirs(out, exist_ok=True); sf.write(out + "/ref.wav", ref, sr); torch.set_num_threads(4)
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", dtype=torch.bfloat16, device_map="cpu"); p = m.create_voice_clone_prompt(ref_audio=(ref, sr), ref_text=" ".join(t[0].upper() + t[1:].replace("galicia", "Galicia") for t in REF)); L = json.load(open(HERE + "/lines.json"))
for s in seeds:
    todo = [k for k in sorted(L, key=lambda k: len(L[k])) if not os.path.exists(f"{out}/{k}.{s}.wav")]
    for i in range(0, len(todo), 5):
        B = todo[i: i + 5]; torch.manual_seed(s * 1000 + i); t = time.time(); w, r = m.generate_voice_clone(text=[L[k] for k in B], language=["English"] * len(B), voice_clone_prompt=p, max_new_tokens=int(12 + 1.5 * max(len(L[k]) for k in B)))
        for k, x in zip(B, w): sf.write(f"{out}/{k}.{s}.wav", x, r)
        print(s, B, [round(len(x) / r, 1) for x in w], round(time.time() - t), "s", flush=True)
