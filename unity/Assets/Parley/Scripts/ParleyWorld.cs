// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// UNTESTED: written without Unity or UdonSharp available. See docs/unity-scripts.md for
// what is known to be unverified. VRChat calls are marked [VRC?] where the exact name
// or signature should be checked first.
using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;
using VRC.SDK3.Persistence;
using Parley.Engine;

namespace Parley.World
{
    /// <summary>
    /// The adapter between VRChat and the engine, and the private order panel.
    /// One of these per world. It knows nothing about a particular map: the map is a text
    /// file (<see cref="mapFile"/>), and the ruleset, powers, provinces and units all come
    /// from it. Swap the file to play another board.
    ///
    /// Everything shown on the panel is local to each player's device and never synced,
    /// which is what keeps a player's order sheet private.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class ParleyWorld : UdonSharpBehaviour
    {
        // ---------- wired in the scene (the editor builder does this) ----------
        public TextAsset mapFile;
        public MapData map;
        public BoardState state;
        public BoardState scratch;
        public BoardState heldState;
        public Adjudicator adj;
        public Adjudicator pad;          // my own scratch adjudicator: holds the orders I am composing
        public OptionGenerator options;
        public GameCodec codec;
        public GameHistory history;
        public OrderSeal seal;
        public Announcement announce;
        public Dice dice;
        public StandardRules standard;
        public PurseRules purse;
        public Ruleset rules;
        public GameFlow flow;
        public PositionDiff diff;
        public NetNode node;

        public ParleySync[] syncs;       // hub, hubrec, page0..63, then the slot pool

        // panel
        public Text statusText;
        public Text hintText;
        public Text sheetSummaryText;
        public Text[] choiceLabels;      // 14
        public GameObject[] choiceObjects;
        public Text submitLabel;
        public Text readyLabel;
        public Text pauseLabel;
        public Text drawLabel;
        public GameObject drawButton;    // shown only while I can vote
        public GameObject hostButtons;
        public Text wallCodeText;        // big wall panel: the game code, for photographing
        public Text wallStatusText;
        public InputField codeInput;     // host: paste a game code here (VRChat's keyboard types into it)

        // board
        public Transform boardRoot;
        public float boardWidth = 2f;
        public float boardDepth = 2f;
        public Transform[] provMarkers;
        public Renderer[] provDiscs;
        public Text[] provLabels;
        public Transform[] unitMarkers;
        public Renderer[] unitRenderers;

        // ---------- state ----------
        private bool ready;
        private string myName = "";
        private float nextStep;
        private float nextOwnerPoll;
        private float nextStir;
        private float nextUi;
        private string lastPhase = "";
        private string boardKey = "";
        private bool saveLoaded;

        // order panel
        private const int PAGE = 12;
        private const int SCR_MAIN = 0;
        private const int SCR_ORDER_TYPE = 1;
        private const int SCR_TARGET = 2;
        private const int SCR_SUPPORT_WHO = 3;
        private const int SCR_SUPPORT_WHERE = 4;
        private const int SCR_CONVOY_WHO = 5;
        private const int SCR_CONVOY_WHERE = 6;
        private const int SCR_MONEY = 7;       // Purse and Dagger: the money menu
        private const int SCR_AMOUNT = 8;
        private const int SCR_POWER = 9;
        private const int SCR_EX_TYPE = 10;
        private const int SCR_EX_TARGET = 11;
        private const int SCR_CONVERT = 12;
        private int screen;
        private int selUnit = -1;       // unit index (move phase) or dislodged index (retreat phase)
        private int selProv = -1;       // the unit being supported / convoyed
        private int page;
        // the list shown: kind (see K_*), two numbers, and the label
        private const int K_NONE = 0, K_SEAT = 1, K_LEAVE = 2, K_START = 3, K_UNIT = 4, K_HOLD = 5, K_MOVE = 6, K_SUPPORT = 7, K_CONVOY = 8,
                          K_TARGET = 9, K_PROV = 10, K_BUILD = 11, K_DISBAND = 12, K_WAIVE = 13, K_RETREAT = 14, K_OFFER = 15, K_TYPE = 16, K_NOTE = 17,
                          K_MONEY = 18, K_MCTX = 19, K_AMT = 20, K_POW = 21, K_EXT = 22, K_EXTARGET = 23, K_CONVERT = 24, K_BESIEGE = 25, K_LIFT = 26,
                          K_CLRMONEY = 27, K_PBUILD = 28, K_PDISBAND = 29, K_CONVERTMENU = 30;
        // Purse and Dagger money orders (see PurseRules, "Sheets")
        private const int M_PAY = 0, M_GIVE = 1, M_BORROW1 = 2, M_BORROW2 = 3, M_EXPENSE = 4;
        private int pPay, pBorrow1, pBorrow2, pExCount, moneyCtx, pendPower, pendType, pendTarget;
        private int[] pGive;
        private int[] pExType, pExTarget, pExAmt;
        private string pAdjust = "";        // adjustment items: D<place> and N<type><class><place>, comma separated
        private int pAdjustCount;
        private int listCount;
        private int[] listKind;
        private int[] listA;
        private int[] listB;
        private string[] listLabel;
        private int[] shownIndex;       // list index behind each button on the page
        private string hint = "";
        private int adjustUsed;

        void Start()
        {
            listKind = new int[256]; listA = new int[256]; listB = new int[256]; listLabel = new string[256];
            shownIndex = new int[PAGE];
            pGive = new int[16]; pExType = new int[4]; pExTarget = new int[4]; pExAmt = new int[4];
            if (!map.Load(mapFile.text)) { Debug.LogError("[Parley] map error: " + map.error); return; }

            // the same wiring order as tools/Parley.Tools/Game.cs
            state.Init(map); state.SetupStart(map);
            adj.Init(map);
            pad.Init(map);
            options.Init(map, adj);
            codec.Init(map);
            history.Init(map, codec);
            scratch.Init(map);
            seal.Init();
            announce.Init(map);
            dice.Init(seal);
            if (!rules.Init(map, adj, codec, dice, standard, purse)) { Debug.LogError("[Parley] rules error: " + rules.error); return; }
            rules.Attach(state); rules.Attach(scratch);
            rules.SetupStart(state);
            flow.Init(map, state, adj, codec, history, scratch, seal, announce, rules, dice);
            diff.Init(map, codec); diff.held = heldState; heldState.Init(map);

            VRCPlayerApi me = Networking.LocalPlayer;
            myName = me != null ? me.displayName : "Player";
            node.diff = diff;
            node.Init(flow, myName);
            // players already here (including me) are reported by OnPlayerJoined as VRChat replays them
            for (int i = 0; i < syncs.Length; i++) syncs[i].world = this;
            ready = true;
            BuildBoard();
            hint = "Take a seat.";
        }

        // =====================================================================
        // VRChat events
        // =====================================================================

        public override void OnPlayerJoined(VRCPlayerApi player)
        {
            if (!ready) return;
            node.OnPlayerJoined(player.displayName);
            if (player.isLocal) ClaimSlot();
        }

        public override void OnPlayerLeft(VRCPlayerApi player)
        {
            if (!ready) return;
            node.OnPlayerLeft(player.displayName);
        }

        // [VRC?] Persistence SDK events: names from the VRChat creator docs (PlayerData), check on import
        public override void OnPlayerRestored(VRCPlayerApi player)
        {
            if (!ready) return;
            ReadSave(player);
        }

        public override void OnPlayerDataUpdated(VRCPlayerApi player, PlayerData.Info[] infos)
        {
            if (!ready) return;
            ReadSave(player);
        }

        private void ReadSave(VRCPlayerApi player)
        {
            string text = "";
            string v;
            if (PlayerData.TryGetString(player, "parley.save", out v)) text = v;
            node.OnPlayerData(player.displayName, text);
        }

        public void OnSyncReceived(ParleySync s)
        {
            if (!ready) return;
            string id = s.Id();
            if (id == "") return;
            node.OnReceive(id, s.syncText);
        }

        public void OnSyncOwner(ParleySync s)
        {
            if (!ready) return;
            string id = s.Id();
            if (id == "") return;
            VRCPlayerApi o = Networking.GetOwner(s.gameObject);
            node.OnOwner(id, o != null ? o.displayName : "");
        }

        // =====================================================================
        // The pool of player slots: the id "slot:NAME" lives on whichever pool object
        // its owner claimed. Claim collisions are resolved by re-claiming another one.
        // =====================================================================

        private const int FIRST_SLOT = 2 + NetNode.MAX_PAGES;
        private ParleySync mySlot;

        private bool PlayerHere(string name)
        {
            for (int i = 0; i < node.playerCount; i++) if (node.players[i] == name) return true;
            return false;
        }

        private void ClaimSlot()
        {
            string want = NetNode.SLOT + history.EscapeName(myName);
            ParleySync pick = null;
            for (int i = FIRST_SLOT; i < syncs.Length && pick == null; i++) if (syncs[i].syncId == want) pick = syncs[i];
            for (int i = FIRST_SLOT; i < syncs.Length && pick == null; i++) if (syncs[i].syncId == "") pick = syncs[i];
            for (int i = FIRST_SLOT; i < syncs.Length && pick == null; i++)
            {
                string other = syncs[i].syncId;
                if (other.Length > NetNode.SLOT.Length && !PlayerHere(history.UnescapeName(other.Substring(NetNode.SLOT.Length)))) pick = syncs[i];
            }
            if (pick == null) { hint = "All player slots are taken."; return; }
            Networking.SetOwner(Networking.LocalPlayer, pick.gameObject);
            mySlot = pick;
            pick.Write(want, "");
        }

        // after a claim, make sure nobody else took the same object
        private void CheckSlot()
        {
            if (mySlot == null) { ClaimSlot(); return; }
            VRCPlayerApi o = Networking.GetOwner(mySlot.gameObject);
            if (o == null || !o.isLocal) { mySlot = null; ClaimSlot(); }
        }

        // =====================================================================
        // The loop
        // =====================================================================

        void Update()
        {
            if (!ready) return;
            float t = Time.time;
            if (t >= nextStep)
            {
                nextStep = t + 0.1f;
                if (t >= nextStir)
                {
                    nextStir = t + 0.5f;
                    node.Stir(StirText());
                }
                if (t >= nextOwnerPoll)
                {
                    nextOwnerPoll = t + 1f;
                    for (int i = 0; i < syncs.Length; i++) OnSyncOwner(syncs[i]);
                    CheckSlot();
                }
                node.Step(Networking.GetServerTimeInMilliseconds());
                Drain();
            }
            if (t >= nextUi)
            {
                nextUi = t + 0.25f;
                RefreshAll();
            }
        }

        private string StirText()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (me == null) return Time.realtimeSinceStartup.ToString();
            Vector3 h = me.GetPosition();
            Quaternion r = me.GetRotation();
            return h.x.ToString() + "|" + h.y.ToString() + "|" + h.z.ToString() + "|" + r.x.ToString() + "|" + r.y.ToString() + "|" + Time.realtimeSinceStartup.ToString();
        }

