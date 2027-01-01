// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Between the end of a turn and the reading of its orders: everybody who is in the villa (or on a ship)
// has some seconds to come back to the war table. The reading begins as soon as all players are there,
// at the latest when the time is over; whoever is still missing is then set down at the table by their own
// browser (wwwroot/villa/muster.js). Somebody who only has the ordinary page open waits for nobody.
using Parley.Engine;

namespace Parley.Web;

public static class Gather
{
    public const float SECONDS = 30;

    private static bool Wanted(WebGame wg) => wg.Guests > 0 && wg.Away > 0 && wg.G.Flow.announcePace != GameFlow.PACE_FIXED;

    /// <summary>Call whenever the game may have moved on, before Aloud.Prepare.</summary>
    public static void Step(WebGame wg, float now)
    {
        var f = wg.G.Flow;
        if (f.stage is GameFlow.STAGE_CLOSING or GameFlow.STAGE_REVEAL)
        {
            if (wg.GatherBy < 0) wg.GatherBy = Wanted(wg) ? now + SECONDS : now;
            else if (wg.Guests > 0 && wg.Away == 0) wg.GatherBy = Math.Min(wg.GatherBy, now);
        }
        else if (f.stage != GameFlow.STAGE_ANNOUNCE) wg.GatherBy = -1;
        else if (wg.Guests > 0 && wg.Away == 0 && wg.Reading.Serial == f.phaseSerial) Begin(wg, now); // everybody is there
    }

    /// <summary>A reading is about to begin: it waits for those who are still on their way.</summary>
    public static void Hold(WebGame wg)
    {
        var f = wg.G.Flow; float by = wg.GatherBy >= 0 ? wg.GatherBy : Wanted(wg) ? f.announceStart + SECONDS : f.announceStart;
        if (by > f.announceStart) { f.stageEnds += by - f.announceStart; f.announceStart = by; }
    }

    /// <summary>No more waiting: the reading begins now. False when it has begun already.</summary>
    public static bool Begin(WebGame wg, float now)
    {
        var f = wg.G.Flow; float left = f.stage == GameFlow.STAGE_ANNOUNCE ? f.announceStart - now : 0; if (left <= 0) return false;
        f.announceStart -= left; f.stageEnds -= left; return true;
    }

    /// <summary>Seconds until the reading begins, or -1 when nobody is waited for.</summary>
    public static float Left(WebGame wg, float now)
    {
        var f = wg.G.Flow; if (f.announcePace == GameFlow.PACE_FIXED) return -1;
        float by = f.stage is GameFlow.STAGE_CLOSING or GameFlow.STAGE_REVEAL ? wg.GatherBy : f.stage == GameFlow.STAGE_ANNOUNCE ? f.announceStart : -1;
        return by > now ? by - now : -1;
    }
}
