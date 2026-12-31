// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using UdonSharp;

namespace Parley.Engine
{
    /// <summary>
    /// How much each order of a movement phase matters to somebody at the table, so that the
    /// reading can pause where there is something to take in. Nobody tells the game what was
    /// promised, so it looks at what players did: who helped whom, who attacked whom, who
    /// left whom in peace.
    ///
    /// Two rules keep a pause from giving anything away. It rests only on the board before
    /// the turn, earlier turns and orders already read, never on an order still to come. And
    /// under fog of war it rests only on what the one listener sees and hears.
    ///
    /// mockups/reading/weigh.js is the same rule for the trial page; both have the same test cases.
    ///
    /// Usage: Clear, AddTurn for each earlier movement phase (the latest first), then Weigh.
    /// </summary>
    public class OrderWeight : UdonSharpBehaviour
    {
        // how much it matters
        public const int QUIET = 0;
        public const int SMALL = 1;      // a further support for an attack that is known
        public const int PRESSED = 2;    // it answers something: holds or leaves under attack, wants what another wants, helps another country
        public const int ATTACK = 3;
        public const int FIRST = 4;      // the first blow after turns of peace
        public const int BROKEN = 5;     // against a country that helped, or was helped, lately

        // why
        public const int W_NONE = 0;
        public const int W_ATTACK = 1;
        public const int W_FIRST = 2;     // number = turns of peace
        public const int W_HELPED = 3;    // against a country it helped; number = turns ago
        public const int W_HELPER = 4;    // against a country that helped it; number = turns ago, 0 = this very turn
        public const int W_RACE = 5;
        public const int W_NOT_GOING = 6; // somebody backed a move that this unit does not make
        public const int W_LEAVES = 7;    // somebody backed it staying, and it goes
        public const int W_IN_VAIN = 8;   // it backs something that was not ordered
        public const int W_THREAT = 9;    // somebody is coming for the place it is in
        public const int W_AID = 10;

        /// <summary>Peace is judged by this many earlier movement turns, help by the last HELP_TURNS of them.</summary>
        public const int TURNS = 3;
        public const int HELP_TURNS = 2;

        public MapData map;
        public int turns;
        /// <summary>Per line of the announcement.</summary>
        public int[] level;
        public int[] why;
        /// <summary>The other country in it, or -1.</summary>
        public int[] who;
        /// <summary>The place in it (a province), or -1.</summary>
        public int[] place;
        public int[] number;

        // earlier turns, [turn * provCount + province]: whose unit stood there and what it was told
        private int[] pastPower; private int[] pastKind; private int[] pastA; private int[] pastB; private int[] pastOwner;
        // this turn, per province: whose unit is known to stand there, and its order once that has been read
        private int[] nowPower; private int[] readLine;
        private int[] attacksBy; // [attacker * powers + target]: orders of this kind already read (moves, then supports)
        private int foundHelp; private int foundAgo; private bool foundWar;

        public void Init(MapData m)
        {
            map = m;
            int n = m.provCount * TURNS;
            pastPower = new int[n]; pastKind = new int[n]; pastA = new int[n]; pastB = new int[n]; pastOwner = new int[n];
            nowPower = new int[m.provCount]; readLine = new int[m.provCount]; attacksBy = new int[m.powerCount * m.powerCount * 2];
            Clear();
        }

        public void Clear() { turns = 0; }

        /// <summary>
        /// Adds an earlier movement phase, the latest first: the position before it, with its
        /// orders entered into the referee. seen: what the listener saw of that turn, or null for everything.
        /// </summary>
        public void AddTurn(BoardState s, Adjudicator adj, bool[] seen, int listener)
        {
            if (turns >= TURNS) return;
            int t = turns * map.provCount;
            for (int p = 0; p < map.provCount; p++) { pastPower[t + p] = -1; pastOwner[t + p] = seen == null || seen[p] ? s.owner[p] : -1; }
            for (int u = 0; u < s.unitCount; u++)
            {
                int p = map.locProv[s.unitLoc[u]]; int k = adj.oType[u]; int a = adj.oA[u]; int b = adj.oB[u];
                if (k == Announcement.K_MOVE && a >= 0) a = map.locProv[a];
                if (k == Announcement.K_SUPPORT_MOVE && b >= 0) b = map.locProv[b];
                if (seen != null && s.unitPower[u] != listener && !seen[p] && !(k == Announcement.K_MOVE && a >= 0 && seen[a])) continue;
                pastPower[t + p] = s.unitPower[u]; pastKind[t + p] = k; pastA[t + p] = a; pastB[t + p] = b;
            }
            turns++;
        }

        // where an order is aimed: the place it moves to, or backs a move to; -1 if nowhere
        private int Into(int k, int a, int b)
        {
            if (k == Announcement.K_MOVE) return a;
            if (k == Announcement.K_SUPPORT_MOVE || k == Announcement.K_CONVOY) return b;
            return -1;
        }

