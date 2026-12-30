// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using Parley.Tools;
using Xunit;

namespace Parley.Tests;

/// <summary>The map-balance test (docs/map-balance.md): is it repeatable, unbiased, and are its players any good?</summary>
public class BalanceTests
{
    private static string Ring(string name) => File.ReadAllText(Path.Combine(Game.RepoRoot(), "maps", name + ".pmap"));

    [Fact]
    public void SameSeedGivesTheSameResultOnAnyNumberOfThreads()
    {
        foreach (var style in BotStyle.All)
        {
            var one = BalanceTest.Run(Ring("ring5i"), style, 6, 3, 12, 1);
            var four = BalanceTest.Run(Ring("ring5i"), style, 6, 3, 12, 4);
            Assert.Equal(BalanceTest.Lines(one), BalanceTest.Lines(four));
        }
    }

    /// <summary>On a perfectly symmetric board nobody may come out ahead: seat order must not matter.</summary>
    [Fact]
    public void SymmetricBoardComesOutFair()
    {
        foreach (var style in BotStyle.All)
        {
            var r = BalanceTest.Run(Ring("ring5"), style, 120, 5, 15);
            for (int p = 0; p < r.Powers.Length; p++)
                Assert.True(Math.Abs(r.Share(p) - 1) < 2.5 * r.Margin(p), $"{style.Name}: {r.Powers[p]} {r.Share(p):0.00} +/- {r.Margin(p):0.00}");
        }
    }

    /// <summary>One player that looks ahead against four quick ones should take far more than its fifth.</summary>
    [Fact]
    public void LookingAheadBeatsTheQuickBot()
    {
        var r = BalanceTest.Run(Ring("ring5"), BotStyle.All[0], 60, 9, 25, 0, 1, 4);
        Assert.True(r.Share(0) > 3, BalanceTest.Format(r));
    }

    [Fact]
    public void ReportAddsUp()
    {
        var r = BalanceTest.Run(Ring("ring3"), BotStyle.All[1], 30, 2, 12);
        Assert.Equal(r.Games, r.Points.Sum(), 6);
        Assert.Equal(r.Solos, r.Wins.Sum());
    }
}