        // carries out what NetNode asked for (see VrSim.Drain for the reference implementation)
        private void Drain()
        {
            for (int i = 0; i < node.outCount; i++)
            {
                string id = node.outId[i];
                ParleySync s = FindSync(id);
                if (s == null) continue;
                if (!Networking.IsOwner(s.gameObject)) { WantOwn(s); continue; }
                s.Write(id, node.outText[i]);
            }
            node.outCount = 0;
            for (int i = 0; i < node.ownWantCount; i++)
            {
                ParleySync s = FindSync(node.ownWant[i]);
                if (s != null) WantOwn(s);
            }
            node.ownWantCount = 0;
            if (node.saveOut != "")
            {
                PlayerData.SetString("parley.save", node.saveOut);   // [VRC?] PlayerData.SetString(key, value)
                node.OnSaveResult(true);
                node.saveOut = "";
            }
        }

        private void WantOwn(ParleySync s)
        {
            if (!Networking.IsOwner(s.gameObject)) Networking.SetOwner(Networking.LocalPlayer, s.gameObject);
        }

        private ParleySync FindSync(string id)
        {
            if (id == NetNode.HUB) return syncs[0];
            if (id == NetNode.RECORDS) return syncs[1];
            if (id.StartsWith(NetNode.PAGE))
            {
                int n = node.map.ParseInt(id.Substring(NetNode.PAGE.Length), -1);
                if (n >= 0 && n < NetNode.MAX_PAGES) return syncs[2 + n];
                return null;
            }
            if (mySlot != null && id == NetNode.SLOT + history.EscapeName(myName)) return mySlot;
            for (int i = FIRST_SLOT; i < syncs.Length; i++) if (syncs[i].syncId == id) return syncs[i];
            return null;
        }

