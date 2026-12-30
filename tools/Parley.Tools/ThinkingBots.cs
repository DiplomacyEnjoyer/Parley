// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using Parley.Engine;

namespace Parley.Tools;

/// <summary>How a table of computer players behaves towards each other.</summary>
public sealed class BotStyle
{
    public string Name = "";
    /// <summary>How much every power minds another power coming close to victory.</summary>
    public double LeaderFear;
    /// <summary>True: neighbours pair up as allies for some years at a time.</summary>
    public bool Alliances;
    /// <summary>
    /// True: everybody fights one neighbour at a time, usually the biggest one nearby, and
    /// keeps the peace with the rest, except that nobody keeps the peace with a power that is
    /// close to winning. The nearest thing here to a table that talks.
    /// </summary>
    public bool OneWar;
    /// <summary>
    /// True (with OneWar): as soon as somebody is clearly ahead, everybody else stops fighting
    /// each other and turns on the leader, until it is no longer ahead.
    /// </summary>
    public bool StopTheLeader;

    /// <summary>
    /// The four tables every map is tested with. A verdict that holds at all of them does
    /// not depend on one guess about how people treat each other.
    /// </summary>
    public static readonly BotStyle[] All =
    {
        new BotStyle { Name = "selfish", LeaderFear = 0.2 },
        new BotStyle { Name = "watchful", LeaderFear = 1.0 },
        new BotStyle { Name = "allied", LeaderFear = 1.0, Alliances = true },
        new BotStyle { Name = "diplomatic", LeaderFear = 1.0, OneWar = true },
    };

    /// <summary>A fifth table, only run when asked for: how much of a map's unevenness is left when people hold down the leader?</summary>
    public static readonly BotStyle United = new() { Name = "united", LeaderFear = 1.0, OneWar = true, StopTheLeader = true };
}

/// <summary>
/// Computer players that look ahead, for judging maps (not opponents for people; see
/// <see cref="Bot"/> for the quick ones that only exercise the rules).
///
/// Every movement phase each power thinks of a handful of complete order sets, and the
/// whole table then plays the turn against itself a number of times on the real referee.
/// Orders that would have done better than what was played are used more often (regret
/// matching), so a power settles on orders that hold up against what the others are
/// likely to do. The weights below are the same on every map. They were chosen only by how
/// well the player does against quick bots (docs/map-balance.md). They must not be adjusted
/// to make a map's result look like real results: that comparison is the only check on the
/// method.
/// </summary>
public sealed class ThinkingTable
{
    private const double STEP = 0.28;      // a centre one step farther away is worth this share of a nearer one
    private const int CROSSING = 3;        // an army crossing one sea counts as this many steps
    private const double FRIEND_CARE = 0.8; // how much a friend's centre counts against one of one's own
    private const double TOO_BIG = 0.65;   // this close to victory (as a share of the target) nobody is a friend any more

    private readonly Game g;
    private readonly MapData map;
    private readonly BoardState s;
    private readonly Random rng;
    private readonly BotStyle style;
    private readonly int plans, rounds, np, nl, nw;
    private readonly Distances dist;
    private readonly Adjudicator adj;
    private readonly BoardState trial;
    private readonly int[] centres;
    private readonly bool[,] friends;
    private readonly int[] ally, target;
    private readonly double[][] worth;     // per power: what each centre is worth to go for
    private readonly double[][][] pull;    // per power, unit type, loc: closeness to worthwhile centres
    private readonly int[] count;          // per province * power: units that can reach it
    private readonly double[] held, value;

    /// <summary>If set: this many powers, the last ones, are played by the quick <see cref="Bot"/> instead (to measure the difference).</summary>
    public int QuickPowers;
    private readonly Bot quick;

    /// <summary>Steps between places for each unit type. Shared by all games on a map.</summary>
    public sealed class Distances
    {
        public readonly int[] Centres;
        public readonly double[][][] Near; // unit type, loc, centre number: STEP to the power of the distance

