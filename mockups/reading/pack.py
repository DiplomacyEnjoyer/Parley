"""Checks the spoken phrases, picks the best take of each and packs them for the villa:
     python pack.py check <folder of speak.py>            hears every take not heard yet (checked.json there) and writes again.json: the phrases with no good take, for speak.py (AGAIN=again.json, another take number)
     python pack.py pack <folder of speak.py> <villa/reader>   one mp3 for each province and voice.json, which says where each phrase is. The hall is added in the browser (villa/aloud.js)
   A take is good if a speech recogniser hears exactly its words, it begins and ends in silence and the voice does not jump up. What the recogniser merely spells differently is in SAME."""
import glob, json, os, re, subprocess, sys
import librosa, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(HERE + "/phrases.json"))
PLACES = "Diplomacy. Places: Tyrolia, Trieste, Ankara, Rumania, Kiel, Ruhr, Picardy, Marseilles, Galicia, Livonia, Piedmont, Sevastopol, Brest, Tunis, Burgundy, Silesia, Prussia, Apulia, Smyrna, Skagerrak, Helgoland Bight, Gulf of Bothnia, Clyde, Armenia, Syria."  # the same for every phrase, so it cannot whisper the right answer
SAME = json.load(open(HERE + "/same.json")) if os.path.exists(HERE + "/same.json") else {}
def norm(t):
    t = " " + " ".join(re.sub(r"[^a-z0-9 ]", "", t.lower().replace("-", " ")).split()) + " "
    for a, b in SAME.items(): t = t.replace(f" {a} ", f" {b} ")
    return t.strip()
def look(f):
    y, sr = librosa.load(f, sr=None); n = int(.02 * sr); e = np.sqrt(np.convolve(y ** 2, np.ones(n) / n, "same")); loud = np.percentile(e, 90); k = np.flatnonzero(e > loud * .045); a, b = (k[0], k[-1]) if loud > .004 and len(k) else (0, sr // 10)
    edge = lambda x: float(np.sqrt(np.mean(x ** 2)) / loud) if len(x) else 0.0
    return y, sr, a, b, edge(y[: n]), edge(y[-n:])
def high(y, sr): f = librosa.pyin(librosa.resample(y, orig_sr=sr, target_sr=16000), fmin=55, fmax=300, sr=16000)[0]; return float(np.nanmedian(f)) if np.isfinite(f).any() else 128.0
W = None
def hear(f):
    global W
    if not W: from faster_whisper import WhisperModel; W = WhisperModel("small.en", compute_type="int8", cpu_threads=1)
    y, sr, a, b, e0, e1 = look(f); x = librosa.resample(np.r_[np.zeros(sr // 3), y[max(0, a - sr // 50): b + sr // 20], np.zeros(sr // 3)], orig_sr=sr, target_sr=16000)
    return f, {"w": " ".join(s.text for s in W.transcribe(x, beam_size=3, initial_prompt=PLACES)[0]).strip(), "e0": round(e0, 3), "e1": round(e1, 3), "hz": round(high(y[a:b], sr)), "d": round(float(b - a) / sr, 2)}
def score(c, t):  # under 3 is good
    return (norm(c["w"]) != norm(t)) * 10 + (c["e0"] > .2) * 3 + (c["e1"] > .15) * 3 + (c["hz"] > 160) * 3 + max(0, c["hz"] - 128) / 40 + abs(c["d"] / (len(t) * .068 + .35) - 1)
def best(C, k): l = [(score(c, L[k]), t) for t, c in C.get(k, {}).items()]; return min(l) if l else (99, None)
if __name__ == "__main__":
    what, src = sys.argv[1:3]; db = src + "/checked.json"; C = json.load(open(db)) if os.path.exists(db) else {}
    if what == "check":
        from multiprocessing import Pool
        todo = [f for f in sorted(glob.glob(src + "/*.wav")) if (q := os.path.basename(f).split("."))[0] in L and q[1] not in C.get(q[0], {})]
        with Pool(4) as pool:
            for n, (f, c) in enumerate(pool.imap_unordered(hear, todo, 4), 1):
                k, take, _ = os.path.basename(f).split("."); C.setdefault(k, {})[take] = c
                if n % 50 == 0: json.dump(C, open(db, "w")); print(n, flush=True)
        json.dump(C, open(db, "w")); bad = [k for k in L if best(C, k)[0] >= 3 and k in C]; json.dump(bad, open(src + "/again.json", "w"))
        for k in bad: print(k, "|", L[k], "|", [(c["w"], c["e0"], c["e1"], c["hz"], c["d"]) for c in C[k].values()])
        print(len(C), "heard,", len(bad), "not good,", len([k for k in L if k not in C]), "missing")
    else:
        out = sys.argv[3]; os.makedirs(out, exist_ok=True); [os.remove(f) for f in glob.glob(out + "/*.mp3")]; P, packs, left, total = {}, {}, [], 0
        for k in L: P.setdefault("y" + k[-4:] if k[0] == "y" else "all" if k[0] in "px" else k.split("_")[1], []).append(k)
        for p, ks in P.items():
            clips, rows, pos = [np.zeros(1200)], [], 1200
            for k in ks:
                s, t = best(C, k)
                if s >= 3: left.append(k); continue
                y, sr, a, b, _, _ = look(f"{src}/{k}.{t}.wav"); open_ = not L[k].endswith("."); d = y[max(0, a - int(.025 * sr)): b + int((.03 if open_ else .08) * sr)].copy(); d = librosa.resample(d, orig_sr=sr * .92, target_sr=24000)  # a little lower and larger than any man
                n = 240; d[:n] *= np.linspace(0, 1, n); m = 480 if open_ else 1400; d[-m:] *= np.linspace(1, 0, m); d *= .085 / max(1e-4, np.sqrt(np.mean(d[np.abs(d) > .01] ** 2))); d = np.tanh(d * 1.9) * 1.45
                rows.append([L[k].lower(), round(pos / 24000, 4), round(len(d) / 24000, 4)]); clips += [d, np.zeros(1680)]; pos += len(d) + 1680; total += len(d) / 24000
            if not rows: continue
            o = np.clip(np.concatenate(clips), -.98, .98); sf.write("/tmp/pack.wav", o, 24000); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/pack.wav", "-ac", "1", "-b:a", "48k", f"{out}/{p}.mp3"], check=True); packs[p] = rows
        json.dump({"packs": packs}, open(out + "/voice.json", "w"), separators=(",", ":")); print(len(packs), "packs,", round(total), "s,", round(sum(os.path.getsize(f) for f in glob.glob(out + "/*")) / 1e6, 1), "MB; left out:", left)
