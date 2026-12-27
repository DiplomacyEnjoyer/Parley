// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using UdonSharp;

namespace Parley.Engine
{
    /// <summary>
    /// The networking of one headset in the VRChat world (docs/vrchat-sync-design.md).
    /// It never calls VRChat itself. A thin adapter feeds it what VRChat reports (the
    /// shared clock, who joined or left, who owns which object, the last received text of
    /// every synced object, PlayerData that has loaded) and carries out what it asks for
    /// (texts to write into the objects this device owns, a save into this player's own
    /// PlayerData, ownership requests). Tests run it against a simulated VRChat.
    ///
    /// Every synced object is one string:
    ///
    ///   hub        (owner: the hub)    who hosts, the hub epoch, the session start, the
    ///                                  seats, the archive's length and checksum, and the
    ///                                  live state of the phase in progress
    ///   hubrec     (owner: the hub)    the last few resolutions: for each, the live state
    ///                                  and seats just before the phase was resolved
    ///   page0..    (owner: the hub)    the archive, cut into pages
    ///   slot:NAME  (owner: player)     that player's seat request, seal, opening, ready, last
    ///                                  alarm, which hub (epoch, name) they follow, draw vote
    ///
    /// The owner of "hub" runs <see cref="GameFlow"/> for real. Every other device follows:
    /// it loads the hub's live state, and when the hub resolves a phase it resolves the
    /// same phase itself from the hub's record and compares. Sheets and salts exist only
    /// on the player's own device until the hub has frozen the seals.
    /// </summary>
    public class NetNode : UdonSharpBehaviour
    {
        public const string HUB = "hub";
        public const string RECORDS = "hubrec";
        public const string PAGE = "page";
        public const string SLOT = "slot:";
        public const int MAX_PLAYERS = 40;
        public const int MAX_PAGES = 64;
        public const int PAGE_CHARS = 1000;
        public const int KEEP_SEALS = 4;
        public const int KEEP_RECORDS = 3;
        public const int MAX_OUT = 80;
        public const int LEAVE_SEAT = -2;
        public const int SLOT_FIELDS = 16;
        /// <summary>No honest device misses this many hand-overs; a bigger step in hub epochs is ignored.</summary>
        public const int EPOCH_JUMP = 1000;
        /// <summary>How long a device waits for the hub's record of a phase before catching up from the pages unchecked.</summary>
        public const int RECORD_WAIT_MS = 8000;
        /// <summary>How long a new hub may stay behind the others before one of them takes over.</summary>
        public const int BEHIND_WAIT_MS = 5000;
        /// <summary>An opened sheet counts as "must have reached the hub" after this long.</summary>
        public const int OPEN_TRAVEL_SECONDS = 8;
        /// <summary>Longest order sheet the hub accepts. A real one is about 7 characters a unit; the hub sends every sheet on to everybody, so a giant one would choke the game.</summary>
        public const int MAX_SHEET_CHARS = 1500;

        public GameFlow flow;
        public OrderSeal seal;
        public GameCodec codec;
        public GameHistory history;
        public MapData map;

        /// <summary>This device's player (VRChat display name).</summary>
        public string me = "";
        /// <summary>True while this device owns "hub" and runs the game.</summary>
        public bool isHub;
        /// <summary>The hub's shortest gap between two writes of "hub", in seconds.</summary>
        public float hubWriteSeconds = 1;
        /// <summary>
        /// This device's own sending budget, in bytes a second on average (text counted at
        /// two bytes a character), with bursts up to <see cref="burstSeconds"/> of it. The
        /// hub state waits for the budget (up to the heartbeat); records and archive pages
        /// come after it; the player's slot always goes.
        /// </summary>
        public int sendBudgetBytes = 3600;
        public float burstSeconds = 1.5f;
        /// <summary>
        /// Late joiners do not reliably receive synced values on joining, so the hub resends
        /// one archive page and its records, and every device its slot, this often.
        /// </summary>
        public float resendSeconds = 30;
        /// <summary>The hub rewrites "hub" at least this often even when nothing changed.</summary>
        public float heartbeatSeconds = 10;
        /// <summary>A player's shortest gap between two writes of their slot, in seconds.</summary>
        public float slotWriteSeconds = 0.25f;

        // ---- who is here (my view) ----
        public string[] players;
        public int playerCount;

        // ---- received copies of other devices' objects ----
        public string[] slotName;   // player name of each received slot
        public string[] slotText;
        public int slotCount;
        public string hubText = "";
        /// <summary>Wired: used to summarise what a load changed (agreed board setup).</summary>
        public PositionDiff diff;
        /// <summary>Plain-language summary of what the host's last load changed; every device shows it before everyone presses Ready. "" if none.</summary>
        public string setupSummary = "";
        public string recText = "";
        public string[] pageText;
        public string[] owner;      // my view of the owner of hub, hubrec, page0.. (index: 0 hub, 1 hubrec, 2+ pages)

        // ---- the hub text I follow ----
        public int maxEpoch = -1;
        public string acceptedHub = "";
        public int acceptedEpoch = -1;
        public int sessionStartMs;
        public bool haveSession;
        public int hubEpoch;
        public int hubWriteMs;
        public int hubArchiveLen;
        public string hubArchiveSum = "";
        public int hubPages;
        public string hubSeats = "";
        public string hubLive = "";
        private bool followDirty;
        private string lastLoaded = "";
        private int stuckEpoch = -1;
        private int behindEpoch = -1; // the hub epoch that is behind my own game, and since when
        private int behindMs;
        private bool demoted;        // I was hub and have not heard from my successor yet
        private bool wasHub;         // ... or not yet taken over its game: what I resolved after losing the object counts for nothing
        private string lateHub = ""; // the last hub text received while I was hub
        private int stepMs;
        private string waitFor = "";
        private int waitStartMs;

        // ---- my slot ----
        public int seatReq = -1;
        public string sealPhase = "";
        public string mySeal = "";
        public string openPhase = "";
        public string openSeal = "";
        public string openSalt = "";
        public string openSheet = "";
        private int openMs;
        public string readyPhase = "";
        public bool myReady;
        public string drawPhase = "";
        public bool myDraw;
        private int drawMs;
        /// <summary>The slot must be written again (set by every change to it).</summary>
        public bool slotDirty;
        private int lastSlotMs;
        private bool slotEverWritten;

        /// <summary>The player's order sheet (GameCodec order text). Never leaves this device before the freeze.</summary>
        public string sheetText = "";
        // the last few seals this device made, with their salts and sheets
        public string[] keptSeal;
        public string[] keptSalt;
        public string[] keptSheet;
        public string[] keptPhase;
        private int keptNext;
        // per phase: the seal that sat in my seat when I first saw the phase (not mine)
        public string seenPhase = "";
        public string inheritedSeal = "";
        private string alarmedPhase = "";
        // the phase in which this device took (or got back) its seat: in that phase it cannot
        // tell a seal it lost in a restart from one forged in its name
        private int seatSeenPower = -2;
        private string seatSincePhase = "";

        // ---- outputs ----
        /// <summary>Objects to write (id, text). The adapter writes them and clears <see cref="outCount"/>.</summary>
        public string[] outId;
        public string[] outText;
        public int outCount;
        /// <summary>Objects whose ownership this device asks for.</summary>
        public string[] ownWant;
        public int ownWantCount;
        /// <summary>Text to store in this player's PlayerData ("" = nothing to store).</summary>
        public string saveOut = "";
        private string savedSig = "";
        /// <summary>Warnings that name the hub or a player: something was not as it must be.</summary>
        public string[] alarms;
        public int alarmCount;
        /// <summary>Plain notices for the players ("X is now hosting", "your save failed").</summary>
        public string[] notices;
        public int noticeCount;
        /// <summary>Alarms raised on other devices, as "name: text" (each device shares its latest in its slot).</summary>
        public string[] heard;
        public int heardCount;
        private bool stepped;
        private int firstStepMs;