        public Distances(MapData map)
        {
            Centres = Enumerable.Range(0, map.provCount).Where(p => map.provSc[p]).ToArray();
            Near = new double[2][][];
            for (int t = 0; t < 2; t++)
            {
                Near[t] = new double[map.locCount][];
                for (int l = 0; l < map.locCount; l++)
                {
                    var d = From(map, t, l);
                    Near[t][l] = Centres.Select(c =>
                    {
                        int best = d[c];
                        for (int i = 0; i < map.provCoastCount[c]; i++) best = Math.Min(best, d[map.provCoastStart[c] + i]);
                        return best >= 1000 ? 0 : Math.Pow(STEP, best);
                    }).ToArray();
                }
            }
        }

        private static int[] From(MapData map, int type, int start)
        {
            var d = new int[map.locCount];
            Array.Fill(d, 1000);
            if (!map.CanStand(type, start)) return d;
            d[start] = 0;
            var q = new PriorityQueue<int, int>();
            q.Enqueue(start, 0);
            while (q.TryDequeue(out int l, out int dl))
            {
                if (dl > d[l]) continue;
                void Step(int to, int cost) { if (dl + cost < d[to]) { d[to] = dl + cost; q.Enqueue(to, dl + cost); } }
                if (type == MapData.FLEET)
                {
                    for (int i = 0; i < map.fleetCount[l]; i++) Step(map.fleetAdj[map.fleetStart[l] + i], 1);
                    continue;
                }
                for (int i = 0; i < map.armyCount[l]; i++) Step(map.armyAdj[map.armyStart[l] + i], 1);
                for (int i = 0; i < map.seaCount[l]; i++)
                {
                    int sea = map.seaAdj[map.seaStart[l] + i];
                    if (map.provType[sea] != MapData.SEA) continue;
                    for (int j = 0; j < map.seaCount[sea]; j++)
                    {
                        int shore = map.seaAdj[map.seaStart[sea] + j];
                        if (map.provType[shore] == MapData.COAST) Step(shore, CROSSING);
                    }
                }
            }
            return d;
        }
    }

    /// <summary>One power's orders for one movement phase; only the entries of its own units are used.</summary>
    private sealed class Plan
    {
        public int[] Type, A, B;
        public bool[] Via;
    }

    public ThinkingTable(Game game, Random random, BotStyle botStyle, Distances distances, int plansPerPower = 10, int roundsOfThought = 12)
    {
        g = game; map = g.Map; s = g.State; rng = random; style = botStyle; dist = distances;
        plans = plansPerPower; rounds = roundsOfThought;
        np = map.provCount; nl = map.locCount; nw = map.powerCount;
        adj = new Adjudicator(); adj.Init(map);
        trial = new BoardState(); trial.Init(map);
        centres = dist.Centres;
        friends = new bool[nw, nw];
        ally = new int[nw]; Array.Fill(ally, -1);
        target = new int[nw]; Array.Fill(target, -1);
        worth = new double[nw][]; pull = new double[nw][][];
        for (int p = 0; p < nw; p++) { worth[p] = new double[centres.Length]; pull[p] = new[] { new double[nl], new double[nl] }; }
        count = new int[np * nw];
        held = new double[nw]; value = new double[nw];
        quick = new Bot(game, random, true);
    }

    /// <summary>Plays the current phase for every power and resolves it.</summary>
    public void PlayPhase()
    {
        if (s.phase == BoardState.PHASE_MOVE && s.season == 0)
        {
            if (style.Alliances) RenewAlliances();
            if (style.OneWar) RenewWars();
        }
        Survey();
        adj.ClearOrders();
        if (s.phase == BoardState.PHASE_MOVE) ThinkMoves();
        else if (s.phase == BoardState.PHASE_RETREAT) ThinkRetreats();
        else ThinkAdjustments();
        for (int w = nw - QuickPowers; w < nw; w++)
        {
            // the quick bot's sheet replaces whatever was thought up for this power
            for (int u = 0; u < s.unitCount; u++) if (s.phase == BoardState.PHASE_MOVE && s.unitPower[u] == w) adj.SetHold(u);
            for (int d = 0; d < s.disCount; d++) if (s.phase == BoardState.PHASE_RETREAT && s.disPower[d] == w) adj.SetRetreat(d, -1);
            for (int i = 0; i < adj.adjCount; i++) if (adj.adjPower[i] == w) adj.adjKind[i] = Adjudicator.ADJ_WAIVE;
            if (!g.Codec.DecodeOrders(quick.Choose(w), s, adj, w)) throw new InvalidOperationException(g.Codec.error);
        }
        adj.Resolve(s);
    }