        // =====================================================================
        // Buttons
        // =====================================================================

        public void OnButton(int kind, int index)
        {
            if (!ready) return;
            int nowMs = Networking.GetServerTimeInMilliseconds();
            int p = node.MyPower();
            if (kind == ParleyButton.CHOICE) { OnChoice(index); }
            else if (kind == ParleyButton.BACK) { Back(); }
            else if (kind == ParleyButton.PREV) { if (page > 0) page--; }
            else if (kind == ParleyButton.NEXT) { if ((page + 1) * PAGE < listCount) page++; }
            else if (kind == ParleyButton.SUBMIT)
            {
                if (p < 0) { hint = "Take a seat first."; return; }
                if (node.IsSubmitted()) { node.SubmitOff(); hint = "Submit is off. You can edit again."; }
                else if (node.SubmitOn()) hint = "Submitted. Switch it off to change your orders.";
                else hint = "Orders are not being taken right now.";
            }
            else if (kind == ParleyButton.READY)
            {
                bool now = node.readyPhase == node.PhaseId() && node.myReady;
                node.PressReady(!now);
            }
            else if (kind == ParleyButton.DRAW)
            {
                bool vote = !node.VotedDraw();
                if (!node.VoteDraw(vote)) hint = "You cannot vote for a draw right now.";
                else if (vote) hint = "You voted for a draw. It counts for this phase and needs every player still in the game.";
                else hint = "You took back your draw vote.";
            }
            else if (kind == ParleyButton.PAUSE)
            {
                if (flow.stage == GameFlow.STAGE_PAUSED) node.HostResume(nowMs); else node.HostPause(nowMs);
            }
            else if (kind == ParleyButton.FORCE) { node.HostForceNext(nowMs); }
            else if (kind == ParleyButton.HERE) { node.HostHere(); hint = "Asked to become the host."; }
            else if (kind == ParleyButton.LOAD)
            {
                string code = codeInput != null ? codeInput.text : "";
                if (node.HostLoadCode(code, nowMs)) { hint = "Code loaded. Everyone presses Ready to go on."; if (codeInput != null) codeInput.text = ""; }
                else hint = "Cannot load: " + node.loadError;
            }
            else if (kind == ParleyButton.CLEAR) { ClearSheet(); hint = "Sheet cleared."; }
            RefreshAll();
        }

        private void Back()
        {
            if (screen == SCR_TARGET || screen == SCR_ORDER_TYPE) { screen = SCR_MAIN; selUnit = -1; }
            else if (screen == SCR_SUPPORT_WHO || screen == SCR_CONVOY_WHO) screen = SCR_ORDER_TYPE;
            else if (screen == SCR_SUPPORT_WHERE) screen = SCR_SUPPORT_WHO;
            else if (screen == SCR_CONVOY_WHERE) screen = SCR_CONVOY_WHO;
            else if (screen == SCR_AMOUNT) screen = (moneyCtx == M_EXPENSE) ? SCR_EX_TARGET : (moneyCtx == M_GIVE ? SCR_POWER : SCR_MONEY);
            else if (screen == SCR_EX_TARGET) screen = SCR_EX_TYPE;
            else if (screen == SCR_POWER || screen == SCR_EX_TYPE) screen = SCR_MONEY;
            else if (screen == SCR_CONVERT) screen = SCR_ORDER_TYPE;
            else if (screen == SCR_MONEY) screen = SCR_MAIN;
            else screen = SCR_MAIN;
            page = 0;
        }

