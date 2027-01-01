"""The sound for the film of shots.js:  python sound.py <villa/reader> <folder of say.py> <music library> <battle folder> <airship_sounds.json> <out folder>
   One clock with shots.js. The waltz stops in the middle of a phrase and goes on later with the very next note."""
import json, sys, subprocess
import librosa, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
R, VO, MU, BA, SO, OUT = sys.argv[1:7]; sr = 44100; P = json.load(open(R + "/voice.json"))["packs"]; rng = np.random.default_rng(4)
def old(t): k, (_, a, d) = next((k, c) for k, l in P.items() for c in l if c[0] == t); y, _ = librosa.load(f"{R}/{k}.mp3", sr=sr); return y[int(a * sr): int((a + d) * sr)]
def new(n, take):
    y, _ = librosa.load(f"{VO}/{n}.{take}.wav", sr=sr); k = np.flatnonzero(np.abs(y) > .02 * np.abs(y).max()); y = y[max(0, k[0] - 400): k[-1] + 3000].copy(); y[-2500:] *= np.linspace(1, 0, 2500); y *= .085 / np.sqrt(np.mean(y[np.abs(y) > .01] ** 2)); return np.tanh(y * 1.9) * 1.45
n = int(2 * sr); ir = np.convolve(rng.standard_normal(n) * 10 ** (-3 * np.arange(n) / n), np.ones(9) / 9, "same"); ir[: int(.028 * sr)] = 0; ir /= np.sqrt((ir ** 2).sum())
def hall(y, wet=.28): z = np.r_[y, np.zeros(int(1.9 * sr))]; return z + wet * fftconvolve(z, ir)[: len(z)]
def save(y, f): y = np.clip(y / max(1, np.abs(y).max() / .93), -1, 1); sf.write("/tmp/_s.wav", y, sr); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_s.wav", "-b:a", "160k", f], check=True)
if __name__ == "__main__":
    T = 51.0; o = np.zeros((int(T * sr) + sr * 4, 2)); tell = {}
    def put(y, t, g=1., pan=0.):
        i = int(t * sr); y = y[: len(o) - i]; L, Q = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4); o[i: i + len(y), 0] += y * g * L * 1.414; o[i: i + len(y), 1] += y * g * Q * 1.414
    # the waltz, left as recorded
    SRC, STOP, BACK = 0.0, 5.25, 44.3; m, _ = librosa.load(MU, sr=sr, mono=True, duration=40); m = m[np.flatnonzero(np.abs(m) > .01)[0]:]; m *= .075 / np.sqrt(np.mean(m[: 12 * sr] ** 2)); cut = 5.44  # just before the chord that ends the phrase: that chord is the first thing heard when the music goes on
    a = m[: int(cut * sr)].copy(); tail = int(.55 * sr); a = np.r_[a, m[int(cut * sr): int(cut * sr) + tail] * 0]; a[int((cut - .05) * sr): int(cut * sr)] *= np.linspace(1, 0, int(cut * sr) - int((cut - .05) * sr)); put(hall(a, .16)[: len(a) + sr], 0, .9)
    nxt = cut; b = m[int(nxt * sr): int((nxt + T - BACK) * sr)].copy(); b[-int(1.6 * sr):] *= np.linspace(1, 0, int(1.6 * sr)); put(hall(b, .10), BACK, .9); tell["waltz stops"], tell["goes on with the note at"] = round(float(cut), 2), round(float(nxt), 2)
    for t, y in [(7.6, old("spring, nineteen oh two.")), (9.75, old("the orders will be read.")), (13.6, old("russia.")), (14.9, old("warsaw to galicia.")), (17.9, old("turkey.")), (19.2, old("bulgaria to serbia.")), (22.2, old("austria.")), (23.5, old("budapest to rumania.")), (27.3, old("the orders have been read.")), (41.4, new("luncheon", 3))]: put(hall(y), t, .62); tell[round(t, 1)] = round(len(y) / sr, 2)
    # the battles: what the page would have played, through the glass
    B, _ = librosa.load(BA + "/battle.mp3", sr=sr); C = json.load(open(BA + "/battle_cuts.json")); g = np.zeros((len(o), 2)); k = 0
    for q in json.load(open(SO)):
        c = C[q["kind"]][k % len(C[q["kind"]])]; k += 1; e = q.get("ear") or q.get("table"); d = min(c[1], q.get("most") or 99); y = librosa.resample(B[int(c[0] * sr): int((c[0] + d) * sr)], orig_sr=sr * q["rate"], target_sr=sr); y[-4000:] *= np.linspace(1, 0, 4000); i = int((29.8 + q["t"]) * sr); y = y[: len(g) - i] * q["gain"] / (1 + max(0, e.get("d", 0) - 500) / 1500); x = max(-1, min(1, e["x"])) * .7; g[i: i + len(y), 0] += y * (1 - x) * .5; g[i: i + len(y), 1] += y * (1 + x) * .5
    g = sosfilt(butter(2, 900, "low", fs=sr, output="sos"), g, axis=0); o += np.tanh(g / max(1e-6, np.abs(g).max()) * 1.6) * .42
    # all that reaches the ship: the glasses on the dining table touch, twice, very softly
    def glass(f): t = np.arange(int(1.6 * sr)) / sr; return sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * d) for r, a, d, p in ((1, 1, 4.5, 0), (2.32, .55, 7, 1), (4.25, .30, 11, 2), (6.63, .14, 18, 3))) * (1 - np.exp(-t * 1500))
    for t, f, v, p in ((34.9, 1870, .020, -.5), (35.02, 2140, .016, -.4), (35.16, 1870, .010, -.5), (35.31, 2410, .010, -.3), (37.0, 2140, .011, -.4), (37.13, 1870, .008, -.5)): put(hall(glass(f), .5), t, v, p)
    save(o[: int(T * sr)], OUT + "/airship.mp3"); print(tell)
