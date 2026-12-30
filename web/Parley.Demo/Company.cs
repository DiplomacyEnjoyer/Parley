// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The simulated players of the demo, at the board: they seal legal orders after a while, open them, say
// that they are ready and answer yes to what is asked. How they stand and walk is in wwwroot/demo/company.js.
using Parley.Engine;
using Parley.Tools;
using Parley.Web;

namespace Parley.Demo;

public sealed class Company
{
    private sealed class Mate { public string Name; public string Token; public int Power; public bool Gone; public SealedDevice Hand; public int Serial = -1; public float Due; public float ReadyAt = -1, YesAt = -1; public int Asked = -1; }
    private readonly Dictionary<string, List<Mate>> tables = new();
    private readonly Random rng = new();
    private readonly Lobby lobby;
    public Company(Lobby lobby) { this.lobby = lobby; }

    public string Seat(string game, string who)
    {
        if (!lobby.Games.TryGetValue(game, out var wg)) return "no such game";
        var table = tables[game] = new List<Mate>();
        foreach (var one in who.Split(','))
        {
            var p = one.Split('|'); int power = Array.IndexOf(wg.G.Map.powerId, p[1]);
            if (power < 0 || wg.G.History.seatName[power] != "") continue;
            string token = "demo-" + p[1]; wg.Players[token] = new Player { Name = p[0], LastSeen = lobby.Now, JoinOrder = wg.Players.Count };
            if (wg.G.Flow.ClaimSeat(power, p[0])) table.Add(new Mate { Name = p[0], Token = token, Power = power, Hand = new SealedDevice(wg.G, power) });
        }
        return string.Join(",", table.Select(m => m.Token));
    }

    public void Drop(string game, string name, bool gone)
    {
        if (!tables.TryGetValue(game, out var table) || table.Find(m => m.Name == name) is not { } m) return;
        m.Gone = gone; if (gone && lobby.Games.TryGetValue(game, out var wg)) wg.Players[m.Token].LastSeen = -1e6f; // as if his headset had died a while ago
    }

    public void Ask(string game, string name, string kind)
    {
        if (tables.TryGetValue(game, out var table) && table.Find(m => m.Name == name) is { } m && lobby.Games.TryGetValue(game, out var wg)) wg.Manners.Ask(wg, kind, m.Power, lobby.Now);
    }

    public void Act(WebGame wg)
    {
        if (!tables.TryGetValue(wg.Id, out var table)) return;
        var f = wg.G.Flow; float now = lobby.Now;
        foreach (var m in table)
        {
            if (m.Gone || !wg.Players.TryGetValue(m.Token, out var me)) continue;
            me.LastSeen = now;
            if (f.stage == GameFlow.STAGE_ORDERS && f.NeedsSeal(m.Power) && !f.submitted[m.Power])
            {
                if (m.Serial != f.phaseSerial) { m.Serial = f.phaseSerial; m.Due = now + 3 + rng.Next(14); m.Hand.Sheet = ""; }
                else if (now >= m.Due) { m.Hand.Sheet = Orders(wg.G, m.Power); m.Hand.SubmitOn(); }
            }
            m.Hand.React();
            if (f.stage == GameFlow.STAGE_READY && !f.ready[m.Power]) { if (m.ReadyAt < 0) m.ReadyAt = now + 1 + rng.Next(5); else if (now >= m.ReadyAt) f.SetReady(m.Power, true); } else m.ReadyAt = -1;
            var q = wg.Manners.Asked;
            if (q != null && !q.Yes.Contains(m.Power)) { if (m.Asked != q.Serial || m.YesAt < 0) { m.Asked = q.Serial; m.YesAt = now + 2 + rng.Next(4); } else if (now >= m.YesAt) { wg.Manners.Answer(wg, m.Power, true, now); m.YesAt = -1; } } else m.YesAt = -1;
            if (wg.Manners.Why != "" && !wg.Manners.Back.Contains(m.Power) && rng.Next(4) == 0) wg.Manners.SetBack(wg, m.Power, true, now);
        }
        lobby.Tick(wg);
    }

    private string Orders(Game g, int power) => g.Map.rulesId == "purse" ? PurseSim.Sheet(g, power, rng, new PurseSim.Report()) : new Bot(g, rng, true).Choose(power);
}