    // =====================================================================
    // Looking at the board
    // =====================================================================

    private void CountReach(BoardState b)
    {
        Array.Clear(count);
        for (int u = 0; u < b.unitCount; u++)
        {
            int w = b.unitPower[u], l = b.unitLoc[u];
            if (b.unitType[u] == MapData.ARMY)
                for (int i = 0; i < map.armyCount[l]; i++) count[map.armyAdj[map.armyStart[l] + i] * nw + w]++;
            else
            {
                int last = -1; // two coasts of one province count once (they are listed together)
                for (int i = 0; i < map.fleetCount[l]; i++)
                {
                    int p = map.locProv[map.fleetAdj[map.fleetStart[l] + i]];
                    if (p != last) count[p * nw + w]++;
                    last = p;
                }
            }
        }
    }

    // The strongest single other power's reach into a province.
    private int Threat(int p, int me)
    {
        int best = 0;
        for (int w = 0; w < nw; w++) if (w != me && !friends[me, w] && count[p * nw + w] > best) best = count[p * nw + w];
        return best;
    }

    private void Survey()
    {
        CountReach(s);
        for (int w = 0; w < nw; w++)
        {
            for (int c = 0; c < centres.Length; c++)
            {
                int p = centres[c]; int o = s.owner[p]; int occ = s.provUnit[p];
                bool enemyThere = occ >= 0 && s.unitPower[occ] != w;
                if (o == w) worth[w][c] = enemyThere ? 1.2 : (Threat(p, w) > 0 ? 0.35 : 0.05);
                else if (o >= 0 && friends[w, o]) worth[w][c] = 0.05;
                else if (occ >= 0 && s.unitPower[occ] == w) worth[w][c] = 0.6; // already standing on it
                else worth[w][c] = (o < 0 ? 1.2 : 1.0) / (1 + 0.25 * Math.Max(0, Threat(p, w) + (enemyThere ? 1 : 0) - count[p * nw + w]));
            }
            for (int t = 0; t < 2; t++)
                for (int l = 0; l < nl; l++)
                {
                    double v = 0; var near = dist.Near[t][l];
                    for (int c = 0; c < near.Length; c++) v += near[c] * worth[w][c];
                    pull[w][t][l] = v;
                }
        }
    }

    /// <summary>How good a position is for each power, in centres. Fills <see cref="value"/>.</summary>
    private void Judge(BoardState b, bool captured)
    {
        CountReach(b);
        for (int w = 0; w < nw; w++) { held[w] = 0; value[w] = 0; }
        foreach (int p in centres)
        {
            int occ = b.provUnit[p]; int on = occ >= 0 ? b.unitPower[occ] : -1;
            int o = b.owner[p];
            if (captured && on >= 0) o = on;
            if (o >= 0)
            {
                double v = 1;
                if (on >= 0 && on != o) v = 0.3;
                else if (Threat(p, o) > count[p * nw + o] + (on == o ? 1 : 0)) v = 0.65;
                held[o] += v;
            }
            if (on >= 0 && on != o) held[on] += 0.7;
            for (int w = 0; w < nw; w++)
            {
                int mine = count[p * nw + w];
                if (mine == 0 || o == w || on == w || (o >= 0 && friends[w, o])) continue;
                int against = Threat(p, w) + (on >= 0 && on != w ? 1 : 0);
                value[w] += mine > against ? 0.3 : (mine == against ? 0.1 : 0);
            }
        }
        for (int u = 0; u < b.unitCount; u++) value[b.unitPower[u]] += 0.3 + 0.12 * pull[b.unitPower[u]][b.unitType[u]][b.unitLoc[u]];
        if (b.phase == BoardState.PHASE_RETREAT) for (int d = 0; d < b.disCount; d++) value[b.disPower[d]] += 0.1;
        double alarm = 0;
        double target = map.victoryCenters;
        for (int w = 0; w < nw; w++) alarm += Alarm(held[w] / target);
        for (int w = 0; w < nw; w++)
        {
            value[w] += held[w] - style.LeaderFear * (alarm - Alarm(held[w] / target));
            if (held[w] >= target - 0.5) value[w] += 10;
        }
    }

    private static double Alarm(double share) { double x = share - 0.4; return x <= 0 ? 0 : 20 * x * x; }