        /// <summary>How many times this device took over the hub's game from the pages without checking the phases in between.</summary>
        public int uncheckedCatchUps;

        // ---- hub side ----
        private int lastHubWriteMs;
        private int lastClaimMs;
        private bool hubWritten;
        private string lastSig = "";
        private string[] pageSent;
        private string[] refusedOpen; // per power: the last opening that did not fit
        private string[] records;
        private int recordCount;
        private bool recDirty;
        private string cacheKey = "";
        private string cacheArchive = "";
        private float tokens;
        private int tokenMs;
        private int lastResendMs;
        private int resendPage;
        private int pageCount = 1;

        // ---- saves seen this session (D) ----
        public string[] saveName;
        public string[] saveText;
        public int saveCount;

        public void Init(GameFlow gameFlow, string myName)
        {
            flow = gameFlow; seal = flow.seal; codec = flow.codec; history = flow.history; map = flow.map;
            me = myName;
            players = new string[MAX_PLAYERS]; playerCount = 0;
            slotName = new string[MAX_PLAYERS]; slotText = new string[MAX_PLAYERS]; slotCount = 0;
            pageText = new string[MAX_PAGES]; pageSent = new string[MAX_PAGES];
            owner = new string[2 + MAX_PAGES];
            for (int i = 0; i < MAX_PAGES; i++) { pageText[i] = ""; pageSent[i] = ""; }
            for (int i = 0; i < owner.Length; i++) owner[i] = "";
            keptSeal = new string[KEEP_SEALS]; keptSalt = new string[KEEP_SEALS]; keptSheet = new string[KEEP_SEALS]; keptPhase = new string[KEEP_SEALS];
            for (int i = 0; i < KEEP_SEALS; i++) { keptSeal[i] = ""; keptSalt[i] = ""; keptSheet[i] = ""; keptPhase[i] = ""; }
            outId = new string[MAX_OUT]; outText = new string[MAX_OUT]; outCount = 0;
            ownWant = new string[MAX_PAGES + 2]; ownWantCount = 0;
            alarms = new string[64]; alarmCount = 0; notices = new string[64]; noticeCount = 0;
            heard = new string[64]; heardCount = 0;
            records = new string[KEEP_RECORDS]; recordCount = 0;
            saveName = new string[MAX_PLAYERS]; saveText = new string[MAX_PLAYERS]; saveCount = 0;
            refusedOpen = new string[map.powerCount];
            for (int i = 0; i < map.powerCount; i++) refusedOpen[i] = "";
            slotDirty = true;
        }

        // =====================================================================
        // Inputs from VRChat
        // =====================================================================

        /// <summary>Unpredictable noise for this device's salts (head and hand positions, tap times).</summary>
        public void Stir(string noise) { seal.Stir(noise); flow.Stir(noise); }

        public void OnPlayerJoined(string name)
        {
            if (name != me && FindPlayer(name) < 0)
            {
                // a newcomer may not receive the current values: send everything again
                slotDirty = true;
                if (isHub) { hubWritten = false; recDirty = true; for (int i = 0; i < MAX_PAGES; i++) pageSent[i] = ""; }
            }
            if (FindPlayer(name) < 0 && playerCount < MAX_PLAYERS) { players[playerCount] = name; playerCount++; }
            if (isHub) flow.PlayerJoined(name);
        }

        public void OnPlayerLeft(string name)
        {
            int i = FindPlayer(name);
            if (i >= 0)
            {
                for (int k = i + 1; k < playerCount; k++) players[k - 1] = players[k];
                playerCount--;
            }
            // the slot copy is kept: a sheet its player opened before leaving still counts
            if (isHub) flow.PlayerLeft(name);
        }

        /// <summary>
        /// Who owns this object now. Call it on VRChat's ownership event and also every tick
        /// with Networking.GetOwner, because that event can be missing or come after
        /// OnPlayerLeft. Nothing happens unless the owner changed.
        /// </summary>
        public void OnOwner(string objectId, string ownerName)
        {
            int k = ObjIndex(objectId);
            if (k < 0 || owner[k] == ownerName) return; // also called every tick with the current owner
            owner[k] = ownerName;
            if (k == 0)
            {
                bool mine = ownerName == me;
                if (mine && !isHub) BecomeHub();
                else if (!mine && isHub)
                {
                    // what I received before I was hub is older than my own state: follow only what the new hub sends
                    isHub = false; hubText = ""; hubLive = ""; followDirty = false; lastLoaded = "";
                    demoted = true; wasHub = true; slotDirty = true;
                    Notice(ownerName + " is now hosting");
                    string late = lateHub; lateHub = "";
                    if (late != "") TakeHub(late);
                }
            }
            else if (ownerName == me && isHub)
            {
                // a page or the record object came to me: write it afresh
                if (k == 1) recDirty = true; else pageSent[k - 2] = "";
            }
        }

        /// <summary>The text of a synced object as just received (VRChat's OnDeserialization).</summary>
        public void OnReceive(string objectId, string text)
        {
            if (text == null) text = "";
            if (objectId == HUB) { TakeHub(text); return; }
            // kept even while this device thinks it is hub: it may be the new hub's, sent before
            // this device has heard that it lost the hub
            if (objectId == RECORDS) { recText = text; followDirty = true; return; }
            int k = ObjIndex(objectId);
            if (k >= 2) { pageText[k - 2] = text; followDirty = true; return; }
            if (objectId.Length > SLOT.Length && objectId.Substring(0, SLOT.Length) == SLOT)
            {
                string name = history.UnescapeName(objectId.Substring(SLOT.Length));
                if (name == me) return;
                int s = FindSlot(name);
                if (s < 0)
                {
                    if (slotCount < MAX_PLAYERS) { s = slotCount; slotCount++; }
                    else
                    {
                        // full of people who have come and gone: reuse the place of one without a seat
                        for (int i = 0; i < slotCount && s < 0; i++) if (FindPlayer(slotName[i]) < 0 && flow.SeatOf(slotName[i]) < 0) s = i;
                        if (s < 0) return;
                    }
                    slotName[s] = name;
                }
                slotText[s] = text;
                string[] f = text.Split('\n');
                if (f.Length != SLOT_FIELDS) return;
                if (f[11] != "") Hear(name + ": " + history.UnescapeName(f[11]));
                // this player has followed a hub that I, the hub, never heard of: move past it, or
                // their device would ignore me as out of date for the rest of the session
                int ep = map.ParseInt(f[12], -1);
                if (isHub && FindPlayer(name) >= 0 && ep >= hubEpoch && ep <= hubEpoch + EPOCH_JUMP
                    && f[13] != history.EscapeName(me) && f[13] != f[1]) // f[1]: it thinks it is hub itself; ownership settles that
                {
                    maxEpoch = ep + 1; hubEpoch = maxEpoch; acceptedEpoch = hubEpoch; hubWritten = false; recDirty = true;
                }
            }
        }

        private void Hear(string text)
        {
            for (int i = 0; i < heardCount; i++) if (heard[i] == text) return;
            if (heardCount < heard.Length) { heard[heardCount] = text; heardCount++; }
        }

        /// <summary>A player's PlayerData has loaded or changed ("" if they have no save).</summary>
        public void OnPlayerData(string name, string text)
        {
            int i = -1;
            for (int k = 0; k < saveCount; k++) if (saveName[k] == name) i = k;
            if (i < 0)
            {
                if (saveCount < MAX_PLAYERS) { i = saveCount; saveCount++; }
                else for (int k = 0; k < saveCount && i < 0; k++) if (FindPlayer(saveName[k]) < 0) i = k;
                if (i < 0) return;
                saveName[i] = name;
            }
            saveText[i] = text == null ? "" : text;
        }

        /// <summary>Whether the last save into this player's PlayerData worked.</summary>
        public void OnSaveResult(bool ok)
        {
            if (!ok) Notice("your save could not be stored; the game goes on, and the others' saves are unaffected");
        }

