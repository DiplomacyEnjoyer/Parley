// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using Parley.Engine;
using Parley.Tools;
using Xunit;
using Xunit.Abstractions;

namespace Parley.Tests;

/// <summary>
/// The scenarios of docs/vr-network-scenarios.md, run against the simulated VRChat
/// (<see cref="VrSim"/>). Each test runs a few seeds; set PARLEY_NET_SEEDS to run more
/// (the "done" bar in the spec is 200).
/// </summary>
public class NetScenarioTests
{
    private readonly ITestOutputHelper output;
    public NetScenarioTests(ITestOutputHelper output) { this.output = output; }

    private static readonly MapData Map = VrSim.ClassicMap();
    public static readonly string[] Names = { "Ada", "Bo", "Cy", "Di", "Ed", "Flo", "Gus", "Hal", "Ivy", "Jo" };

    public static IEnumerable<object[]> Seeds(int n)
    {
        string env = Environment.GetEnvironmentVariable("PARLEY_NET_SEEDS");
        if (int.TryParse(env, out int m) && m > 0) n = m;
        for (int i = 1; i <= n; i++) yield return new object[] { i };
    }
    public static IEnumerable<object[]> FewSeeds() => Seeds(3);
    public static IEnumerable<object[]> OneSeed() => Seeds(1);

    /// <summary>Everybody joins, takes a seat, and the first to arrive starts the game.</summary>
    public static VrSim Table(int seed, VrSim.Settings s = null, int players = -1)
    {
        var sim = new VrSim(Map, seed, s);
        if (players < 0) players = Map.powerCount;
        for (int i = 0; i < players; i++) { sim.Join(Names[i], i); sim.RunFor(500 + sim.Rng.Next(1500)); }
        Assert.True(sim.RunUntil(() => sim.Hub != null && sim.Hub.G.Flow.SeatedCount() == players, 30_000), "seats were not taken");
        Assert.True(sim.Hub.Node.HostStart(sim.NowMs), sim.Hub.G.Flow.error);
        return sim;
    }

    private void Done(VrSim sim, bool alarmsAllowed = false)
    {
        sim.Settle();
        sim.CheckSettled(alarmsAllowed);
        output.WriteLine(sim.Report());
        Assert.True(sim.Violations.Count == 0, sim.Report() + "\n" + string.Join("\n", sim.Log.TakeLast(30)));
    }

    // phases played in this session (1 once the game has started): VR keeps only the newest
    // positions, so the archive's length no longer counts them
    private static int Phases(VrSim sim) => sim.HubPhases + (sim.Hub != null && sim.Hub.G.History.count > 0 ? 1 : 0);

    private static bool Finished(VrSim sim) => sim.Hub != null && sim.Hub.G.Flow.stage == GameFlow.STAGE_FINISHED;

    /// <summary>Where every device is, for the message of a failed test.</summary>
    private static string Describe(VrSim sim) => "\n" + string.Join("\n", sim.Present.Select(d => d.Name + (d == sim.Hub ? " (hub)" : "") + " epoch " + d.Node.hubEpoch + ", "
        + VrSim.Label(VrSim.Newest(d.G.History)) + ", stage " + d.G.Flow.stage + ", seats " + string.Join("", d.G.Flow.seatPresent.Select(x => x ? "+" : "-"))
        + (d.ExtraDelayMs > 0 ? ", slow" : ""))) + "\n" + string.Join("\n", sim.AllAlarms()) + "\n" + string.Join("\n", sim.Log.TakeLast(12));

    // ------------------------------------------------------------------ A. ordinary play

