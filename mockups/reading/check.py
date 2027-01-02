"""Listens to single finished lines: python check.py god 20 27 ..."""
import json, sys, librosa
from faster_whisper import WhisperModel
who = sys.argv[1]; y, _ = librosa.load(who + ".mp3", sr=16000); L = json.load(open(who + ".json"))["lines"]; W = WhisperModel("small.en", compute_type="int8", cpu_threads=3)
for i in map(int, sys.argv[2:]):
    l = L[i]; print(i, l["d"], " ".join(s.text for s in W.transcribe(y[int(l["s"] * 16000): int((l["s"] + l["d"] + .3) * 16000)], beam_size=1)[0]), flush=True)
