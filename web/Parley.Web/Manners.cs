// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using System.Security.Cryptography;
using System.Text;
using Parley.Engine;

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
/// Whoever is away is never asked and never waited for in a vote. Who said no is not told.
/// Call everything with the game locked.
/// </summary>
public sealed class Manners
{
    public const float ExtraSeconds = 300;
    private static float Setting(string name, float v) => float.TryParse(Environment.GetEnvironmentVariable(name), out var a) && a > 0 ? a : v;
    /// <summary>How long a question stays open, and how long the others wait for somebody who does not tap "ready".</summary>
    public static readonly float DropSeconds = Setting("PARLEY_DROP_SECONDS", 180), AskSeconds = Setting("PARLEY_ASK_SECONDS", 90), PausePatience = Setting("PARLEY_PAUSE_PATIENCE", 300), ReadyPatience = Setting("PARLEY_READY_PATIENCE", 120);

    /// <summary>One open question. Kinds: "time", "pause", "seat".</summary>
    public sealed class Question
    {
        public string Kind = "", By = "", Token = "";
        public int Power = -1, Serial;
        public float Ends;
        public readonly HashSet<int> Yes = new();
    }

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
        if (!Voters(wg).Contains(p)) return "you are not asked";
        if (yes) { Asked.Yes.Add(p); Count(wg, now); return ""; }
        var a = Asked; Asked = null;
        Say(p == a.Power && a.Kind != "seat" ? a.By + " took the question back." : a.Kind == "time" ? "No extra time: not everybody agreed." : a.Kind == "pause" ? "No pause: not everybody agreed." : a.By + " was not let in: not everybody agreed.");
        return "";
    }

    private void Count(WebGame wg, float now)
    {
        var a = Asked; var v = Voters(wg); int yes = v.Count(a.Yes.Contains);
        if (v.Count == 0 || (a.Kind == "seat" ? yes * 2 <= v.Count : yes < v.Count)) return;
        Asked = null; var f = wg.G.Flow;
        if (a.Kind == "time") { if (f.Extend(ExtraSeconds)) { extended = f.phaseSerial; Say("Everybody agreed: five more minutes."); } }
        else if (a.Kind == "pause") { f.Pause(now); Hold("asked", -1, now); Say("Everybody agreed: the clock is paused."); }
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
            bool over = Asked.Kind != "seat" && (Asked.Serial != f.phaseSerial || f.stage != GameFlow.STAGE_ORDERS && !(Asked.Kind == "time" && f.stage == GameFlow.STAGE_PAUSED));
            if (over) Asked = null;
            else if (Asked.Kind == "seat" && !wg.Players.ContainsKey(Asked.Token) || Asked.Kind == "seat" && f.seatPresent[Asked.Power]) Asked = null;
            else if (now >= Asked.Ends) { Say(Asked.Kind == "seat" ? "Nobody answered, so " + Asked.By + " is not in yet." : "Not everybody answered, so the clock stays as it is."); Asked = null; }
            else { Count(wg, now); changed |= Asked == null; } // somebody who left is no longer waited for
        }

        // a player drops out while the clock runs: it waits for them, unless nobody else is there to be kept waiting
        if (f.stage == GameFlow.STAGE_ORDERS && f.deadline >= 0)
            for (int p = 0; p < n && f.stage == GameFlow.STAGE_ORDERS; p++)
                if (was[p] && !f.seatPresent[p] && Name(wg, p) != "" && !wg.G.Rules.IsOut(wg.G.State, p) && Voters(wg).Count > 0 && dropped.Add((f.phaseSerial, p)))
                { f.Pause(now); Hold("drop", p, now); lastStage = f.stage; Say(Name(wg, p) + " lost the connection. The clock waits a few minutes."); changed = true; }
        for (int p = 0; p < n; p++) was[p] = f.seatPresent[p];

        if (f.stage == GameFlow.STAGE_PAUSED)
        {
            var v = Voters(wg); Back.RemoveWhere(p => !v.Contains(p));
            string go = Why == "drop" && f.seatPresent[Away] ? Name(wg, Away) + " is back. The clock runs again."
                : Why == "drop" && now >= goesOn ? "The clock runs again. " + Name(wg, Away) + " can still come back."
                : v.Count > 0 && v.All(Back.Contains) ? "Everybody is ready. The clock runs again." : "";
            if (go != "") { f.Resume(now); lastStage = f.stage; Why = ""; Away = -1; Back.Clear(); Say(go); changed = true; }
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
        var f = wg.G.Flow; var v = Voters(wg); bool asked = Asked != null && v.Contains(me);
        return new
        {
            asked = Asked == null ? null : new { kind = Asked.Kind, by = Asked.By, power = Asked.Power, seat = Asked.Kind == "seat" ? Name(wg, Asked.Power) : "", same = Asked.Kind == "seat" && Bare(Asked.By) == Bare(Name(wg, Asked.Power)),
                left = Math.Max(0, Asked.Ends - now), yes = v.Count(Asked.Yes.Contains), of = v.Count, answer = asked && !Asked.Yes.Contains(me), mine = token != null && token == Asked.Token || Asked.Kind != "seat" && Asked.Power == me },
            paused = f.stage != GameFlow.STAGE_PAUSED ? null : new { why = Why, name = Away >= 0 ? Name(wg, Away) : "", left = WaitLeft(now), ready = v.Count(Back.Contains), of = v.Count, me = Back.Contains(me) },
            waiting = f.stage == GameFlow.STAGE_READY ? v.Where(p => !f.ready[p]).ToArray() : f.stage == GameFlow.STAGE_PAUSED ? v.Where(p => !Back.Contains(p)).ToArray() : Array.Empty<int>(),
            time = MayAskTime(wg, me), pause = MayAskPause(wg, me), goOn = MayGoOn(wg, me, now), moved = Moved(token), newsNo = NewsNo, news = News
        };
    }
}
