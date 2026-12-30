// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using System.Security.Cryptography;
using System.Text;
using Parley.Engine;
using Parley.Tools;

namespace Parley.Web;

/// <summary>
/// What players ask of each other at the table, next to the rules of the game (DECISIONS.md, 21):
///
///   more time   Anyone may ask once a turn for five more minutes. Everybody has to say yes, and it is given once a turn.
///   a pause     Anyone may ask, as often as needed. Everybody has to say yes. The clock runs again when everybody has
///               tapped "ready". Nobody can keep the others waiting for ever: after a while those who are ready may go on.
///   a drop      When a player's connection goes, the clock waits for them, a few minutes, once a turn for each player.
///   coming back A player goes on from another device with their own code, orders and all. Without the code the
///               others decide: more than half of those here say yes, and nobody says no.
///
///   putting the game right (DECISIONS.md, 46)   When something went wrong, everybody together can go back to an
///               earlier turn, or pick one player who corrects the board by hand; what that player changed is shown
///               to all and needs everybody's yes again. The last correction can be taken back the same way. Those who
///               are out of the game are asked too: the mistake may be that they are out. More than half of the players
///               still in the game must be here. In fog of war the board cannot be corrected by hand, because
///               whoever corrects it would see everything.
///
/// Whoever is away is never asked and never waited for in a vote. Who said no is not told.
/// Call everything with the game locked.
/// </summary>
public sealed class Manners
{
    public const float ExtraSeconds = 300;
    private static float Setting(string name, float v) => float.TryParse(Environment.GetEnvironmentVariable(name), out var a) && a > 0 ? a : v;
    /// <summary>How long a question stays open, and how long the others wait for somebody who does not tap "ready".</summary>
    public static readonly float DropSeconds = Setting("PARLEY_DROP_SECONDS", 180), AskSeconds = Setting("PARLEY_ASK_SECONDS", 90), PausePatience = Setting("PARLEY_PAUSE_PATIENCE", 300), ReadyPatience = Setting("PARLEY_READY_PATIENCE", 120);

    /// <summary>One open question. Kinds: "time", "pause", "seat"; "back", "fix", "board", "undo".</summary>
    public sealed class Question
    {
        public string Kind = "", By = "", Token = "";
        public int Power = -1, Serial;
        public float Ends;
        public readonly HashSet<int> Yes = new();
        /// <summary>back: the turn to go back to. fix: who is to correct the board. board: the new position, and what it changes.</summary>
        public int Index = -1, Who = -1;
        public string Label = "", Code = "", Changes = "";
        public object Board;
    }

    /// <summary>The game as it was before the last correction, so that it can be taken back.</summary>
    public sealed class Kept { public string Archive { get; set; } = ""; public string Label { get; set; } = ""; public int LastYear { get; set; } }
    public Kept Before;
    /// <summary>The player whom everybody picked to correct the board; the clock stands still meanwhile. -1: nobody.</summary>
    public int Fixer = -1;
    private float fixerGone = -1;
    private static bool Repair(string kind) => kind is "back" or "fix" or "board" or "undo";

    /// <summary>A player's own sheet, locked by their browser with their code. We hold it, but cannot read it.</summary>
    public sealed class Box { public string Lock { get; set; } = ""; public string Sheet { get; set; } = ""; }

    public Question Asked;
    public readonly Dictionary<string, Box> Boxes = new();
    /// <summary>Why the clock stands still: "" (the host, or a loaded game), "asked", or "drop" with the player who is away.</summary>
    public string Why = "";
    public int Away = -1;
    private float goesOn;
    /// <summary>Who has tapped "ready" to go on after a pause.</summary>
    public readonly HashSet<int> Back = new();
    /// <summary>The last thing that was decided, for everybody to read once.</summary>
    public int NewsNo; public string News = "";

    private readonly HashSet<(int serial, int power)> askedTime = new(), dropped = new();
    private readonly HashSet<string> movedOn = new();
    private int extended = -1, lastStage = -1, lastSerial = -1;
    private float since;
    private bool[] was;

    private void Say(string text) { NewsNo++; News = text; }
    private static string Name(WebGame wg, int p) => wg.G.History.seatName[p];