    private double Gain(int w)
    {
        double v = value[w];
        for (int o = 0; o < nw; o++) if (friends[w, o]) v += FRIEND_CARE * held[o];
        return v;
    }

    // =====================================================================
    // Alliances
    // =====================================================================

    // Neighbours pair up at random. A pair stays together for four years on average, and
    // ends at once when either gets close to winning.
    private void RenewAlliances()
    {
        var size = Enumerable.Range(0, nw).Select(w => s.CountCenters(w)).ToArray();
        for (int w = 0; w < nw; w++)
        {
            int a = ally[w];
            if (a < w) continue;
            if (size[w] == 0 || size[a] == 0 || Math.Max(size[w], size[a]) > TOO_BIG * map.victoryCenters || rng.Next(4) == 0) { ally[w] = -1; ally[a] = -1; }
        }
        CountReach(s);
        foreach (int w in Enumerable.Range(0, nw).OrderBy(_ => rng.Next()).ToList())
        {
            if (ally[w] >= 0 || size[w] == 0 || size[w] > TOO_BIG * map.victoryCenters) continue;
            var near = Enumerable.Range(0, nw).Where(o => o != w && ally[o] < 0 && size[o] > 0 && size[o] <= TOO_BIG * map.victoryCenters)
                .Select(o => (o, d: Closeness(w, o) * (0.3 + rng.NextDouble()))).Where(x => x.d > 0).OrderByDescending(x => x.d).ToList();
            if (near.Count == 0) continue;
            ally[w] = near[0].o; ally[near[0].o] = w;
        }
        for (int a = 0; a < nw; a++) for (int b = 0; b < nw; b++) friends[a, b] = ally[a] == b;
    }

    // Everybody picks the neighbour to fight: near and big ones first, with a good deal of
    // chance. A war lasts two and a half years on average. Everybody else is left in peace.
    private void RenewWars()
    {
        var size = Enumerable.Range(0, nw).Select(w => s.CountCenters(w)).ToArray();
        for (int w = 0; w < nw; w++)
        {
            if (target[w] >= 0 && size[target[w]] > 0 && rng.Next(5) < 3) continue;
            target[w] = -1; double most = 0;
            for (int o = 0; o < nw; o++)
            {
                if (o == w || size[o] == 0) continue;
                double v = Closeness(w, o) * (0.3 + rng.NextDouble());
                if (v > most) { most = v; target[w] = o; }
            }
        }
        for (int a = 0; a < nw; a++)
            for (int b = 0; b < nw; b++)
                friends[a, b] = a != b && target[a] != b && target[b] != a && Math.Max(size[a], size[b]) <= TOO_BIG * map.victoryCenters;
        if (!style.StopTheLeader) return;
        int leader = Array.IndexOf(size, size.Max());
        double rest = size.Where((c, w) => w != leader && c > 0).DefaultIfEmpty(0).Max();
        // clearly ahead: a third of the way to winning, and at least two centres more than anybody else
        if (size[leader] < map.victoryCenters / 3.0 || size[leader] < rest + 2) return;
        for (int a = 0; a < nw; a++)
            for (int b = 0; b < nw; b++)
                friends[a, b] = a != b && a != leader && b != leader;
    }

    // How near this power's units are to another one's centres. Counts every centre, so big powers seem nearer.
    private double Closeness(int w, int o)
    {
        double v = 0;
        for (int u = 0; u < s.unitCount; u++)
        {
            if (s.unitPower[u] != w) continue;
            var near = dist.Near[s.unitType[u]][s.unitLoc[u]];
            for (int c = 0; c < near.Length; c++) if (s.owner[centres[c]] == o) v += near[c];
        }
        return v;
    }

    // =====================================================================
    // Movement
    // =====================================================================