        private void OnChoice(int button)
        {
            if (button < 0 || button >= PAGE) return;
            int li = shownIndex[button];
            if (li < 0 || li >= listCount) return;
            int k = listKind[li]; int a = listA[li]; int b = listB[li];
            int nowMs = Networking.GetServerTimeInMilliseconds();
            if (k == K_SEAT) { node.RequestSeat(a); hint = "Asked for " + map.powerName[a] + "."; return; }
            if (k == K_LEAVE) { node.RequestSeat(NetNode.LEAVE_SEAT); hint = "Leaving your seat."; return; }
            if (k == K_START) { if (!node.HostStart(nowMs)) hint = "Cannot start: " + flow.error; return; }
            if (k == K_OFFER) { if (!node.HostLoad(node.offerArchive[a], nowMs)) hint = "Cannot load: " + node.loadError; else hint = "Loaded. Everyone presses Ready to go on."; return; }
            if (k == K_NOTE) return;

            // anything below edits my sheet
            if (node.IsSubmitted()) { hint = "Switch Submit off to change your orders."; return; }
            int power = node.MyPower();
            if (power < 0) return;
            if (k == K_UNIT) { selUnit = a; screen = SCR_ORDER_TYPE; page = 0; return; }
            if (k == K_MONEY) { screen = SCR_MONEY; page = 0; return; }
            if (k == K_MCTX)
            {
                moneyCtx = a; page = 0;
                if (a == M_GIVE) screen = SCR_POWER;
                else if (a == M_EXPENSE) screen = SCR_EX_TYPE;
                else screen = SCR_AMOUNT;
                return;
            }
            if (k == K_POW) { pendPower = a; screen = SCR_AMOUNT; page = 0; return; }
            if (k == K_EXT) { pendType = a; screen = SCR_EX_TARGET; page = 0; return; }
            if (k == K_EXTARGET) { pendTarget = a; screen = SCR_AMOUNT; page = 0; return; }
            if (k == K_AMT)
            {
                if (moneyCtx == M_PAY) pPay = a;
                else if (moneyCtx == M_BORROW1) pBorrow1 = a;
                else if (moneyCtx == M_BORROW2) pBorrow2 = a;
                else if (moneyCtx == M_GIVE) pGive[pendPower] = a;
                else if (moneyCtx == M_EXPENSE && pExCount < 4 && a > 0) { pExType[pExCount] = pendType; pExTarget[pExCount] = pendTarget; pExAmt[pExCount] = a; pExCount++; }
                PushSheet(); screen = SCR_MONEY; page = 0; return;
            }
            if (k == K_CLRMONEY) { ClearMoney(); PushSheet(); screen = SCR_MAIN; return; }
            if (k == K_CONVERTMENU) { screen = SCR_CONVERT; page = 0; return; }
            if (k == K_CONVERT) { pad.SetConvert(selUnit, a, b); Done(); return; }
            if (k == K_BESIEGE) { pad.SetBesiege(selUnit); Done(); return; }
            if (k == K_LIFT) { pad.SetLiftSiege(selUnit); Done(); return; }
            if (k == K_PBUILD) { pAdjust += (pAdjust == "" ? "" : ",") + "N" + b.ToString() + "0" + purse.PlaceChars(a); pAdjustCount++; PushSheet(); return; }
            if (k == K_PDISBAND) { pAdjust += (pAdjust == "" ? "" : ",") + "D" + purse.PlaceChars(a); pAdjustCount++; PushSheet(); return; }
            if (k == K_HOLD) { pad.SetHold(selUnit); Done(); return; }
            if (k == K_MOVE) { screen = SCR_TARGET; page = 0; return; }
            if (k == K_SUPPORT) { screen = SCR_SUPPORT_WHO; page = 0; return; }
            if (k == K_CONVOY) { screen = SCR_CONVOY_WHO; page = 0; return; }
            if (k == K_TARGET) { pad.SetMove(selUnit, a, b == 1); Done(); return; }
            if (k == K_PROV)
            {
                selProv = a;
                screen = screen == SCR_SUPPORT_WHO ? SCR_SUPPORT_WHERE : SCR_CONVOY_WHERE;
                page = 0; return;
            }
            if (k == K_TYPE)
            {
                // support target (a = -1: hold) or convoy destination (b = 1)
                if (b == 1) pad.SetConvoy(selUnit, selProv, a);
                else if (a < 0) pad.SetSupportHold(selUnit, selProv);
                else pad.SetSupportMove(selUnit, selProv, a);
                Done(); return;
            }
            if (k == K_RETREAT)
            {
                if (screen == SCR_MAIN) { selUnit = a; screen = SCR_TARGET; page = 0; return; }
                pad.SetRetreat(selUnit, a); Done(); return;
            }
            if (k == K_BUILD) { pad.AddAdjust(power, b == MapData.ARMY ? Adjudicator.ADJ_BUILD_ARMY : Adjudicator.ADJ_BUILD_FLEET, a); adjustUsed++; Done(); return; }
            if (k == K_DISBAND) { pad.AddAdjust(power, Adjudicator.ADJ_DISBAND, a); adjustUsed++; Done(); return; }
            if (k == K_WAIVE) { pad.AddAdjust(power, Adjudicator.ADJ_WAIVE, -1); adjustUsed++; Done(); return; }
        }

        // an order was chosen: publish the sheet text to the engine and go back to the unit list
        private void Done()
        {
            PushSheet();
            screen = SCR_MAIN; selUnit = -1; selProv = -1; page = 0;
        }

        private void PushSheet()
        {
            int p = node.MyPower();
            if (p < 0) { node.SetSheet(""); return; }
            string t = codec.EncodeOrders(state, pad, p);
            if (rules.kind == Ruleset.KIND_PURSE)
            {
                string m = MoneyItems();
                if (m != "") t += "!" + m;
            }
            node.SetSheet(t);
        }

        private bool IsPurse() { return rules.kind == Ruleset.KIND_PURSE; }

        // the money part of a Purse and Dagger sheet: campaign items in the move phase, D/N items in the adjustment phase
        private string MoneyItems()
        {
            if (state.phase == BoardState.PHASE_ADJUST) return pAdjust;
            if (state.phase != BoardState.PHASE_MOVE) return "";
            string r = "";
            if (pPay > 0) r += "P" + pPay.ToString() + ",";
            for (int q = 0; q < map.powerCount; q++) if (pGive[q] > 0) r += "G" + purse.PowerChar(q) + pGive[q].ToString() + ",";
            if (pBorrow1 > 0) r += "B1" + pBorrow1.ToString() + ",";
            if (pBorrow2 > 0) r += "B2" + pBorrow2.ToString() + ",";
            for (int i = 0; i < pExCount; i++) r += purse.ExpenseItem(pExType[i], pExTarget[i], pExAmt[i]) + ",";
            return r.Length > 0 ? r.Substring(0, r.Length - 1) : "";
        }

        private void ClearMoney()
        {
            pPay = 0; pBorrow1 = 0; pBorrow2 = 0; pExCount = 0; pAdjust = ""; pAdjustCount = 0;
            for (int i = 0; i < pGive.Length; i++) pGive[i] = 0;
        }

