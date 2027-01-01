// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using UdonSharp;

namespace Parley.Engine
{
    /// <summary>
    /// Describes in plain words what differs between two positions, for the "agreed board
    /// setup" step: after the host loads a game code or an edited position, everybody sees
    /// this summary before pressing Ready. Order is fixed (date, then per power, then
    /// supply centres by province index), so every device prints the same text.
    /// </summary>
    public class PositionDiff : UdonSharpBehaviour
    {
        public MapData map;
        public GameCodec codec;
        /// <summary>A copy of a position kept by <see cref="Hold"/> (wired by whoever builds the objects).</summary>
        public BoardState held;

        public void Init(MapData m, GameCodec c) { map = m; codec = c; }

        /// <summary>Remembers a position (before a load) to compare against later.</summary>
        public void Hold(BoardState s) { held.CopyFrom(s); }

        /// <summary>What changed between the position kept by Hold and this one.</summary>
        public string SummaryFromHeld(BoardState after) { return Summary(held, after); }

        private string LocName(int loc)
        {
            string s = map.provName[map.locProv[loc]];
            if (map.locCoast[loc] != "") s += " (" + map.locCoast[loc] + ")";
            return s;
        }

        private string TypeName(int type)
        {
            if (type == MapData.FLEET) return "fleet";
            if (type == MapData.ARMY) return "army";
            if (type == MapData.GARRISON) return "garrison";
            return "unit " + type.ToString();
        }

        private string Owner(int p) { return p < 0 ? "nobody" : map.powerName[p]; }

        public string Summary(BoardState before, BoardState after)
        {
            string r = "";
            if (before.year != after.year || before.season != after.season || before.phase != after.phase)
                r += "Date: " + before.PhaseLabel() + " -> " + after.PhaseLabel() + "\n";
            if (before.winner != after.winner || before.drawn != after.drawn)
                r += "Result: " + (after.drawn ? "drawn" : (after.winner >= 0 ? Owner(after.winner) + " has won" : "game open")) + "\n";
            for (int p = 0; p < map.powerCount; p++)
            {
                string line = "";
                // units of this power that are in only one of the positions
                bool[] keepB = new bool[before.unitCount];
                bool[] keepA = new bool[after.unitCount];
                for (int i = 0; i < before.unitCount; i++)
                {
                    if (before.unitPower[i] != p) { keepB[i] = true; continue; }
                    for (int j = 0; j < after.unitCount; j++)
                        if (!keepA[j] && after.unitPower[j] == p && after.unitType[j] == before.unitType[i] && after.unitLoc[j] == before.unitLoc[i])
                        { keepB[i] = true; keepA[j] = true; break; }
                }
                for (int j = 0; j < after.unitCount; j++) if (after.unitPower[j] != p) keepA[j] = true;
                // pair what is left by type, in province order: a unit that "moved"
                int[] ordB = SortedByProvince(before, keepB, p);
                int[] ordA = SortedByProvince(after, keepA, p);
                bool[] usedA = new bool[ordA.Length];
                for (int a = 0; a < ordB.Length; a++)
                {
                    int ub = ordB[a]; int match = -1;
                    for (int b = 0; b < ordA.Length; b++)
                        if (!usedA[b] && after.unitType[ordA[b]] == before.unitType[ub]) { match = b; break; }
                    if (match < 0) { line += "  " + TypeName(before.unitType[ub]) + " in " + LocName(before.unitLoc[ub]) + " removed\n"; continue; }
                    usedA[match] = true;
                    line += "  " + TypeName(before.unitType[ub]) + " moved from " + LocName(before.unitLoc[ub]) + " to " + LocName(after.unitLoc[ordA[match]]) + "\n";
                }
                for (int b = 0; b < ordA.Length; b++)
                    if (!usedA[b]) line += "  " + TypeName(after.unitType[ordA[b]]) + " added in " + LocName(after.unitLoc[ordA[b]]) + "\n";
                if (line != "") r += map.powerName[p] + ":\n" + line;
            }
            string centres = "";
            for (int v = 0; v < map.provCount; v++)
                if (before.owner[v] != after.owner[v])
                    centres += "  " + map.provName[v] + ": " + Owner(before.owner[v]) + " -> " + Owner(after.owner[v]) + "\n";
            if (centres != "") r += "Supply centres:\n" + centres;
            if (r == "") return "No change from the position before.";
            return r.Substring(0, r.Length - 1);
        }

        // indices of this power's units not marked in skip, ordered by province index (then loc)
        private int[] SortedByProvince(BoardState s, bool[] skip, int p)
        {
            int n = 0;
            for (int i = 0; i < s.unitCount; i++) if (!skip[i]) n++;
            int[] o = new int[n]; int k = 0;
            for (int i = 0; i < s.unitCount; i++) if (!skip[i]) { o[k] = i; k++; }
            for (int a = 1; a < n; a++)
            {
                int x = o[a]; int b = a - 1;
                while (b >= 0 && s.unitLoc[o[b]] > s.unitLoc[x]) { o[b + 1] = o[b]; b--; }
                o[b + 1] = x;
            }
            return o;
        }
    }
}
