// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using UdonSharp;

namespace Parley.Engine
{
    /// <summary>
    /// The timetable of one listener's reading: which lines they hear, how long each takes
    /// (the words, then a silence that depends on what the order means), and where the
    /// reading is at a given moment. Without fog of war everybody has the same one; under
    /// fog each listener gets a closed-up list of their own, without gaps for hidden orders,
    /// and the results start for all at the same moment.
    /// </summary>
    public class Reading : UdonSharpBehaviour
    {
        public const float LEAD = 6f;        // "Autumn 1903. The orders will be read."
        public const float CLOSE = 2.6f;     // "The orders have been read."
        public const float COUNTRY = 1.6f;   // a country's name and the silence after it
        public const float LAST = 0.3f;      // a little more after a country's last line

        public Announcement an;
        /// <summary>Lines heard, in reading order, when each begins and how long its words take.</summary>
        public int count;
        public int[] line;
        public float[] begins;
        public float[] speaks;
        /// <summary>The countries that are named, when, and how many lines come before.</summary>
        public int groupCount;
        public int[] groupPower;
        public float[] groupBegins;
        public int[] groupFirst;
        /// <summary>Seconds until the last word and the silence after it are over.</summary>
        public float length;

        // result of Locate
        public int at;
        public int atPower;
        public int read;

        /// <summary>
        /// How long the words take, in seconds. The voice's own lines were measured
        /// (mockups/reading): about 0.074 s per letter and 0.42 s on top.
        /// </summary>
        public float Speaks(string words) { return 0.42f + 0.074f * words.Length; }

        /// <summary>w: the weights for this listener, already worked out. told: which lines they hear (null = all).</summary>
        public void Set(Announcement announcement, OrderWeight w, bool[] told, bool slow)
        {
            an = announcement;
            int cap = an.count + 1;
            line = new int[cap]; begins = new float[cap]; speaks = new float[cap];
            groupPower = new int[an.groupCount + 1]; groupBegins = new float[an.groupCount + 1]; groupFirst = new int[an.groupCount + 1];
            count = 0; groupCount = 0;
            float t = LEAD;
            for (int g = 0; g < an.groupCount; g++)
            {
                bool any = false;
                for (int k = an.groupFirst[g]; k < an.groupFirst[g] + an.groupItems[g]; k++)
                {
                    int i = an.seq[k];
                    if (told != null && !told[i]) continue;
                    if (!any)
                    {
                        any = true;
                        groupPower[groupCount] = an.groupPower[g]; groupBegins[groupCount] = t; groupFirst[groupCount] = count; groupCount++;
                        if (an.groupPower[g] >= 0) t += COUNTRY;
                    }
                    line[count] = i; begins[count] = t; speaks[count] = Speaks(an.Spoken(i));
                    t += speaks[count] + w.Pause(w.level[i], slow);
                    count++;
                }
                if (any) t += LAST;
            }
            length = t + CLOSE;
        }

        /// <summary>
        /// Where this listener is, t seconds after the reading began: at (Announcement.AT_*), atPower
        /// and read (how many of their lines have begun). results: when the results start for everybody.
        /// A listener who is through earlier simply waits (AT_ORDER, no country).
        /// </summary>
        public void Locate(float t, float results)
        {
            atPower = -1; read = 0;
            if (t >= results) { at = Announcement.AT_RESULT; read = count; return; }
            if (groupCount == 0 || t < groupBegins[0]) { at = Announcement.AT_LEAD; return; }
            for (int n = 0; n < count; n++) if (begins[n] <= t) read = n + 1;
            at = Announcement.AT_ORDER;
            if (t >= length - CLOSE) return;
            for (int g = 0; g < groupCount; g++)
                if (groupBegins[g] <= t) { atPower = groupPower[g]; at = read <= groupFirst[g] ? Announcement.AT_POWER : Announcement.AT_ORDER; }
        }
    }
}