        private void ClearSheet()
        {
            if (node.IsSubmitted()) return;
            pad.ClearOrders(); adjustUsed = 0; ClearMoney();
            node.SetSheet("");
            screen = SCR_MAIN; selUnit = -1; selProv = -1; page = 0;
        }

        // =====================================================================
        // The panel
        // =====================================================================

        private void Add(int kind, int a, int b, string label)
        {
            if (listCount >= listKind.Length) return;
            listKind[listCount] = kind; listA[listCount] = a; listB[listCount] = b; listLabel[listCount] = label;
            listCount++;
        }

        private string UnitName(int u)
        {
            return (state.unitType[u] == MapData.FLEET ? "F " : (state.unitType[u] == MapData.GARRISON ? "G " : "A ")) + map.LocName(state.unitLoc[u]);
        }

        private string OrderText(int u)
        {
            int t = pad.oType[u];
            if (t == Adjudicator.HOLD) return "holds";
            if (t == Adjudicator.MOVE) return (pad.oVia[u] ? "convoyed to " : "to ") + map.LocName(pad.oA[u]);
            if (t == Adjudicator.SUPPORT_HOLD) return "supports " + map.provName[pad.oA[u]];
            if (t == Adjudicator.SUPPORT_MOVE) return "supports " + map.provName[pad.oA[u]] + " to " + map.LocName(pad.oB[u]);
            if (t == Adjudicator.CONVOY) return "convoys " + map.provName[pad.oA[u]] + " to " + map.provName[pad.oB[u]];
            return "?";
        }

        // fills the list for the current screen
        private void BuildList()
        {
            listCount = 0;
            int p = node.MyPower();
            int stage = flow.stage;
            if (stage == GameFlow.STAGE_LOBBY)
            {
                for (int i = 0; i < map.powerCount; i++)
                {
                    string who = history.seatName[i];
                    Add(K_SEAT, i, 0, map.powerName[i] + (who == "" ? "  (free)" : "  " + who));
                }
                if (p >= 0) Add(K_LEAVE, 0, 0, "Leave my seat");
                if (node.isHub) Add(K_START, 0, 0, "START GAME (" + flow.SeatedCount().ToString() + " seated)");
                int offers = node.ComputeOffers();
                if (node.isHub) for (int i = 0; i < offers; i++) Add(K_OFFER, i, 0, "Resume: " + node.offerLabel[i]);
                return;
            }
            if (p < 0)
            {
                Add(K_NOTE, 0, 0, "You are watching.");
                if (stage == GameFlow.STAGE_FINISHED) return;
                for (int i = 0; i < map.powerCount; i++)
                    if (rules.Playable(i) && !rules.IsOut(state, i) && !flow.seatPresent[i])
                        Add(K_SEAT, i, 0, "Take over " + map.powerName[i] + (history.seatName[i] == "" ? "  (free)" : "  (" + history.seatName[i] + " is away)"));
                return;
            }
            if (!flow.NeedsOrders(p) || (stage != GameFlow.STAGE_ORDERS && stage != GameFlow.STAGE_PAUSED && stage != GameFlow.STAGE_CLOSING))
            {
                Add(K_NOTE, 0, 0, stage == GameFlow.STAGE_READY ? "Press Ready when you are." : "Nothing to order now.");
                return;
            }
            if (state.phase == BoardState.PHASE_MOVE) BuildMoveList(p);
            else if (state.phase == BoardState.PHASE_RETREAT) BuildRetreatList(p);
            else if (state.phase == BoardState.PHASE_ADJUST) { if (IsPurse()) BuildPurseAdjust(p); else BuildAdjustList(p); }
        }

        private void BuildMoveList(int p)
        {
            if (screen == SCR_MAIN)
            {
                for (int u = 0; u < state.unitCount; u++)
                    if (state.unitPower[u] == p) Add(K_UNIT, u, 0, UnitName(u) + "  " + OrderText(u));
                if (IsPurse()) Add(K_MONEY, 0, 0, "MONEY AND EXPENSES  (ducats: " + purse.Treasury(state, p).ToString() + ")");
            }
            else if (IsPurse() && screen >= SCR_MONEY && screen != SCR_CONVERT) BuildPurseMoney(p);
            else if (screen == SCR_ORDER_TYPE)
            {
                Add(K_HOLD, 0, 0, "Hold");
                if (options.ListMoves(state, selUnit) > 0) Add(K_MOVE, 0, 0, "Move");
                if (options.CanSupportAnything(state, selUnit)) Add(K_SUPPORT, 0, 0, "Support");
                if (state.unitType[selUnit] == MapData.FLEET && options.CanConvoyAnything(state, selUnit)) Add(K_CONVOY, 0, 0, "Convoy");
                if (IsPurse())
                {
                    if (options.ListConversions(state, selUnit) > 0) Add(K_CONVERTMENU, 0, 0, "Convert (enter or leave a city)");
                    Add(K_BESIEGE, 0, 0, "Besiege");
                    Add(K_LIFT, 0, 0, "Lift siege");
                }
            }
            else if (screen == SCR_TARGET)
            {
                int n = options.ListMoves(state, selUnit);
                for (int i = 0; i < n; i++) Add(K_TARGET, options.optA[i], options.optB[i], map.LocName(options.optA[i]) + (options.optB[i] == 1 ? "  (by convoy)" : ""));
            }
            else if (screen == SCR_CONVERT)
            {
                int n = options.ListConversions(state, selUnit);
                for (int i = 0; i < n; i++) Add(K_CONVERT, options.optA[i], options.optB[i], "Become " + (options.optB[i] == MapData.ARMY ? "army" : (options.optB[i] == MapData.FLEET ? "fleet" : "garrison")) + " at " + map.LocName(options.optA[i]));
            }
            else if (screen == SCR_SUPPORT_WHO)
            {
                int n = options.ListSupportable(state, selUnit);
                for (int i = 0; i < n; i++) Add(K_PROV, options.optA[i], 0, "Support " + map.provName[options.optA[i]]);
            }
            else if (screen == SCR_SUPPORT_WHERE)
            {
                int n = options.ListSupportTargets(state, selUnit, selProv);
                for (int i = 0; i < n; i++)
                {
                    int a = options.optA[i];
                    Add(K_TYPE, a, 0, a < 0 ? "...to hold" : "...into " + map.LocName(a));
                }
            }
            else if (screen == SCR_CONVOY_WHO)
            {
                int n = options.ListConvoyArmies(state, selUnit);
                for (int i = 0; i < n; i++) Add(K_PROV, options.optA[i], 0, "Convoy the army in " + map.provName[options.optA[i]]);
            }
            else if (screen == SCR_CONVOY_WHERE)
            {
                int n = options.ListConvoyDestinations(state, selUnit, selProv);
                for (int i = 0; i < n; i++) Add(K_TYPE, options.optA[i], 1, "...to " + map.provName[options.optA[i]]);
            }
        }