        private void TakeHub(string text)
        {
            // the next hub's text can come before the news that this device lost the hub
            if (isHub) { lateHub = text; return; }
            string[] f = text.Split('\n');
            if (f.Length != 11 || f[0] != "GH2") return;
            string hub = history.UnescapeName(f[1]);
            int ep = map.ParseInt(f[2], -1);
            if (ep < 0) return;
            // A device that has just stopped being hub follows whoever took the object from it,
            // whatever number it gave itself meanwhile.
            if (demoted)
            {
                if (hub != owner[0]) return;
                demoted = false; maxEpoch = ep; acceptedEpoch = ep - 1; stuckEpoch = -1;
            }
            // A send from a hub that has been replaced can still arrive: ignore anything
            // older than what was already accepted. Equal epochs (two devices that took
            // over at once) go to whoever VRChat says owns the object.
            if (ep < maxEpoch || (haveSession && ep > maxEpoch + EPOCH_JUMP)) return;
            if (ep == maxEpoch && hub != acceptedHub && hub != owner[0]) return;
            if (ep == maxEpoch && hub != acceptedHub)
            {
                // two hubs took the same number: this one is as new to me as any later one
                if (acceptedEpoch == ep) acceptedEpoch = ep - 1;
                if (stuckEpoch == ep) stuckEpoch = -1;
            }
            if (ep != maxEpoch || hub != acceptedHub) slotDirty = true; // tell everyone whom I follow
            maxEpoch = ep; acceptedHub = hub; hubEpoch = ep;
            sessionStartMs = ParseMs(f[3]); haveSession = true;
            hubWriteMs = ParseMs(f[4]);
            hubArchiveLen = map.ParseInt(f[5], -1); hubArchiveSum = f[6]; hubPages = map.ParseInt(f[7], 0);
            hubSeats = f[8]; hubLive = f[9];
            setupSummary = f[10].Replace(SUM_NL, "\n");
            hubText = text;
            followDirty = true;
        }

        // =====================================================================
        // Local player's actions
        // =====================================================================

        public void SetSheet(string ordersText) { sheetText = ordersText == null ? "" : ordersText; }

        public int MyPower() { return flow.SeatOf(me); }

        /// <summary>
        /// Names the phase in progress: the run of the game, the phase's date and a checksum
        /// of the position. Never the archive length: VR keeps only the last few positions,
        /// so the archive stops growing while phases go on (DECISIONS 30). The date moves on
        /// at every resolution, so even a phase in which nothing moved gets a new name.
        /// </summary>
        public string PhaseId() { PosCache(); return posId; }

        // the current position: checksum, place in the calendar, and phase id (cached: Udon is slow)
        private string posKey = "";
        private string posSum = "";
        private string posId = "";
        private int posOrder = -1;

        private void PosCache()
        {
            string key = flow.timeline + "|" + flow.phaseSerial.ToString() + "|" + history.count.ToString();
            if (key == posKey) return;
            posKey = key;
            string b = codec.EncodeBody(flow.state);
            posSum = codec.Checksum(b);
            posOrder = codec.PhaseOrder(flow.state);
            int dot = b.IndexOf('.');
            posId = flow.timeline + "." + (dot > 0 ? b.Substring(0, dot) : "") + "." + posSum;
        }

        private string MySum() { PosCache(); return posSum; }

        private int MyOrder() { PosCache(); return posOrder; }

        // the newest archived position ("" before a game has started)
        private string Newest() { return history.count > 0 ? history.body[history.count - 1] : ""; }

        // whether a position with this checksum is one of the older ones in my archive
        private bool IsOlder(string sum)
        {
            for (int i = 0; i < history.count - 1; i++) if (codec.Checksum(history.body[i]) == sum) return true;
            return false;
        }

        /// <summary>The submit toggle on: seals the sheet as it is now and publishes only the seal.</summary>
        public bool SubmitOn()
        {
            int p = MyPower();
            if (p < 0 || !flow.NeedsSeal(p)) return false;
            int st = flow.stage;
            string pid = PhaseId();
            if (st != GameFlow.STAGE_ORDERS && st != GameFlow.STAGE_PAUSED && st != GameFlow.STAGE_CLOSING) return false;
            if (st == GameFlow.STAGE_CLOSING && sealPhase == pid && mySeal != "") return false;
            string salt = seal.NextSalt();
            string s = seal.Make(salt, p, flow.SealKey(), sheetText);
            keptSeal[keptNext] = s; keptSalt[keptNext] = salt; keptSheet[keptNext] = sheetText; keptPhase[keptNext] = pid;
            keptNext = (keptNext + 1) % KEEP_SEALS;
            sealPhase = pid; mySeal = s; slotDirty = true;
            return true;
        }

        /// <summary>The submit toggle off: withdraws the seal so the sheet can be edited.</summary>
        public bool SubmitOff()
        {
            if (flow.stage != GameFlow.STAGE_ORDERS && flow.stage != GameFlow.STAGE_PAUSED) return false;
            sealPhase = PhaseId(); mySeal = ""; slotDirty = true;
            return true;
        }

        public bool IsSubmitted() { return sealPhase == PhaseId() && mySeal != ""; }

        public void PressReady(bool value) { readyPhase = PhaseId(); myReady = value; slotDirty = true; }

        /// <summary>
        /// This player's vote to end the game as a draw, on or off. It holds for the phase in
        /// progress; the game ends once every surviving player with a seat has voted for it.
        /// </summary>
        public bool VoteDraw(bool value)
        {
            if (!CanVoteDraw()) return false;
            drawPhase = PhaseId(); myDraw = value; drawMs = stepMs; slotDirty = true;
            return true;
        }

        public bool CanVoteDraw()
        {
            int p = MyPower();
            int st = flow.stage;
            return p >= 0 && !flow.rules.IsOut(flow.state, p) && (st == GameFlow.STAGE_ORDERS || st == GameFlow.STAGE_PAUSED || st == GameFlow.STAGE_READY);
        }

        public bool VotedDraw() { return myDraw && drawPhase == PhaseId(); }

        /// <summary>How many players must agree to a draw, and how many do so far (as the hub has it).</summary>
        public int DrawVotesNeeded() { return CountDraw(false); }
        public int DrawVotes() { return CountDraw(true); }

        private int CountDraw(bool votedOnly)
        {
            int c = 0;
            for (int p = 0; p < map.powerCount; p++)
                if (history.seatName[p] != "" && !flow.rules.IsOut(flow.state, p) && (!votedOnly || flow.drawVote[p])) c++;
            return c;
        }

        /// <summary>Asks for a seat; <see cref="LEAVE_SEAT"/> gives up this player's own (lobby only).</summary>
        public void RequestSeat(int power) { seatReq = power; slotDirty = true; }

        /// <summary>"Host here": asks VRChat for the hub objects.</summary>
        public void HostHere()
        {
            // a device that has only just arrived would take over with an empty board
            if (!isHub && acceptedEpoch < 0) { Notice("the game is still loading on this device; try again in a moment"); return; }
            WantOwn(HUB);
        }

        // host-only actions (ignored on other devices)
        public bool HostStart(int nowMs)
        {
            if (!isHub || !flow.StartGame(Now(nowMs))) return false;
            Canonical();
            return true;
        }
        /// <summary>Text for the big wall panel: the current game code, or "" in the lobby. Must always be visible so anyone can photograph it.</summary>
        public string WallCode() { return flow.stage == GameFlow.STAGE_LOBBY ? "" : flow.CurrentCode(); }
        public void HostPause(int nowMs) { if (isHub) flow.Pause(Now(nowMs)); }
        public void HostResume(int nowMs) { if (isHub) flow.Resume(Now(nowMs)); }
        public void HostForceNext(int nowMs) { if (isHub) HubTick(Now(nowMs), true); }

        /// <summary>Host: continue a saved game (an archive from somebody's PlayerData). It comes back waiting for everyone to press Ready.</summary>
        private const string SUM_NL = "\u001f";
        private const int SUMMARY_MAX = 400;

