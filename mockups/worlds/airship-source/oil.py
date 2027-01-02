"""The painting in front of the hidden loft: our own ship under a tower of evening cloud, as an oil painting. From a render of the ship (balloons/6), a painted sky above it, and a Kuwahara filter for the brush.
    python3 oil.py <render.jpg> -> /tmp/bld/oil.png"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
W, H = 560, 1044; rng = np.random.default_rng(11)
src = np.asarray(Image.open(sys.argv[1]).convert('RGB').crop((440, 250, 1600, 1125)).resize((W, round(875 * W / 1160)), 3)).astype(np.float32) / 255
h = src.shape[0]; top = H - h; Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
def fbm(s0, n=6, ay=1.):
    o = np.zeros((H, W), np.float32); a = 1; t = 0
    for k in range(n): s = s0 / 2 ** k; g = rng.random((int(H / s * ay) + 3, int(W / s) + 3)); o += a * nd.map_coordinates(g, [Y / s * ay, X / s], order=3, mode='nearest'); t += a; a *= .52
    return o / t
t = np.clip(Y / (top + 90), 0, 1)[..., None]; sky = (1 - t) * np.array([.20, .30, .40]) + t * np.array([.93, .76, .52])
# a tower of cloud: round heads, lit from the left, its foot behind the ship
n = fbm(190); fine = fbm(60); cx = W * .62 + 60 * np.sin(Y / 170); wide = 95 + 130 * np.clip((Y - 120) / top, 0, 1) ** .6 + 60 * np.sin(Y / 61 + .8)
body = np.clip((wide - np.abs(X - cx)) / 130 + (n - .5) * 3.4 + (fine - .5) * 1.1, 0, 1) * np.clip((Y - 70) / 120, 0, 1); body = body * body * (3 - 2 * body)
hgt = nd.gaussian_filter(body * .8 + n * 1.2 + fine * .5, 2.5); gy, gx = np.gradient(hgt); lit = np.clip(.50 - gx * 26 - gy * 20, 0, 1)[..., None]
cloud = (1 - lit) * np.array([.46, .42, .47]) + lit * np.array([1.0, .90, .70]); P = sky * (1 - body[..., None] * .96) + cloud * body[..., None] * .96
far = np.clip((fbm(120, 5, 3.) - .55) * 4, 0, 1)[..., None] * np.clip((Y - 260) / 300, 0, 1)[..., None] * (1 - body[..., None]); P = P * (1 - far * .6) + np.array([.97, .80, .60]) * far * .6
low = np.zeros((H, W, 3), np.float32); low[top:] = src; warm = low * np.array([1.12, .97, .78]) + np.array([.05, .02, 0]); m = np.clip((Y - top) / 70, 0, 1)
pale = (src.min(-1) > .45) & (src[..., 0] >= src[..., 2] * 1.05); ship = np.zeros((H, W), np.float32); ship[top:] = nd.gaussian_filter(nd.binary_dilation(nd.binary_opening(pale, iterations=2), iterations=3).astype(np.float32), 1.5); m = np.maximum(m, ship)[..., None]; P = P * (1 - m) + warm * m
# the brush: every spot takes the calmest of eight neighbouring patches, a little turned by chance
def kuwahara(I, r):
    g = I.mean(-1); best = np.full((H, W), 9., np.float32); out = I.copy()
    for k in range(8):
        a = k * np.pi / 4 + .3; s = (round(np.sin(a) * r), round(np.cos(a) * r)); mean = nd.uniform_filter(I, (r + 1, r + 1, 1)); v = nd.uniform_filter(g * g, r + 1) - nd.uniform_filter(g, r + 1) ** 2
        mean = np.roll(mean, s, (0, 1)); v = np.roll(v, s, (0, 1)); q = v < best; best[q] = v[q]; out[q] = mean[q]
    return out
P = np.clip(P, 0, 1); Q = kuwahara(kuwahara(P, 5), 3); s = ship[..., None]; Q = Q * (1 - s) + (.45 * kuwahara(P, 2) + .55 * P) * s
g = nd.gaussian_filter(Q.mean(-1), 1.); gy, gx = np.gradient(g); a = np.arctan2(gx, -gy) ; stroke = nd.gaussian_filter(rng.random((H, W)), (1.0, 3.2)) - .5; Q *= (1 + stroke * .8)[..., None]
v = 1 - .42 * np.clip((np.hypot((X / W - .5) * 1.5, (Y / H - .5) * 1.35) - .5) * 1.5, 0, 1); Q = Q * v[..., None] * np.array([1.1, 1.03, .88]); Q = np.clip(Q, 0, 1) ** 1.02
Image.fromarray((np.clip(Q, 0, 1) * 255).astype(np.uint8)).save('/tmp/bld/oil.png')
