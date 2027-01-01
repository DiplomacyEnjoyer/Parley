"""The sample turn of the order reading: 34 orders of autumn 1903, checked with the `diplomacy` package's own adjudicator.

python turn.py   -> turn.json: every order with the words that are read aloud and what became of it
"""
import json, os
from diplomacy import Game
HERE = os.path.dirname(os.path.abspath(__file__))
B = {p["c"]: p["n"] for p in json.load(open(f"{HERE}/../../web/Parley.Web/wwwroot/villa/flat_europe.json"))["prov"]}
SAY = {"eng": "the English Channel", "nth": "the North Sea", "mao": "the Mid-Atlantic", "iri": "the Irish Sea", "nwg": "the Norwegian Sea", "ion": "the Ionian Sea", "bla": "the Black Sea", "aeg": "the Aegean Sea"}
n = lambda c: SAY.get(c, B[c])
COAST = {"nc": "north", "sc": "south", "ec": "east", "wc": "west"}; SEA = {p["c"] for p in json.load(open(f"{HERE}/../../web/Parley.Web/wwwroot/villa/flat_europe.json"))["prov"] if p["sea"]}
# a fleet never goes to a country but to its coast, and where a place has two coasts the order says which
to = lambda kind, c: n(c) if kind != "F" or c[:3] in SEA else f"the {COAST[c[4:]] + ' ' if '/' in c else ''}coast of {n(c[:3])}"
# power, piece, where, kind, a, b, words (where the plain ones would not do), betrays whom
T = [
    ("england", "A bel", "H"), ("england", "F nth", "S", "bel"), ("england", "F eng", "M", "mao"), ("england", "F iri", "S", "eng", "mao", "The Irish Sea supports the Channel."), ("england", "F nwg", "M", "nwy"),
    ("france", "F mao", "H"), ("france", "A bur", "M", "bel"), ("france", "A pic", "S", "bur", "bel"), ("france", "A mar", "M", "pie"), ("france", "F bre", "M", "eng"),
    ("germany", "A kie", "M", "den"), ("germany", "A mun", "H"), ("germany", "A sil", "M", "war"), ("germany", "A pru", "S", "sil", "war"), ("germany", "A ruh", "S", "bur", "bel", "Ruhr supports France, into Belgium.", "england"),
    ("italy", "A pie", "H"), ("italy", "F ion", "M", "tun"), ("italy", "A tyr", "S", "ven", "tri", "Tyrolia supports Venice, into Trieste.", "austria"), ("italy", "A ven", "M", "tri", None, None, "austria"),
    ("austria", "A tri", "H"), ("austria", "A vie", "M", "boh"), ("austria", "A bud", "M", "rum"), ("austria", "A gal", "S", "bud", "rum"),
    ("russia", "A war", "H"), ("russia", "A mos", "S", "war"), ("russia", "A ukr", "M", "rum"), ("russia", "A fin", "M", "nwy"), ("russia", "F sev", "M", "arm"), ("russia", "F bla", "S", "sev", "arm"),
    ("turkey", "A arm", "H"), ("turkey", "F ank", "M", "bla"), ("turkey", "F con", "S", "ank", "bla"), ("turkey", "A bul", "M", "ser"), ("turkey", "F aeg", "M", "bul/sc"),
]
if __name__ == "__main__":
    g = Game(); g.clear_units(); g.set_current_phase("F1903M")
    P = {}; type_ = {}
    X = lambda c: c.upper()
    for t in T: P.setdefault(t[0], []).append(t); type_[t[1][2:]] = t[1][0]
    for p, L in P.items(): g.set_units(p.upper(), [f"{t[1][0]} {X(t[1][2:])}" for t in L])
    for p, L in P.items():
        O = []
        for t in L:
            u, k, a, b = t[1][0] + " " + X(t[1][2:]), t[2], *(t[3:5] + (None, None))[:2]
            O.append(u + (" H" if k == "H" else f" - {X(a)}" if k == "M" else f" S {type_[a]} {X(a)}" + (f" - {X(b)}" if b else "")))
        g.set_orders(p.upper(), O)
        assert len(g.get_orders(p.upper())) == len(L), (O, g.get_orders(p.upper()))
    g.process(); res = {k: [str(r) for r in v] for k, v in g.result_history.last_value().items()}
    out = []
    for t in T:
        p, u, k, a, b, words, on = (t + (None,) * 7)[:7]; c = u[2:]; r = res[f"{u[0]} {X(c)}"]
        cap = lambda s: s[0].upper() + s[1:]
        w = words or cap(n(c)) + (" holds." if k == "H" else f" to {to(u[0], a)}." if k == "M" else f" supports {n(a)}" + ("." if not b else f" to {to(type_[a], b)}." if to(type_[a], b) != n(b) else f", into {n(b)}."))
        out.append(dict(p=p, t=u[0], at=c, k=k, a=a and a[:3], b=b, coast=a[4:] if a else '', w=w, on=on, r=[x for x in r if x]))
        print(f"{p:8}{w:55}{r}")
    json.dump(out, open(HERE + "/turn.json", "w"), indent=0); print(len(out), g.get_state()["retreats"])
