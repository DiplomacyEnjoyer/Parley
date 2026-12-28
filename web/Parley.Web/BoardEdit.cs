// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using Parley.Engine;
using Parley.Tools;

namespace Parley.Web;

public record EditUnit(int T, int P, int L);

/// <summary>A position as the board editor describes it: date, units and supply-centre owners.</summary>
public record BoardSpec(int Year, int Season, int Phase, EditUnit[] Units, int[] Owners);

/// <summary>
/// "Agreed board setup": builds a position from what the host edited, checks it, and loads it
/// into the running game (everyone must then press Ready). The server never trusts the page:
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
        if (map.extended) { error = "the board editor only works for the standard rules (this map uses the '" + map.rulesId + "' rules); load a game code instead"; return false; }
        if (spec.Year < 0 || spec.Year > 99999) { error = "the year must be between 0 and 99999"; return false; }
        if (spec.Season < 0 || spec.Season > map.seasonCount) { error = "unknown season"; return false; }
        if (spec.Phase != BoardState.PHASE_MOVE && spec.Phase != BoardState.PHASE_ADJUST) { error = "the date must be an orders phase or a builds phase"; return false; }
        var s = new BoardState(); s.Init(map); g.Rules.Attach(s);
        s.year = spec.Year; s.season = spec.Season; s.phase = spec.Phase;
        foreach (var u in spec.Units ?? Array.Empty<EditUnit>())
        {
            if (u == null || u.P < 0 || u.P >= map.powerCount) { error = "a unit belongs to a power that does not exist"; return false; }
            if (u.T != MapData.ARMY && u.T != MapData.FLEET) { error = "a unit must be an army or a fleet"; return false; }
            if (u.L < 0 || u.L >= map.locCount) { error = "a unit is in a place that does not exist"; return false; }
            string place = map.LocName(u.L), kind = u.T == MapData.FLEET ? "fleet" : "army";
            if (!map.CanStand(u.T, u.L)) { error = "a " + kind + " cannot be in " + place + (u.T == MapData.FLEET ? " (fleets need sea or a coast)" : " (armies need land)"); return false; }
            int prov = map.locProv[u.L];
            if (s.provUnit[prov] >= 0)
            {
                int o = s.provUnit[prov];
                error = "two units are in " + map.provName[prov] + " (" + map.powerName[s.unitPower[o]] + " and " + map.powerName[u.P] + "); only one unit fits in a province";
                return false;
            }
            if (s.AddUnit(map, u.T, u.P, u.L) < 0) { error = "a " + kind + " cannot be placed in " + place; return false; }
        }
        for (int p = 0; p < map.provCount; p++)
        {
            int o = spec.Owners != null && p < spec.Owners.Length ? spec.Owners[p] : -1;
            if (!map.provSc[p]) continue;
            if (o < -1 || o >= map.powerCount) { error = "the owner of " + map.provName[p] + " is not a power in this game"; return false; }
            s.owner[p] = o;
        }
        string c = g.Codec.EncodeState(s);
        // read it back: whatever the engine would refuse later is refused now
        var check = new BoardState(); check.Init(map);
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
        g.Diff.Hold(f.state);
        f.readyAfterLoad = true;
        bool ok;
        try { ok = f.LoadCode(code, now); }
        finally { f.readyAfterLoad = false; }
        if (!ok) { error = f.error; return false; }
        summary = g.Diff.SummaryFromHeld(f.state);
        return true;
    }
}