        private bool Backs(int k) { return k == Announcement.K_SUPPORT_HOLD || k == Announcement.K_SUPPORT_MOVE || k == Announcement.K_CONVOY; }

        // whom an order of an earlier turn was aimed at, or -1
        private int PastTarget(int t, int p)
        {
            int c = Into(pastKind[t + p], pastA[t + p], pastB[t + p]);
            if (c < 0) return -1;
            int q = pastPower[t + c] >= 0 ? pastPower[t + c] : pastOwner[t + c];
            if (q == pastPower[t + p]) return -1;
            if (pastKind[t + p] != Announcement.K_MOVE && pastA[t + p] >= 0 && pastPower[t + pastA[t + p]] == q) return -1;
            return q;
        }

        // what two countries did to each other lately: foundWar, foundHelp (who helped, -1 nobody), foundAgo
        private void Between(int p, int q)
        {
            foundWar = false; foundHelp = -1; foundAgo = 0;
            for (int n = 0; n < turns; n++)
            {
                int t = n * map.provCount;
                for (int c = 0; c < map.provCount; c++)
                {
                    int by = pastPower[t + c];
                    if (by != p && by != q) continue;
                    int other = by == p ? q : p;
                    if (PastTarget(t, c) == other) foundWar = true;
                    if (n < HELP_TURNS && foundHelp < 0 && Backs(pastKind[t + c]) && pastA[t + c] >= 0 && pastPower[t + pastA[t + c]] == other) { foundHelp = by; foundAgo = n + 1; }
                }
            }
        }

        private void Is(int i, int lv, int reason, int other, int where, int n)
        {
            if (lv <= level[i]) return;
            level[i] = lv; why[i] = reason; who[i] = other; place[i] = where; number[i] = n;
        }

        /// <summary>
        /// Weighs every line of a captured movement phase. owner: who owned each province before the
        /// turn. told: which lines the listener hears, seen: which provinces are in the listener's sight
        /// (both null when there is no fog).
        /// </summary>
        public void Weigh(Announcement an, int[] owner, bool[] told, bool[] seen)
        {
            if (level == null || level.Length < an.outcome.Length)
            {
                int cap = an.outcome.Length;
                level = new int[cap]; why = new int[cap]; who = new int[cap]; place = new int[cap]; number = new int[cap];
            }
            for (int i = 0; i < an.count; i++) { level[i] = QUIET; why[i] = W_NONE; who[i] = -1; place[i] = -1; number[i] = 0; }
            if (an.phase != BoardState.PHASE_MOVE) return;
            for (int p = 0; p < map.provCount; p++) { nowPower[p] = -1; readLine[p] = -1; }
            for (int x = 0; x < attacksBy.Length; x++) attacksBy[x] = 0;
            for (int i = 0; i < an.count; i++)
            {
                if (an.fromLoc[i] < 0 || an.power[i] < 0) continue;
                int p = map.locProv[an.fromLoc[i]];
                if (told != null && !told[i]) continue;
                if (seen == null || seen[p]) nowPower[p] = an.power[i];
            }
            for (int n = 0; n < an.count; n++)
            {
                int i = an.seq[n];
                if (an.fromLoc[i] < 0 || an.power[i] < 0 || (told != null && !told[i])) continue;
                int from = map.locProv[an.fromLoc[i]];
                nowPower[from] = an.power[i]; // a piece out of sight is known once its order is read
                if (an.kind[i] <= Announcement.K_CONVOY) WeighLine(an, i, from, owner, seen);
                readLine[from] = i;
            }
        }

        private int LineA(Announcement an, int i) { return an.kind[i] == Announcement.K_MOVE && an.a[i] >= 0 ? map.locProv[an.a[i]] : an.a[i]; }
        private int LineB(Announcement an, int i) { return an.kind[i] == Announcement.K_SUPPORT_MOVE && an.b[i] >= 0 ? map.locProv[an.b[i]] : an.b[i]; }