    /// <summary>The players who are asked: here right now, and still in the game.</summary>
    public static List<int> Voters(WebGame wg)
    {
        var f = wg.G.Flow;
        return Enumerable.Range(0, wg.G.Map.powerCount).Where(p => Name(wg, p) != "" && f.seatPresent[p] && (f.stage == GameFlow.STAGE_LOBBY || !wg.G.Rules.IsOut(wg.G.State, p))).ToList();
    }

    /// <summary>Who is asked when the game itself is to be put right: everybody with a seat who is here, also those who are out.</summary>
    private static List<int> Everybody(WebGame wg) => Enumerable.Range(0, wg.G.Map.powerCount).Where(p => Name(wg, p) != "" && wg.G.Flow.seatPresent[p]).ToList();
    private List<int> Asks(WebGame wg) => Asked != null && Repair(Asked.Kind) ? Everybody(wg) : Voters(wg);
    /// <summary>More than half of those still playing must be here, so that two cannot rewrite the game while the others are away.</summary>
    private static bool Enough(WebGame wg)
    {
        var inIt = Enumerable.Range(0, wg.G.Map.powerCount).Where(p => Name(wg, p) != "" && !wg.G.Rules.IsOut(wg.G.State, p)).ToList();
        return inIt.Count(p => wg.G.Flow.seatPresent[p]) * 2 > inIt.Count;
    }
    public bool MayRepair(WebGame wg, int p) => p >= 0 && wg.G.Flow.stage != GameFlow.STAGE_LOBBY && wg.G.History.count > 0 && Everybody(wg).Contains(p) && Enough(wg);

    /// <summary>The date of every turn that can be gone back to, as in "F1903M".</summary>
    public static string[] Turns(WebGame wg) { var h = wg.G.History; return Enumerable.Range(0, h.count).Select(i => h.body[i][..h.body[i].IndexOf('.')]).ToArray(); }

    /// <summary>One player asks the others to put the game right: "back" to turn `index`, "fix" by the player `who`, the corrected "board", or "undo". Returns what is wrong, or "".</summary>
    public string AskRepair(WebGame wg, string kind, int p, float now, int index = -1, int who = -1, BoardSpec board = null, string text = null)
    {
        var g = wg.G; var f = g.Flow;
        if (Asked != null) return "one question at a time; the players are still answering the last one";
        if (f.stage == GameFlow.STAGE_LOBBY || g.History.count == 0) return "the game has not started yet";
        if (!MayRepair(wg, p)) return "more than half of the players must be here for that";
        var a = new Question { Kind = kind, By = Name(wg, p), Power = p, Serial = f.phaseSerial, Ends = now + AskSeconds, Index = index, Who = who };
        if (kind == "back")
        {
            var turns = Turns(wg);
            if (index < 0 || index >= turns.Length || turns[index].EndsWith('X')) return "there is no such turn to go back to";
            a.Label = turns[index];
        }
        else if (kind == "undo") { if (Before == null) return "there is no correction to take back"; a.Label = Before.Label; }
        else if (wg.Fog) return "in fog of war the board cannot be corrected by hand, because whoever does it would see everything. Go back to an earlier turn instead";
        else if (kind == "fix")
        {
            if (!Everybody(wg).Contains(who)) return "that player is not here";
            if (g.Rules.kind != Ruleset.KIND_STANDARD && g.Rules.kind != Ruleset.KIND_PURSE) return "this board cannot be corrected by hand; go back to an earlier turn instead";
        }
        else if (kind == "board")
        {
            if (Fixer != p) return "the players have not picked you to correct the board";
            string code = (text ?? "").Trim();
            if (code == "" && !BoardEdit.Build(g, board, out code, out string why)) return why;
            if (!BoardEdit.Changes(g, code, out a.Changes, out string err)) return err;
            if (a.Changes.StartsWith("No change") && f.stage != GameFlow.STAGE_FINISHED) return "nothing is different yet";
            a.Code = code; a.Board = Views.Proposed(g, code); a.Label = g.State.PhaseLabel();
        }
        else return "unknown question";
        Asked = a; a.Yes.Add(p);
        Count(wg, now);
        return "";
    }

    private static string Date(Game g) { var s = g.State; string se = s.season <= g.Map.seasonCount ? g.Map.seasonNames[s.season] : ""; return $"{se} {s.year}{(s.phase == BoardState.PHASE_RETREAT ? ", retreats" : "")}"; }