        // runs a load (flow call) so that it comes back waiting for Ready, and records what it changed
        private void BeginLoad() { diff.Hold(flow.state); flow.readyAfterLoad = true; }
        private void EndLoad()
        {
            flow.readyAfterLoad = false;
            string s = diff.SummaryFromHeld(flow.state);
            if (s.Length > SUMMARY_MAX) s = s.Substring(0, SUMMARY_MAX) + "\n...";
            setupSummary = s;
        }

        public bool HostLoad(string archive, int nowMs)
        {
            loadError = "";
            if (!isHub) { loadError = "only the host can load a game"; return false; }
            float now = Now(nowMs);
            BeginLoad();
            bool ok = flow.LoadArchive(archive, now);
            flow.readyAfterLoad = false;
            if (!ok) { loadError = flow.error; return false; }
            EndLoad();
            recordCount = 0; recDirty = true;
            for (int i = 0; i < playerCount; i++) flow.PlayerJoined(players[i]);
            return true;
        }

        /// <summary>Why the last HostLoad / HostLoadCode was refused ("" if it was not).</summary>
        public string loadError = "";

        /// <summary>Host: continue from a pasted game code (one position, no history). It comes back waiting for everyone to press Ready, seats already claimed stay claimed.</summary>
        public bool HostLoadCode(string code, int nowMs)
        {
            loadError = "";
            if (!isHub) { loadError = "only the host can load a game"; return false; }
            if (code == null) code = "";
            code = code.Trim();
            if (code.Length == 0) { loadError = "no game code was pasted"; return false; }
            float now = Now(nowMs);
            BeginLoad();
            bool ok = flow.LoadCode(code, now);
            flow.readyAfterLoad = false;
            if (!ok) { loadError = flow.error; return false; }
            EndLoad();
            recordCount = 0; recDirty = true;
            for (int i = 0; i < playerCount; i++) flow.PlayerJoined(players[i]);
            return true;
        }

        // =====================================================================
        // Every frame (or a few times a second)
        // =====================================================================

        public float Now(int nowMs) { return (nowMs - sessionStartMs) / 1000f; }

        public void Step(int nowMs)
        {
            // VRChat's server time is any whole number, often negative: only differences mean
            // anything, and no value may stand for "not set yet"
            stepMs = nowMs;
            float burst = sendBudgetBytes * burstSeconds;
            if (!stepped) { stepped = true; firstStepMs = nowMs; lastResendMs = nowMs; tokens = burst; }
            else tokens += (nowMs - tokenMs) / 1000f * sendBudgetBytes;
            if (tokens > burst) tokens = burst;
            tokenMs = nowMs;
            if (nowMs - lastResendMs >= (int)(resendSeconds * 1000))
            {
                lastResendMs = nowMs;
                slotDirty = true;
                if (isHub) { recDirty = true; resendPage = (resendPage + 1) % pageCount; pageSent[resendPage] = ""; }
            }
            if (isHub)
            {
                if (!haveSession) { sessionStartMs = nowMs; haveSession = true; }
                HubTick(Now(nowMs), false);
            }
            else if (followDirty && haveSession && hubEpoch != stuckEpoch)
            {
                followDirty = false;
                Follow();
            }
            if (haveSession) PlayerStep(Now(nowMs));
            if (isHub) HubPublish(nowMs);
            if (slotDirty && (!slotEverWritten || nowMs - lastSlotMs >= (int)(slotWriteSeconds * 1000)))
            {
                Put(SLOT + history.EscapeName(me), MySlot());
                slotDirty = false; slotEverWritten = true; lastSlotMs = nowMs;
            }
            SaveIfNew();
        }

        // ---- the player's own device: auto-seal at the deadline, open after the freeze ----
        private void PlayerStep(float now)
        {
            int p = MyPower();
            string pid = PhaseId();
            if (pid != seenPhase)
            {
                seenPhase = pid;
                inheritedSeal = "";
                if (p >= 0 && flow.sealText[p] != "" && FindKept(flow.sealText[p]) < 0)
                {
                    inheritedSeal = flow.sealText[p];
                    // a seal from before my headset restarted (or from the seat's previous
                    // player): it can never be opened, so withdraw it while that is possible
                    if (flow.stage == GameFlow.STAGE_ORDERS || flow.stage == GameFlow.STAGE_PAUSED) { sealPhase = pid; mySeal = ""; slotDirty = true; }
                }
            }
            if (p != seatSeenPower) { seatSeenPower = p; seatSincePhase = pid; }
            if (seatReq == LEAVE_SEAT && (p < 0 || flow.stage != GameFlow.STAGE_LOBBY)) { seatReq = -1; slotDirty = true; }
            if (seatReq >= 0) SettleSeatRequest(p);
            if (p < 0) return;
            int st = flow.stage;
            bool timeUp = (st == GameFlow.STAGE_ORDERS && flow.deadline >= 0 && now >= flow.deadline) || st == GameFlow.STAGE_CLOSING;
            if (timeUp && flow.NeedsSeal(p) && !(sealPhase == pid && mySeal != "") && openPhase != pid) SubmitOn();
            if (st == GameFlow.STAGE_REVEAL)
            {
                CheckFrozen(p, pid, flow.sealText[p], true);
                CheckFairClose(p, pid);
            }
        }

        // A seat request ends once it is answered. Left standing, it would take the seat of
        // whoever got there first the moment that player's headset dropped out.
        private void SettleSeatRequest(int mine)
        {
            if (seatReq == mine) { seatReq = -1; slotDirty = true; return; }
            if (seatReq >= map.powerCount) return;
            string holder = history.seatName[seatReq];
            bool taken = holder != "" && holder != me && flow.seatPresent[seatReq];
            if (!taken && (mine < 0 || flow.stage == GameFlow.STAGE_LOBBY)) return;
            Notice(taken ? map.powerName[seatReq] + " is already taken by " + holder : "you already play " + map.powerName[mine]);
            seatReq = -1; slotDirty = true;
        }

        // The phase closed without my seal although I was here and had to give one: the hub
        // treated me as absent, or said everyone had submitted (E2). A close on time with my
        // seal arriving too late is not this: my device seals at the deadline by itself.
        private void CheckFairClose(int p, string pid)
        {
            if (p < 0 || flow.sealText[p] != "" || !flow.NeedsSeal(p) || alarmedPhase == pid) return;
            if (stepMs - firstStepMs < 15000 || seatSincePhase == pid) return;
            if (flow.closeReason != GameFlow.CLOSED_ALL_SUBMITTED && flow.seatPresent[p]) return;
            alarmedPhase = pid;
            Alarm(acceptedHub + " closed the phase while this device was still writing (" + map.powerName[p] + " was treated as absent)");
        }

        // The hub resolved without the sheet I opened. It sees the others' sheets as they come in,
        // so a hub that could drop one unnoticed could make a rival's units hold at will. Not
        // flagged: a sheet opened so late that it may still have been on its way.
        private void CheckOpeningUsed(int p, string pid, float resolvedAt)
        {
            if (flow.stage != GameFlow.STAGE_REVEAL || flow.opened[p] || openPhase != pid || openSeal != flow.sealText[p]) return;
            bool longAgo = resolvedAt - Now(openMs) > OPEN_TRAVEL_SECONDS;
            bool rushed = resolvedAt - flow.stageBegan < flow.revealFloorSeconds - 1;
            if (!longAgo && !rushed && flow.seatPresent[p]) return;
            Alarm(acceptedHub + " resolved the phase without the orders this device had opened for " + map.powerName[p]);
        }

        // My seat's frozen seal: open it if it is mine; alarm if it is a seal I never made.
        private void CheckFrozen(int p, string pid, string frozen, bool open)
        {
            if (frozen == "" || (openPhase == pid && openSeal == frozen)) return;
            int k = FindKept(frozen);
            if (k >= 0)
            {
                if (open && keptPhase[k] == pid)
                {
                    openPhase = pid; openSeal = frozen; openSalt = keptSalt[k]; openSheet = keptSheet[k]; openMs = stepMs; slotDirty = true;
                }
                return;
            }
            if (frozen == inheritedSeal || seatSincePhase == pid || alarmedPhase == pid) return;
            alarmedPhase = pid;
            Alarm(acceptedHub + " froze a seal for " + map.powerName[p] + " that this device never made");
        }