    [Fact]
    public void WallCode_IsEmptyInLobbyAndCurrentCodeInGame()
    {
        var sim = new VrSim(Map, 1);
        sim.Join(Names[0], 0); sim.RunFor(1000);
        Assert.True(sim.RunUntil(() => sim.Hub != null, 30_000));
        Assert.Equal("", sim.Hub.Node.WallCode());
        sim = Table(1);
        string code = sim.Hub.Node.WallCode();
        Assert.NotEqual("", code);
        Assert.Equal(sim.Hub.G.Flow.CurrentCode(), code);
        var g = sim.Hub.G;
        Assert.True(g.Codec.DecodeState(code, g.State), g.Codec.error);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A1_SevenHonestPlayersPlayAWholeGame(int seed)
    {
        var sim = Table(seed);
        int startYear = sim.Hub.G.State.year;
        sim.RunUntil(() => Finished(sim) || sim.Hub.G.State.year >= startYear + 12, 6 * 3600_000);
        sim.RunFor(25_000);
        Done(sim);
        Assert.True(Phases(sim) > 20, "too few phases: " + Phases(sim) + " stage " + sim.Hub.G.Flow.stage + "\n" + sim.Report());
        Assert.True(sim.LargestSaveBytes <= 3000, "saves keep only the newest positions, yet one was " + sim.LargestSaveBytes + " B"); // ~1.2 KB measured
        sim.CheckSaves();
        Assert.Empty(sim.Violations);
        Assert.Empty(sim.LostSheets);
        // everybody was here throughout, so every phase was checked on every device
        foreach (var d in sim.Present) Assert.Equal(0, d.Node.uncheckedCatchUps);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A2_SlowNetworkUpToThreeSeconds(int seed)
    {
        var s = new VrSim.Settings { MinDelayMs = 100, MaxDelayMs = 3000, AgreeAfterMs = 30_000 };
        var sim = Table(seed, s);
        int startYear = sim.Hub.G.State.year;
        sim.RunUntil(() => Finished(sim) || sim.Hub.G.State.year >= startYear + 4, 4 * 3600_000);
        sim.RunFor(40_000);
        Done(sim);
        Assert.True(Phases(sim) > 12);
        Assert.Empty(sim.LostSheets);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A3_EverybodySubmitsEarlyAndThePhaseEndsEarly(int seed)
    {
        var s = new VrSim.Settings { MoveSeconds = 900, RetreatSeconds = 300, AdjustSeconds = 300, SubmitMaxMs = 10_000 };
        var sim = Table(seed, s);
        long start = sim.Now;
        sim.RunUntil(() => Phases(sim) >= 8, 900_000);
        Assert.True(Phases(sim) >= 8, "phases did not end early");
        Assert.True(sim.Now - start < 900_000);
        sim.RunFor(10_000);
        Done(sim);
        // no device saw its phase frozen before it had pressed submit itself
        foreach (var d in sim.Devices)
            foreach (var kv in d.SubmittedAt)
                if (d.SawFrozenAt.TryGetValue(kv.Key, out long seen)) Assert.True(seen >= kv.Value, d.Name + " saw " + kv.Key + " close before its own submit");
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A4_ClockRunsOutAndUnsubmittedSheetsAreStillUsed(int seed)
    {
        var s = new VrSim.Settings { MoveSeconds = 60, RetreatSeconds = 20, AdjustSeconds = 20, MaxDelayMs = 2000 };
        var sim = Table(seed, s);
        sim.Find("Bo").NeverSubmit = true; sim.Find("Cy").NeverSubmit = true; sim.Find("Flo").NeverSubmit = true;
        sim.RunUntil(() => Phases(sim) >= 10, 3600_000);
        sim.RunFor(10_000);
        Done(sim);
        Assert.True(Phases(sim) >= 10);
        Assert.Empty(sim.LostSheets);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A5_SubmitOnOffEditOnCloseToTheDeadline(int seed)
    {
        var s = new VrSim.Settings { MoveSeconds = 60, RetreatSeconds = 20, AdjustSeconds = 20 };
        var sim = Table(seed, s);
        var ada = sim.Find("Ada");
        foreach (var d in sim.Present) d.NeverSubmit = true; // the others' devices seal at the deadline
        string lastSeal = ""; string lastSheet = ""; string donePid = "";
        ada.Script = (sm, d) =>
        {
            var f = d.G.Flow; int p = d.Node.MyPower();
            if (f.stage != GameFlow.STAGE_ORDERS || f.deadline < 0 || !f.NeedsOrders(p) || d.Node.PhaseId() == donePid) return;
            float left = f.deadline - d.Node.Now(sm.NowMs);
            string pid = d.Node.PhaseId();
            if (left < 8 && left >= 6 && !d.Node.IsSubmitted()) d.Node.SubmitOn();
            else if (left < 5 && left >= 3 && d.Node.IsSubmitted()) { d.Node.SubmitOff(); d.Node.SetSheet(d.Bot.Choose(p)); }
            else if (left < 2 && !d.Node.IsSubmitted()) { d.Node.SubmitOn(); lastSeal = d.Node.mySeal; lastSheet = d.Node.sheetText; donePid = pid; }
        };
        int checkedPhases = 0;
        for (int round = 0; round < 3; round++)
        {
            Assert.True(sim.RunUntil(() => donePid != "" && sim.Hub.G.Flow.stage == GameFlow.STAGE_REVEAL, 600_000), "no reveal");
            int p = ada.Node.MyPower();
            Assert.Equal(lastSeal, sim.Hub.G.Flow.sealText[p]);
            sim.RunUntil(() => sim.Hub.G.Flow.stage != GameFlow.STAGE_REVEAL, 60_000);
            Assert.Equal(lastSheet, sim.Hub.G.Flow.lastSheet[p]);
            // the device still holds the salts of its earlier seals of that phase
            Assert.True(ada.Node.keptSeal.Count(x => x != "") >= 2);
            checkedPhases++; donePid = "";
            sim.RunUntil(() => sim.Hub.G.State.phase == BoardState.PHASE_MOVE && sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 600_000);
        }
        Done(sim);
        Assert.Equal(3, checkedPhases);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A6_ReadyUpWaitsForEveryoneAndTheHostCanOverride(int seed)
    {
        var sim = Table(seed);
        var gus = sim.Find("Gus");
        gus.NeverReady = true;
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_READY, 60_000));
        sim.RunFor(60_000);
        Assert.Equal(GameFlow.STAGE_READY, sim.Hub.G.Flow.stage);
        // everyone else pressed Ready
        for (int p = 0; p < Map.powerCount; p++) if (sim.Hub.G.History.seatName[p] != "Gus") Assert.True(sim.Hub.G.Flow.ready[p]);
        sim.Hub.Node.HostForceNext(sim.NowMs);
        Assert.Equal(GameFlow.STAGE_ORDERS, sim.Hub.G.Flow.stage);
        sim.RunFor(5_000);
        foreach (var d in sim.Present) Assert.Equal(GameFlow.STAGE_ORDERS, d.G.Flow.stage);
        // and a slow (but not absent) player is waited for
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_READY, 3600_000));
        sim.RunFor(20_000);
        Assert.Equal(GameFlow.STAGE_READY, sim.Hub.G.Flow.stage);
        gus.NeverReady = false;
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 30_000));
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A7_PauseAndResumeKeepEveryClockTogether(int seed)
    {
        var s = new VrSim.Settings { MoveSeconds = 600, SubmitMinMs = 400_000, SubmitMaxMs = 500_000, MaxDelayMs = 1500 };
        var sim = Table(seed, s);
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 60_000));
        sim.RunFor(30_000);
        sim.Hub.Node.HostPause(sim.NowMs);
        sim.RunFor(45_000);
        foreach (var d in sim.Present) Assert.Equal(GameFlow.STAGE_PAUSED, d.G.Flow.stage);
        sim.Hub.Node.HostResume(sim.NowMs);
        sim.RunFor(10_000);
        float hubLeft = sim.Hub.G.Flow.SecondsLeft(sim.Hub.Node.Now(sim.NowMs));
        Assert.InRange(hubLeft, 600 - 30 - 10 - 2, 600 - 30 - 10 + 2);
        foreach (var d in sim.Present)
        {
            Assert.Equal(GameFlow.STAGE_ORDERS, d.G.Flow.stage);
            Assert.InRange(d.G.Flow.SecondsLeft(d.Node.Now(sim.NowMs)), hubLeft - 1, hubLeft + 1);
        }
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A8_TheGameEndsInADrawOnlyWhenEverybodyVotesForIt(int seed)
    {
        var s = HandoverSettings(); s.MoveSeconds = 600;
        var sim = Table(seed, s);
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && sim.Hub.G.State.phase == BoardState.PHASE_MOVE && sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 3600_000));
        foreach (var d in sim.Present) { d.NeverSubmit = true; d.SubmitAt = -1; if (d.Node.IsSubmitted()) d.Node.SubmitOff(); }
        sim.RunFor(5_000);
        var last = sim.Present[1 + seed % (sim.Present.Count - 1)];
        foreach (var d in sim.Present) if (d != last) Assert.True(d.Node.VoteDraw(true));
        sim.RunFor(5_000);
        foreach (var d in sim.Present)
        {
            Assert.Equal(GameFlow.STAGE_ORDERS, d.G.Flow.stage);
            Assert.Equal(Map.powerCount, d.Node.DrawVotesNeeded());
            Assert.Equal(Map.powerCount - 1, d.Node.DrawVotes());
        }
        // a vote can be taken back
        var fickle = sim.Present.First(d => d != last && d != sim.Hub);
        fickle.Node.VoteDraw(false); sim.RunFor(4_000);
        last.Node.VoteDraw(true); sim.RunFor(4_000);
        Assert.False(sim.Hub.G.State.drawn);
        // the hub crashes: the votes are in the players' own objects, so the new hub has them
        if (seed % 2 == 0) { string old = sim.Hub.Name; sim.Leave(old); sim.RunFor(5_000); sim.Join(old); sim.RunFor(8_000); Assert.Equal(Map.powerCount - (old == fickle.Name ? 0 : 2), sim.Hub.Node.DrawVotes()); sim.Find(old).Node.VoteDraw(true); sim.RunFor(3_000); }
        fickle.Node.VoteDraw(true);
        Assert.True(sim.RunUntil(() => sim.Present.All(d => d.G.State.drawn && d.G.Flow.stage == GameFlow.STAGE_FINISHED), 6_000), "the draw did not reach everybody" + Describe(sim));
        sim.RunFor(10_000);
        Done(sim);
        sim.CheckSaves();
        Assert.Empty(sim.Violations);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A9_DrawVotesLapseWhenThePhaseEnds(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 3600_000));
        sim.RunFor(1_000);
        int c = Phases(sim);
        foreach (var d in sim.Present.Skip(1)) d.Node.VoteDraw(true);
        Assert.True(sim.RunUntil(() => Phases(sim) > c && sim.Hub.G.Flow.stage != GameFlow.STAGE_ANNOUNCE, 600_000));
        Assert.Equal(0, sim.Hub.Node.DrawVotes());
        sim.Hub.Node.VoteDraw(true); sim.RunFor(3_000);
        Assert.False(sim.Hub.G.State.drawn);
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void A10_ASeatCanBeLeftInTheLobby(int seed)
    {
        var sim = new VrSim(Map, seed);
        for (int i = 0; i < 3; i++) { sim.Join(Names[i], i); sim.RunFor(1_500); }
        Assert.True(sim.RunUntil(() => sim.Present.All(d => d.Node.MyPower() >= 0), 20_000));
        int q = seed % 3; var x = sim.Find(Names[q]);
        x.Node.RequestSeat(NetNode.LEAVE_SEAT);
        Assert.True(sim.RunUntil(() => sim.Present.All(d => d.G.History.seatName[q] == ""), 10_000), "the seat was not given up");
        sim.RunFor(35_000);
        Assert.Equal("", sim.Hub.G.History.seatName[q]);
        x.Node.RequestSeat(5);
        Assert.True(sim.RunUntil(() => sim.Hub.G.History.seatName[5] == x.Name, 10_000));
    }

    // ------------------------------------------------------------------ C. the hub leaving

    private static VrSim.Settings HandoverSettings() => new VrSim.Settings { MoveSeconds = 90, RetreatSeconds = 30, AdjustSeconds = 30, MaxDelayMs = 800 };

    /// <summary>Plays on after the hub left and checks the game went on under the new master.</summary>
    private void AfterHandover(VrSim sim, string oldHub, int phasesMore = 6)
    {
        Assert.True(sim.RunUntil(() => sim.Hub != null && sim.Hub.Node.isHub, 10_000), "nobody took over");
        Assert.NotEqual(oldHub, sim.Hub.Name);
        int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + phasesMore, 3600_000), "the game did not go on after the handover" + Describe(sim));
        sim.RunFor(20_000);
        Done(sim);
        Assert.Empty(sim.LostSheets);
        // no phase was resolved twice into the archive
        var labels = VrSim.Bodies(sim.Hub.G.Flow.Archive()).Select(b => b.Split('.')[0]).ToList();
        Assert.Equal(labels.Count, labels.Distinct().Count());
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C1_HubLeavesWhileTheClockRuns(int seed)
    {
        var s = HandoverSettings(); s.SubmitMinMs = 20_000; s.SubmitMaxMs = 70_000;
        var sim = Table(seed, s);
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS && sim.Hub.G.State.phase == BoardState.PHASE_MOVE, 600_000));
        sim.RunFor(25_000 + sim.Rng.Next(10_000));
        var old = sim.Hub; var f = old.G.Flow;
        Assert.Equal(GameFlow.STAGE_ORDERS, f.stage);
        float deadline = f.deadline;
        var seals = (string[])f.sealText.Clone();
        sim.Leave(old.Name);
        Assert.True(sim.RunUntil(() => sim.Hub != null && sim.Hub.Node.isHub && sim.Hub.Node.hubEpoch > 0, 5_000), "the new master did not take over within seconds");
        sim.RunFor(2_000); // a seal made just before the hub left may still be on its way to the new one
        var nf = sim.Hub.G.Flow;
        if (nf.stage == GameFlow.STAGE_ORDERS) Assert.InRange(nf.deadline, deadline - 0.5f, deadline + 0.5f);
        for (int p = 0; p < Map.powerCount; p++)
        {
            var holder = sim.Find(nf.history.seatName[p]);
            if (seals[p] == "" || holder == null || nf.stage != GameFlow.STAGE_ORDERS) continue;
            Assert.True(nf.sealText[p] == seals[p] || nf.sealText[p] == holder.Node.mySeal, "a seal was lost with the hub");
        }
        AfterHandover(sim, old.Name);
    }

    private void LeaveInStage(int seed, int stage, int inFlight = VrSim.IN_FLIGHT_ARRIVE)
    {
        var s = HandoverSettings();
        var sim = Table(seed, s);
        foreach (var d in sim.Present) d.NeverSubmit = true; // so that the clock runs out and the phase closes
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == stage && Phases(sim) > 1, 3600_000), "stage " + stage + " never came");
        var old = sim.Hub;
        sim.Leave(old.Name, inFlight);
        foreach (var d in sim.Present) d.NeverSubmit = false;
        AfterHandover(sim, old.Name);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C2_HubLeavesDuringClosing(int seed) => LeaveInStage(seed, GameFlow.STAGE_CLOSING);

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C3_HubLeavesDuringTheReveal(int seed) => LeaveInStage(seed, GameFlow.STAGE_REVEAL);

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C5_HubLeavesDuringTheAnnouncement(int seed) => LeaveInStage(seed, GameFlow.STAGE_ANNOUNCE);

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C4_HubLeavesRightAfterResolvingAndNobodyGotTheResult(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && sim.Hub.G.Flow.stage == GameFlow.STAGE_REVEAL, 3600_000));
        var old = sim.Hub; string before = VrSim.Newest(old.G.History);
        Assert.True(sim.RunUntil(() => VrSim.Newest(old.G.History) != before, 120_000), "the hub did not resolve");
        string lost = VrSim.Newest(old.G.History);
        sim.Leave(old.Name, VrSim.IN_FLIGHT_LOST);
        Assert.True(sim.RunUntil(() => sim.Hub != null && sim.Hub.Node.isHub && VrSim.Newest(sim.Hub.G.History) != before, 120_000), "the new hub did not resolve the phase again");
        Assert.Equal(lost, VrSim.Newest(sim.Hub.G.History));
        AfterHandover(sim, old.Name);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C6_TwoHubsInARowLeaveWithinTenSeconds(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 2 + seed % 3, 3600_000));
        var first = sim.Hub.Name;
        sim.Leave(first);
        sim.RunFor(1_000 + sim.Rng.Next(8_000));
        var second = sim.Present[0].Name;
        sim.Leave(second);
        AfterHandover(sim, second);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C7_ASlowNewMasterThenHostHere(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        sim.Find("Bo").ExtraDelayMs = 2500; // the next master is on weak Wi-Fi
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3, 3600_000));
        sim.Leave("Ada");
        Assert.True(sim.RunUntil(() => sim.Hub != null && sim.Hub.Name == "Bo" && sim.Hub.Node.isHub, 10_000));
        int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 3, 3600_000), "the slow hub did not keep the game going");
        sim.RunFor(sim.Rng.Next(60_000));
        sim.Find("Cy").Node.HostHere();
        Assert.True(sim.RunUntil(() => sim.Hub != null && sim.Hub.Name == "Cy" && sim.Hub.Node.isHub, 10_000), "host here did not move the hub");
        AfterHandover(sim, "Bo");
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C8_TheOldHubsLastSendArrivesAfterTheHandover(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 2 + seed % 4, 3600_000));
        sim.RunFor(sim.Rng.Next(20_000));
        var old = sim.Hub.Name;
        sim.Leave(old, VrSim.IN_FLIGHT_LATE);
        AfterHandover(sim, old);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void C9_HostsComeAndGoQuicklyOnABadNetwork(int seed)
    {
        var s = HandoverSettings(); s.MaxDelayMs = 3000; s.AgreeAfterMs = 60_000;
        var sim = Table(seed, s);
        foreach (var d in sim.Present) d.ExtraDelayMs = sim.Rng.Next(3) == 0 ? 2500 : 0;
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3, 3600_000));
        for (int round = 0; round < 4; round++)
        {
            int furthest = sim.Present.Max(d => d.G.Codec.PhaseOrder(d.G.State));
            var gone = new List<string>();
            for (int k = 0; k < 3; k++)
            {
                if (sim.Rng.Next(2) == 0) sim.Present[sim.Rng.Next(sim.Present.Count)].Node.HostHere();
                else { string n = (sim.Hub ?? sim.Present[0]).Name; gone.Add(n); sim.Leave(n, sim.Rng.Next(3)); }
                sim.RunFor(sim.Rng.Next(6_000));
            }
            foreach (var n in gone) { sim.Join(n); sim.RunFor(sim.Rng.Next(3_000)); }
            Assert.True(sim.RunUntil(() => sim.Hub != null && sim.Hub.Node.isHub, 20_000), "nobody took over");
            int c = Phases(sim);
            Assert.True(sim.RunUntil(() => Phases(sim) >= c + 3 || Finished(sim), 1200_000), "the game did not go on after round " + round + ": " + Describe(sim));
            Assert.True(sim.Settle(90_000), "the devices did not agree again after round " + round + ": " + Describe(sim));
            Assert.True(sim.Hub.G.Codec.PhaseOrder(sim.Hub.G.State) > furthest, "the game went back");
        }
        Done(sim);
    }

    // ------------------------------------------------------------------ B. people coming and going

    private static int PowerOf(VrSim sim, string name) => sim.Hub.G.Flow.SeatOf(name);

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void B1_ASpectatorJoinsMidPhase(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 3600_000));
        sim.RunFor(sim.Rng.Next(30_000));
        var spec = sim.Join("Hal");
        Assert.True(sim.RunUntil(() => spec.G.Flow.Archive() == sim.Hub.G.Flow.Archive() && spec.G.Flow.stage == sim.Hub.G.Flow.stage, 30_000), "the spectator did not get the game");
        Assert.Equal(sim.Hub.G.Flow.CurrentCode(), spec.G.Flow.CurrentCode());
        Assert.Equal(-1, spec.Node.MyPower());
        for (int k = 0; k < 40; k++)
        {
            sim.Step();
            for (int p = 0; p < Map.powerCount; p++)
                if (!spec.G.Flow.opened[p]) Assert.Equal("", spec.G.Flow.sheet[p]);
        }
        int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 3, 3600_000));
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void B2_AHeadsetRestartsBeforeTheFreezeAndWritesTheSheetAgain(int seed)
    {
        var s = HandoverSettings(); s.MoveSeconds = 150; s.SubmitMinMs = 1000; s.SubmitMaxMs = 20_000;
        var sim = Table(seed, s);
        string who = Names[1 + seed % (Map.powerCount - 1)];
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && sim.Hub.G.State.phase == BoardState.PHASE_MOVE && sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS
            && sim.Hub.G.Flow.sealText[PowerOf(sim, who)] != "", 3600_000), "no sealed movement phase");
        int p = PowerOf(sim, who); int c = Phases(sim);
        foreach (var d in sim.Present) if (d.Name != who) { d.NeverSubmit = true; d.Node.SubmitOff(); } // the phase runs on its clock
        var back = sim.Restart(who, 5000);
        Assert.True(sim.RunUntil(() => back.Node.MyPower() == p, 30_000), "the seat did not come back by name");
        Assert.True(sim.RunUntil(() => Phases(sim) > c, 600_000));
        Assert.Equal(Announcement.S_ORDERS, sim.Hub.G.Announce.powerStatus[p]);
        Assert.Equal(back.Node.keptSheet.First(x => x != null && sim.Hub.G.Flow.lastSheet[p] == x), sim.Hub.G.Flow.lastSheet[p]);
        foreach (var d in sim.Present) d.NeverSubmit = false;
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 4, 3600_000));
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void B3_AHeadsetRestartsAfterItsSealWasFrozen(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        string who = Names[1 + seed % (Map.powerCount - 1)];
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && sim.Hub.G.Flow.stage == GameFlow.STAGE_REVEAL && sim.Hub.G.Flow.sealText[PowerOf(sim, who)] != ""
            && !sim.Hub.G.Flow.opened[PowerOf(sim, who)], 3600_000), "no reveal with that seal");
        int p = PowerOf(sim, who); int c = Phases(sim); long frozenAt = sim.Now;
        sim.Restart(who, 300);
        Assert.True(sim.RunUntil(() => Phases(sim) > c, 60_000));
        Assert.True(sim.Now - frozenAt <= 1000 * (20 + 3), "the others waited beyond the reveal window");
        Assert.Equal(Announcement.S_UNOPENED, sim.Hub.G.Announce.powerStatus[p]);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 4, 3600_000));
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void B4_APlayerLeavesForGoodAndSomebodyElseTakesTheSeat(int seed)
    {
        var s = HandoverSettings(); s.MoveSeconds = 150; s.SubmitMaxMs = 10_000;
        var sim = Table(seed, s);
        string who = Names[1 + seed % (Map.powerCount - 1)];
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && sim.Hub.G.State.phase == BoardState.PHASE_MOVE && sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS
            && sim.Hub.G.Flow.sealText[PowerOf(sim, who)] != "", 3600_000), "no sealed movement phase");
        int p = PowerOf(sim, who); int c = Phases(sim);
        string oldSeal = sim.Hub.G.Flow.sealText[p];
        foreach (var d in sim.Present) if (d.Name != who) { d.NeverSubmit = true; d.Node.SubmitOff(); } // the phase runs on its clock
        sim.Leave(who);
        sim.RunFor(5_000);
        var hal = sim.Join("Hal", p);
        Assert.True(sim.RunUntil(() => sim.Hub.G.History.seatName[p] == "Hal", 30_000), "the seat was not taken over");
        Assert.NotEqual(oldSeal, sim.Hub.G.Flow.sealText[p]);
        Assert.True(sim.RunUntil(() => Phases(sim) > c, 600_000));
        Assert.Equal(Announcement.S_ORDERS, sim.Hub.G.Announce.powerStatus[p]);
        Assert.Contains(sim.Hub.G.Flow.lastSeal[p], hal.Node.keptSeal);
        foreach (var d in sim.Present) d.NeverSubmit = false;
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 4, 3600_000));
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void B5_ThreePlayersDropAndRejoinThroughAWholeGame(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        var flaky = Names.Take(Map.powerCount).OrderBy(_ => sim.Rng.Next()).Take(3).ToList();
        var nextAt = flaky.ToDictionary(n => n, n => sim.Now + 20_000 + sim.Rng.Next(200_000));
        var backAt = new Dictionary<string, long>();
        int startYear = sim.Hub.G.State.year;
        int drops = 0;
        while (!Finished(sim) && sim.Hub.G.State.year < startYear + 8 && sim.Now < 1_000_000 + 8 * 3600_000L)
        {
            sim.Step();
            foreach (var n in flaky)
            {
                if (sim.Find(n) != null && sim.Now >= nextAt[n] && sim.Present.Count > 1)
                {
                    sim.Leave(n); drops++;
                    backAt[n] = sim.Now + 5_000 + sim.Rng.Next(60_000);
                    nextAt[n] = long.MaxValue;
                }
                else if (sim.Find(n) == null && backAt.TryGetValue(n, out long t) && sim.Now >= t)
                {
                    sim.Join(n);
                    nextAt[n] = sim.Now + 30_000 + sim.Rng.Next(300_000);
                }
            }
        }
        foreach (var n in flaky) if (sim.Find(n) == null) sim.Join(n);
        sim.RunFor(30_000);
        Assert.True(drops >= 6, "only " + drops + " drops");
        Assert.True(sim.Hub.G.State.year >= startYear + 8 || Finished(sim), "the game did not get far: " + sim.Hub.G.State.year);
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void B7_ALateJoinerGetsAWholeArchiveWhileAPhaseResolves(int seed)
    {
        var s = HandoverSettings(); s.MaxArchiveChars = 40_000;
        var sim = Table(seed, s);
        Assert.True(sim.RunUntil(() => Phases(sim) >= 10 && sim.Hub.G.Flow.stage == GameFlow.STAGE_REVEAL, 3600_000));
        var late = sim.Join("Hal", -1, 2500);
        int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) > c, 60_000));
        Assert.True(sim.RunUntil(() => late.G.Flow.Archive() == sim.Hub.G.Flow.Archive(), 40_000), "the late joiner did not end with the new archive");
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void B8_AnOldSeatRequestDoesNotTakeTheSeatWhenItsPlayerDropsOut(int seed)
    {
        string who = Names[1 + seed % (Map.powerCount - 1)];
        var sim = Table(seed, HandoverSettings());
        int p = PowerOf(sim, who);
        var hal = sim.Join("Hal", p); // asks for a seat somebody else holds
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3, 3600_000));
        Assert.Contains(hal.Node.notices.Take(hal.Node.noticeCount), n => n.Contains("already taken"));
        sim.Leave(who); // the headset's battery is empty
        sim.RunFor(20_000);
        Assert.Equal(who, sim.Hub.G.History.seatName[p]);
        sim.Join(who);
        sim.RunFor(10_000);
        Assert.Equal(who, sim.Hub.G.History.seatName[p]);
        Assert.True(sim.Hub.G.Flow.seatPresent[p]);
        // asking again while the seat is empty does take it over
        sim.Leave(who); sim.RunFor(5_000);
        hal.Node.RequestSeat(p);
        Assert.True(sim.RunUntil(() => sim.Hub.G.History.seatName[p] == "Hal", 10_000));
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void B9_SomebodyArrivesWhileTheWinningOrdersAreReadOut(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        sim.Settle();
        var st = sim.Hub.G.Scratch;
        Assert.True(sim.Hub.G.Codec.DecodeState(sim.Hub.G.Flow.CurrentCode(), st));
        int winner = 0; // one power holds every centre and nearly every unit: it wins at the end of the year
        for (int v = 0; v < Map.provCount; v++) if (Map.provSc[v]) st.owner[v] = winner;
        for (int u = 0; u < st.unitCount; u++) if (st.unitPower[u] != Map.powerCount - 1) st.unitPower[u] = winner;
        Assert.True(sim.Hub.Node.HostLoadCode(sim.Hub.G.Codec.EncodeState(st), sim.NowMs), sim.Hub.Node.loadError);
        Assert.True(sim.RunUntil(() => sim.Hub.G.State.phase == BoardState.PHASE_FINISHED && sim.Hub.G.Flow.stage == GameFlow.STAGE_ANNOUNCE, 3600_000), "the winning orders were not read out");
        var late = sim.Join("Hal");
        Assert.True(sim.RunUntil(() => Finished(sim), 120_000));
        Assert.True(sim.RunUntil(() => late.G.Flow.stage == GameFlow.STAGE_FINISHED && late.G.State.winner == winner, 30_000), "the newcomer did not see the result: " + Describe(sim));
        Done(sim);
    }

    [Fact]
    public void B10_AStreamOfVisitorsDoesNotUseUpTheRoom()
    {
        var sim = Table(1, HandoverSettings(), Map.powerCount - 1);
        for (int i = 0; i < NetNode.MAX_PLAYERS + 10; i++) { sim.Join("Visitor" + i); sim.RunFor(2_000); sim.Leave("Visitor" + i); sim.RunFor(500); }
        sim.Join("Hal", Map.powerCount - 1);
        Assert.True(sim.RunUntil(() => sim.Hub.G.History.seatName[Map.powerCount - 1] == "Hal", 30_000), "the newcomer cannot sit down");
        Done(sim);
    }

    // ------------------------------------------------------------------ D. saves and resuming next week

    /// <summary>Plays some phases, then everybody leaves mid-phase (B6). Returns the archive the game had.</summary>
    private static string PlayThenAllLeave(VrSim sim, int phases)
    {
        Assert.True(sim.RunUntil(() => Phases(sim) >= phases || Finished(sim), 3600_000));
        sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 600_000);
        sim.RunFor(10_000 + sim.Rng.Next(20_000));
        sim.Settle();
        string archive = sim.Hub.G.Flow.Archive();
        foreach (var d in sim.Present.ToList()) sim.Leave(d.Name); // within one moment, so no phase resolves meanwhile
        Assert.Empty(sim.Present);
        return archive;
    }

    /// <summary>Next week: a new instance with the same PlayerData; these players come back one by one.</summary>
    private static VrSim NextSession(VrSim old, int seed, IEnumerable<string> who, VrSim.Settings s = null)
    {
        var sim = new VrSim(Map, seed + 1000, s ?? old.S, old.Cloud);
        foreach (var n in who) { sim.Join(n); sim.RunFor(1000 + sim.Rng.Next(10_000)); }
        return sim;
    }

    private static void ResumeOffer(VrSim sim, int offer)
    {
        var hub = sim.Hub;
        Assert.True(hub.Node.HostLoad(hub.Node.offerArchive[offer], sim.NowMs), hub.G.Flow.error);
        sim.RunFor(10_000);
        hub.Node.HostResume(sim.NowMs);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D1_EverybodyLeavesAndNextSessionEverybodyReturns(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        string archive = PlayThenAllLeave(sim, 6 + seed % 5);
        var next = NextSession(sim, seed, Names.Take(Map.powerCount));
        Assert.True(next.RunUntil(() => next.Hub.Node.ComputeOffers() == 1 && next.Hub.Node.offerHolders[0] == Map.powerCount, 60_000), "no resume offer held by everybody");
        Assert.Equal(archive.Split(';').Length, next.Hub.Node.offerArchive[0].Split(';').Length);
        Assert.Equal(VrSim.Bodies(archive), VrSim.Bodies(next.Hub.Node.offerArchive[0]));
        Assert.True(next.Hub.Node.HostLoad(next.Hub.Node.offerArchive[0], next.NowMs), next.Hub.G.Flow.error);
        // checked the moment the clock starts: quick players can close the phase seconds later
        Assert.True(next.RunUntil(() => next.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 30_000), "the clock did not start");
        Assert.Equal(VrSim.Bodies(archive).Last(), VrSim.Bodies(next.Hub.G.Flow.Archive()).Last());
        for (int p = 0; p < Map.powerCount; p++) Assert.Equal(Names[p], next.Hub.G.History.seatName[p]);
        int c = Phases(next);
        Assert.True(next.RunUntil(() => Phases(next) >= c + 4, 3600_000), "the resumed game did not go on");
        Done(next);
        next.CheckSaves();
        Assert.Empty(next.Violations);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D2_OnlyTwoReturnOneByOne(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        string archive = PlayThenAllLeave(sim, 5);
        var next = NextSession(sim, seed, new[] { Names[3], Names[5] });
        Assert.True(next.RunUntil(() => next.Hub.Node.ComputeOffers() == 1 && next.Hub.Node.offerHolders[0] == 2, 60_000), "no offer once both saves loaded");
        Assert.Equal(VrSim.Bodies(archive), VrSim.Bodies(next.Hub.Node.offerArchive[0]));
        ResumeOffer(next, 0);
        int c = Phases(next);
        Assert.True(next.RunUntil(() => Phases(next) >= c + 3, 3600_000), "the resumed game did not go on");
        Done(next);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D3_OneMissedTheLastPhaseAndTheNewerSaveWins(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 5, 3600_000));
        sim.S.SaveFailNames.Add("Bo");
        int c = Phases(sim);
        string archive = PlayThenAllLeave(sim, c + 2);
        Assert.NotEqual(VrSim.Bodies(archive).Last(), VrSim.Bodies(sim.Cloud["Bo"]).Last());
        sim.S.SaveFailNames.Clear();
        var next = NextSession(sim, seed, Names.Take(Map.powerCount).OrderBy(_ => sim.Rng.Next()));
        Assert.True(next.RunUntil(() => next.Hub.Node.ComputeOffers() == 1 && next.Hub.Node.offerHolders[0] == Map.powerCount, 60_000));
        Assert.Equal(VrSim.Bodies(archive), VrSim.Bodies(next.Hub.Node.offerArchive[0]));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D4_AForgedSaveIsShownButNotPreferred(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        string archive = PlayThenAllLeave(sim, 6);
        // Cy edits an old position in their save and fixes the checksum
        var parts = sim.Cloud["Cy"].Split(';');
        int plus = parts[5].IndexOf('+'); int at = (plus < 0 ? parts[5].Length : plus) / 2;
        var b = parts[5].ToCharArray(); b[at] = b[at] == 'a' ? 'b' : 'a'; parts[5] = new string(b);
        string content = string.Join(";", parts.Take(parts.Length - 1));
        sim.Cloud["Cy"] = content + ";" + sim.Devices[0].G.Codec.Checksum(content);
        var next = NextSession(sim, seed, Names.Take(Map.powerCount));
        Assert.True(next.RunUntil(() => next.Hub.Node.ComputeOffers() == 2 && next.Hub.Node.offerHolders[0] + next.Hub.Node.offerHolders[1] == Map.powerCount, 60_000), "the forged save was not shown separately");
        Assert.Equal(Map.powerCount - 1, next.Hub.Node.offerHolders[0]);
        Assert.Equal(1, next.Hub.Node.offerHolders[1]);
        Assert.Equal(VrSim.Bodies(archive), VrSim.Bodies(next.Hub.Node.offerArchive[0]));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D5_PlayersFromTwoGamesAreInTheRoom(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        string gameX = PlayThenAllLeave(sim, 5);
        // another group plays another game in another week, with the same world
        var other = new VrSim(Map, seed + 500, sim.S, sim.Cloud);
        other.Join("Hal", 0); other.RunFor(1000); other.Join("Ivy", 1); other.RunFor(1000); other.Join("Jo", 2);
        Assert.True(other.RunUntil(() => other.Hub.G.Flow.SeatedCount() == 3, 30_000));
        other.Hub.Node.HostStart(other.NowMs);
        string gameY = PlayThenAllLeave(other, 4);
        string halBefore = sim.Cloud["Hal"];
        var next = NextSession(sim, seed, new[] { "Ada", "Hal", "Bo", "Ivy" });
        Assert.True(next.RunUntil(() => next.Hub.Node.ComputeOffers() == 2 && next.Hub.Node.offerHolders[0] == 2 && next.Hub.Node.offerHolders[1] == 2, 60_000), "both games were not offered");
        int x = VrSim.Bodies(next.Hub.Node.offerArchive[0]).SequenceEqual(VrSim.Bodies(gameX)) ? 0 : 1;
        Assert.Equal(VrSim.Bodies(gameY), VrSim.Bodies(next.Hub.Node.offerArchive[1 - x]));
        ResumeOffer(next, x);
        int c = Phases(next);
        Assert.True(next.RunUntil(() => Phases(next) >= c + 2, 3600_000));
        Assert.Equal(halBefore, next.Cloud["Hal"]);
        Assert.NotEqual(gameX, next.Cloud["Ada"]);
        Done(next);
    }

    [Theory]
    [MemberData(nameof(OneSeed))]
    public void D6_ALongGameIsTrimmedToTheSaveSize(int seed)
    {
        var s = HandoverSettings(); s.MaxArchiveChars = 4000; s.PlayerDataLimitBytes = 2 * 5000;
        var sim = Table(seed, s);
        int startYear = sim.Hub.G.State.year;
        string archive = PlayThenAllLeave(sim, 30);
        var entries = archive.Split(';').Skip(4).SkipLast(2).ToList();
        Assert.True(entries.Count(e => e.Contains('+')) < entries.Count, "nothing was trimmed");
        Assert.True(archive.Length <= 5000);
        var next = NextSession(sim, seed, Names.Take(Map.powerCount));
        Assert.True(next.RunUntil(() => next.Hub.Node.ComputeOffers() == 1, 60_000));
        Assert.Equal(VrSim.Bodies(archive), VrSim.Bodies(next.Hub.Node.offerArchive[0]));
        ResumeOffer(next, 0);
        int c = Phases(next);
        Assert.True(Finished(next) || next.RunUntil(() => Phases(next) >= c + 6 || Finished(next), 3600_000), "the resumed game did not go on");
        Done(next);
        next.CheckSaves();
        Assert.Empty(next.Violations);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D7_ASaveWriteFailsAndTheGameGoesOn(int seed)
    {
        var s = HandoverSettings();
        s.SaveFailNames.Add("Di");
        var sim = Table(seed, s);
        Assert.True(sim.RunUntil(() => Phases(sim) >= 6, 3600_000));
        sim.RunFor(10_000);
        var di = sim.Find("Di");
        Assert.Contains(Enumerable.Range(0, di.Node.noticeCount).Select(i => di.Node.notices[i]), n => n.Contains("could not be stored"));
        Assert.False(sim.Cloud.ContainsKey("Di"));
        foreach (var d in sim.Present) if (d.Name != "Di") Assert.True(sim.Cloud.ContainsKey(d.Name));
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D8_RollBackThenTheSessionEnds(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 8, 3600_000));
        sim.Settle();
        int back = 0; // VR keeps the current position and the two before it: back two phases
        string discarded = sim.Hub.G.Flow.Archive();
        Assert.True(sim.Hub.Node.HostRollBack(back, sim.NowMs), sim.Hub.G.Flow.error);
        sim.RunFor(10_000);
        sim.Hub.Node.HostResume(sim.NowMs);
        sim.RunFor(5_000);
        Assert.True(sim.Settle(), "the devices did not follow the roll-back");
        var kept = VrSim.Bodies(discarded).Take(back + 1).ToList();
        foreach (var d in sim.Present) Assert.Equal(kept, VrSim.Bodies(d.G.Flow.Archive()).Take(back + 1).ToList());
        Assert.True(sim.Hub.G.History.count <= back + 3);
        string archive = PlayThenAllLeave(sim, Phases(sim));
        var next = NextSession(sim, seed, Names.Take(Map.powerCount));
        Assert.True(next.RunUntil(() => next.Hub.Node.ComputeOffers() >= 1 && next.Hub.Node.offerHolders[0] == Map.powerCount, 60_000));
        Assert.Equal(1, next.Hub.Node.offerCount);
        Assert.Equal(VrSim.Bodies(archive), VrSim.Bodies(next.Hub.Node.offerArchive[0]));
        // (now and then the replayed phases turn out exactly as the discarded ones did)
        if (!VrSim.Bodies(archive).SequenceEqual(VrSim.Bodies(discarded))) Assert.NotEqual(VrSim.Bodies(discarded), VrSim.Bodies(next.Hub.Node.offerArchive[0]));
        Assert.Empty(sim.AllAlarms());
        Assert.Empty(sim.Violations);
    }

    // ------------------------------------------------------------------ F. limits

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void F1_F2_BandwidthAndLargestSendInTheWorstCasePhase(int seed)
    {
        // everybody submits at the same moment, so all seals, then all openings, arrive together
        var s = new VrSim.Settings { SubmitMinMs = 3000, SubmitMaxMs = 3000, ThinkMinMs = 1000, ThinkMaxMs = 1000 };
        var sim = Table(seed, s);
        sim.RunUntil(() => Phases(sim) >= 20, 3600_000);
        Done(sim);
        output.WriteLine("F1 peak on any device: " + sim.PeakAverage + " B/s averaged over 5 s (budget " + s.BudgetBytesPerSecond + "), " + sim.PeakBytesPerSecond + " B in a single second");
        output.WriteLine("F2 largest single send: " + sim.LargestSendBytes + " bytes (" + sim.LargestSendObj + "), limit " + s.ObjectLimitBytes);
        Assert.Equal(0, sim.OverBudgetSeconds);
        Assert.True(sim.PeakAverage <= s.BudgetBytesPerSecond);
        Assert.True(sim.LargestSendBytes < s.ObjectLimitBytes);
    }

    /// <summary>A long game played by the engine alone (no network), for a full-size archive.</summary>
    private static string LongArchive(int seed, int chars)
    {
        var g = Game.FromMap(Map);
        g.Flow.SetTimers(0, 0, 0);
        g.Flow.maxArchiveChars = 40_000;
        for (int p = 0; p < Map.powerCount; p++) g.Flow.ClaimSeat(p, Names[p]);
        g.Flow.StartGame(0);
        var bot = new Bot(g, new Random(seed), false);
        for (int i = 0; i < 2000 && g.Flow.Archive().Length < chars && g.Flow.stage != GameFlow.STAGE_FINISHED; i++)
        {
            for (int p = 0; p < Map.powerCount; p++) if (g.Flow.NeedsOrders(p)) g.Flow.Submit(p, bot.Choose(p));
            g.Flow.ForceNext(i);
        }
        return g.Flow.Archive();
    }

    [Theory]
    [MemberData(nameof(OneSeed))]
    public void F3_AFullSizeArchiveReachesEveryoneAndALateJoiner(int seed)
    {
        string archive = "";
        for (int k = 0; k < 20 && archive.Length < 30_000; k++) archive = LongArchive(seed + 1000 * k, 36_000);
        Assert.True(archive.Length >= 30_000, "the long game is only " + archive.Length + " characters");
        // 72 KB at 3.6 KB/s takes 20 s, so the usual 20 s limit on lagging cannot apply
        var sim = Table(seed, new VrSim.Settings { AgreeAfterMs = 40_000 });
        sim.RunFor(5_000);
        long t0 = sim.Now;
        Assert.True(sim.Hub.Node.HostLoad(archive, sim.NowMs), sim.Hub.G.Flow.error);
        Assert.True(sim.Settle(120_000), "the archive did not reach everyone");
        double spread = (sim.Now - t0) / 1000.0;
        var late = sim.Join("Hal");
        long t1 = sim.Now;
        Assert.True(sim.RunUntil(() => late.G.Flow.Archive() == sim.Hub.G.Flow.Archive(), 60_000), "the late joiner did not get the archive");
        double join = (sim.Now - t1) / 1000.0;
        output.WriteLine("F3 archive of " + archive.Length + " characters (" + 2 * archive.Length + " bytes): published to everyone in " + spread
            + " s at the hub's budget; a late joiner had it after " + join + " s (VRChat's own late-join delivery; at the ~11 KB/s budget it would take about "
            + Math.Round(2.0 * archive.Length / sim.S.BudgetBytesPerSecond, 1) + " s)");
        sim.Hub.Node.HostResume(sim.NowMs);
        int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 2 || Finished(sim), 3600_000));
        Done(sim);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D9_APastedGameCodeIsLoadedByEveryoneAndTheGameGoesOn(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 4, 3600_000));
        sim.Settle();
        string code = sim.Hub.G.Flow.CurrentCode();
        int c0 = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c0 + 3, 3600_000));
        sim.Settle();
        Assert.NotEqual(code, sim.Hub.G.Flow.CurrentCode());
        Assert.True(sim.Hub.Node.HostLoadCode("  \n" + code + "\r\n ", sim.NowMs), sim.Hub.Node.loadError);
        Assert.Equal("", sim.Hub.Node.loadError);
        sim.RunFor(10_000);
        Assert.True(sim.Settle(60_000), "the devices did not follow the loaded code");
        foreach (var d in sim.Present) Assert.Equal(code, d.G.Flow.CurrentCode());
        foreach (var d in sim.Present.Where(x => x != sim.Hub))
            Assert.Contains(Enumerable.Range(0, d.Node.noticeCount).Select(i => d.Node.notices[i]), n => n.Contains("loaded another game"));
        sim.Hub.Node.HostResume(sim.NowMs);
        int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 2 || Finished(sim), 3600_000), "the loaded game did not go on");
        Done(sim);
    }

    /// <summary>A hand-edited copy of the hub's current position: its first unit moved to an empty place, and one centre given to another power.</summary>
    private static string EditedCode(VrSim sim, out string moved)
    {
        var g = sim.Hub.G;
        var st = g.Scratch;
        Assert.True(g.Codec.DecodeState(g.Flow.CurrentCode(), st), g.Codec.error);
        int u = 0, to = -1;
        for (int l = 0; l < Map.provCount && to < 0; l++)
            if (st.provUnit[l] < 0 && Map.CanStand(st.unitType[u], l)) to = l;
        Assert.True(to >= 0);
        moved = Map.provName[Map.locProv[st.unitLoc[u]]] + " to " + Map.provName[to];
        st.unitLoc[u] = to;
        st.Reindex(Map);
        for (int v = 0; v < Map.provCount; v++)
            if (st.owner[v] >= 0) { st.owner[v] = (st.owner[v] + 1) % Map.powerCount; break; }
        return g.Codec.EncodeState(st);
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D11_AnEditedPositionIsSummarisedToEveryoneAndPlayStartsOnlyWhenAllAreReady(int seed)
    {
        var s = HandoverSettings();
        var sim = Table(seed, s);
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3, 3600_000));
        sim.Settle();
        string code = EditedCode(sim, out string moved);
        Assert.NotEqual(sim.Hub.G.Flow.CurrentCode(), code);
        // nobody presses Ready until we say so
        foreach (var d in sim.Present) d.NeverReady = true;
        Assert.True(sim.Hub.Node.HostLoadCode(code, sim.NowMs), sim.Hub.Node.loadError);
        Assert.True(sim.Settle(60_000), "the devices did not follow the loaded code");
        string summary = sim.Hub.Node.setupSummary;
        output.WriteLine(summary);
        Assert.NotEqual("", summary);
        Assert.Contains("moved", summary);
        Assert.Contains("Supply centres", summary);
        foreach (var d in sim.Present)
        {
            Assert.Equal(code, d.G.Flow.CurrentCode());
            Assert.Equal(summary, d.Node.setupSummary);
        }
        // the game does not start by itself
        sim.RunFor(120_000);
        foreach (var d in sim.Present) Assert.Equal(GameFlow.STAGE_READY, d.G.Flow.stage);
        Assert.Equal(code, sim.Hub.G.Flow.CurrentCode());
        // everybody but one presses Ready: still waiting
        var last = sim.Present.First(d => d != sim.Hub);
        foreach (var d in sim.Present.Where(x => x != last)) d.NeverReady = false;
        sim.RunFor(60_000);
        Assert.Equal(GameFlow.STAGE_READY, sim.Hub.G.Flow.stage);
        last.NeverReady = false;
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 60_000), "play did not start once everyone was ready");
        int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 2 || Finished(sim), 3600_000), "the loaded game did not go on");
        Done(sim);
    }

    [Fact]
    public void PositionDiff_ReportsAMovedUnitAChangedCentreAndNoChange()
    {
        var g = Game.FromMap(Map);
        var a = g.State; var b = g.Scratch;
        b.CopyFrom(a);
        Assert.Equal("No change from the position before.", g.Diff.Summary(a, b));
        int u = 0, to = -1;
        for (int l = 0; l < Map.provCount && to < 0; l++)
            if (b.provUnit[l] < 0 && Map.CanStand(b.unitType[u], l)) to = l;
        int from = b.unitLoc[u], pw = b.unitPower[u];
        b.unitLoc[u] = to; b.Reindex(Map);
        int cv = -1;
        for (int v = 0; v < Map.provCount; v++) if (b.owner[v] >= 0) { cv = v; break; }
        int oldOwner = b.owner[cv]; b.owner[cv] = -1;
        string t = g.Diff.Summary(a, b);
        output.WriteLine(t);
        Assert.Contains(Map.powerName[pw] + ":", t);
        Assert.Contains("moved from " + Map.provName[Map.locProv[from]] + " to " + Map.provName[to], t);
        Assert.Contains(Map.provName[cv] + ": " + Map.powerName[oldOwner] + " -> nobody", t);
        Assert.Equal(t, g.Diff.Summary(a, b));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void D10_ADamagedGameCodeIsRefusedAndNothingChanges(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3, 3600_000));
        sim.Settle();
        string code = sim.Hub.G.Flow.CurrentCode();
        string archive = sim.Hub.G.Flow.Archive();
        var bad = new[] { code.Substring(0, code.Length / 2), code.Substring(0, code.Length - 3) + "zzz", "", "   ", "not a code" };
        foreach (var b in bad)
        {
            Assert.False(sim.Hub.Node.HostLoadCode(b, sim.NowMs));
            Assert.NotEqual("", sim.Hub.Node.loadError);
            output.WriteLine("refused: " + sim.Hub.Node.loadError);
        }
        Assert.Equal(archive, sim.Hub.G.Flow.Archive());
        sim.RunFor(5_000);
        Assert.True(sim.Settle(60_000));
        foreach (var d in sim.Present) Assert.Equal(sim.Hub.G.Flow.CurrentCode(), d.G.Flow.CurrentCode());
        int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 1 || Finished(sim), 3600_000));
        Done(sim);
    }

    // ------------------------------------------------------------------ E. adversaries (one bad device each)

    private static List<string> AlarmsOn(VrSim.Device d) => Enumerable.Range(0, d.Node.alarmCount).Select(i => d.Node.alarms[i]).ToList();
    private static List<string> HeardOn(VrSim.Device d) => Enumerable.Range(0, d.Node.heardCount).Select(i => d.Node.heard[i]).ToList();

    /// <summary>Every honest device other than the alarming one has heard its alarm.</summary>
    private static void EveryoneHeard(VrSim sim, VrSim.Device from, string part)
    {
        Assert.True(sim.RunUntil(() => sim.Present.Where(d => d.Honest && d != from).All(d => HeardOn(d).Any(h => h.StartsWith(from.Name + ": ") && h.Contains(part))), 20_000),
            "not everybody saw " + from.Name + "'s alarm");
    }

    private static VrSim BadHub(int seed, Action<VrSim, VrSim.Device> script)
    {
        var sim = Table(seed, HandoverSettings());
        var hub = sim.Hub;
        hub.Honest = false;
        hub.Script = script;
        return sim;
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E1_TheHubFreezesASealThePlayerNeverMade(int seed)
    {
        string victim = Names[1 + seed % (Map.powerCount - 1)];
        bool done = false;
        var sim = BadHub(seed, (sm, h) =>
        {
            var f = h.G.Flow; int p = f.SeatOf(victim);
            if (done || f.stage != GameFlow.STAGE_REVEAL || f.history.count < 3 || f.sealText[p] == "" || f.opened[p]) return;
            f.sealText[p] = h.G.Seal.Make(h.G.Seal.NextSalt(), p, f.SealKey(), "");
            done = true;
        });
        var v = sim.Find(victim);
        Assert.True(sim.RunUntil(() => v.Node.alarmCount > 0, 3600_000), "the victim's device did not alarm");
        Assert.Contains(AlarmsOn(v), a => a.Contains("never made") && a.Contains("Ada"));
        EveryoneHeard(sim, v, "never made");
        foreach (var d in sim.Present) if (d != v && d.Honest) Assert.Empty(AlarmsOn(d));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E2_TheHubClosesEarlyTreatingAPresentPlayerAsAbsent(int seed)
    {
        string victim = Names[1 + seed % (Map.powerCount - 1)];
        var s = HandoverSettings(); s.MoveSeconds = 300; s.SubmitMaxMs = 20_000;
        var sim = Table(seed, s);
        var v = sim.Find(victim);
        var hub = sim.Hub; hub.Honest = false;
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && hub.G.State.phase == BoardState.PHASE_MOVE && hub.G.Flow.stage == GameFlow.STAGE_ORDERS, 3600_000));
        v.NeverSubmit = true; v.Node.SubmitOff(); // still writing
        hub.Script = (sm, h) => { var f = h.G.Flow; if (f.stage == GameFlow.STAGE_ORDERS) f.seatPresent[f.SeatOf(victim)] = false; };
        Assert.True(sim.RunUntil(() => v.Node.alarmCount > 0, 600_000), "the victim's device did not alarm");
        Assert.Contains(AlarmsOn(v), a => a.Contains("still writing"));
        EveryoneHeard(sim, v, "still writing");
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E3_TheHubPublishesAWrongResult(int seed)
    {
        bool done = false;
        var sim = BadHub(seed, (sm, h) =>
        {
            var hist = h.G.History;
            if (done || sm.HubPhases < 3) return;
            // the result of the last phase is replaced by "nothing moved"
            hist.body[hist.count - 1] = hist.body[hist.count - 2].Replace(hist.body[hist.count - 2].Split('.')[0], hist.body[hist.count - 1].Split('.')[0]);
            h.G.Codec.DecodeBody(hist.body[hist.count - 1], h.G.State);
            h.G.Flow.phaseSerial++;
            done = true;
        });
        Assert.True(sim.RunUntil(() => sim.Present.Count(d => d.Honest && d.Node.alarmCount > 0) == Map.powerCount - 1, 3600_000), "not every honest device alarmed");
        foreach (var d in sim.Present.Where(d => d.Honest))
            Assert.Contains(AlarmsOn(d), a => a.Contains("Ada") && (a.Contains("differs") || a.Contains("refused") || a.Contains("rewrote")));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E4_TheHubRewritesHistory(int seed)
    {
        bool done = false;
        var sim = BadHub(seed, (sm, h) =>
        {
            var hist = h.G.History;
            if (done || sm.HubPhases < 4 || h.G.Flow.stage != GameFlow.STAGE_ORDERS) return;
            hist.orders[1] = hist.orders[2]; hist.body[1] = hist.body[1].Replace(hist.body[1].Split('.')[0], "S1901M") == hist.body[1] ? hist.body[2] : hist.body[1];
            hist.body[1] = hist.body[2];
            h.G.Flow.phaseSerial++;
            done = true;
        });
        Assert.True(sim.RunUntil(() => sim.Present.Count(d => d.Honest && d.Node.alarmCount > 0) == Map.powerCount - 1, 3600_000), "not every honest device alarmed");
        foreach (var d in sim.Present.Where(d => d.Honest))
        {
            Assert.Contains(AlarmsOn(d), a => a.Contains("rewrote"));
            Assert.NotEqual(sim.Hub.G.History.body[1], d.G.History.body[1]); // kept its own archive
        }
    }

    // a modified client: changes the opening (fields 5-8) in its slot before sending it
    private static VrSim BadOpener(int seed, string who, Func<VrSim.Device, string[], bool> change)
    {
        var sim = Table(seed, HandoverSettings());
        var d = sim.Find(who); d.Honest = false;
        d.OutFilter = (obj, text) =>
        {
            if (!obj.StartsWith(NetNode.SLOT)) return text;
            var f = text.Split('\n');
            if (f.Length != NetNode.SLOT_FIELDS || f[5] == "" || d.G.History.count < 3) return text;
            return change(d, f) ? string.Join("\n", f) : text;
        };
        return sim;
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E5_APlayerOpensADifferentSheetThanTheySealed(int seed)
    {
        string who = Names[1 + seed % (Map.powerCount - 1)];
        string cheatedPhase = "";
        var sim = BadOpener(seed, who, (d, f) =>
        {
            // every opening of the phase in progress is changed, always into something else
            if (d.G.State.phase != BoardState.PHASE_MOVE || f[5] != d.Node.PhaseId()) return false;
            string other = d.Bot.Choose(d.Node.MyPower());
            f[8] = other != f[8] ? other : "";
            if (f[8] == d.Node.openSheet) return false; // no orders at all: nothing to change
            cheatedPhase = f[5];
            return true;
        });
        int p = sim.Hub.G.Flow.SeatOf(who);
        Assert.True(sim.RunUntil(() => cheatedPhase != "", 3600_000), "the cheat never happened");
        int before = sim.Hub.G.Flow.unopened[p]; int c = Phases(sim);
        Assert.Equal(cheatedPhase, sim.Hub.Node.PhaseId());
        Assert.True(sim.RunUntil(() => Phases(sim) > c, 60_000));
        // refused, counted, announced, and the units held
        Assert.Equal(before + 1, sim.Hub.G.Flow.unopened[p]);
        Assert.Equal(Announcement.S_UNOPENED, sim.Hub.G.Announce.powerStatus[p]);
        Assert.Equal("", sim.Hub.G.Flow.lastSheet[p]);
        sim.RunFor(60_000);
        Done(sim, true);
        foreach (var d in sim.Present.Where(d => d.Honest)) Assert.Empty(AlarmsOn(d));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E6_APlayerWithholdsTheirOpening(int seed)
    {
        string who = Names[1 + seed % (Map.powerCount - 1)];
        var sim = BadOpener(seed, who, (d, f) => { f[5] = ""; f[6] = ""; f[7] = ""; f[8] = ""; return true; });
        int p = sim.Hub.G.Flow.SeatOf(who);
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_REVEAL && Phases(sim) >= 3 && sim.Hub.G.Flow.sealText[p] != "", 3600_000));
        long frozen = sim.Now; int c = Phases(sim);
        Assert.True(sim.RunUntil(() => Phases(sim) > c, 60_000));
        Assert.True(sim.Now - frozen <= 1000 * (20 + 3), "the others waited beyond the reveal window");
        Assert.Equal(Announcement.S_UNOPENED, sim.Hub.G.Announce.powerStatus[p]);
        Assert.True(sim.Hub.G.Flow.unopened[p] >= 1);
        sim.RunFor(60_000);
        Done(sim, true);
        foreach (var d in sim.Present.Where(d => d.Honest)) Assert.Empty(AlarmsOn(d));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E9_TheHubDropsASheetThatWasOpened(int seed)
    {
        string victim = Names[1 + seed % (Map.powerCount - 1)];
        bool asAbsent = seed % 2 == 0;
        var sim = BadHub(seed, (sm, h) =>
        {
            var f = h.G.Flow; int p = f.SeatOf(victim);
            if (sm.HubPhases < 3 || f.stage != GameFlow.STAGE_REVEAL || f.sealText[p] == "") return;
            for (int i = 0; i < h.Node.slotCount; i++) if (h.Node.slotName[i] == victim) h.Node.slotText[i] = "";
            if (asAbsent) f.seatPresent[p] = false; // so that nobody waits for the sheet
        });
        var v = sim.Find(victim);
        Assert.True(sim.RunUntil(() => v.Node.alarmCount > 0, 3600_000), "the victim's device did not alarm");
        Assert.Contains(AlarmsOn(v), a => a.Contains("without the orders this device had opened"));
        EveryoneHeard(sim, v, "without the orders");
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E11_TheHubDeclaresADrawNobodyAgreedTo(int seed)
    {
        bool done = false;
        var sim = BadHub(seed, (sm, h) =>
        {
            var f = h.G.Flow;
            if (done || sm.HubPhases < 3 || f.stage != GameFlow.STAGE_ORDERS) return;
            for (int p = 0; p < Map.powerCount; p++) f.VoteDraw(p, true);
            done = f.stage == GameFlow.STAGE_FINISHED;
        });
        var honest = sim.Present.Where(d => d.Honest).ToList();
        Assert.True(sim.RunUntil(() => honest.All(d => d.Node.alarmCount > 0), 3600_000), "not every honest device alarmed");
        foreach (var d in honest)
        {
            Assert.Contains(AlarmsOn(d), a => a.Contains("had not agreed"));
            Assert.False(d.G.State.drawn); // keeps the game, and its save
        }
        // another device hosts, and the game goes on
        int c = Phases(sim);
        sim.Leave(sim.Hub.Name);
        Assert.True(sim.RunUntil(() => Phases(sim) >= c + 2, 3600_000), "the game did not go on" + Describe(sim));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E10_AGiantSheetIsRefusedAndPlayGoesOn(int seed)
    {
        string who = Names[1 + seed % (Map.powerCount - 1)];
        var sim = Table(seed, HandoverSettings());
        var d = sim.Find(who); d.Honest = false;
        // valid orders, repeated until they would fill the hub's sending budget for a minute
        d.Script = (sm, x) => { var t = x.Node.sheetText; if (t.Length > 0 && t.Length < 100_000) x.Node.sheetText = string.Concat(Enumerable.Repeat(t, 100_000 / t.Length + 1)); };
        Assert.True(sim.RunUntil(() => Phases(sim) >= 6, 3600_000), "play was held up");
        Assert.True(sim.Hub.PeakAverage <= sim.S.BudgetBytesPerSecond * 1.2);
        Assert.True(sim.Hub.G.Flow.unopened[sim.Hub.G.Flow.SeatOf(who)] >= 1);
        d.Script = null;
        Done(sim, true);
        foreach (var x in sim.Present.Where(x => x.Honest)) Assert.Empty(AlarmsOn(x));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E7_AModifiedClientWritesIntoAnotherPlayersSlot(int seed)
    {
        string victim = Names[1 + seed % (Map.powerCount - 1)];
        string attacker = Names[1 + (seed + 1) % (Map.powerCount - 1)];
        var sim = Table(seed, HandoverSettings());
        var a = sim.Find(attacker); a.Honest = false;
        var v = sim.Find(victim);
        Assert.True(sim.RunUntil(() => Phases(sim) >= 3 && sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS && sim.Hub.G.State.phase == BoardState.PHASE_MOVE, 3600_000));
        // a forged seal for the victim, written into the victim's slot
        var f = a.G.Flow; int p = f.SeatOf(victim);
        string pid = a.Node.PhaseId();
        string forged = a.G.Seal.Make(a.G.Seal.NextSalt(), p, f.SealKey(), "");
        string slot = string.Join("\n", new[] { "PS1", a.G.History.EscapeName(victim), "-1", pid, forged, "", "", "", "", "", "0", "", "0", "Ada", "", "0" });
        int dropped = sim.DroppedNonOwnerWrites;
        Assert.False(sim.Write(a, sim.SlotId(victim), slot));
        Assert.Equal(dropped + 1, sim.DroppedNonOwnerWrites);
        sim.RunFor(5_000);
        Assert.NotEqual(forged, sim.Hub.G.Flow.sealText[p]);
        // if VRChat let a modified client take the object, the victim's device notices at the freeze
        foreach (var d in sim.Present) d.NeverSubmit = true;
        Assert.True(sim.RunUntil(() => sim.Hub.G.Flow.stage == GameFlow.STAGE_ORDERS && sim.Hub.G.State.phase == BoardState.PHASE_MOVE
            && a.Node.PhaseId() == sim.Hub.Node.PhaseId() && sim.Hub.G.Flow.SecondsLeft(sim.Hub.Node.Now(sim.NowMs)) > 30, 3600_000));
        foreach (var d in sim.Present) d.Node.SubmitOff();
        sim.ForceOwner(sim.SlotId(victim), a);
        sim.RunFor(sim.S.StaleWindowMs + 1_000); // until then the victim's own sends still win
        pid = a.Node.PhaseId();
        forged = a.G.Seal.Make(a.G.Seal.NextSalt(), p, f.SealKey(), "");
        slot = string.Join("\n", new[] { "PS1", a.G.History.EscapeName(victim), "-1", pid, forged, "", "", "", "", "", "0", "", "0", "Ada", "", "0" });
        Assert.True(sim.Write(a, sim.SlotId(victim), slot));
        Assert.True(sim.RunUntil(() => v.Node.alarmCount > 0, 600_000), "the victim's device did not alarm");
        Assert.Contains(AlarmsOn(v), x => x.Contains("never made"));
    }

    [Theory]
    [MemberData(nameof(FewSeeds))]
    public void E8_ASpectatorSpamsSeatClaimsAndReadyToggles(int seed)
    {
        var sim = Table(seed, HandoverSettings());
        var spam = sim.Join("Hal");
        spam.Honest = false; spam.Passive = true;
        spam.Script = (sm, d) => { d.Node.RequestSeat(sm.Rng.Next(Map.powerCount)); d.Node.PressReady(!d.Node.myReady); };
        sim.RunUntil(() => Phases(sim) >= 12, 3600_000);
        Assert.True(Phases(sim) >= 12, "play was held up");
        for (int p = 0; p < Map.powerCount; p++) Assert.Equal(Names[p], sim.Hub.G.History.seatName[p]);
        Assert.True(spam.PeakAverage <= sim.S.BudgetBytesPerSecond, "the spammer sent " + spam.PeakAverage + " bytes a second");
        Done(sim);
    }
}
