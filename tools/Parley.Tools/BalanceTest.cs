// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using System.Globalization;
using System.Text;
using Parley.Engine;

namespace Parley.Tools;

/// <summary>
/// Plays many games of <see cref="ThinkingTable"/> on a map and reports how each power
/// does. See docs/map-balance.md for what the numbers can and cannot say.
/// </summary>
public static class BalanceTest
{
    public sealed class Result
    {
        public string Map = "", Style = "";
        public string[] Powers = Array.Empty<string>();
        public int Games, Solos;
        public double Years;
        public int[] Wins, Draws, Out;
        public double[] Points, PointsSquared, Centres;
        public GameLog[] Log;

        /// <summary>1.0 is exactly a fair share of the points.</summary>
        public double Share(int p) { return Points[p] / Games * Powers.Length; }

        /// <summary>Half the width of the 95% range around <see cref="Share"/> (luck only, not the bots' faults).</summary>
        public double Margin(int p)
        {
            double mean = Points[p] / Games;
            return 1.96 * Math.Sqrt(Math.Max(0, PointsSquared[p] / Games - mean * mean) / Games) * Powers.Length;
        }
    }

    /// <summary>What happened in one game, year by year; scripts/balance_report.py reads these.</summary>
    public sealed class GameLog
    {
        public string Map { get; set; }
        public string Style { get; set; }
        public string[] Powers { get; set; }
        public int Target { get; set; }
        /// <summary>The winning power, or -1.</summary>
        public int Winner { get; set; } = -1;
        /// <summary>"win", "still" (nothing changed hands for three years) or "limit" (years ran out).</summary>
        public string End { get; set; } = "limit";
        /// <summary>Centres of each power at the start and after every year.</summary>
        public List<int[]> Size { get; set; } = new();
        /// <summary>Owner of each centre after the first, second and third year.</summary>
        public List<int[]> Owners { get; set; } = new();
    }

    /// <summary>
    /// A game ends with an outright win, or is a draw between everybody left when no centre
    /// has changed hands for three years or the year limit is reached. A win is one point;
    /// a draw splits the point equally.
    /// </summary>
    public static Result Run(string pmapText, BotStyle style, int games, int seed, int maxYears, int threads = 0, int thought = 1, int quickPowers = 0)
    {
        var map = new MapData();
        if (!map.Load(pmapText)) throw new InvalidDataException("map error: " + map.error);
        if (map.rulesId != "standard") throw new InvalidDataException("the balance test only knows the standard rules, not " + map.rulesId);
        var dist = new ThinkingTable.Distances(map);
        int nw = map.powerCount;
        var r = new Result
        {
            Map = map.mapName, Style = style.Name, Powers = map.powerName, Games = games,
            Wins = new int[nw], Draws = new int[nw], Out = new int[nw],
            Points = new double[nw], PointsSquared = new double[nw], Centres = new double[nw]
        };
        var logs = new GameLog[games];
        Parallel.For(0, games, new ParallelOptions { MaxDegreeOfParallelism = threads > 0 ? threads : Environment.ProcessorCount }, i =>
        {
            var g = Game.FromPmap(pmapText); var s = g.State;
            var table = new ThinkingTable(g, new Random(seed * 1000003 + i), style, dist, 6 + 4 * thought, 12 * thought) { QuickPowers = quickPowers };
            var log = new GameLog { Map = map.mapName, Style = style.Name, Powers = map.powerName, Target = map.victoryCenters };
            int[] Sizes() { return Enumerable.Range(0, nw).Select(p => s.CountCenters(p)).ToArray(); }
            log.Size.Add(Sizes());
            int still = 0; var before = (int[])s.owner.Clone();
            while (true)
            {
                int year = s.year;
                table.PlayPhase();
                bool over = s.phase == BoardState.PHASE_FINISHED;
                if (!over && s.year == year) continue;
                log.Size.Add(Sizes());
                if (log.Owners.Count < 3) log.Owners.Add(dist.Centres.Select(c => s.owner[c]).ToArray());
                if (over) { log.End = "win"; log.Winner = s.winner; break; }
                still = s.owner.SequenceEqual(before) ? still + 1 : 0; before = (int[])s.owner.Clone();
                if (still >= 3) { log.End = "still"; break; }
                if (s.year - map.startYear >= maxYears) break;
            }
            logs[i] = log;
        });
        r.Log = logs;
        foreach (var log in logs)
        {
            int winner = log.Winner; var size = log.Size[^1];
            r.Years += log.Size.Count - 1;
            int left = size.Count(c => c > 0);
            if (winner >= 0) r.Solos++;
            for (int p = 0; p < nw; p++)
            {
                double pts = winner >= 0 ? (p == winner ? 1 : 0) : (size[p] > 0 ? 1.0 / left : 0);
                if (winner == p) r.Wins[p]++;
                else if (winner < 0 && size[p] > 0) r.Draws[p]++;
                if (size[p] == 0) r.Out[p]++;
                r.Points[p] += pts; r.PointsSquared[p] += pts * pts; r.Centres[p] += size[p];
            }
        }
        return r;
    }

    public static string Format(Result r)
    {
        var c = CultureInfo.InvariantCulture; var sb = new StringBuilder();
        sb.AppendLine(c, $"{r.Map}, {r.Style} table: {r.Games} games, {100.0 * r.Solos / r.Games:0}% won outright, {r.Years / r.Games:0.0} years on average");
        sb.AppendLine("  power                win%  draw%   out%  centres  share (1.00 = fair)");
        for (int p = 0; p < r.Powers.Length; p++)
            sb.AppendLine(c, $"  {r.Powers[p],-18} {100.0 * r.Wins[p] / r.Games,6:0.0} {100.0 * r.Draws[p] / r.Games,6:0.0} {100.0 * r.Out[p] / r.Games,6:0.0} {r.Centres[p] / r.Games,8:0.0}  {r.Share(p),5:0.00} +/- {r.Margin(p):0.00}");
        return sb.ToString();
    }

    /// <summary>One line of JSON per game.</summary>
    public static string Lines(Result r)
    {
        var sb = new StringBuilder();
        foreach (var g in r.Log) sb.Append(System.Text.Json.JsonSerializer.Serialize(g)).Append('\n');
        return sb.ToString();
    }
}