    private void ThinkMoves()
    {
        var active = Enumerable.Range(0, nw).Where(w => s.CountUnits(w) > 0).ToArray();
        var units = active.Select(w => Enumerable.Range(0, s.unitCount).Where(u => s.unitPower[u] == w).ToArray()).ToArray();
        // plans are made with the reach counts of the real position
        CountReach(s);
        var plan = active.Select((w, i) => Enumerable.Range(0, plans).Select(k => MakePlan(w, units[i], k)).ToArray()).ToArray();
        var regret = active.Select(_ => new double[plans]).ToArray();
        var used = active.Select(_ => new double[plans]).ToArray();
        var pick = new int[active.Length];
        var gain = new double[plans];
        bool capture = map.seasonCapture[s.season];
        for (int r = 0; r < rounds; r++)
        {
            for (int i = 0; i < active.Length; i++)
            {
                var mix = Mix(regret[i]);
                for (int k = 0; k < plans; k++) used[i][k] += (r + 1) * mix[k]; // later rounds count more
                pick[i] = Draw(mix);
                Enter(plan[i][pick[i]], units[i]);
            }
            for (int i = 0; i < active.Length; i++)
            {
                for (int k = 0; k < plans; k++)
                {
                    Enter(plan[i][k], units[i]);
                    trial.CopyFrom(s);
                    adj.Resolve(trial);
                    Judge(trial, capture);
                    gain[k] = Gain(active[i]);
                }
                for (int k = 0; k < plans; k++) regret[i][k] += gain[k] - gain[pick[i]];
                Enter(plan[i][pick[i]], units[i]);
            }
        }
        for (int i = 0; i < active.Length; i++)
        {
            double total = used[i].Sum();
            Enter(plan[i][Draw(used[i].Select(x => x / total).ToArray())], units[i]);
        }
    }

    private void Enter(Plan p, int[] units)
    {
        for (int i = 0; i < units.Length; i++)
        {
            int u = units[i];
            adj.oType[u] = p.Type[i]; adj.oA[u] = p.A[i]; adj.oB[u] = p.B[i]; adj.oVia[u] = p.Via[i];
        }
    }

    private double[] Mix(double[] regret)
    {
        double sum = regret.Sum(x => Math.Max(0, x));
        return regret.Select(x => sum <= 0 ? 1.0 / regret.Length : Math.Max(0, x) / sum).ToArray();
    }

    private int Draw(double[] mix)
    {
        double x = rng.NextDouble();
        for (int k = 0; k < mix.Length; k++) { x -= mix[k]; if (x < 0) return k; }
        return Array.IndexOf(mix, mix.Max());
    }

    /// <summary>
    /// One sensible, partly random set of orders: units head for worthwhile centres, help
    /// each other into contested ones, and armies cross water on their own power's fleets.
    /// Plan 0 is the least random; the last plan mostly stays and defends.
    /// </summary>
    private Plan MakePlan(int w, int[] units, int k)
    {
        int n = units.Length;
        var plan = new Plan { Type = new int[n], A = new int[n], B = new int[n], Via = new bool[n] };
        Array.Fill(plan.A, -1); Array.Fill(plan.B, -1);
        var going = new Dictionary<int, int>(); // province -> index of my unit that will be there
        var set = new bool[n];
        double noise = k == 0 ? 0.05 : 0.15 + 0.6 * k / plans;
        bool careful = k == plans - 1;
        var typePull = pull[w];

        void Go(int i, int loc, bool via) { plan.Type[i] = Adjudicator.MOVE; plan.A[i] = loc; plan.Via[i] = via; going[map.locProv[loc]] = i; set[i] = true; }

        if (k % 2 == 1 || k == 0) TryCrossings(w, units, plan, going, set, noise);

        for (int pass = 0; pass < 2; pass++)
            foreach (int i in Enumerable.Range(0, n).OrderBy(_ => rng.Next()).ToList())
            {
                if (set[i]) continue;
                int u = units[i], t = s.unitType[u], here = s.unitLoc[u], hp = map.locProv[here];
                double best = Score(w, t, here, hp, noise) + (careful ? 0.8 : 0);
                if (going.ContainsKey(hp)) best = -1; // a friend is coming here
                int to = -1;
                bool army = t == MapData.ARMY;
                int c = army ? map.armyCount[hp] : map.fleetCount[here];
                bool waits = false;
                for (int j = 0; j < c; j++)
                {
                    int loc = army ? map.armyAdj[map.armyStart[hp] + j] : map.fleetAdj[map.fleetStart[here] + j];
                    int p = map.locProv[loc];
                    double v = Score(w, t, loc, p, noise);
                    if (v <= best) continue;
                    int occ = s.provUnit[p];
                    bool mine = occ >= 0 && s.unitPower[occ] == w;
                    if (mine && !set[Array.IndexOf(units, occ)]) { if (pass == 0) { waits = true; best = v; to = loc; } continue; }
                    best = v; to = loc; waits = false;
                }
                if (waits) continue; // a friend stands there and has not decided yet: come back later
                int tp = to < 0 ? hp : map.locProv[to];
                if (to >= 0 && going.TryGetValue(tp, out int friend))
                {
                    if (NeedsHelp(w, tp) && plan.Type[friend] != Adjudicator.CONVOY) Help(w, plan, units, i, friend, tp);
                    else to = -1;
                    if (to >= 0) { set[i] = true; going.TryAdd(hp, i); continue; }
                }
                if (to >= 0) { Go(i, to, false); continue; }
                // staying: help a neighbour if one can use it
                set[i] = true; going.TryAdd(hp, i);
                if (rng.NextDouble() < 0.8) HelpSomebody(w, plan, units, i, going);
            }
        // whoever is still undecided stays, and late helpers join attacks that were chosen after them
        for (int i = 0; i < n; i++)
            if (plan.Type[i] == Adjudicator.HOLD && rng.NextDouble() < 0.8) HelpSomebody(w, plan, units, i, going);
        return plan;
    }