    /// <summary>Everybody said yes: do it. The game comes back waiting for all to be ready.</summary>
    private void PutRight(WebGame wg, Question a, float now)
    {
        var g = wg.G; var f = g.Flow; var h = g.History;
        if (a.Kind == "fix") { Fixer = a.Who; fixerGone = -1; Say(Name(wg, Fixer) + " corrects the board now. The clock waits."); return; }
        var was = new Kept { Archive = f.Archive(), Label = g.State.PhaseLabel(), LastYear = f.lastYear };
        string error, told = "", changes = a.Changes;
        if (a.Kind == "board") BoardEdit.Load(g, a.Code, now, out changes, out error);
        else
        {
            var seats = (string[])h.seatName.Clone(); int[] schedule = h.moveSchedule.Take(h.moveScheduleCount).ToArray(); int retreat = h.retreatSeconds, adjust = h.adjustSeconds;
            f.readyAfterLoad = true;
            try
            {
                if (a.Kind == "back" ? !f.RollBack(a.Index, now) : !f.LoadArchive(Before.Archive, now)) { Say("That did not work: " + f.error + "."); return; }
            }
            finally { f.readyAfterLoad = false; }
            // who sits where and how long a turn lasts stays as it is today
            Array.Copy(seats, h.seatName, seats.Length); h.SetMoveSchedule(schedule, schedule.Length); h.retreatSeconds = retreat; h.adjustSeconds = adjust;
            if (a.Kind == "undo") f.lastYear = Before.LastYear;
            error = "";
        }
        if (error != "") { Say("That did not work: " + error + "."); return; }
        Before = was; Fixer = -1; Why = ""; Away = -1; Back.Clear(); Boxes.Values.ToList().ForEach(b => b.Sheet = "");
        if (g.State.year > f.lastYear) f.lastYear = 0; // already past the agreed end
        string to = Date(g);
        told = a.Kind == "back" ? $"Everybody agreed. The game is back in {to}." : a.Kind == "undo" ? $"Everybody agreed. The last correction is taken back, and it is {to} again." : "Everybody agreed. The board is corrected.";
        wg.Setup = a.Kind == "board" ? changes : told;
        Say(told);
    }

    /// <summary>The player who corrects the board gives up, or is gone: everything stays as it was.</summary>
    public string StopFixing(int p, float now, string told = null)
    {
        if (Fixer < 0 || p != Fixer) return "you are not correcting the board";
        Fixer = -1; fixerGone = -1; if (Asked?.Kind == "board") Asked = null;
        if (Why == "fix") Hold("asked", -1, now);
        Say(told ?? "The board stays as it was."); return "";
    }

    public bool MayAskTime(WebGame wg, int p)
    {
        var f = wg.G.Flow;
        return p >= 0 && Asked == null && Voters(wg).Contains(p) && extended != f.phaseSerial && !askedTime.Contains((f.phaseSerial, p))
            && (f.stage == GameFlow.STAGE_ORDERS && f.deadline >= 0 || f.stage == GameFlow.STAGE_PAUSED && f.pausedRemaining >= 0);
    }
    public bool MayAskPause(WebGame wg, int p) => p >= 0 && Asked == null && wg.G.Flow.stage == GameFlow.STAGE_ORDERS && Voters(wg).Contains(p);

    /// <summary>After a while, those who are ready need not wait any longer, if they are more than half of those here.</summary>
    public bool MayGoOn(WebGame wg, int p, float now)
    {
        var f = wg.G.Flow; var v = Voters(wg);
        if (!v.Contains(p)) return false;
        if (f.stage == GameFlow.STAGE_PAUSED) return Back.Contains(p) && v.Count(Back.Contains) * 2 > v.Count && now - since >= PausePatience;
        if (f.stage == GameFlow.STAGE_READY) return f.ready[p] && v.Count(q => f.ready[q]) * 2 > v.Count && now - since >= ReadyPatience;
        return false;
    }

    /// <summary>One player asks the others. Returns what is wrong, or "".</summary>
    public string Ask(WebGame wg, string kind, int p, float now)
    {
        if (Asked != null) return "one question at a time; the players are still answering the last one";
        if (kind == "time") { if (!MayAskTime(wg, p)) return extended == wg.G.Flow.phaseSerial ? "this turn already got its five minutes" : askedTime.Contains((wg.G.Flow.phaseSerial, p)) ? "you asked already this turn" : "there is no clock to add time to"; askedTime.Add((wg.G.Flow.phaseSerial, p)); }
        else if (kind == "pause") { if (!MayAskPause(wg, p)) return "the clock is not running"; }
        else return "unknown question";
        Asked = new Question { Kind = kind, By = Name(wg, p), Power = p, Serial = wg.G.Flow.phaseSerial, Ends = now + AskSeconds };
        Asked.Yes.Add(p);
        Count(wg, now);
        return "";
    }

