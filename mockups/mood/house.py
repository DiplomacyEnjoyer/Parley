"""The voice runs the house: the new lines one after another, in the same hall.  python house.py <villa/reader> <folder of say.py> <out.mp3>"""
import sys, numpy as np
R, VO, out = sys.argv[1:4]; sys.argv = ["", R, VO, "", "", "", ""]
from sound import new, hall, save, sr
T = [("minute", 1), ("awaited", 2), ("nothing", 1), ("port", 2), ("bath", 3), ("turkey", 2), ("all", 2)]; o = np.zeros((int(50 * sr), 2)); t = .4
for k, n in T: y = hall(new(k, n)) * .7; i = int(t * sr); o[i: i + len(y)] += y[:, None]; print(k, round(t, 1)); t += len(y) / sr + .5
save(o[: int(t * sr)], out)