    private double Score(int w, int type, int loc, int p, double noise)
    {
        double v = pull[w][type][loc];
        bool fall = map.seasonCapture[s.season];
        if (map.provSc[p])
        {
            int occ = s.provUnit[p];
            if (s.owner[p] != w && !(s.owner[p] >= 0 && friends[w, s.owner[p]])) v += fall ? 1.0 : 0.4;
            else if (s.owner[p] == w && Threat(p, w) > 0) v += 0.4;
            if (occ >= 0 && s.unitPower[occ] != w) v -= 0.3;
        }
        int there = s.provUnit[p];
        if (there >= 0 && friends[w, s.unitPower[there]]) v -= 1.0;
        return v * (1 + noise * (rng.NextDouble() * 2 - 1)) + noise * rng.NextDouble() * 0.5;
    }

    private bool NeedsHelp(int w, int p)
    {
        int occ = s.provUnit[p];
        return (occ >= 0 && s.unitPower[occ] != w) || Threat(p, w) > 0;
    }

    private bool CanReach(int u, int p)
    {
        if (s.unitType[u] == MapData.ARMY) return map.ArmyAdjacent(s.unitLoc[u], p);
        return map.FleetCanReachProv(s.unitLoc[u], p);
    }

    private void Help(int w, Plan plan, int[] units, int i, int friend, int p)
    {
        int from = map.locProv[s.unitLoc[units[friend]]];
        if (plan.Type[friend] == Adjudicator.MOVE) { plan.Type[i] = Adjudicator.SUPPORT_MOVE; plan.A[i] = from; plan.B[i] = plan.A[friend]; }
        else { plan.Type[i] = Adjudicator.SUPPORT_HOLD; plan.A[i] = from; plan.B[i] = -1; }
        plan.Via[i] = false;
    }

    private void HelpSomebody(int w, Plan plan, int[] units, int i, Dictionary<int, int> going)
    {
        int best = -1; double most = 0;
        foreach (var (p, friend) in going)
        {
            if (friend == i || !CanReach(units[i], p) || !NeedsHelp(w, p)) continue;
            double v = (map.provSc[p] ? 1 : 0.2) + rng.NextDouble();
            if (plan.Type[friend] == Adjudicator.MOVE) v += 0.5;
            if (v > most) { most = v; best = p; }
        }
        if (best >= 0) Help(w, plan, units, i, going[best], best);
    }