    /// <summary>Somebody without a seat asks for the seat of a player who is away: that player on a new device, or a replacement.</summary>
    public string AskSeat(WebGame wg, int p, string token, string by, float now)
    {
        var f = wg.G.Flow;
        if (f.seatPresent[p]) return Name(wg, p) + " is still here on another device. Use your code to move over from there";
        if (Asked != null) return "the players are still answering another question; try again in a moment";
        if (Voters(wg).Count == 0) return "nobody is here who could let you in. Use your code, or wait for the others";
        Asked = new Question { Kind = "seat", By = by, Token = token, Power = p, Serial = f.phaseSerial, Ends = now + AskSeconds };
        return "";
    }

    public string Answer(WebGame wg, int p, bool yes, float now)
    {
        if (Asked == null) return "there is nothing to answer any more";
        if (!Asks(wg).Contains(p)) return "you are not asked";
        if (yes) { Asked.Yes.Add(p); Count(wg, now); return ""; }
        var a = Asked; Asked = null;
        Say(p == a.Power && a.Kind != "seat" ? a.By + " took the question back." : a.Kind == "time" ? "No extra time: not everybody agreed." : a.Kind == "pause" ? "No pause: not everybody agreed."
            : a.Kind == "board" ? "Not everybody agreed to the correction. " + a.By + " can change it and ask again." : Repair(a.Kind) ? "Not everybody agreed, so the game stays as it is." : a.By + " was not let in: not everybody agreed.");
        return "";
    }

    private void Count(WebGame wg, float now)
    {
        var a = Asked; var v = Asks(wg); int yes = v.Count(a.Yes.Contains);
        if (Repair(a.Kind) && !Enough(wg)) return;
        if (v.Count == 0 || (a.Kind == "seat" ? yes * 2 <= v.Count : yes < v.Count)) return;
        Asked = null; var f = wg.G.Flow;
        if (a.Kind == "time") { if (f.Extend(ExtraSeconds)) { extended = f.phaseSerial; Say("Everybody agreed: five more minutes."); } }
        else if (a.Kind == "pause") { f.Pause(now); Hold("asked", -1, now); Say("Everybody agreed: the clock is paused."); }
        else if (Repair(a.Kind)) PutRight(wg, a, now);
        else if (!f.seatPresent[a.Power] && wg.Players.TryGetValue(a.Token, out var guest))
        {
            string old = Name(wg, a.Power), other = guest.Name;
            // back on another device under the same name, or somebody new who takes over: the old device loses the seat
            foreach (var k in wg.Players.Where(q => q.Value.Name == old && q.Key != a.Token).Select(q => q.Key).ToList()) { if (wg.HostToken == k) wg.HostToken = a.Token; movedOn.Add(k); wg.Players.Remove(k); }
            Boxes.Remove(old);
            bool same = Bare(other) == Bare(old);
            if (same) guest.Name = old; else f.ReleaseSeat(a.Power);
            f.ClaimSeat(a.Power, guest.Name);
            if (same && (f.stage == GameFlow.STAGE_ORDERS || f.stage == GameFlow.STAGE_PAUSED) && f.submitted[a.Power]) f.SetSubmitted(a.Power, false); // only the old device could have opened that sheet
            guest.LastSeen = now;
            Say(same ? old + " is back." : guest.Name + " plays on for " + old + ".");
        }
    }
    /// <summary>"Bo 2" is what Bo is called when he comes in a second time.</summary>
    private static string Bare(string name) => System.Text.RegularExpressions.Regex.Replace(name, " [2-9]$", "").Trim().ToLowerInvariant();

    private void Hold(string why, int away, float now) { Why = why; Away = away; Back.Clear(); since = now; goesOn = why == "drop" ? now + DropSeconds : -1; }
    /// <summary>The clock was stopped by the host, not by the players.</summary>
    public void HostPaused(float now) => Hold("", -1, now);
    public float WaitLeft(float now) => Why == "drop" ? Math.Max(0, goesOn - now) : -1;

