// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using System.Security.Cryptography;
using Parley.Engine;
using Parley.Tools;

namespace Parley.Web;

/// <summary>
/// The reading of the orders with pauses that depend on what an order means. Every player gets
/// a timetable of their own, worked out only from what they may know; the results start for all
/// at once, when the longest one is through. Without fog all timetables are the same.
/// </summary>
public sealed class Aloud
{
    public readonly Reading Times = new();
    public readonly OrderWeight Weight = new();
    /// <summary>The board before the turn, for whoever comes in while the orders are being read, and what this player could see of it (null: all).</summary>
    public BoardState Before;
    public bool[] Sight;

    /// <summary>All timetables of one turn.</summary>
    public sealed class Turn { public int Serial = -1; public float Results; public readonly Dictionary<int, Aloud> Of = new(); }

    private static bool Paced(WebGame wg) => wg.G.Flow.announcePace != GameFlow.PACE_FIXED && wg.G.Flow.stage == GameFlow.STAGE_ANNOUNCE && wg.G.Announce.count > 0;

    /// <summary>Call whenever the game may have moved on: gives a reading that has just begun its real length.</summary>
    public static void Prepare(WebGame wg, bool gather = true)
    {
        if (!Paced(wg) || wg.Reading.Serial == wg.G.Flow.phaseSerial) return;
        var f = wg.G.Flow; var turn = new Turn { Serial = f.phaseSerial }; bool foggy = Fog.On(wg);
        for (int p = foggy ? 0 : -1; p < (foggy ? wg.G.Map.powerCount : 0); p++) { var a = Make(wg, p, foggy, f.announcePace == GameFlow.PACE_SLOWEST); turn.Of[p] = a; if (wg.Deaf == null || !wg.Deaf.Contains(p)) turn.Results = Math.Max(turn.Results, a.Times.length); }
        if (turn.Results <= 0) foreach (var a in turn.Of.Values) turn.Results = Math.Max(turn.Results, a.Times.length); // only simulated players: somebody is watching them
        // whoever is through early waits for the others; a few random seconds keep them from telling exactly how much others heard
        if (foggy && wg.Deaf == null) turn.Results += RandomNumberGenerator.GetInt32(0, 5000) / 1000f;
        if (gather) Gather.Hold(wg);
        wg.Reading = turn; f.SetAnnouncementLength(turn.Results, wg.G.Announce.phase == BoardState.PHASE_MOVE ? f.announceResultSeconds : 3);
    }

    /// <summary>What a saved game keeps of a reading: when it began, when the results start, and how each country's orders came in.</summary>
    public sealed class Kept { public DateTime Began { get; set; } public float Results { get; set; } public int[] Status { get; set; } }

    public static Kept Keep(WebGame wg, float now)
    {
        if (!Paced(wg) || wg.G.Rules.kind != Ruleset.KIND_STANDARD) return null;
        Prepare(wg);
        return new Kept { Began = DateTime.UtcNow.AddSeconds(wg.G.Flow.announceStart - now), Results = wg.Reading.Results, Status = wg.G.Announce.powerStatus.ToArray() };
    }

    /// <summary>
    /// The server was restarted in the middle of a reading: it goes on, so that nobody finds the new board before the last order.
    /// The announcement is made again from the turn just played. Otherwise the game simply stands at the next phase (GameFlow.LoadLiveState).
    /// </summary>
    public static void PickUp(WebGame wg, Kept kept, float now)
    {
        var g = wg.G; var f = g.Flow; var h = g.History;
        if (kept == null || kept.Status == null || kept.Status.Length != g.Map.powerCount || f.announcePace == GameFlow.PACE_FIXED || g.Rules.kind != Ruleset.KIND_STANDARD || h.count < 2) return;
        float since = (float)(DateTime.UtcNow - kept.Began).TotalSeconds; if (since < -Gather.SECONDS || since >= kept.Results) return;
        var s = new BoardState(); s.Init(g.Map); g.Rules.Attach(s);
        if (!g.Codec.DecodeBody(h.body[h.count - 2], s)) return;
        g.Rules.ClearOrders(); bool read = g.Rules.AddOrders(h.orders[h.count - 2], s, -1);
        if (read) { g.Rules.Resolve(s, "", g.Announce, kept.Status); read = g.Announce.count > 0 && g.Codec.EncodeBody(s) == h.body[h.count - 1]; }
        g.Rules.ClearOrders(); if (!read) { g.Announce.Clear(); return; }
        f.stage = GameFlow.STAGE_ANNOUNCE; f.deadline = -1; f.announceStart = f.stageBegan = now - since; f.stageEnds = now + 1; // its real length comes with the timetables
        Prepare(wg, false); wg.Reading.Results = Math.Max(wg.Reading.Results, kept.Results); f.SetAnnouncementLength(wg.Reading.Results, g.Announce.phase == BoardState.PHASE_MOVE ? f.announceResultSeconds : 3);
    }

