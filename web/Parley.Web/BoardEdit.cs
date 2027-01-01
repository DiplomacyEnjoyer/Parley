// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using Parley.Engine;
using Parley.Tools;

namespace Parley.Web;

public record EditUnit(int T, int P, int L);

/// <summary>A position as the board editor describes it: date, units, owners, and in Machiavelli what everybody has in the purse.</summary>
public record BoardSpec(int Year, int Season, int Phase, EditUnit[] Units, int[] Owners, int[] Money = null);

/// <summary>
/// Correcting the board by hand: builds a position from what a player edited, checks it, and loads it
/// into the running game (everyone must then press Ready). Who may do that and when: Manners.cs. The server never trusts the page:
/// the position is rebuilt here, written as a game code and read back before anything changes.
/// </summary>
public static class BoardEdit
{
    /// <summary>Turns an edited position into a game code. Returns false with a readable message if it is not a legal setup.</summary>
    public static bool Build(Game g, BoardSpec spec, out string code, out string error)
    {
        code = ""; error = "";
        var map = g.Map;
        if (spec == null) { error = "no board was sent"; return false; }
        bool purse = g.Rules.kind == Ruleset.KIND_PURSE;
        if (map.extended && !purse) { error = "this board cannot be corrected by hand (it uses the '" + map.rulesId + "' rules); go back to an earlier turn instead"; return false; }
        if (spec.Year < 0 || spec.Year > 99999) { error = "the year must be between 0 and 99999"; return false; }
        if (spec.Season < 0 || spec.Season > map.seasonCount) { error = "unknown season"; return false; }
        if (spec.Phase != BoardState.PHASE_MOVE && spec.Phase != BoardState.PHASE_ADJUST) { error = "the date must be an orders phase or a builds phase"; return false; }
        var s = new BoardState(); s.Init(map); g.Rules.Attach(s);
        var old = g.State;
        if (purse)
        {
            // loans, famine, rebellions and the like stay as they are: only what the editor shows changes
            s.CopyFrom(old); s.unitCount = 0; s.disCount = 0; s.winner = -1; s.drawn = false; s.Reindex(map);
            for (int p = 0; p < map.provCount; p++) s.contested[p] = false;
        }
        s.year = spec.Year; s.season = spec.Season; s.phase = spec.Phase;
        foreach (var u in spec.Units ?? Array.Empty<EditUnit>())
        {
            if (u == null || u.P < 0 || u.P >= map.powerCount) { error = "a unit belongs to a power that does not exist"; return false; }
            if (u.T != MapData.ARMY && u.T != MapData.FLEET && !(purse && u.T == MapData.GARRISON)) { error = "a unit must be an army or a fleet"; return false; }
            if (u.L < 0 || u.L >= map.locCount) { error = "a unit is in a place that does not exist"; return false; }
            string place = map.LocName(u.L), kind = u.T == MapData.FLEET ? "fleet" : u.T == MapData.GARRISON ? "garrison" : "army";
            if (!map.CanStand(u.T, u.L)) { error = "a " + kind + " cannot be in " + place + (u.T == MapData.FLEET ? " (fleets need sea or a coast)" : u.T == MapData.GARRISON ? " (garrisons need a walled city)" : " (armies need land)"); return false; }
            int prov = map.locProv[u.L];
            if (s.provUnit[prov] >= 0)
            {
                int o = s.provUnit[prov];
                error = "two units are in " + map.provName[prov] + " (" + map.powerName[s.unitPower[o]] + " and " + map.powerName[u.P] + "); only one unit fits in a province";
                return false;
            }
            int n = s.AddUnit(map, u.T, u.P, u.L);
            if (n < 0) { error = "a " + kind + " cannot be placed in " + place; return false; }
            int same = purse ? old.provUnit[prov] : -1; // the same unit as before keeps its class (militia, elite ...)
            if (same >= 0 && old.unitPower[same] == u.P && old.unitType[same] == u.T) s.unitFlag[n] = old.unitFlag[same];
        }
        for (int p = 0; p < map.provCount; p++)
        {
            int o = spec.Owners != null && p < spec.Owners.Length ? spec.Owners[p] : -1;
            if (!map.provSc[p] && !purse) continue;
            if (o < -1 || o >= map.powerCount) { error = "the owner of " + map.provName[p] + " is not a power in this game"; return false; }
            s.owner[p] = o;
        }
        if (purse)
        {
            for (int p = 0; p < map.powerCount; p++)
            {
                if (!g.Rules.Playable(p)) continue;
                int money = spec.Money != null && p < spec.Money.Length ? spec.Money[p] : g.Purse.Treasury(s, p);
                if (money < 0 || money > 9999) { error = "the money of " + map.powerName[p] + " must be between 0 and 9999"; return false; }
                g.Purse.SetTreasury(s, p, money);
                if (g.Rules.IsOut(s, p) && (s.CountUnits(p) > 0 || s.owner.Contains(p))) g.Purse.Revive(s, p); // somebody put out by mistake is in the game again
            }
            g.Purse.UpdateControl(s); // whoever stands in a province holds it
        }
        string c = g.Codec.EncodeState(s);
        // read it back: whatever the engine would refuse later is refused now
        var check = new BoardState(); check.Init(map); g.Rules.Attach(check);
        if (!g.Codec.DecodeState(c, check)) { error = g.Codec.error; return false; }
        code = c;
        return true;
    }

    /// <summary>
    /// Loads a game code into the running game. The game comes back waiting for everyone to press
    /// Ready; seats stay as they are. Returns the plain-language list of what changed.
    /// </summary>
    public static bool Load(Game g, string code, float now, out string summary, out string error)
    {
        summary = ""; error = "";
        code = (code ?? "").Trim();
        if (code.Length == 0) { error = "no game code was given"; return false; }
        var f = g.Flow;
        if (!Changes(g, code, out string list, out error)) return false;
        f.readyAfterLoad = true;
        bool ok;
        try { ok = f.Correct(code, now); }
        finally { f.readyAfterLoad = false; }
        if (!ok) { error = f.error; return false; }
        summary = list;
        return true;
    }

    /// <summary>In plain words, what a game code would change on the board as it is now. Changes nothing.</summary>
    public static bool Changes(Game g, string code, out string summary, out string error)
    {
        summary = ""; error = "";
        var after = new BoardState(); after.Init(g.Map); g.Rules.Attach(after);
        if (!g.Codec.DecodeState(code, after)) { error = g.Codec.error; return false; }
        summary = g.Diff.Summary(g.State, after);
        if (g.Rules.kind != Ruleset.KIND_PURSE) return true;
        string money = "";
        for (int p = 0; p < g.Map.powerCount; p++)
            if (g.Purse.Treasury(g.State, p) != g.Purse.Treasury(after, p)) money += $"\n  {g.Map.powerName[p]}: {g.Purse.Treasury(g.State, p)} -> {g.Purse.Treasury(after, p)} ducats";
        summary = summary.Replace("Supply centres:", "Owners:");
        if (money != "") summary = (summary.StartsWith("No change") ? "" : summary + "\n") + "Money:" + money;
        return true;
    }
}
