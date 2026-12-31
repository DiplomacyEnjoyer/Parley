"""Takes the single lines of lines.py, checks every one, picks the best take and gives it the sound of the hall:  python mix.py <folder of lines> <out folder>
   A take is only used if a speech recogniser hears exactly its own words and it begins and ends in silence, so that no line carries a piece of another. Writes god.mp3 and god.json."""
import glob, json, os, re, subprocess, sys
import librosa, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import fftconvolve
from lines import spoken
src, out = sys.argv[1:3]; L = spoken(); W = WhisperModel("small.en", compute_type="int8", cpu_threads=4)
PLACES = "Diplomacy. Places: Tyrolia, Trieste, Ankara, Rumania, Kiel, Ruhr, Picardy, Marseilles, Galicia, Livonia, Piedmont, Sevastopol, Brest, Tunis, Burgundy, Silesia, Prussia."  # the same for every line, so it cannot whisper the right answer
SAME = {"marseille": "marseilles", "romania": "rumania", "turalia": "tyrolia", "tirolia": "tyrolia", "tyrollia": "tyrolia", "onkara": "ankara", "kiehl": "kiel", "keel": "kiel", "rur": "ruhr", "ruhrs": "ruhr", "1903": "autumn nineteen oh three".split(" ", 1)[1], "picardi": "picardy", "tunisia": "tunis", "surbia": "serbia"}
norm = lambda t: " ".join(SAME.get(w, w) for w in re.sub(r"[^a-z0-9 ]", "", t.lower().replace("-", " ")).split())
def look(f):
    y, sr = librosa.load(f, sr=None); n = int(.02 * sr); e = np.sqrt(np.convolve(y ** 2, np.ones(n) / n, "same")); loud = np.percentile(e, 90); k = np.flatnonzero(e > loud * .045); a, b = (k[0], k[-1]) if loud > .004 and len(k) else (0, sr // 10)
    edge = lambda x: float(np.sqrt(np.mean(x ** 2)) / loud) if len(x) else 0.0
    return y, sr, a, b, loud, edge(y[: n]), edge(y[-n:])
def high(y, sr): f = librosa.pyin(librosa.resample(y, orig_sr=sr, target_sr=16000), fmin=55, fmax=300, sr=16000)[0]; return float(np.nanmedian(f)) if np.isfinite(f).any() else 128.0
clips, info, pos, bad = [], [], 0, []
T = 2.0; wet, tail = .28, 1.2
for i, t in enumerate(L):
    best = None
    for f in sorted(glob.glob(f"{src}/{i:02d}_*.wav")):
        y, sr, a, b, loud, e0, e1 = look(f); d = (b - a) / sr
        w = " ".join(s.text for s in W.transcribe(librosa.resample(np.r_[np.zeros(sr // 3), y[max(0, a - sr // 50): b + sr // 20], np.zeros(sr // 3)], orig_sr=sr, target_sr=16000), beam_size=3, initial_prompt=PLACES)[0])
        ok = norm(w) == norm(t); score = (not ok) * 10 + (e0 > .06) * 3 + (e1 > .06) * 3 + abs(d / (len(t) * .068 + .35) - 1) + max(0, high(y[a:b], sr) - 128) / 40  # never a take in which the old man's voice jumps up
        print(f"{os.path.basename(f)} {d:5.2f}s edges {e0:.3f} {e1:.3f} {'ok ' if ok else 'NO '} {high(y[a:b], sr):.0f} Hz {w.strip()}", flush=True)
        if best is None or score < best[0]: best = (score, f, y, sr, a, b, w)
    if best[0] >= 3: bad.append((i, t, best[6]))
    _, f, y, sr, a, b, w = best; d = y[max(0, a - int(.03 * sr)): b + int(.09 * sr)].copy(); K = .92; d = librosa.resample(d, orig_sr=sr * K, target_sr=sr)  # a little lower and larger than any man
    k = int(.01 * sr); d[:k] *= np.linspace(0, 1, k); d[-4 * k:] *= np.linspace(1, 0, 4 * k); d *= .085 / max(1e-4, np.sqrt(np.mean(d[np.abs(d) > .01] ** 2)))
    n = int(T * sr); ir = np.random.default_rng(3).standard_normal(n) * 10 ** (-3 * np.arange(n) / n); ir = np.convolve(ir, np.ones(5) / 5, "same"); ir[: int(.028 * sr)] = 0; ir /= np.sqrt((ir ** 2).sum())
    e = np.r_[d, np.zeros(int(tail * sr))]; e = e + wet * fftconvolve(e, ir)[: len(e)]; k = int(.3 * sr); e[-k:] *= np.linspace(1, 0, k); e = np.tanh(e * 1.9)
    info.append({"s": round(pos / sr, 3), "d": round(len(d) / sr, 3), "t": round(tail, 2)}); clips += [e, np.zeros(int(.1 * sr))]; pos += len(e) + int(.1 * sr)
o = np.concatenate(clips); o *= .89 / np.abs(o).max(); sf.write("/tmp/v.wav", o, sr); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/v.wav", "-ac", "1", "-b:a", "80k", f"{out}/god.mp3"], check=True); json.dump({"lines": info}, open(f"{out}/god.json", "w"))
print("NOT RIGHT:", bad); print(len(info), "lines", round(sum(x["d"] for x in info), 1), "s of speech")