    /// <summary>The host has heard enough: straight to the results, for everybody (or, while people still come to the table, to the reading). False when nothing is being read, or the results are there already.</summary>
    public static bool Skip(WebGame wg, float now)
    {
        if (!Paced(wg)) return false;
        Prepare(wg); if (Gather.Begin(wg, now)) return true; /* people are still on their way: first the reading */ var f = wg.G.Flow; float left = wg.Reading.Results - (now - f.announceStart); if (left <= 0) return false;
        f.announceStart -= left; f.stageEnds -= left; return true;
    }

    /// <summary>This player's timetable, set to this moment, or null when the reading runs on fixed times.</summary>
    public static Aloud For(WebGame wg, int power, float now)
    {
        if (!Paced(wg)) return null;
        Prepare(wg); if (!Fog.On(wg)) power = -1;
        if (!wg.Reading.Of.TryGetValue(power, out var a)) { a = Make(wg, power, true, wg.G.Flow.announcePace == GameFlow.PACE_SLOWEST); wg.Reading.Of[power] = a; } // somebody without a country, in fog
        a.Times.Locate(now - wg.G.Flow.announceStart, wg.Reading.Results);
        return a;
    }

    private static Aloud Make(WebGame wg, int power, bool foggy, bool slow)
    {
        var g = wg.G; var h = g.History; var map = g.Map; var an = g.Announce; var a = new Aloud(); a.Weight.Init(map);
        bool[] told = null, seen = null; var owner = new int[map.provCount]; Array.Fill(owner, -1);
        if (foggy) { var fog = Fog.For(wg, power); told = Enumerable.Range(0, an.count).Select(i => fog.Turn.SeesLine(an, i, power)).ToArray(); }
        int last = h.count - 2; // the phase that was just resolved; the position after it is already the latest
        if (last >= 0 && g.Rules.kind == Ruleset.KIND_STANDARD && an.phase == BoardState.PHASE_MOVE)
        {
            var s = new BoardState(); s.Init(map); var adj = new Adjudicator(); adj.Init(map);
            for (int i = last; i >= 0 && a.Weight.turns < OrderWeight.TURNS; i--)
            {
                s.Clear(); if (!g.Codec.DecodeBody(h.body[i], s)) break;
                if (i < last && s.phase != BoardState.PHASE_MOVE) continue;
                // sight BEFORE the turn: what comes into sight only through the turn would tell how it ends
                bool[] sight = null; if (foggy) { var v = new Visibility(); v.Init(map); v.Look(s, power); sight = v.seen; }
                if (i == last) { Array.Copy(s.owner, owner, owner.Length); seen = sight; continue; }
                adj.ClearOrders(); g.Codec.DecodeOrders(h.orders[i], s, adj, -1); a.Weight.AddTurn(s, adj, sight, power);
            }
        }
        if (last >= 0) { var b = new BoardState(); b.Init(map); b.Clear(); if (g.Codec.DecodeBody(h.body[last], b)) { a.Before = b; if (foggy) { var v = new Visibility(); v.Init(map); v.Look(b, power); a.Sight = v.seen; } } }
        if (foggy) seen ??= new bool[map.provCount];
        a.Weight.Weigh(an, owner, told, seen); a.Times.Set(an, a.Weight, told, slow);
        return a;
    }
}