        private void WeighLine(Announcement an, int i, int from, int[] owner, bool[] seen)
        {
            int me = an.power[i]; int k = an.kind[i]; int a = LineA(an, i); int b = LineB(an, i);
            bool backs = Backs(k); int c = Into(k, a, b);
            int aided = backs && a >= 0 ? nowPower[a] : -1;
            if (aided == me) aided = -1;

            int q = -1;
            if (c >= 0)
            {
                bool gone = readLine[c] >= 0 && an.kind[readLine[c]] == Announcement.K_MOVE;
                q = nowPower[c] >= 0 && !gone ? nowPower[c] : (seen == null || seen[c] ? owner[c] : -1);
                if (q == me || (backs && a >= 0 && nowPower[a] == q)) q = -1;
            }
            if (q >= 0)
            {
                int slot = (me * map.powerCount + q) * 2 + (k == Announcement.K_MOVE ? 0 : 1);
                bool again = attacksBy[slot] > 0;
                attacksBy[slot]++;
                Between(me, q);
                for (int p = 0; p < map.provCount; p++)
                {
                    int r = readLine[p];
                    if (r >= 0 && an.power[r] == q && Backs(an.kind[r]) && an.a[r] >= 0 && nowPower[an.a[r]] == me) { foundHelp = q; foundAgo = 0; foundWar = false; }
                }
                if (!again && foundHelp >= 0 && !foundWar) Is(i, BROKEN, foundHelp == me ? W_HELPED : W_HELPER, q, -1, foundAgo);
                else if (!again && !foundWar && turns >= 2) Is(i, FIRST, W_FIRST, q, -1, turns);
                else Is(i, k == Announcement.K_MOVE || aided >= 0 ? ATTACK : SMALL, W_ATTACK, q, -1, 0);
            }
            for (int p = 0; p < map.provCount; p++)
            {
                int r = readLine[p];
                if (r < 0) continue;
                int rk = an.kind[r]; int ra = LineA(an, r); int rb = LineB(an, r); int rp = an.power[r];
                // two countries want the same place
                if (k == Announcement.K_MOVE && rk == Announcement.K_MOVE && ra == a && rp != me) Is(i, PRESSED, W_RACE, rp, a, 0);
                // somebody is coming for the place this unit is in
                if (rk == Announcement.K_MOVE && ra == from && rp != me) Is(i, PRESSED, W_THREAT, rp, from, 0);
                // others backed this unit, and it does something else
                if (Backs(rk) && ra == from)
                {
                    if (rb >= 0 && rk != Announcement.K_SUPPORT_HOLD) { if (!(k == Announcement.K_MOVE && a == rb)) Is(i, rp == me ? PRESSED : ATTACK, W_NOT_GOING, rp, rb, 0); }
                    else if (k == Announcement.K_MOVE) Is(i, rp == me ? PRESSED : ATTACK, W_LEAVES, rp, from, 0);
                }
            }
            // it backs a unit whose own order was something else
            if (backs && a >= 0 && readLine[a] >= 0)
            {
                int u = readLine[a]; bool moves = an.kind[u] == Announcement.K_MOVE;
                if (k == Announcement.K_SUPPORT_HOLD ? moves : !(moves && LineA(an, u) == b)) Is(i, an.power[u] == me ? PRESSED : ATTACK, W_IN_VAIN, an.power[u], a, 0);
            }
            if (aided >= 0) Is(i, PRESSED, W_AID, aided, -1, 0);
        }

        /// <summary>The silence after a line of this level, in seconds. slow: the "slowest" reading.</summary>
        public float Pause(int lv, bool slow)
        {
            if (slow) return lv >= BROKEN ? 4f : (lv == FIRST ? 3.4f : (lv == ATTACK ? 2.6f : 2.2f));
            return lv >= BROKEN ? 3.8f : (lv == FIRST ? 3.2f : (lv == ATTACK ? 2.4f : (lv == PRESSED ? 1.7f : (lv == SMALL ? 1.1f : 0.45f))));
        }

        private string Turns(int n) { return n == 1 ? "one turn" : (n == 2 ? "two turns" : "three turns"); }

        /// <summary>The reason in a few words, for whoever plays listener (-1: nobody); "" when there is none.</summary>
        public string Text(Announcement an, int i, int listener)
        {
            int w = why[i]; int q = who[i];
            if (w == W_NONE) return "";
            bool you = q >= 0 && q == listener; bool mine = an.power[i] == listener;
            string name = you ? "you" : (q >= 0 ? map.powerName[q] : "?"); string Name = you ? "You" : name; string me = mine ? "you" : map.powerName[an.power[i]];
            string ago = number[i] == 0 ? "this very turn" : (number[i] == 1 ? "last turn" : "two turns ago");
            string at = place[i] >= 0 ? map.provName[place[i]] : "?";
            if (w == W_HELPED) return "Against " + name + ", " + (you ? "whom " : "which ") + me + " helped " + ago + ".";
            if (w == W_HELPER) return "Against " + name + ", " + (you ? "who" : "which") + " helped " + me + " " + ago + ".";
            if (w == W_FIRST) return "Against " + name + ", after " + Turns(number[i]) + " of peace.";
            if (w == W_ATTACK) return "Against " + name + ".";
            if (w == W_RACE) return Name + (you ? " want" : " wants") + " it too.";
            if (w == W_NOT_GOING) return Name + " had counted on it going to " + at + ".";
            if (w == W_LEAVES) return Name + " had counted on it staying.";
            if (w == W_IN_VAIN) return "In vain: " + at + " has other plans.";
            if (w == W_THREAT) return Name + (you ? " are" : " is") + " coming for it.";
            if (w == W_AID) return "In aid of " + name + ".";
            return "";
        }
    }
}