    /// <summary>"Ready to go on" after a pause.</summary>
    public string SetBack(WebGame wg, int p, bool value, float now)
    {
        if (wg.G.Flow.stage != GameFlow.STAGE_PAUSED) return "the clock is not paused";
        if (value) Back.Add(p); else Back.Remove(p);
        return "";
    }
    public string GoOn(WebGame wg, int p, float now)
    {
        if (!MayGoOn(wg, p, now)) return "not yet: wait a little longer for the others";
        Fixer = -1;
        if (wg.G.Flow.stage == GameFlow.STAGE_PAUSED) wg.G.Flow.Resume(now); else wg.G.Flow.ForceNext(now);
        Say("The clock runs again."); return "";
    }

    /// <summary>Runs before the flow's own clock, right after it is known who is here.</summary>
    public bool Tick(WebGame wg, float now)
    {
        var f = wg.G.Flow; bool changed = false; int n = wg.G.Map.powerCount; was ??= new bool[n];
        if (f.phaseSerial != lastSerial) { lastSerial = f.phaseSerial; askedTime.RemoveWhere(x => x.serial != lastSerial); dropped.RemoveWhere(x => x.serial != lastSerial); }
        if (f.stage != lastStage) { lastStage = f.stage; if (f.stage == GameFlow.STAGE_READY || f.stage == GameFlow.STAGE_PAUSED) since = now; if (f.stage != GameFlow.STAGE_PAUSED) { Why = ""; Away = -1; Back.Clear(); } }

        if (Asked != null)
        {
            bool over = Asked.Kind == "board" ? Asked.Serial != f.phaseSerial || Fixer != Asked.Power : !Repair(Asked.Kind) && Asked.Kind != "seat" && (Asked.Serial != f.phaseSerial || f.stage != GameFlow.STAGE_ORDERS && !(Asked.Kind == "time" && f.stage == GameFlow.STAGE_PAUSED));
            if (over) Asked = null;
            else if (Asked.Kind == "seat" && !wg.Players.ContainsKey(Asked.Token) || Asked.Kind == "seat" && f.seatPresent[Asked.Power]) Asked = null;
            else if (now >= Asked.Ends) { Say(Asked.Kind == "seat" ? "Nobody answered, so " + Asked.By + " is not in yet." : Repair(Asked.Kind) ? "Not everybody answered, so the game stays as it is." : "Not everybody answered, so the clock stays as it is."); Asked = null; }
            else { Count(wg, now); changed |= Asked == null; } // somebody who left is no longer waited for
        }

        // one player is correcting the board: no turn runs meanwhile, and nobody waits for ever
        if (Fixer >= 0)
        {
            if (f.seatPresent[Fixer]) fixerGone = -1; else if (fixerGone < 0) fixerGone = now;
            if (fixerGone >= 0 && now - fixerGone >= DropSeconds) { StopFixing(Fixer, now, Name(wg, Fixer) + " is away, so the board stays as it was."); changed = true; }
            else if (f.stage == GameFlow.STAGE_ORDERS) { f.Pause(now); Hold("fix", Fixer, now); lastStage = f.stage; changed = true; }
            else if (f.stage == GameFlow.STAGE_PAUSED && (Why != "fix" || Away != Fixer)) Hold("fix", Fixer, now);
        }

        // a player drops out while the clock runs: it waits for them, unless nobody else is there to be kept waiting
        if (f.stage == GameFlow.STAGE_ORDERS && f.deadline >= 0)
            for (int p = 0; p < n && f.stage == GameFlow.STAGE_ORDERS; p++)
                if (was[p] && !f.seatPresent[p] && Name(wg, p) != "" && !wg.G.Rules.IsOut(wg.G.State, p) && Voters(wg).Count > 0 && dropped.Add((f.phaseSerial, p)))
                { f.Pause(now); Hold("drop", p, now); lastStage = f.stage; Say(Name(wg, p) + " lost the connection. The clock waits a few minutes."); changed = true; }
        for (int p = 0; p < n; p++) was[p] = f.seatPresent[p];

        if (f.stage == GameFlow.STAGE_PAUSED)
        {
            var v = Voters(wg); Back.RemoveWhere(p => !v.Contains(p)); if (Why == "fix") v.Remove(Fixer);
            string go = Why == "drop" && f.seatPresent[Away] ? Name(wg, Away) + " is back. The clock runs again."
                : Why == "drop" && now >= goesOn ? "The clock runs again. " + Name(wg, Away) + " can still come back."
                : v.Count > 0 && v.All(Back.Contains) ? "Everybody is ready. The clock runs again." : "";
            if (go != "") { Fixer = -1; f.Resume(now); lastStage = f.stage; Why = ""; Away = -1; Back.Clear(); Say(go); changed = true; }
        }
        return changed;
    }