    // Armies carried by one or more of the power's own fleets.
    private void TryCrossings(int w, int[] units, Plan plan, Dictionary<int, int> going, bool[] set, double noise)
    {
        foreach (int i in Enumerable.Range(0, units.Length).OrderBy(_ => rng.Next()).ToList())
        {
            int u = units[i];
            if (set[i] || s.unitType[u] != MapData.ARMY || map.provType[s.unitLoc[u]] != MapData.COAST) continue;
            int src = s.unitLoc[u];
            var cameFrom = new Dictionary<int, int>(); // sea -> index of the fleet before it (-1: first)
            var queue = new Queue<int>();
            void Look(int from, int prev)
            {
                for (int j = 0; j < map.seaCount[from]; j++)
                {
                    int sea = map.seaAdj[map.seaStart[from] + j];
                    if (map.provType[sea] != MapData.SEA || cameFrom.ContainsKey(sea)) continue;
                    int f = s.provUnit[sea];
                    if (f < 0 || s.unitPower[f] != w || set[Array.IndexOf(units, f)]) continue;
                    cameFrom[sea] = prev; queue.Enqueue(sea);
                }
            }
            Look(src, -1);
            double best = Score(w, MapData.ARMY, src, src, noise); int to = -1, last = -1;
            for (int j = 0; j < map.armyCount[src]; j++) best = Math.Max(best, Score(w, MapData.ARMY, map.armyAdj[map.armyStart[src] + j], map.armyAdj[map.armyStart[src] + j], noise));
            best += 0.1; // a crossing ties up a fleet
            while (queue.Count > 0)
            {
                int sea = queue.Dequeue();
                for (int j = 0; j < map.seaCount[sea]; j++)
                {
                    int p = map.seaAdj[map.seaStart[sea] + j];
                    if (map.provType[p] != MapData.COAST || p == src || going.ContainsKey(p)) continue;
                    if (s.provUnit[p] >= 0 && s.unitPower[s.provUnit[p]] == w) continue;
                    double v = Score(w, MapData.ARMY, p, p, noise);
                    if (v > best) { best = v; to = p; last = sea; }
                }
                Look(sea, sea);
            }
            if (to < 0) continue;
            plan.Type[i] = Adjudicator.MOVE; plan.A[i] = to; plan.Via[i] = true; going[to] = i; set[i] = true;
            for (int sea = last; sea >= 0; sea = cameFrom[sea])
            {
                int f = Array.IndexOf(units, s.provUnit[sea]);
                plan.Type[f] = Adjudicator.CONVOY; plan.A[f] = src; plan.B[f] = to; set[f] = true; going[sea] = f;
            }
        }
    }

    // =====================================================================
    // Retreats, builds and removals
    // =====================================================================

    private void ThinkRetreats()
    {
        var taken = new HashSet<int>();
        for (int d = 0; d < s.disCount; d++)
        {
            int w = s.disPower[d]; int n = g.Options.ListRetreats(s, d);
            int to = -1; double best = 0;
            for (int i = 0; i < n; i++)
            {
                int loc = g.Options.optA[i];
                if (taken.Contains(map.locProv[loc] * nw + w)) continue;
                double v = 0.01 + Score(w, s.disType[d], loc, map.locProv[loc], 0.1);
                if (v > best) { best = v; to = loc; }
            }
            // rebuilding at home is better than a retreat to nowhere, but that is rare enough to ignore
            if (to >= 0) { adj.SetRetreat(d, to); taken.Add(map.locProv[to] * nw + w); }
        }
    }

    private void ThinkAdjustments()
    {
        for (int w = 0; w < nw; w++)
        {
            int delta = adj.AdjustDelta(s, w);
            if (delta > 0)
            {
                int n = g.Options.ListBuilds(s, w);
                var sites = Enumerable.Range(0, n).Select(i => (loc: g.Options.optA[i], type: g.Options.optB[i]))
                    .Select(b => (b.loc, b.type, v: pull[w][b.type][b.loc] * (0.75 + 0.5 * rng.NextDouble()) + (Threat(map.locProv[b.loc], w) > 0 ? 0.5 : 0)))
                    .OrderByDescending(b => b.v).ToList();
                var used = new HashSet<int>();
                foreach (var b in sites)
                {
                    if (delta == 0) break;
                    if (!used.Add(map.locProv[b.loc])) continue;
                    adj.AddAdjust(w, b.type == MapData.ARMY ? Adjudicator.ADJ_BUILD_ARMY : Adjudicator.ADJ_BUILD_FLEET, b.loc);
                    delta--;
                }
            }
            else if (delta < 0)
                foreach (int u in Enumerable.Range(0, s.unitCount).Where(u => s.unitPower[u] == w)
                             .OrderBy(u => pull[w][s.unitType[u]][s.unitLoc[u]] + (map.provSc[map.locProv[s.unitLoc[u]]] ? 0.5 : 0)).Take(-delta).ToList())
                    adj.AddAdjust(w, Adjudicator.ADJ_DISBAND, s.unitLoc[u]);
        }
    }
}