        // =====================================================================
        // The hub
        // =====================================================================

        private void BecomeHub()
        {
            // first catch up with whatever the old hub sent last
            if (haveSession && hubText != "" && hubEpoch != stuckEpoch)
            {
                Follow();
                // its record of a phase can have arrived without the hub state that goes with it
                for (int i = 0; i < KEEP_RECORDS && history.count > 0 && hubEpoch != stuckEpoch; i++)
                {
                    string rec = FindRecord(flow.timeline, MySum());
                    if (rec == "" || !VerifyRecord(rec)) break;
                }
            }
            isHub = true; demoted = false; lateHub = "";
            // the others may have followed a hub this device never heard of
            for (int i = 0; i < slotCount; i++)
            {
                string[] f = slotText[i].Split('\n');
                int ep = f.Length == SLOT_FIELDS && FindPlayer(slotName[i]) >= 0 ? map.ParseInt(f[12], -1) : -1;
                if (ep > maxEpoch && (!haveSession || ep <= maxEpoch + EPOCH_JUMP)) maxEpoch = ep;
            }
            maxEpoch = maxEpoch + 1; hubEpoch = maxEpoch; acceptedHub = me; acceptedEpoch = hubEpoch;
            for (int p = 0; p < map.powerCount; p++)
                flow.seatPresent[p] = history.seatName[p] != "" && FindPlayer(history.seatName[p]) >= 0;
            // keep the records I received, so a device that missed a resolution can still check it
            recordCount = 0;
            if (recText != "")
            {
                string[] r = recText.Split('\t');
                for (int i = 1; i < r.Length && recordCount < KEEP_RECORDS; i++)
                {
                    // only phases that are over for me: the one I am in I will resolve, and record, myself
                    string[] q = r[i].Split('~');
                    if (map.ParseInt(q[0], int.MaxValue) < MyOrder()) { records[recordCount] = r[i]; recordCount++; }
                }
            }
            recDirty = true; hubWritten = false; lastSig = ""; lastClaimMs = stepMs;
            for (int i = 0; i < MAX_PAGES; i++) pageSent[i] = "";
            WantOwn(RECORDS);
            for (int i = 0; i < MAX_PAGES; i++) WantOwn(PAGE + i.ToString());
            Notice(me + " is now hosting");
        }

        private void HubTick(float now, bool force)
        {
            ReadSlots();
            string pre = flow.LiveState(now);
            string preSeats = SeatsText();
            int preCount = history.count;
            string preBody = Newest();
            string preLine = flow.timeline;
            if (force) flow.ForceNext(now); else flow.Tick(now);
            // resolved: the newest position changed within the same run (the archive need not
            // grow: it is trimmed to the last few positions)
            bool moved = Newest() != preBody;
            if (moved || history.count != preCount) Canonical();
            if (moved && preBody != "" && flow.timeline == preLine) AddRecord(codec.BodyOrder(preBody).ToString() + "~" + preSeats + "~" + Tenths(now) + "~" + pre);
            ReadSlots();
        }

        // Applies what the players' slots say. State-based, so a new hub simply re-reads them.
        private void ReadSlots()
        {
            ApplySlot(me, MySlot(), true);
            for (int i = 0; i < slotCount; i++)
                if (slotText[i] != "") ApplySlot(slotName[i], slotText[i], FindPlayer(slotName[i]) >= 0);
        }

        // A player who has left counts only with a sheet they opened before leaving.
        private void ApplySlot(string name, string text, bool present)
        {
            string[] f = text.Split('\n');
            if (f.Length != SLOT_FIELDS || f[0] != "PS1" || history.UnescapeName(f[1]) != name) return;
            int req = map.ParseInt(f[2], -1);
            int p = flow.SeatOf(name);
            if (present && req >= 0 && req != p && flow.ClaimSeat(req, name)) p = req;
            if (present && req == LEAVE_SEAT && p >= 0 && flow.stage == GameFlow.STAGE_LOBBY) { flow.ReleaseSeat(p); return; }
            if (p < 0) return;
            string pid = PhaseId();
            string sPhase = f[3]; string sSeal = f[4];
            string oPhase = f[5]; string oSeal = f[6]; string oSalt = f[7]; string oSheet = f[8];
            int st = flow.stage;
            if (!present)
            {
                if (st == GameFlow.STAGE_REVEAL && !flow.opened[p] && oPhase == pid && oSeal != "" && oSeal == flow.sealText[p]) TryOpen(p, oSalt, oSheet);
                return;
            }
            // a sheet already opened under an earlier hub pins the seal it opened
            string want = "";
            bool known = false;
            if (oPhase == pid && oSeal != "") { want = oSeal; known = true; }
            else if (sPhase == pid) { want = sSeal; known = true; }
            if (known && (st == GameFlow.STAGE_ORDERS || st == GameFlow.STAGE_PAUSED) && flow.sealText[p] != want)
            {
                if (flow.sealText[p] != "") flow.SetSubmitted(p, false);
                if (want != "") flow.SetSeal(p, want);
            }
            else if (known && st == GameFlow.STAGE_CLOSING && flow.sealText[p] == "" && want != "") flow.SetSeal(p, want);
            if (st == GameFlow.STAGE_REVEAL && !flow.opened[p] && oPhase == pid && oSeal != "" && oSeal == flow.sealText[p])
                TryOpen(p, oSalt, oSheet);
            if (st == GameFlow.STAGE_READY && f[9] == pid)
            {
                bool r = f[10] == "1";
                if (flow.ready[p] != r) flow.SetReady(p, r);
            }
            bool vote = f[14] == pid && f[15] == "1";
            if (flow.drawVote[p] != vote && flow.VoteDraw(p, vote)) Notice("everyone agreed: the game ends in a draw");
        }

        // Each opening is checked once: hashing the same wrong one again on every tick would
        // let a modified client slow the hub down.
        private void TryOpen(int p, string salt, string sheet)
        {
            string text = PhaseId() + "|" + flow.sealText[p] + "|" + salt + "|" + sheet;
            if (refusedOpen[p] == text) return;
            refusedOpen[p] = "";
            if (sheet.Length > MAX_SHEET_CHARS || !flow.Open(p, salt, sheet)) refusedOpen[p] = text;
        }

        private void AddRecord(string rec)
        {
            if (recordCount == KEEP_RECORDS)
            {
                for (int i = 1; i < KEEP_RECORDS; i++) records[i - 1] = records[i];
                recordCount--;
            }
            records[recordCount] = rec; recordCount++;
            recDirty = true;
        }

        // Asks for the record object and the pages in use until this device owns them. Asking
        // once is not enough: when two devices take over shortly after each other, the pages can
        // end up with the one that lost, and then nobody could ever read the game again.
        private void ClaimHubObjects(int nowMs, int pages)
        {
            if (nowMs - lastClaimMs < 2000) return;
            lastClaimMs = nowMs;
            if (owner[1] != me) WantOwn(RECORDS);
            for (int i = 0; i < pages; i++) if (owner[2 + i] != me) WantOwn(PAGE + i.ToString());
        }

