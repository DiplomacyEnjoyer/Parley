"""Speaks phrases.json in the voice of God, five at a time, and can be stopped and started again:  python speak.py <the reading that voices.py made> <folder> <take> [minutes]"""
import json, os, sys, time
import librosa, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from lines import HERE, ODD
if __name__ == "__main__":
    src, out, take = sys.argv[1], sys.argv[2], int(sys.argv[3]); end = time.time() + 60 * float((sys.argv + ["600"])[4]); torch.set_num_threads(4); os.makedirs(out, exist_ok=True)
    R = json.load(open(HERE + "/ref.json")); y, sr = librosa.load(src, sr=None); y = y[int(R["from"] * sr): int(R["to"] * sr)]; again = os.environ.get("AGAIN")
    L = json.load(open(HERE + "/phrases.json")); todo = [k for k in (json.load(open(again)) if again else L) if not os.path.exists(f"{out}/{k}.{take}.wav")]; todo.sort(key=lambda k: len(L[k])); N = int(os.environ.get("BATCH", 5))  # equal lengths together: a batch lasts as long as its longest
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", dtype=torch.bfloat16, device_map="cpu"); p = m.create_voice_clone_prompt(ref_audio=(y, sr), ref_text=R["text"]); print(len(todo), "to go", flush=True)
    for i in range(0, len(todo), N):
        if time.time() > end: break
        B = todo[i: i + N]; torch.manual_seed(take * 100000 + i); t = time.time(); w, r = m.generate_voice_clone(text=[ODD.get(L[k], L[k]).replace("St Petersburg", "Saint Petersburg") for k in B], language=["English"] * len(B), voice_clone_prompt=p, max_new_tokens=int(8 + 1.35 * max(len(L[k]) for k in B)))
        for k, x in zip(B, w): sf.write(f"{out}/{k}.{take}.wav", x, r)
        print(i + len(B), round(sum(len(x) for x in w) / r, 1), "s in", round(time.time() - t), [round(len(x) / r, 1) for x in w], flush=True)