        private string[] exName = new string[] { "", "Famine relief", "Pacify a rebellion", "Counter-bribe (protect my unit)", "Bribe a unit to disband", "Bribe a unit to join me", "Turn a garrison autonomous", "Stir up a rebellion", "Assassinate a ruler" };

        private void BuildPurseMoney(int p)
        {
            if (screen == SCR_MONEY)
            {
                Add(K_MCTX, M_PAY, 0, "Repay the bank: " + pPay.ToString());
                Add(K_MCTX, M_GIVE, 0, "Give ducats to a player...");
                Add(K_MCTX, M_BORROW1, 0, "Borrow for 1 year: " + pBorrow1.ToString());
                Add(K_MCTX, M_BORROW2, 0, "Borrow for 2 years: " + pBorrow2.ToString());
                for (int i = 0; i < pExCount; i++) Add(K_NOTE, 0, 0, "Expense " + (i + 1).ToString() + ": " + exName[pExType[i]] + " " + pExAmt[i].ToString());
                if (pExCount < 4) Add(K_MCTX, M_EXPENSE, 0, "Add an expense...");
                Add(K_CLRMONEY, 0, 0, "Clear all money orders");
            }
            else if (screen == SCR_POWER)
            {
                for (int q = 0; q < map.powerCount; q++) if (q != p && purse.Playable(q)) Add(K_POW, q, 0, map.powerName[q] + (pGive[q] > 0 ? "  (now " + pGive[q].ToString() + ")" : ""));
            }
            else if (screen == SCR_EX_TYPE)
            {
                for (int t = 1; t <= 8; t++)
                {
                    if (t == PurseRules.EX_ASSASSINATE && !purse.Has(state, PurseRules.OPT_ASSASSINS)) continue;
                    Add(K_EXT, t, 0, exName[t]);
                }
            }
            else if (screen == SCR_EX_TARGET) BuildExpenseTargets(p);
            else if (screen == SCR_AMOUNT) BuildAmounts(p);
        }

        private void BuildExpenseTargets(int p)
        {
            int t = pendType;
            if (t == PurseRules.EX_ASSASSINATE)
            {
                for (int q = 0; q < map.powerCount; q++) if (q != p && purse.Alive(state, q) && purse.Chits(state, p, q) > 0) Add(K_EXTARGET, q, 0, map.powerName[q]);
                return;
            }
            if (t == PurseRules.EX_RELIEF || t == PurseRules.EX_PACIFY || t == PurseRules.EX_REBEL)
            {
                for (int q = 0; q < map.landCount; q++)
                {
                    if (map.provType[q] == MapData.SEA) continue;
                    bool ok = t == PurseRules.EX_RELIEF ? (state.provFlag[q] & PurseRules.F_FAMINE) != 0
                            : (t == PurseRules.EX_PACIFY ? ((state.provFlag[q] & PurseRules.F_REBEL) != 0 || purse.CityRebels(state, q)) : purse.RebellionCost(state, p, q) > 0);
                    if (ok) Add(K_EXTARGET, q, 0, map.provName[q]);
                }
                return;
            }
            for (int u = 0; u < state.unitCount; u++)
            {
                int loc = state.unitLoc[u];
                bool mine = state.unitPower[u] == p;
                if (t == PurseRules.EX_COUNTER) { if (mine) Add(K_EXTARGET, loc, 0, UnitName(u)); }
                else if (!mine && purse.MinBribe(state, p, t, loc) > 0) Add(K_EXTARGET, loc, 0, UnitName(u) + "  (" + map.powerName[state.unitPower[u]] + ", from " + purse.MinBribe(state, p, t, loc).ToString() + ")");
            }
        }

        private void AddAmount(int v) { Add(K_AMT, v, 0, v == 0 ? "None" : v.ToString() + " ducats"); }

        private void BuildAmounts(int p)
        {
            if (moneyCtx != M_EXPENSE)
            {
                int[] v = new int[] { 0, 3, 6, 9, 12, 15, 18, 24, 30, 36 };
                for (int i = 0; i < v.Length; i++) AddAmount(v[i]);
                return;
            }
            int t = pendType;
            int min = 0;
            if (t == PurseRules.EX_DISBAND || t == PurseRules.EX_BUY || t == PurseRules.EX_AUTONOMOUS) min = purse.MinBribe(state, p, t, pendTarget);
            else if (t == PurseRules.EX_REBEL) min = purse.RebellionCost(state, p, pendTarget);
            if (min > 0)
            {
                AddAmount(min); AddAmount(min + 3); AddAmount(min + 6); AddAmount(min + 12);
            }
            else if (t == PurseRules.EX_RELIEF) { AddAmount(3); AddAmount(6); }
            else if (t == PurseRules.EX_PACIFY) { AddAmount(12); AddAmount(15); }
            else if (t == PurseRules.EX_ASSASSINATE) { AddAmount(12); AddAmount(24); AddAmount(36); }
            else { AddAmount(3); AddAmount(6); AddAmount(9); AddAmount(12); AddAmount(18); }
        }