        private void HubPublish(int nowMs)
        {
            string archive = CachedArchive();
            int pages = (archive.Length + PAGE_CHARS - 1) / PAGE_CHARS;
            if (pages > MAX_PAGES) { pages = MAX_PAGES; Alarm("the archive is too long for the pages; lower maxArchiveChars"); }
            pageCount = pages < 1 ? 1 : pages;
            ClaimHubObjects(nowMs, pageCount);
            string sum = codec.Checksum(archive);
            string seats = SeatsText();
            string sig = maxEpoch.ToString() + "|" + sum + "|" + seats + "|" + flow.LiveState(0) + "|" + setupSummary;
            bool changed = sig != lastSig;
            int gap = nowMs - lastHubWriteMs;
            bool due = gap >= (int)(heartbeatSeconds * 1000);
            if (!hubWritten || (changed && gap >= (int)(hubWriteSeconds * 1000)) || due)
            {
                string t = "GH2\n" + history.EscapeName(me) + "\n" + hubEpoch.ToString() + "\n" + sessionStartMs.ToString() + "\n" + nowMs.ToString()
                    + "\n" + archive.Length.ToString() + "\n" + sum + "\n" + pages.ToString() + "\n" + seats + "\n" + flow.LiveState(Now(nowMs)) + "\n" + setupSummary.Replace("\n", SUM_NL);
                if (!hubWritten || due || Fits(t))
                {
                    Put(HUB, t);
                    hubWritten = true; lastSig = sig; lastHubWriteMs = nowMs;
                }
                else return; // the hub state goes first; nothing else until it has
            }
            if (recDirty && owner[1] == me)
            {
                string r = RecordHead(hubEpoch, me);
                for (int i = 0; i < recordCount; i++) r += "\t" + records[i];
                if (Fits(r)) { Put(RECORDS, r); recDirty = false; }
            }
            for (int i = 0; i < pages; i++)
            {
                int start = i * PAGE_CHARS;
                int len = archive.Length - start < PAGE_CHARS ? archive.Length - start : PAGE_CHARS;
                string chunk = archive.Substring(start, len);
                if (chunk == pageSent[i] || owner[2 + i] != me) continue;
                if (!Fits(chunk)) break;
                Put(PAGE + i.ToString(), chunk); pageSent[i] = chunk;
            }
        }

        // whether a text fits in the sending budget now
        private bool Fits(string text)
        {
            // a text bigger than the whole burst goes when the budget is full (it is then paid
            // back); otherwise it would never be sent at all
            int need = 2 * text.Length;
            int burst = (int)(sendBudgetBytes * burstSeconds);
            return tokens >= (need < burst ? need : burst);
        }

        private string CachedArchive()
        {
            string key = flow.timeline + "|" + history.count.ToString() + "|" + flow.phaseSerial.ToString() + "|" + SeatNames();
            if (key != cacheKey) { cacheKey = key; cacheArchive = flow.Archive(); }
            return cacheArchive;
        }

        // =====================================================================
        // Following the hub (every device that is not the hub)
        // =====================================================================

        private void Follow()
        {
            if (hubText == "") return;
            string[] lf = hubLive.Split('|');
            if (lf.Length < 8) return;
            string line = lf[1];
            int hst = map.ParseInt(lf[2], -1);
            int hubOrder = map.ParseInt(lf[3], -1);
            string hubSum = lf[4];
            if (hst < 0) return;
            bool hubEmpty = hst == GameFlow.STAGE_LOBBY;
            float writeT = Now(hubWriteMs);

            // a new hub that is still at an earlier phase of this game: it lost the end of its
            // predecessor's messages. It can only play that phase again, without everybody's
            // orders, so if it has not caught up shortly, a device that has the game takes over.
            if (!hubEmpty && line == flow.timeline && history.count > 0 && hubOrder < MyOrder() && hubEpoch > acceptedEpoch && !wasHub)
            {
                if (behindEpoch != hubEpoch) { behindEpoch = hubEpoch; behindMs = stepMs; }
                int p = MyPower();
                // one after the other, so that the devices do not all grab it at once
                if (stepMs - behindMs >= BEHIND_WAIT_MS + 2000 * (p < 0 ? map.powerCount : p))
                {
                    behindMs = stepMs;
                    Notice(acceptedHub + "'s device is behind; this one takes over");
                    WantOwn(HUB);
                }
                followDirty = true;
                return;
            }

            // the hub resolved phases from my position on: check each from its record by
            // resolving it myself. Phases are told apart by their position, never by the
            // archive length (which trimming keeps constant).
            int guard = 0;
            while (!hubEmpty && line == flow.timeline && history.count > 0 && hubSum != MySum() && hubOrder > MyOrder() && guard < KEEP_RECORDS + 1)
            {
                guard++;
                string rec = FindRecord(flow.timeline, MySum());
                if (rec == "")
                {
                    // the record travels in another object and may come a little later than the hub state
                    if (hst == GameFlow.STAGE_FINISHED && DrawInPages()) break; // an agreed draw has no record
                    string pid = PhaseId();
                    if (waitFor != pid) { waitFor = pid; waitStartMs = stepMs; }
                    if (stepMs - waitStartMs < RECORD_WAIT_MS) { followDirty = true; return; }
                    break;
                }
                if (!VerifyRecord(rec)) { stuckEpoch = hubEpoch; return; }
            }

            if (hubEmpty ? history.count == 0 : (history.count > 0 && hubSum == MySum()))
            {
                MirrorSeats(hubSeats);
                string archive = CachedArchive();
                if (archive.Length == hubArchiveLen && codec.Checksum(archive) == hubArchiveSum)
                {
                    LoadHubLive(lf, writeT);
                    return;
                }
            }
            if (!hubEmpty && !wasHub && line == flow.timeline && IsOlder(hubSum))
            {
                // the same hub going backwards is a rewrite (a new one was dealt with above)
                Alarm(acceptedHub + " went back in the game without a roll-back being announced");
                stuckEpoch = hubEpoch;
                return;
            }
            TrySync(lf, writeT, line);
        }

        private void LoadHubLive(string[] lf, float writeT)
        {
            if (hubText == lastLoaded) return;
            int st = map.ParseInt(lf[2], -1);
            if (st == GameFlow.STAGE_ANNOUNCE && flow.stage == GameFlow.STAGE_ANNOUNCE && lf[1] == flow.timeline)
            {
                // I resolved this phase myself and hold the same reading: only take the hub's timing
                int clockT = map.ParseInt(lf[6], -1); int beganT = map.ParseInt(lf[7], 0);
                flow.announceStart = writeT - beganT / 10f;
                flow.stageEnds = clockT < 0 ? -1 : writeT + clockT / 10f;
            }
            else if (!flow.LoadLiveState(hubLive, writeT))
            {
                Alarm(acceptedHub + "'s live state was refused: " + flow.error);
                stuckEpoch = hubEpoch;
                return;
            }
            lastLoaded = hubText;
            acceptedEpoch = hubEpoch;
            wasHub = false;
        }

        // The hub's record of the phase resolved from the position with this checksum, in this run.
        private string FindRecord(string line, string sum)
        {
            if (recText == "") return "";
            string[] r = recText.Split('\t');
            // the last hub's records can outlive it: held against the new hub's result, which may
            // rightly differ in that one phase, they would accuse it of cheating
            if (r[0] != RecordHead(hubEpoch, acceptedHub)) return "";
            for (int i = r.Length - 1; i >= 1; i--) // newest first
            {
                string[] q = r[i].Split('~');
                if (q.Length != 4) continue;
                string[] lf = q[3].Split('|');
                if (lf.Length > 4 && lf[1] == line && lf[4] == sum) return r[i];
            }
            return "";
        }

        private string RecordHead(int epoch, string hub) { return "GR2|" + epoch.ToString() + "|" + history.EscapeName(hub); }

