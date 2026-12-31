"""Cuts a whole reading (tts/gen.py) into its lines and gives it the sound of the hall:  python cut.py god|registrar <reading.wav> <folder>
   Finds every line by listening for its words (faster-whisper), trims to the silence round it, says which words it did not recognise, writes <who>.mp3 and <who>.json."""
import difflib, json, os, re, subprocess, sys
import librosa, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.abspath(__file__)); who, src, out = sys.argv[1:4]
L, last = ["Autumn 1903. The orders will be read."], None
for o in json.load(open(f"{HERE}/turn.json")):
    if o["p"] != last: last = o["p"]; L.append(last.capitalize() + ".")
    L.append(o["w"])
L.append("The orders have been read.")
y, sr = librosa.load(src, sr=None); norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower().replace("marseille", "marseilles").replace("marseilless", "marseilles").replace("romania", "rumania"))
want = [(norm(w), i) for i, l in enumerate(L) for w in l.replace("-", " ").split()]
cache = src + ".words.json"
if not os.path.exists(cache):
    seg, _ = WhisperModel("small.en", compute_type="int8", cpu_threads=3).transcribe(librosa.resample(y, orig_sr=sr, target_sr=16000), word_timestamps=True, initial_prompt="Diplomacy orders: " + " ".join(L[1:]), condition_on_previous_text=False)
    json.dump([(w.word, w.start, w.end) for s in seg for w in s.words], open(cache, "w"))
got = [(norm(x), a, b) for w, a, b in json.load(open(cache)) for x in w.replace("-", " ").split() if norm(x)]
m = difflib.SequenceMatcher(None, [w for w, _ in want], [g[0] for g in got], autojunk=False); at = {}
for a, b, n in m.get_matching_blocks():
    for k in range(n): at[a + k] = b + k
print("words not recognised:", [(want[i][0], L[want[i][1]]) for i in range(len(want)) if i not in at]); print("heard but not written:", [got[j][0] for j in range(len(got)) if j not in at.values()])
env = np.convolve(np.abs(y), np.ones(int(.05 * sr)) / int(.05 * sr), "same"); loud = np.percentile(env, 95)
first = {}; end = {}; word1 = {}
for i, (w, l) in enumerate(want):
    if i in at: g = got[at[i]]; word1.setdefault(l, g[2]) if l not in first else None; first.setdefault(l, g[1]); end[l] = g[2]
# the quietest moment between the last word of one line and the first of the next, then the silence round it
start, stop = [0.0], []
for l in range(1, len(L)):
    a, b = end.get(l - 1, first.get(l, 0) - .6) - .25, first.get(l, end.get(l - 1, 0) + .6) + .25; b = max(b, word1.get(l, 0) - .35); a = max(a, start[-1] + .3); i, j = int(a * sr), int(b * sr); c = i + int(np.argmin(env[i:j])); q = max(env[c] * 1.6, loud * .05); p = c
    while p > i and env[p] < q: p -= 1
    while c < j and env[c] < q: c += 1
    if env[i:j].min() > loud * .12: print("no real silence before", L[l], round(env[i:j].min() / loud, 2))
    stop.append(p / sr); start.append(c / sr)
stop.append(len(y) / sr); k = np.flatnonzero(env > loud * .06); start[0], stop[-1] = k[0] / sr, k[-1] / sr
k = .92 if who == "god" else 1.08  # God a little lower, larger and slower than any man; the Registrar thinner and brisker
y = librosa.resample(y, orig_sr=sr * k, target_sr=sr); start, stop = [t / k for t in start], [t / k for t in stop]
R = np.random.default_rng(3); T = 2.6 if who == "god" else 1.3; n = int(T * sr); ir = R.standard_normal(n) * 10 ** (-3 * np.arange(n) / n); ir = np.convolve(ir, np.ones(5) / 5, "same"); ir[: int(.028 * sr)] = 0; ir /= np.sqrt((ir ** 2).sum()); wet = .34 if who == "god" else .13; tail = 1.5 if who == "god" else .7
from scipy.signal import fftconvolve
clips, info, pos = [], [], 0
for a, b in zip(start, stop):
    d = y[max(0, int((a - .03) * sr)): int((b + .07) * sr)].copy(); k = int(.012 * sr); d[:k] *= np.linspace(0, 1, k); d[-3 * k:] *= np.linspace(1, 0, 3 * k); d *= .085 / max(1e-4, np.sqrt(np.mean(d[np.abs(d) > .01] ** 2)))
    e = np.r_[d, np.zeros(int(tail * sr))]; e = e + wet * fftconvolve(e, ir)[: len(e)]; k = int(.3 * sr); e[-k:] *= np.linspace(1, 0, k); e = np.tanh(e * 1.9) / 1.9 * 1.9
    info.append({"s": round(pos / sr, 3), "d": round(len(d) / sr, 3), "t": round(tail, 2)}); clips.append(e); clips.append(np.zeros(int(.1 * sr))); pos += len(e) + int(.1 * sr)
o = np.concatenate(clips); o *= .89 / np.abs(o).max(); sf.write("/tmp/v.wav", o, sr); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/v.wav", "-ac", "1", "-b:a", "80k", f"{out}/{who}.mp3"], check=True)
json.dump({"lines": info}, open(f"{out}/{who}.json", "w")); print(who, len(info), "lines,", round(sum(i["d"] for i in info), 1), "s of speech; longest", max((i["d"], L[k]) for k, i in enumerate(info)), "shortest", min((i["d"], L[k]) for k, i in enumerate(info)))
