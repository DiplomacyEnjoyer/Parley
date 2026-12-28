#!/usr/bin/env python3
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""Turns the games written by `parley balance` into the comparison in docs/map-balance.md.

    python3 scripts/balance_report.py out/balance/games.jsonl

A power's share is the points it won (an outright win 1, a draw split between the survivors)
against an equal split: 1.0 is exactly fair, 2.0 twice its due.
"""
import collections
import json
import random
import statistics
import sys

STYLES = ["selfish", "watchful", "allied", "diplomatic"]


def leaders(size):
    top = max(size)
    return [p for p, c in enumerate(size) if c == top]


def at(game, year):
    """Centres after this many years (the final position if the game was over by then)."""
    return game["Size"][min(year, len(game["Size"]) - 1)]


def split(winners, n):
    return [1 / len(winners) if p in winners else 0 for p in range(n)]


def points(game):
    n = len(game["Powers"])
    if game["Winner"] >= 0:
        return split([game["Winner"]], n)
    last = game["Size"][-1]
    return split([p for p in range(n) if last[p] > 0], n)


def shares(games, score):
    """Average share of each power, and the lowest and highest over the four tables."""
    n = len(games[0]["Powers"])
    by = collections.defaultdict(list)
    for g in games:
        by[g["Style"]].append(score(g))
    per = {s: [n * sum(x[p] for x in v) / len(v) for p in range(n)] for s, v in by.items()}
    return [(statistics.mean(v[p] for v in per.values()), min(v[p] for v in per.values()),
             max(v[p] for v in per.values())) for p in range(n)]


def real_contenders(sh):
    """How many powers really compete: 7.0 of 7 if all are equal, 1.0 if one always wins."""
    n = len(sh)
    return 1 / sum((s[0] / n) ** 2 for s in sh)


def stuck(game):
    """No winner, and hardly a centre changed hands in the last five years."""
    if game["Winner"] >= 0:
        return False
    tail = game["Size"][-6:]
    moved = sum(sum(abs(a - b) for a, b in zip(x, y)) / 2 for x, y in zip(tail, tail[1:]))
    return moved / (len(tail) - 1) < 0.5


def lead_changes(game, years=12):
    """How often a different power is alone in front, over the first years."""
    last, n = None, 0
    for size in game["Size"][1:years + 1]:
        top = leaders(size)
        if len(top) == 1:
            n += last is not None and top[0] != last
            last = top[0]
    return n


def difference(games, year):
    """Two random games of a map: what part of the centres has a different owner after this year?"""
    rng = random.Random(1)
    boards = [g["Owners"][year - 1] for g in games if len(g["Owners"]) >= year]
    if len(boards) < 2:
        return 0
    total = 0
    for _ in range(4000):
        a, b = rng.sample(boards, 2)
        total += sum(x != y for x, y in zip(a, b)) / len(a)
    return total / 4000


def short_target(game, target):
    """First year somebody is alone in front with this many centres: (year, winner)."""
    for y, size in enumerate(game["Size"]):
        top = leaders(size)
        if size[top[0]] >= target and len(top) == 1:
            return y, top[0]
    return None


def main(path):
    maps = collections.OrderedDict()
    with open(path) as f:
        for line in f:
            g = json.loads(line)
            maps.setdefault(g["Map"], []).append(g)

    print("## How each map plays\n")
    print("| Map | Powers | Really compete: ahead after 9 years | ahead when play stops | Highest / lowest, when play stops | Won outright | Typical year of a win | Stuck | "
          "First knockout (year) | Out by year 5 | Out by year 10 | Changes of leader in 12 years | "
          "Leader after year 5 ends up best | Boards differ after year 3 |")
    print("|---|" + "---|" * 13)
    for name, games in maps.items():
        # who is ahead, not points: on a big board many games run out of years, and splitting
        # those between all survivors would make it look fairer than it is
        n = len(games[0]["Powers"])
        sh = shares(games, lambda g: split(leaders(g["Size"][-1]), n))
        wins = [g for g in games if g["Winner"] >= 0]
        first = [next((y for y, s in enumerate(g["Size"]) if 0 in s), 99) for g in games]
        out = lambda y: sum(at(g, y).count(0) for g in games) / len(games)
        kept = statistics.mean(
            len(set(leaders(at(g, 5))) & set(leaders(g["Size"][-1]))) / len(leaders(at(g, 5))) for g in games)
        year = f"{statistics.median(len(g['Size']) - 1 for g in wins):.0f}" if wins else "-"
        nine = shares(games, lambda g: split(leaders(at(g, 9)), n))
        print(f"| {name} | {n} | {real_contenders(nine):.1f} ({100 * real_contenders(nine) / n:.0f}%) "
              f"| {real_contenders(sh):.1f} ({100 * real_contenders(sh) / n:.0f}%) "
              f"| {max(s[0] for s in sh):.1f} / {min(s[0] for s in sh):.2f} | {100 * len(wins) / len(games):.0f}% | {year} "
              f"| {100 * sum(map(stuck, games)) / len(games):.0f}% | {statistics.median(first):.0f} | {out(5):.1f} | {out(10):.1f} "
              f"| {statistics.mean(map(lead_changes, games)):.1f} | {100 * kept:.0f}% | {100 * difference(games, 3):.0f}% |")

    print("\n## Each power's share\n")
    print("Average over the four tables, with the lowest and highest table in brackets. "
          "The last three columns: share of the games led after that many years.\n")
    for name, games in maps.items():
        sh = shares(games, points)
        ends = [shares(games, lambda g, y=y: split(leaders(at(g, y)), len(g["Powers"]))) for y in (7, 9, 11)]
        knocked = [100 * sum(g["Size"][-1][p] == 0 for g in games) / len(games) for p in range(len(sh))]
        print(f"### {name}\n\n| Power | Share | Knocked out | Ahead after 7 | after 9 | after 11 |\n|---|---|---|---|---|---|")
        for p in sorted(range(len(sh)), key=lambda p: -sh[p][0]):
            m, lo, hi = sh[p]
            print(f"| {games[0]['Powers'][p]} | {m:.2f} ({lo:.2f} to {hi:.2f}) | {knocked[p]:.0f}% | "
                  + " | ".join(f"{e[p][0]:.2f}" for e in ends) + " |")
        print()

    print("## Shorter games\n")
    print("Read off the same games: the players did not know about the earlier end.\n")
    print("| Map | Ending | Decided | Really compete | Highest / lowest share |")
    print("|---|---|---|---|---|")
    for name, games in maps.items():
        n = len(games[0]["Powers"])
        sh = shares(games, points)
        print(f"| {name} | full rules, up to {max(len(g['Size']) for g in games) - 1} years | {100 * sum(g['Winner'] >= 0 for g in games) / len(games):.0f}% won "
              f"| {100 * real_contenders(sh) / n:.0f}% | {max(s[0] for s in sh):.1f} / {min(s[0] for s in sh):.2f} |")
        for y in (7, 9, 11, 99):
            e = shares(games, lambda g: split(leaders(at(g, y)), n))
            when = f"most centers after {y} years" if y < 99 else "most centers when play stops"
            alone = sum(len(leaders(at(g, y))) == 1 for g in games) / len(games)
            print(f"| {name} | {when} | {100 * alone:.0f}% one leader "
                  f"| {100 * real_contenders(e) / n:.0f}% | {max(s[0] for s in e):.1f} / {min(s[0] for s in e):.2f} |")
        full = games[0]["Target"]
        for part in (0.6, 0.8):
            t = round(full * part)
            hit = [(g, short_target(g, t)) for g in games]
            done = [h for _, h in hit if h]
            if not done:
                continue
            e = shares(games, lambda g: split([short_target(g, t)[1]], n) if short_target(g, t) else points(g))
            print(f"| {name} | first to {t} centers instead of {full} | {100 * len(done) / len(games):.0f}% won, typically in year "
                  f"{statistics.median(d[0] for d in done):.0f} | {100 * real_contenders(e) / n:.0f}% "
                  f"| {max(s[0] for s in e):.1f} / {min(s[0] for s in e):.2f} |")


if __name__ == "__main__":
    main(sys.argv[1])