        // adjustment phase: every unit must be paid for; disbanded units are not (the engine checks the sums)
        private void BuildPurseAdjust(int p)
        {
            Add(K_NOTE, 0, 0, "Ducats: " + purse.Treasury(state, p).ToString() + "   items chosen: " + pAdjustCount.ToString());
            for (int u = 0; u < state.unitCount; u++)
                if (state.unitPower[u] == p) Add(K_PDISBAND, state.unitLoc[u], 0, "Disband " + UnitName(u));
            for (int type = 0; type < map.unitTypeCount; type++)
                for (int loc = 0; loc < map.locCount; loc++)
                    if (purse.BuildOk(state, p, type, PurseRules.CLASS_NORMAL, loc))
                        Add(K_PBUILD, loc, type, "Build " + (type == MapData.ARMY ? "army" : (type == MapData.FLEET ? "fleet" : "garrison")) + " at " + map.LocName(loc));
        }

        private void BuildRetreatList(int p)
        {
            if (screen == SCR_MAIN)
            {
                for (int d = 0; d < state.disCount; d++)
                    if (state.disPower[d] == p)
                    {
                        int to = pad.retDest[d];
                        Add(K_RETREAT, d, 0, (state.disType[d] == MapData.FLEET ? "F " : "A ") + map.LocName(state.disLoc[d]) + "  " + (to >= 0 ? "retreats to " + map.LocName(to) : "disbands"));
                    }
            }
            else
            {
                int n = options.ListRetreats(state, selUnit);
                Add(K_RETREAT, -1, 0, "Disband");
                for (int i = 0; i < n; i++) Add(K_RETREAT, options.optA[i], 0, "Retreat to " + map.LocName(options.optA[i]));
            }
        }

        private void BuildAdjustList(int p)
        {
            int delta = adj.AdjustDelta(state, p);
            if (delta > 0)
            {
                Add(K_NOTE, 0, 0, "You may build " + (delta - adjustUsed).ToString() + " more");
                if (adjustUsed < delta)
                {
                    int n = options.ListBuilds(state, p);
                    for (int i = 0; i < n; i++) Add(K_BUILD, options.optA[i], options.optB[i], (options.optB[i] == MapData.ARMY ? "Build army: " : "Build fleet: ") + map.LocName(options.optA[i]));
                    Add(K_WAIVE, 0, 0, "Waive one build");
                }
            }
            else if (delta < 0)
            {
                Add(K_NOTE, 0, 0, "You must disband " + (-delta - adjustUsed).ToString() + " more");
                if (adjustUsed < -delta)
                {
                    int n = options.ListDisbands(state, p);
                    for (int i = 0; i < n; i++) Add(K_DISBAND, options.optA[i], 0, "Disband " + map.LocName(options.optA[i]));
                }
            }
            else Add(K_NOTE, 0, 0, "No builds or disbands for you.");
        }

        private void RefreshAll()
        {
            // new phase: my old sheet is meaningless
            string phase = node.PhaseId();
            if (phase != lastPhase)
            {
                lastPhase = phase;
                pad.ClearOrders(); adjustUsed = 0; ClearMoney();
                node.SetSheet("");
                screen = SCR_MAIN; selUnit = -1; selProv = -1; page = 0;
            }
            if (phase + "|" + flow.stage.ToString() != boardKey) { boardKey = phase + "|" + flow.stage.ToString(); RefreshBoard(); }

            BuildList();
            int first = page * PAGE;
            for (int i = 0; i < PAGE; i++)
            {
                int li = first + i;
                bool on = li < listCount;
                shownIndex[i] = on ? li : -1;
                if (choiceObjects[i].activeSelf != on) choiceObjects[i].SetActive(on);
                if (on) choiceLabels[i].text = listLabel[li];
            }

            int now = Networking.GetServerTimeInMilliseconds();
            float left = flow.SecondsLeft(node.Now(now));
            string clock = left < 0 ? "" : "  " + ((int)left / 60).ToString() + ":" + (((int)left % 60) < 10 ? "0" : "") + ((int)left % 60).ToString();
            string line = StageName() + "  " + state.PhaseLabel() + clock;
            int votes = flow.stage == GameFlow.STAGE_FINISHED ? 0 : node.DrawVotes();
            if (votes > 0) line += "  draw votes: " + votes.ToString() + " of " + node.DrawVotesNeeded().ToString();
            int p = node.MyPower();
            string you = p < 0 ? "no seat" : map.powerName[p];
            string host = node.acceptedHub == "" ? "no host yet" : "host: " + node.acceptedHub;
            statusText.text = line + "\nYou: " + you + (IsPurse() && p >= 0 ? "  ducats " + purse.Treasury(state, p).ToString() : "") + "   " + host;
            if (wallStatusText != null) wallStatusText.text = line;
            if (wallCodeText != null) wallCodeText.text = node.WallCode();

            string h = hint;
            if (node.noticeCount > 0) h = node.notices[node.noticeCount - 1];
            if (node.alarmCount > 0) h = "ALARM: " + node.alarms[node.alarmCount - 1];
            if (node.setupSummary != "" && flow.stage == GameFlow.STAGE_READY) h = "Loaded position: " + node.setupSummary;
            hintText.text = h;

            sheetSummaryText.text = SheetSummary(p);
            submitLabel.text = node.IsSubmitted() ? "SUBMITTED (tap to edit)" : "Submit orders";
            readyLabel.text = (node.readyPhase == phase && node.myReady) ? "Ready (tap to undo)" : "Ready";
            pauseLabel.text = flow.stage == GameFlow.STAGE_PAUSED ? "Resume" : "Pause";
            bool canDraw = node.CanVoteDraw();
            if (drawButton.activeSelf != canDraw) drawButton.SetActive(canDraw);
            if (canDraw) drawLabel.text = node.VotedDraw() ? "Undo draw" : "Vote draw";
            if (hostButtons.activeSelf != node.isHub) hostButtons.SetActive(node.isHub);
        }