        // Resolves the hub's last phase on this device, from the live state the hub had
        // just before resolving it. Every opened sheet in it is checked against its seal.
        private bool VerifyRecord(string rec)
        {
            string[] q = rec.Split('~');
            float t = map.ParseInt(q[2], 0) / 10f;
            MirrorSeats(q[1]);
            if (!flow.LoadLiveState(q[3], t))
            {
                Alarm(acceptedHub + "'s record of the last phase was refused: " + flow.error);
                return false;
            }
            int p = MyPower();
            // not for a phase that closed before (or just as) this device arrived: a seal in it is
            // from this player's headset before a restart
            if (p >= 0 && t > Now(firstStepMs) + 15)
            {
                CheckFrozen(p, PhaseId(), flow.sealText[p], false);
                if (flow.stage == GameFlow.STAGE_REVEAL || !flow.seatPresent[p]) CheckFairClose(p, PhaseId());
                CheckOpeningUsed(p, PhaseId(), t);
            }
            string before = Newest();
            string line = flow.timeline;
            float ahead = 0;
            for (int k = 1; k <= 4 && Newest() == before; k++) { ahead = 1000 * k; flow.ForceNext(t + ahead); }
            // those times were only to get past the waiting: put the clocks back to when the hub
            // resolved, in case this device becomes the hub before it hears the hub's own timing
            flow.announceStart -= ahead;
            if (flow.stageEnds >= 0) flow.stageEnds -= ahead;
            if (flow.deadline >= 0) flow.deadline -= ahead;
            if (Newest() == before || flow.timeline != line)
            {
                Alarm("could not resolve " + acceptedHub + "'s last phase here");
                return false;
            }
            if (!flow.VerifyLast()) { Alarm(acceptedHub + ": " + flow.error); return false; }
            Canonical();
            // after resolving, the hub's seats are what count (someone may have sat down since)
            // if the hub is at the same point of the calendar now, it must hold what I hold
            string[] hl = hubLive.Split('|');
            if (hl.Length > 4 && hl[1] == flow.timeline && map.ParseInt(hl[3], -1) == MyOrder())
            {
                // the position decides. If only the text about older turns differs (a new hub had
                // resolved the phase before without a late sheet), Follow takes over the hub's.
                MirrorSeats(hubSeats);
                if (hl[4] != MySum())
                {
                    Alarm(acceptedHub + " published a result that differs from this device's own resolution");
                    return false;
                }
            }
            acceptedEpoch = hubEpoch;
            return true;
        }

        // The hub's archive as put together from the pages, "" while some are still on their way.
        private string PagesArchive()
        {
            if (hubPages <= 0 || hubPages > MAX_PAGES) return "";
            string a = "";
            for (int i = 0; i < hubPages; i++) a += pageText[i];
            return a.Length == hubArchiveLen && codec.Checksum(a) == hubArchiveSum ? a : "";
        }

        private bool DrawInPages() { return EndsInDraw(PagesArchive()); }

        private bool EndsInDraw(string archive)
        {
            string[] p = archive.Split(';');
            return p.Length >= 6 && codec.DecodeBody(Body(p[p.Length - 2]), flow.scratch) && flow.scratch.drawn;
        }

        // The archive ends the very phase I am in as a draw, and I, still in the game, have not voted for
        // one. Not when I withdrew my vote only just now: the hub may have counted it before.
        private bool DrawWithoutMe(string archive)
        {
            int p = MyPower();
            if (p < 0 || flow.stage == GameFlow.STAGE_FINISHED || flow.rules.IsOut(flow.state, p) || VotedDraw() || seatSincePhase == PhaseId()) return false;
            if (drawPhase == PhaseId() && stepMs - drawMs < OPEN_TRAVEL_SECONDS * 1000) return false;
            string[] q = archive.Split(';');
            return q.Length >= 7 && Body(q[q.Length - 3]) == Newest() && EndsInDraw(archive);
        }

        // Rebuilds the hub's archive from the pages and adopts it, if it may replace mine.
        private void TrySync(string[] lf, float writeT, string line)
        {
            string a = PagesArchive();
            if (a == "") return; // pages still on their way
            int verdict = Compare(a, line == flow.timeline);
            if (wasHub && verdict >= 2 && verdict <= 4) Notice("caught up with the new host");
            else if (verdict == 3)
            {
                if (hubEpoch > acceptedEpoch) Notice("the new host resolved the last phase again; its result stands");
                else
                {
                    Alarm(acceptedHub + " rewrote the history of the game");
                    stuckEpoch = hubEpoch;
                    return;
                }
            }
            else if (verdict == 4)
            {
                Alarm(acceptedHub + " rewrote the history of the game");
                stuckEpoch = hubEpoch;
                return;
            }
            else if (verdict == 2) Notice(acceptedHub + " rolled the game back");
            else if (verdict == 5) Notice(acceptedHub + " loaded another game");
            if (DrawWithoutMe(a))
            {
                Alarm(acceptedHub + " ended the game as a draw, but " + map.powerName[MyPower()] + " had not agreed");
                stuckEpoch = hubEpoch;
                return;
            }
            if (!flow.LoadArchive(a, writeT)) { Alarm(acceptedHub + "'s archive was refused: " + flow.error); stuckEpoch = hubEpoch; return; }
            if (verdict == 1 && !flow.state.drawn) uncheckedCatchUps++;
            MirrorSeats(hubSeats);
            lastLoaded = "";
            LoadHubLive(lf, writeT);
        }

        // 0 = I have no game yet, 1 = it extends mine, 2 = it is a beginning of mine (roll-back),
        // 3 = differs from mine only in my last phase, 4 = differs earlier, 5 = unrelated game.
        // Archives may be trimmed to their newest positions, so they are aligned on a position
        // both hold. Two stretches of the same run that share none are told apart by the date.
        private int Compare(string archive, bool sameLine)
        {
            if (history.count == 0) return 0;
            string[] p = archive.Split(';');
            int n = p.Length - 5;
            if (n <= 0) return 5;
            // align on the oldest position both hold (trimming drops the oldest first)
            int offMine = -1; int offTheirs = -1;
            string first = Body(p[4]);
            for (int i = 0; i < history.count && offMine < 0; i++) if (history.body[i] == first) { offMine = i; offTheirs = 0; }
            if (offMine < 0)
                for (int j = 0; j < n && offTheirs < 0; j++) if (Body(p[4 + j]) == history.body[0]) { offTheirs = j; offMine = 0; }
            if (offMine < 0)
            {
                if (!sameLine) return 5;
                // the same run, further on than anything I hold (I was away for a while)
                return codec.BodyOrder(first) > codec.BodyOrder(history.body[history.count - 1]) ? 1 : 4;
            }
            int k = 0;
            while (offMine + k < history.count && offTheirs + k < n && history.body[offMine + k] == Body(p[4 + offTheirs + k])) k++;
            if (offMine + k == history.count) return 1;
            if (offTheirs + k == n) return 2;
            if (offMine + k == history.count - 1) return 3;
            return 4;
        }

        private string Body(string entry)
        {
            int plus = entry.IndexOf('+');
            return plus < 0 ? entry : entry.Substring(0, plus);
        }

        // =====================================================================
        // Saves
        // =====================================================================

        private void SaveIfNew()
        {
            if (history.count == 0 || MyPower() < 0) return;
            if (!isHub && (hubEpoch == stuckEpoch || acceptedEpoch < 0)) return;
            string sig = PhaseId();
            if (sig == savedSig) return;
            savedSig = sig;
            saveOut = CachedArchive();
        }

        // Every device holds the board exactly as decoded from the latest archived position.
        // The engine lists units in the order it happened to create them, and the order text
        // in the archive follows that order, so without this a hub that started the game
        // and a device that loaded it would write the same orders in a different order.
        private void Canonical()
        {
            if (history.count > 0) codec.DecodeBody(history.body[history.count - 1], flow.state);
        }

        // =====================================================================
        // Resuming next session: what the saves of the players present offer
        // =====================================================================

        /// <summary>Per offered game: the newest archive, how many present players' saves belong to it, and its phase.</summary>
        public string[] offerArchive;
        public int[] offerHolders;
        public string[] offerLabel;
        public int offerCount;

