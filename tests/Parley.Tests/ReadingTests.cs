// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using System.Text;
using System.Text.Json;
using Parley.Engine;
using Parley.Tools;
using Xunit;

namespace Parley.Tests;

/// <summary>Reading the orders aloud: what matters to whom (OrderWeight), when each line is read (Reading), and how it is said.</summary>
public class ReadingTests
{
    private sealed record Case(string name, string[] orders, int line, string[][] past, Dictionary<string, string> owner, string level, string why);

    private static readonly string[] Levels = { "quiet", "small", "pressed", "attack", "first", "broken" };
    private static readonly string[] Whys = { null, "attack", "first", "broken", "broken", "race", "notgoing", "leaves", "invain", "pressed", "helps" };

    public static IEnumerable<object[]> Cases()
    {
        var all = JsonSerializer.Deserialize<Case[]>(File.ReadAllText(Path.Combine(Game.RepoRoot(), "tests", "reading", "weigh_cases.json")));
        return all.Select(c => new object[] { c.name });
    }

    private static Game Board(params string[] sea)
    {
        var t = new StringBuilder("parleymap 1\nid t\nname T\ncredit t\nlicense none\nstart 1\nsize 100 100\n");
        foreach (var p in "EFGIART") t.Append($"power {p} P{p} #112233 {p}\n");
        var places = "ven tri tyr vie bud rum ukr gal boh bur bel pic ruh fin alb nwy arm sev spa stp".Split(' ');
        foreach (var p in places) t.Append($"prov {p} c * {char.ToUpper(p[0]) + p[1..]}\n");
        t.Append("prov bla s - Black Sea\nprov mao s - Mid-Atlantic Ocean\ncoast spa nc\ncoast spa sc\n");
        foreach (var p in places) t.Append($"army {p}: {(p == "ven" ? "tri" : "ven")}\n");
        foreach (var p in places) if (p != "spa") t.Append($"fleet {p}: bla\n");
        t.Append("fleet bla: " + string.Join(" ", places.Where(p => p != "spa")) + " spa/sc\nfleet mao: spa/nc\nfleet spa/nc: mao\nfleet spa/sc: bla\n");
        return Game.FromPmap(t.ToString());
    }

    // "I ven M tri", "A gal S bud rum"; a fleet is written "I ven/F M tri"
    private static void Put(Game g, BoardState s, Adjudicator adj, string[] orders)
    {
        var m = g.Map; s.Clear(); s.year = 1; s.season = BoardState.SPRING; s.phase = BoardState.PHASE_MOVE; adj.ClearOrders();
        foreach (var o in orders)
        {
            var w = o.Split(' '); var at = w[1].Split('/');
            s.AddUnit(m, at.Length > 1 ? MapData.FLEET : MapData.ARMY, "EFGIART".IndexOf(w[0][0]), m.FindLoc(at[0]));
        }
        for (int u = 0; u < orders.Length; u++)
        {
            var w = orders[u].Split(' ');
            if (w[2] == "H") adj.SetHold(u);
            else if (w[2] == "M") adj.SetMove(u, m.FindLoc(w[3]), false);
            else if (w[2] == "C") adj.SetConvoy(u, m.FindProv(w[3]), m.FindProv(w[4]));
            else if (w.Length > 4) adj.SetSupportMove(u, m.FindProv(w[3]), m.FindLoc(w[4]));
            else adj.SetSupportHold(u, m.FindProv(w[3]));
        }
    }

    // the test's own reading order is the order in which the lines are written, also where that is not country by country
    private static void Capture(Game g, string[] orders)
    {
        Put(g, g.State, g.Adj, orders); g.Announce.Capture(g.State, g.Adj, null); g.Announce.Group();
        for (int i = 0; i < orders.Length; i++) g.Announce.seq[i] = i;
    }

    private static int[] Owners(Game g, Dictionary<string, string> own)
    {
        var o = Enumerable.Repeat(-1, g.Map.provCount).ToArray();
        if (own != null) foreach (var (p, c) in own) o[g.Map.FindProv(p)] = "EFGIART".IndexOf(c[0]);
        return o;
    }

    [Theory]
    [MemberData(nameof(Cases))]
    public void SamePositionsAsOnTheTrialPage(string name)
    {
        var c = JsonSerializer.Deserialize<Case[]>(File.ReadAllText(Path.Combine(Game.RepoRoot(), "tests", "reading", "weigh_cases.json"))).Single(x => x.name == name);
        var g = Board(); var w = new OrderWeight(); w.Init(g.Map);
        foreach (var t in c.past) { Put(g, g.Scratch, g.Adj, t); Array.Fill(g.Scratch.owner, -1); w.AddTurn(g.Scratch, g.Adj, null, -1); }
        Capture(g, c.orders);
        w.Weigh(g.Announce, Owners(g, c.owner), null, null);
        Assert.Equal(c.level, Levels[w.level[c.line]]);
        if (c.why != null) Assert.Equal(c.why, Whys[w.why[c.line]]);
        // nothing that is read later may change what was said before: let every later unit simply hold
        int level = w.level[c.line];
        Capture(g, c.orders.Select((o, i) => i <= c.line ? o : string.Join(' ', o.Split(' ').Take(2)) + " H").ToArray());
        w.Weigh(g.Announce, Owners(g, c.owner), null, null);
        Assert.Equal(level, w.level[c.line]);
    }