        private string StageName()
        {
            int s = flow.stage;
            if (s == GameFlow.STAGE_LOBBY) return "Lobby";
            if (s == GameFlow.STAGE_ORDERS) return "Negotiate and order";
            if (s == GameFlow.STAGE_PAUSED) return "Paused";
            if (s == GameFlow.STAGE_FINISHED) return state.drawn ? "Draw" : "Game over";
            if (s == GameFlow.STAGE_CLOSING) return "Closing";
            if (s == GameFlow.STAGE_REVEAL) return "Opening orders";
            if (s == GameFlow.STAGE_ANNOUNCE) return "Orders read out";
            if (s == GameFlow.STAGE_READY) return "Ready check";
            return "";
        }

        private string SheetSummary(int p)
        {
            if (p < 0 || flow.stage == GameFlow.STAGE_LOBBY) return "";
            string r = "";
            if (state.phase == BoardState.PHASE_MOVE)
            {
                for (int u = 0; u < state.unitCount; u++)
                    if (state.unitPower[u] == p) r += UnitName(u) + " " + OrderText(u) + "\n";
            }
            else if (state.phase == BoardState.PHASE_RETREAT)
            {
                for (int d = 0; d < state.disCount; d++)
                    if (state.disPower[d] == p) r += map.LocName(state.disLoc[d]) + (pad.retDest[d] >= 0 ? " -> " + map.LocName(pad.retDest[d]) : " disbands") + "\n";
            }
            else if (state.phase == BoardState.PHASE_ADJUST)
            {
                for (int i = 0; i < pad.adjCount; i++)
                {
                    int k = pad.adjKind[i];
                    r += (k == Adjudicator.ADJ_BUILD_ARMY ? "Build army " : (k == Adjudicator.ADJ_BUILD_FLEET ? "Build fleet " : (k == Adjudicator.ADJ_DISBAND ? "Disband " : "Waive"))) + (pad.adjLoc[i] >= 0 ? map.LocName(pad.adjLoc[i]) : "") + "\n";
                }
            }
            if (IsPurse())
            {
                string m = MoneyItems();
                if (m != "") r += "Money: " + m + "\n";
            }
            return r;
        }

        // =====================================================================
        // The board: generated from the map's layout, no art
        // =====================================================================

        private void BuildBoard()
        {
            int w = map.layoutWidth > 0 ? map.layoutWidth : 1000;
            int h = map.layoutHeight > 0 ? map.layoutHeight : 1000;
            for (int i = 0; i < provMarkers.Length; i++)
            {
                bool used = i < map.provCount && map.provX[i] >= 0;
                provMarkers[i].gameObject.SetActive(used);
                if (!used) continue;
                float x = ((float)map.provX[i] / w - 0.5f) * boardWidth;
                float z = (0.5f - (float)map.provY[i] / h) * boardDepth;
                provMarkers[i].localPosition = new Vector3(x, 0f, z);
                provLabels[i].text = map.provId[i];
                Color c = map.provType[i] == MapData.SEA ? new Color(0.45f, 0.62f, 0.78f) : new Color(0.86f, 0.82f, 0.68f);
                provDiscs[i].material.color = c;
            }
        }

        private void RefreshBoard()
        {
            for (int i = 0; i < map.provCount && i < provDiscs.Length; i++)
            {
                if (map.provX[i] < 0) continue;
                if (map.provType[i] == MapData.SEA) continue;
                int o = state.owner[i];
                provDiscs[i].material.color = o >= 0 ? Lighter(PowerColor(o)) : new Color(0.86f, 0.82f, 0.68f);
            }
            for (int u = 0; u < unitMarkers.Length; u++)
            {
                bool on = u < state.unitCount;
                unitMarkers[u].gameObject.SetActive(on);
                if (!on) continue;
                int loc = state.unitLoc[u];
                int prov = map.locProv[loc];
                int w = map.layoutWidth > 0 ? map.layoutWidth : 1000;
                int h = map.layoutHeight > 0 ? map.layoutHeight : 1000;
                float x = ((float)map.provX[prov] / w - 0.5f) * boardWidth;
                float z = (0.5f - (float)map.provY[prov] / h) * boardDepth;
                unitMarkers[u].localPosition = new Vector3(x, 0.03f, z);
                bool fleet = state.unitType[u] == MapData.FLEET;
                unitMarkers[u].localScale = fleet ? new Vector3(0.07f, 0.03f, 0.035f) : new Vector3(0.04f, 0.05f, 0.04f);
                unitRenderers[u].material.color = PowerColor(state.unitPower[u]);
            }
        }

        private Color Lighter(Color c) { return new Color(0.5f + c.r * 0.5f, 0.5f + c.g * 0.5f, 0.5f + c.b * 0.5f); }

        private Color PowerColor(int p)
        {
            string s = map.powerColor[p];
            if (s == null || s.Length < 7) return Color.gray;
            return new Color(Hex(s, 1) / 255f, Hex(s, 3) / 255f, Hex(s, 5) / 255f);
        }

        private int Hex(string s, int at) { return HexDigit(s[at]) * 16 + HexDigit(s[at + 1]); }

        private int HexDigit(char c)
        {
            if (c >= '0' && c <= '9') return c - '0';
            if (c >= 'a' && c <= 'f') return c - 'a' + 10;
            if (c >= 'A' && c <= 'F') return c - 'A' + 10;
            return 0;
        }
    }
}
