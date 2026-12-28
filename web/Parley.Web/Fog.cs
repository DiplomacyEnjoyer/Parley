// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Fog of war in the web game: what one player may be told. The server knows the whole
// board; everything that leaves it in a fog game goes through here first (Views.cs).
// The rule for what a power sees is the engine's (Visibility.cs). See docs/fog-of-war.md.
using Parley.Engine;
using Parley.Tools;

namespace Parley.Web;

public sealed class Fog
{
    /// <summary>What one power sees now, and whom it last saw holding each province.</summary>
    public readonly bool[] Seen;
    public readonly int[] Owners;
    /// <summary>In sight before or after the turn that was played last: decides which orders were witnessed.</summary>
    public readonly Visibility Turn;
    public readonly int Power;
    private int serial, count;

    private Fog(MapData map, int power)
    {
        Power = power; Seen = new bool[map.provCount]; Owners = (int[])map.startOwner.Clone();
        Turn = new Visibility(); Turn.Init(map);
    }

    /// <summary>The fog lifts for everybody when the game is over.</summary>
    public static bool On(WebGame wg) => wg.Fog && wg.G.Flow.stage != GameFlow.STAGE_FINISHED && wg.G.State.phase != BoardState.PHASE_FINISHED;

    /// <summary>What this power may know in the current phase, or null when there is no fog.</summary>
    public static Fog For(WebGame wg, int power)
    {
        if (!On(wg)) return null;
        var g = wg.G; var h = g.History;
        if (wg.Sights.TryGetValue(power, out var kept) && kept.serial == g.Flow.phaseSerial && kept.count == h.count) return kept;
        var fog = new Fog(g.Map, power) { serial = g.Flow.phaseSerial, count = h.count };
        var eye = new Visibility(); eye.Init(g.Map);
        for (int i = 0; i < h.count - 1; i++)
        {
            var then = Board(g, h.body[i]);
            if (then == null) continue;
            if (i == 0) Array.Copy(then.owner, fog.Owners, fog.Owners.Length); // everybody knows how it began
            eye.Look(then, power); fog.Remember(eye, then);
        }
        if (h.count < 2) Array.Copy(g.State.owner, fog.Owners, fog.Owners.Length);
        eye.Look(g.State, power); fog.Remember(eye, g.State);
        Array.Copy(eye.seen, fog.Seen, fog.Seen.Length);
        var before = h.count > 1 ? Board(g, h.body[h.count - 2]) : null;
        fog.Turn.Look(before ?? g.State, power); if (before != null && power >= 0) fog.Turn.AlsoLook(g.State, power);
        wg.Sights[power] = fog;
        return fog;
    }

    /// <summary>What this power could see of a past phase: before the turn and, once it was played, after it.</summary>
    public static (Visibility at, Visibility turn, int[] owners) Past(WebGame wg, int power, int index)
    {
        var g = wg.G; var h = g.History; var map = g.Map;
        var owners = (int[])map.startOwner.Clone(); var at = new Visibility(); at.Init(map);
        for (int i = 0; i <= index; i++)
        {
            var then = Board(g, h.body[i]);
            if (i == 0) Array.Copy(then.owner, owners, owners.Length);
            at.Look(then, power);
            for (int p = 0; p < owners.Length; p++) if (at.seen[p]) owners[p] = then.owner[p];
        }
        var turn = new Visibility(); turn.Init(map); Array.Copy(at.seen, turn.seen, at.seen.Length);
        if (power >= 0 && index + 1 < h.count) turn.AlsoLook(Board(g, h.body[index + 1]), power);
        return (at, turn, owners);
    }

    private static BoardState Board(Game g, string body)
    {
        var s = new BoardState(); s.Init(g.Map); g.Rules.Attach(s);
        return g.Codec.DecodeBody(body, s) ? s : null;
    }

    private void Remember(Visibility eye, BoardState s)
    {
        for (int p = 0; p < Owners.Length; p++) if (eye.seen[p]) Owners[p] = s.owner[p];
    }

    public bool SeesLoc(MapData map, int loc) => Seen[map.locProv[loc]];

    /// <summary>
    /// Boards for working out what may be ordered. Listing only what fits the real board would give
    /// hidden units away, and listing only what is in sight would make it impossible to support a friend's
    /// army in the fog. So every place out of sight counts as occupied: once by armies (fleets at sea),
    /// and once for each coast by fleets. An order for a unit that turns out not to be there does nothing.
    /// The first board holds only what is in sight; what the others add is kept to likely distances (MayCome, MayCarry).
    /// </summary>
    public List<BoardState> Guesses(Game g)
    {
        var map = g.Map; var boards = new List<BoardState>();
        int coasts = 1 + map.provCoastCount.Max();
        for (int v = -1; v <= coasts; v++)
        {
            var s = new BoardState(); s.Init(map); g.Rules.Attach(s); s.CopyFrom(g.State);
            for (int u = s.unitCount - 1; u >= 0; u--) if (!SeesLoc(map, s.unitLoc[u])) s.RemoveUnit(map, u);
            for (int p = 0; p < map.provCount; p++) if (!Seen[p]) { s.owner[p] = Owners[p]; s.contested[p] = false; s.provFlag[p] = 0; }
            for (int p = 0; p < map.provCount && v >= 0; p++)
            {
                if (Seen[p]) continue;
                if (map.provType[p] == MapData.SEA) s.AddUnit(map, MapData.FLEET, -1, p);
                else if (map.cityProv[p] >= 0) s.AddUnit(map, MapData.GARRISON, -1, p);
                else if (v == 0) s.AddUnit(map, MapData.ARMY, -1, p);
                else if (map.provCoastCount[p] >= v) s.AddUnit(map, MapData.FLEET, -1, map.provCoastStart[p] + v - 1);
                else if (map.FleetCanStand(p)) s.AddUnit(map, MapData.FLEET, -1, p);
            }
            boards.Add(s);
        }
        return boards;
    }

    private static bool Touch(MapData map, int p, int q)
    {
        for (int i = 0; i < map.anyCount[p]; i++) if (map.anyAdj[map.anyStart[p] + i] == q) return true;
        return false;
    }

    /// <summary>Could something in the fog at p get to d: next door, or an army over a single sea?</summary>
    public bool MayCome(Game g, int p, int d)
    {
        var map = g.Map;
        if (Touch(map, p, d) || map.locProv[d] == map.cityProv[p]) return true;
        return Enumerable.Range(0, map.provCount).Any(q => map.provType[q] == MapData.SEA && Touch(map, p, q) && Touch(map, q, d));
    }

    /// <summary>
    /// Could an army go from p to d over at most two seas, one of which holds a fleet in sight
    /// (the one in "own", if given)? Longer convoys can be ordered only as far as the fleets are in sight.
    /// </summary>
    public bool MayCarry(Game g, int p, int d, int own)
    {
        var map = g.Map; var s = g.State;
        for (int q = 0; q < map.provCount; q++)
        {
            int u = s.provUnit[q];
            if (own >= 0 ? q != own : !Seen[q] || u < 0 || s.unitType[u] != MapData.FLEET || map.provType[q] != MapData.SEA) continue;
            bool from = Touch(map, p, q), to = Touch(map, q, d);
            if (from && to) return true;
            for (int r = 0; r < map.provCount; r++)
                if (map.provType[r] == MapData.SEA && Touch(map, q, r) && ((from && Touch(map, r, d)) || (to && Touch(map, p, r)))) return true;
        }
        return false;
    }
}