    [Fact]
    public void InFogThePauseSaysNothingAboutWhatIsHidden()
    {
        var g = Board(); var m = g.Map; var w = new OrderWeight(); w.Init(m);
        var seen = new bool[m.provCount]; foreach (var p in new[] { "ven", "tri", "tyr" }) seen[m.FindProv(p)] = true;
        // Italy goes from Venice, in sight, to Vienna, out of sight: that somebody stands there must not show
        Capture(g, new[] { "I ven M vie", "A vie H", "A tri H" });
        var told = new[] { true, false, true };
        w.Weigh(g.Announce, Owners(g, new() { ["vie"] = "A" }), told, seen);
        Assert.Equal(OrderWeight.QUIET, w.level[0]); Assert.Equal("", w.Text(g.Announce, 0, 4));
        w.Weigh(g.Announce, Owners(g, new() { ["vie"] = "A" }), null, null);
        Assert.Equal(OrderWeight.ATTACK, w.level[0]);
        // and help that was out of sight in an earlier turn is not remembered
        Put(g, g.Scratch, g.Adj, new[] { "A vie S ven", "I ven H" }); w.AddTurn(g.Scratch, g.Adj, seen, 3);
        Capture(g, new[] { "I ven M tri", "A tri H" }); w.Weigh(g.Announce, Owners(g, null), null, seen);
        Assert.Equal(OrderWeight.ATTACK, w.level[0]);
    }

    [Fact]
    public void EveryListenerHasAClosedUpTimetable()
    {
        var g = Board(); var w = new OrderWeight(); w.Init(g.Map); var an = g.Announce;
        Capture(g, new[] { "F bur M bel", "G ruh S bur bel", "I ven M tri", "A tri H" }); an.Group();
        w.Weigh(an, Owners(g, null), null, null);
        var all = new Reading(); all.Set(an, w, null, false); var slow = new Reading(); slow.Set(an, w, null, true);
        Assert.Equal(4, all.count); Assert.Equal(4, all.groupCount); Assert.True(slow.length > all.length);
        for (int n = 1; n < all.count; n++) Assert.True(all.begins[n] >= all.begins[n - 1] + all.speaks[n - 1] + 0.44f);
        // a longer silence where Trieste is attacked than after the quiet first move
        float Gap(int n) => all.groupBegins[n + 1] - all.begins[n] - all.speaks[n];
        Assert.True(Gap(2) > Gap(0) + 1);

        var some = new Reading(); some.Set(an, w, new[] { false, false, true, true }, false);
        Assert.Equal(2, some.count); Assert.Equal(Reading.LEAD, some.groupBegins[0]); // no gap where the hidden orders were
        float results = all.length + 2;
        some.Locate(1, results); Assert.Equal(Announcement.AT_LEAD, some.at); Assert.Equal(0, some.read);
        some.Locate(Reading.LEAD + .1f, results); Assert.Equal(Announcement.AT_POWER, some.at); Assert.Equal(3, some.atPower); Assert.Equal(0, some.read);
        some.Locate(some.begins[0] + .1f, results); Assert.Equal(Announcement.AT_ORDER, some.at); Assert.Equal(1, some.read);
        some.Locate(some.groupBegins[1] + .1f, results); Assert.Equal(Announcement.AT_POWER, some.at); Assert.Equal(4, some.atPower); Assert.Equal(1, some.read);
        some.Locate(some.length + .1f, results); Assert.Equal(Announcement.AT_ORDER, some.at); Assert.Equal(-1, some.atPower); Assert.Equal(2, some.read); // waits like everybody
        some.Locate(results, results); Assert.Equal(Announcement.AT_RESULT, some.at);
    }

    [Fact]
    public void AFleetGoesToACoast()
    {
        var g = Board(); var an = g.Announce; var m = g.Map;
        Capture(g, new[] { "E bla/F M nwy", "F mao/F M spa/nc", "R sev/F M arm", "R ukr S sev arm", "I ven M tri", "G bel/F S bur" , "F bur H", "A bud S ukr rum" });
        Assert.Equal("The Black Sea to the coast of Nwy", an.Spoken(0));
        Assert.Equal("The Mid-Atlantic Ocean to the north coast of Spa", an.Spoken(1));
        Assert.Equal("Ukr supports Sev to the coast of Arm", an.Spoken(3));
        Assert.Equal("Ven to Tri", an.Spoken(4)); Assert.Equal("Bel supports Bur", an.Spoken(5)); Assert.Equal("Bud supports Ukr, into Rum", an.Spoken(7));
        Assert.Equal("Fleet Mid-Atlantic Ocean moves to the north coast of Spa", an.Text(1));
        Assert.Equal("Army Ukr supports Fleet Sev to the coast of Arm", an.Text(3));
        Assert.Equal("Army Ven moves to Tri", an.Text(4));
    }

    [Fact]
    public void AReadingMayTakeAsLongAsItsTimetable()
    {
        var g = Game.FromFile(Path.Combine(Game.RepoRoot(), "maps", "ring3.pmap")); var f = g.Flow;
        f.announceOrderSeconds = 1; f.announceResultSeconds = 6;
        for (int p = 0; p < 3; p++) f.ClaimSeat(p, "P" + p);
        f.StartGame(0); f.ForceNext(10);
        Assert.Equal(GameFlow.STAGE_ANNOUNCE, f.stage);
        f.SetAnnouncementLength(80, 6);
        Assert.False(f.Tick(95.9f)); Assert.True(f.Tick(96));
    }
}