        /// <summary>
        /// Groups the saves of everybody present: two saves are the same game if one archive
        /// continues the other (the one further on is newer; saves keep only the newest
        /// positions, so they are matched by position, not length). A save that conflicts with the
        /// others (edited, or from before a roll-back) is its own group. Groups held by more
        /// players come first.
        /// </summary>
        public int ComputeOffers()
        {
            offerArchive = new string[MAX_PLAYERS]; offerHolders = new int[MAX_PLAYERS]; offerLabel = new string[MAX_PLAYERS];
            offerCount = 0;
            for (int i = 0; i < saveCount; i++)
            {
                if (saveText[i] == "" || FindPlayer(saveName[i]) < 0 || history.PeekMap(saveText[i]) != map.mapId + "." + map.hash) continue;
                bool placed = false;
                for (int g = 0; g < offerCount && !placed; g++)
                {
                    int rel = Related(saveText[i], offerArchive[g]);
                    if (rel < 0) continue;
                    if (rel == 1) offerArchive[g] = saveText[i];
                    offerHolders[g]++;
                    placed = true;
                }
                if (!placed && offerCount < MAX_PLAYERS) { offerArchive[offerCount] = saveText[i]; offerHolders[offerCount] = 1; offerCount++; }
            }
            // most holders first (a few entries: a simple exchange sort)
            for (int a = 0; a < offerCount; a++)
                for (int b = a + 1; b < offerCount; b++)
                    if (offerHolders[b] > offerHolders[a])
                    {
                        string t = offerArchive[a]; offerArchive[a] = offerArchive[b]; offerArchive[b] = t;
                        int h = offerHolders[a]; offerHolders[a] = offerHolders[b]; offerHolders[b] = h;
                    }
            for (int g = 0; g < offerCount; g++)
            {
                string[] p = offerArchive[g].Split(';');
                string last = p.Length >= 6 ? Body(p[p.Length - 2]) : "";
                int dot = last.IndexOf('.');
                offerLabel[g] = dot > 0 ? last.Substring(0, dot) : last;
            }
            return offerCount;
        }

        // -1 unrelated, 0 the same positions, 1 a extends b, 2 b extends a
        private int Related(string a, string b)
        {
            string[] pa = a.Split(';'); string[] pb = b.Split(';');
            int na = pa.Length - 5; int nb = pb.Length - 5;
            if (na <= 0 || nb <= 0) return -1;
            int offA = -1; int offB = -1;
            string firstB = Body(pb[4]);
            for (int i = 0; i < na && offA < 0; i++) if (Body(pa[4 + i]) == firstB) { offA = i; offB = 0; }
            if (offA < 0)
            {
                string firstA = Body(pa[4]);
                for (int j = 0; j < nb && offB < 0; j++) if (Body(pb[4 + j]) == firstA) { offB = j; offA = 0; }
            }
            if (offA < 0)
            {
                // Saves keep only the newest positions, so a player who missed a few phases
                // shares none with the others. Same seats and timers, and one wholly later
                // than the other: the same game, further on.
                if (pa[2] != pb[2] || pa[3] != pb[3]) return -1;
                if (codec.BodyOrder(Body(pa[4])) > codec.BodyOrder(Body(pb[pb.Length - 2]))) return 1;
                if (codec.BodyOrder(Body(pb[4])) > codec.BodyOrder(Body(pa[pa.Length - 2]))) return 2;
                return -1;
            }
            int k = 0;
            while (offA + k < na && offB + k < nb && Body(pa[4 + offA + k]) == Body(pb[4 + offB + k])) k++;
            bool endA = offA + k == na; bool endB = offB + k == nb;
            if (endA && endB) return 0;
            if (endB) return 1;
            if (endA) return 2;
            return -1;
        }

        /// <summary>Host: go back to the start of an earlier phase (an index into the archive). Every device follows.</summary>
        public bool HostRollBack(int historyIndex, int nowMs)
        {
            if (!isHub) return false;
            if (!flow.RollBack(historyIndex, Now(nowMs))) return false;
            recordCount = 0; recDirty = true;
            for (int i = 0; i < playerCount; i++) flow.PlayerJoined(players[i]);
            return true;
        }

        // =====================================================================
        // Small helpers
        // =====================================================================

        private string MySlot()
        {
            return "PS1\n" + history.EscapeName(me) + "\n" + seatReq.ToString() + "\n" + sealPhase + "\n" + mySeal + "\n" + openPhase + "\n" + openSeal
                + "\n" + openSalt + "\n" + openSheet + "\n" + readyPhase + "\n" + (myReady ? "1" : "0")
                + "\n" + (alarmCount > 0 ? history.EscapeName(alarms[alarmCount - 1]) : "")
                + "\n" + maxEpoch.ToString() + "\n" + history.EscapeName(acceptedHub)
                + "\n" + drawPhase + "\n" + (myDraw ? "1" : "0");
        }

        private string SeatsText()
        {
            string r = "";
            for (int p = 0; p < map.powerCount; p++)
            {
                if (p > 0) r += ",";
                r += history.EscapeName(history.seatName[p]) + (flow.seatPresent[p] ? "+" : "-");
            }
            return r;
        }

        private string SeatNames()
        {
            string r = "";
            for (int p = 0; p < map.powerCount; p++) r += history.seatName[p] + ",";
            return r;
        }

        private void MirrorSeats(string text)
        {
            string[] s = text.Split(',');
            if (s.Length != map.powerCount) return;
            for (int p = 0; p < map.powerCount; p++)
            {
                if (s[p].Length == 0) continue;
                history.seatName[p] = history.UnescapeName(s[p].Substring(0, s[p].Length - 1));
                flow.seatPresent[p] = s[p][s[p].Length - 1] == '+';
            }
        }

        private int FindPlayer(string name)
        {
            for (int i = 0; i < playerCount; i++) if (players[i] == name) return i;
            return -1;
        }

        private int FindSlot(string name)
        {
            for (int i = 0; i < slotCount; i++) if (slotName[i] == name) return i;
            return -1;
        }

        private string SlotOf(string name)
        {
            int s = FindSlot(name);
            return s < 0 ? "" : slotText[s];
        }

        private int FindKept(string s)
        {
            if (s == "") return -1;
            for (int i = 0; i < KEEP_SEALS; i++) if (keptSeal[i] == s) return i;
            return -1;
        }

        private int ObjIndex(string id)
        {
            if (id == HUB) return 0;
            if (id == RECORDS) return 1;
            if (id.Length > PAGE.Length && id.Substring(0, PAGE.Length) == PAGE)
            {
                int i = map.ParseInt(id.Substring(PAGE.Length), -1);
                if (i >= 0 && i < MAX_PAGES) return 2 + i;
            }
            return -1;
        }

        private void Put(string id, string text)
        {
            tokens -= 2 * text.Length;
            for (int i = 0; i < outCount; i++) if (outId[i] == id) { outText[i] = text; return; }
            if (outCount >= MAX_OUT) return;
            outId[outCount] = id; outText[outCount] = text; outCount++;
        }

        private void WantOwn(string id)
        {
            for (int i = 0; i < ownWantCount; i++) if (ownWant[i] == id) return;
            if (ownWantCount < ownWant.Length) { ownWant[ownWantCount] = id; ownWantCount++; }
        }

        // A server time as written by ToString: any int, so not MapData.ParseInt, which stops at a
        // thousand million. Counts downwards because the smallest int has no positive twin.
        private int ParseMs(string s)
        {
            int i = s.Length > 0 && s[0] == '-' ? 1 : 0;
            if (s.Length == i || s.Length > i + 10) return 0;
            bool neg = i == 1;
            int v = 0;
            for (; i < s.Length; i++)
            {
                int d = s[i] - '0';
                if (d < 0 || d > 9 || v < -214748364 || (v == -214748364 && d > (neg ? 8 : 7))) return 0;
                v = v * 10 - d;
            }
            return neg ? v : -v;
        }

        private string Tenths(float seconds)
        {
            int t = (int)(seconds * 10 + 0.5f);
            return t.ToString();
        }

        private void Alarm(string text)
        {
            for (int i = 0; i < alarmCount; i++) if (alarms[i] == text) return;
            if (alarmCount < alarms.Length) { alarms[alarmCount] = text; alarmCount++; }
            slotDirty = true;
        }

        private void Notice(string text)
        {
            if (noticeCount == notices.Length)
            {
                for (int i = 1; i < notices.Length; i++) notices[i - 1] = notices[i];
                noticeCount--;
            }
            notices[noticeCount] = text; noticeCount++;
        }
    }
}
