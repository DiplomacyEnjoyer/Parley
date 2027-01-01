"""Every phrase the voice needs to read any order on a map:  python vocab.py ../../maps-local/standard.pmap  -> phrases.json, a list of [file, words]
   An order is said in one or two of them: "Burgundy to Belgium." or "Picardy supports" + "Burgundy to Belgium." A convoyed army may go anywhere: "Livonia" + "to Sweden." """
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = {"nc": "north ", "sc": "south ", "ec": "east ", "wc": "west ", "": ""}
def phrases(f):
    P, C, A, F, U, pw = {}, {}, set(), set(), [], []
    for l in open(f):
        t = l.split()
        if not t: continue
        if t[0] == "prov": P[t[1]] = (t[2], t[3], " ".join(t[4:]))
        elif t[0] == "power": pw.append((t[1], " ".join(t[4:]) or t[2]))
        elif t[0] == "coast": C.setdefault(t[1], []).append(t[2])
        elif t[0] in ("army", "fleet"):
            for b in t[2:]: (A if t[0] == "army" else F).update({(t[1].strip(":"), b), (b, t[1].strip(":"))})
    of = lambda x: x.split("/")[0]; sea = lambda c: P[of(c)][0] == "s"
    n = lambda c: ("the " if sea(c) and not P[c][2].startswith("The ") else "") + P[c][2]; N = lambda c: n(c)[0].upper() + n(c)[1:]
    goal = lambda kind, c: n(of(c)) if kind == "A" or sea(c) else f"the {W[c[4:] if '/' in c else '']}coast of {n(of(c))}"
    out = {"x_open": "The orders will be read.", "x_retreats": "The retreats will be read.", "x_builds": "The new armies and fleets will be read.", "x_close": "The orders have been read."}
    TENS = ["", "", "twenty", "thirty"]; ONES = "oh one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    for y in range(1901, 1921):
        n2 = y - 1900; word = "nineteen " + ("oh " + ONES[n2] if n2 < 10 else ONES[n2] if n2 < 20 else "twenty")
        for a, se in (("s", "Spring"), ("f", "Fall"), ("w", "Winter")): out[f"y_{a}{y}"] = f"{se}, {word}."
    for i, name in pw: out["p_" + i] = name + "."
    for c in P: out["h_" + c] = N(c) + " holds."; out["s_" + c] = N(c) + " supports"; out["n_" + c] = N(c) + "."
    for c in P:
        if sea(c): out["c_" + c] = N(c) + " convoys"
        if P[c][0] == "c": out["f_" + c] = N(c); out["t_" + c] = "to " + n(c) + "."
        out["d_" + c] = N(c) + " disbands."
        if P[c][1] not in "*-": out["ba_" + c] = "An army in " + n(c) + "."
        if P[c][1] not in "*-" and P[c][0] == "c":
            for x in C.get(c, [""]): out["bf_" + c + x] = "A fleet " + (f"on {goal('F', c + '/' + x)}." if x else f"in {n(c)}.")
    for kind, E in (("A", A), ("F", F)):
        for a, b in sorted(E): out[f"m_{of(a)}_{b.replace('/', '')}" + ("f" if kind == "F" and not sea(b) else "")] = f"{N(of(a))} to {goal(kind, b)}."
    return out
if __name__ == "__main__":
    o = phrases(sys.argv[1]); json.dump(o, open(HERE + "/phrases.json", "w"), indent=0); print(len(o), "phrases,", sum(len(v) for v in o.values()), "letters")