    // ---- the same player on another device

    private static string Hash(string s) => Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(s))).ToLowerInvariant();

    /// <summary>`key` proves that somebody knows the player's code; `sheet` is locked with another half of it.</summary>
    public string Keep(string name, string key, string sheet)
    {
        if (key == null || key.Length != 64 || !key.All(char.IsAsciiHexDigit) || sheet != null && sheet.Length > 24000) return "that cannot be kept";
        string l = Hash(key);
        if (!Boxes.TryGetValue(name, out var b)) Boxes[name] = b = new Box { Lock = l };
        b.Lock = l; if (sheet != null) b.Sheet = sheet;
        return "";
    }

    /// <summary>The right code: a new personal token for the new device, the old one stops working. Null for a wrong code.</summary>
    public (string token, string sheet, string name)? Return(WebGame wg, string key, float now)
    {
        string l = Hash(key ?? "");
        var hit = Boxes.FirstOrDefault(b => CryptographicOperations.FixedTimeEquals(Encoding.ASCII.GetBytes(b.Value.Lock), Encoding.ASCII.GetBytes(l)));
        if (hit.Key == null) return null;
        var old = wg.Players.Where(p => p.Value.Name == hit.Key).ToList(); if (old.Count == 0) return null;
        string token = Convert.ToHexString(RandomNumberGenerator.GetBytes(12)).ToLowerInvariant();
        foreach (var o in old) { movedOn.Add(o.Key); wg.Players.Remove(o.Key); }
        wg.Players[token] = new Player { Name = hit.Key, LastSeen = now, JoinOrder = old[0].Value.JoinOrder };
        if (old.Any(o => o.Key == wg.HostToken)) wg.HostToken = token;
        return (token, hit.Value.Sheet, hit.Key);
    }
    public bool Moved(string token) => token != null && movedOn.Contains(token);

    /// <summary>What everyone may see of all this, and what `me` may do.</summary>
    public object View(WebGame wg, int me, string token, float now)
    {
        var f = wg.G.Flow; var v = Voters(wg); var u = Asks(wg); bool asked = Asked != null && u.Contains(me); var a = Asked;
        return new
        {
            asked = Asked == null ? null : new { kind = Asked.Kind, by = Asked.By, power = Asked.Power, seat = Asked.Kind == "seat" ? Name(wg, Asked.Power) : "", same = Asked.Kind == "seat" && Bare(Asked.By) == Bare(Name(wg, Asked.Power)),
                left = Math.Max(0, Asked.Ends - now), yes = u.Count(Asked.Yes.Contains), of = u.Count, answer = asked && !Asked.Yes.Contains(me), mine = token != null && token == Asked.Token || Asked.Kind != "seat" && Asked.Power == me,
                index = a.Index, who = a.Who >= 0 ? Name(wg, a.Who) : "", label = a.Label, changes = a.Changes, board = a.Board },
            repair = MayRepair(wg, me), byHand = !wg.Fog, undo = Before?.Label ?? "", turns = f.stage == GameFlow.STAGE_LOBBY ? null : Turns(wg),
            fixer = Fixer < 0 ? null : new { power = Fixer, name = Name(wg, Fixer), me = Fixer == me },
            paused = f.stage != GameFlow.STAGE_PAUSED ? null : new { why = Why, name = Away >= 0 ? Name(wg, Away) : "", left = WaitLeft(now), ready = v.Count(Back.Contains), of = v.Count, me = Back.Contains(me) },
            waiting = f.stage == GameFlow.STAGE_READY ? v.Where(p => !f.ready[p]).ToArray() : f.stage == GameFlow.STAGE_PAUSED ? v.Where(p => !Back.Contains(p)).ToArray() : Array.Empty<int>(),
            time = MayAskTime(wg, me), pause = MayAskPause(wg, me), goOn = MayGoOn(wg, me, now), moved = Moved(token), newsNo = NewsNo, news = News
        };
    }
}
