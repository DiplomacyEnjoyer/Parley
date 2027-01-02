// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Meeting in the villa: who is there, where they stand, who is behind which locked door.
// Voices never pass through here. Browsers send them straight to each other (WebRTC); this
// server only introduces them, and says who is in which talking room so that a browser
// knows whom to leave out. See docs/browser-villa.md.
using System.Collections.Concurrent;
using System.Net.WebSockets;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using System.Threading.Channels;
using Parley.Engine;

namespace Parley.Web;

public sealed class Meet
{
    public const int MaxPeople = 24, MaxMessage = 32 * 1024, MaxNumbers = 24;

    private sealed class Guest
    {
        public int Id;
        public string Name = "", Key = "", Token = "", Claim = "", Zone = "";
        public string Power = "", Look = ""; // Look: the character they chose, as costume-head-tone
        public bool Watch; // only here to look on
        public bool Here; // at the war table
        public JsonNode Pose;
        public WebSocket Socket;
        public readonly CancellationTokenSource Gone = new();
        public readonly Channel<string> Out = Channel.CreateBounded<string>(new BoundedChannelOptions(3000) { SingleReader = true });
        public double Allowance = 800; public DateTime Checked = DateTime.UtcNow; public DateTime LastMusic = DateTime.MinValue, LastScope = DateTime.MinValue;

        /// <summary>A guest too slow to keep up is let go; their browser comes back by itself.</summary>
        public void Send(string text) { if (!Out.Writer.TryWrite(text)) Gone.Cancel(); }

        /// <summary>At most 100 messages a second on average, 800 in a burst: whoever joins sixteen others introduces themselves to each of them at once.</summary>
        public bool MaySpeak()
        {
            var now = DateTime.UtcNow;
            Allowance = Math.Min(800, Allowance + (now - Checked).TotalSeconds * 100); Checked = now;
            if (Allowance < 1) return false;
            Allowance -= 1; return true;
        }
    }

    private sealed class Door { public bool Locked; public readonly HashSet<int> Knocking = new(), Pass = new(); } // Pass: for whom the locked door stands open just now

    private sealed class House
    {
        public string Code = "", GameId = "", Board = "", World = "";
        public bool Fog;
        public int LastYear; // of the next game here; 0 = until somebody wins
        public int NextId = 1;
        // the lobby, for as long as there is no game: who decides, which countries nobody plays, and how they are given out
        public string HostKey = "";
        public string[] Out; public int OutFor; // the host's own choice, made for that many players; null = as the browsers suggest for the number present (wwwroot/villa/lobby.js)
        public bool Lot = true;
        public readonly Dictionary<int, Guest> Guests = new();
        public readonly Dictionary<string, Door> Doors = new();
        public bool Closed;
        public string Music = "off"; public int MusicSeed; public long MusicSince; public int MusicBy; public readonly Dictionary<string, string> Scopes = new(); // where the telescope of a room points; what the gramophone plays: a station, a number that fixes its order, and when it began (wwwroot/villa/music.js)
    }

    private readonly ConcurrentDictionary<string, House> houses = new();
    private readonly Lobby lobby;
    public Meet(Lobby lobby) { this.lobby = lobby; }

    /// <summary>How the orders are read out in games that begin in a lobby (Lobby.ApplySettings).</summary>
    public string Announce = "importance";

    public static bool GoodCode(string code) => code != null && Regex.IsMatch(code, "^[a-z0-9-]{4,40}$");

    private static string Json(object o) => JsonSerializer.Serialize(o);
    private static void All(House h, string text, int except = 0) { foreach (var g in h.Guests.Values) if (g.Id != except) g.Send(text); }
    private static object Card(Guest g) => new { id = g.Id, name = g.Name, power = g.Power, look = g.Look, zone = g.Zone, d = g.Pose };
    private static object DoorCard(House h) => h.Doors.ToDictionary(d => d.Key, d => new { locked = d.Value.Locked, knocking = d.Value.Knocking.ToArray(), pass = d.Value.Pass.ToArray() });
    private static object MusicCard(House h) => new { st = h.Music, seed = h.MusicSeed, since = h.MusicSince, by = h.MusicBy, now = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds() };
    private static void TellDoors(House h) => All(h, Json(new { t = "doors", doors = DoorCard(h) }));
    /// <summary>The one who decides: whoever came first or was handed the part. While they are away it is the one who has been here longest.</summary>
    private static Guest Host(House h) => h.Guests.Values.FirstOrDefault(g => g.Key == h.HostKey) ?? h.Guests.Values.MinBy(g => g.Id);
    private static int Players(House h) => h.Guests.Values.Count(g => !g.Watch);
    private static object PartyCard(House h) => new { host = Host(h)?.Id ?? 0, lot = h.Lot, @out = h.OutFor == Players(h) ? h.Out : null, watch = h.Guests.Values.Where(g => g.Watch).Select(g => g.Id).ToArray() };
    private static void TellParty(House h) { if (h.GameId == "") All(h, Json(new { t = "party", party = PartyCard(h) })); }
    /// <summary>The game's clock wants to know who is at the war table (Gather.cs). Whoever only looks on is not waited for.</summary>
    private void Count(House h)
    {
        if (h.GameId == "" || !lobby.Games.TryGetValue(h.GameId, out var wg)) return;
        lock (wg) { var play = h.Guests.Values.Where(g => wg.Players.TryGetValue(g.Token, out var p) && wg.G.Flow.SeatOf(p.Name) >= 0).ToArray();
        wg.Away = play.Count(g => !g.Here); wg.Guests = play.Length; }
    }

    private static void TellWho(House h, Guest g) => All(h, Json(new { t = "who", who = Card(g) }));

    public async Task Run(WebSocket socket, string code)
    {
        Guest me = null; House house = null;
        try
        {
            using var hurry = new CancellationTokenSource(TimeSpan.FromSeconds(15));
            var hello = Parse(await Receive(socket, hurry.Token));
            if (Text(hello, "t") != "hello") return;
            me = new Guest { Socket = socket, Name = CleanName(Text(hello, "name")), Key = Text(hello, "key"), Token = Text(hello, "token"), Claim = Text(hello, "power"), Watch = Yes(hello, "watch"), Look = GoodLook(Text(hello, "look")) };
            if (me.Key == "") me.Key = Guid.NewGuid().ToString();
            while (true)
            {
                house = houses.GetOrAdd(code, c => new House { Code = c, GameId = lobby.InVilla(c)?.Id ?? "" }); // an unfinished game is still on the table
                lock (house)
                {
                    if (house.Closed) continue; // the last guest left a moment ago; open it afresh
                    // the same browser coming back replaces its old, perhaps half-dead, connection
                    var old = house.Guests.Values.FirstOrDefault(g => g.Key == me.Key);
                    if (old != null) { Leave(house, old, false); old.Gone.Cancel(); }
                    if (house.Guests.Count >= MaxPeople) { me.Send(Json(new { t = "full" })); break; }
                    me.Id = house.NextId++;
                    me.Power = PowerFor(house, me);
                    if (house.Board == "") house.Fog = GameFor(code)?.Fog ?? hello["fog"] is JsonValue fv && fv.TryGetValue(out bool fog) && fog;
                    if (house.Board == "") house.LastYear = GameFor(code)?.G.Flow.lastYear ?? (Number(hello, "last", out int last) ? GoodYear(last) : 0);
                    if (house.Board == "") house.Board = BoardFor(code) is var b && b != "" ? b : Regex.IsMatch(Text(hello, "board"), "^[a-z0-9]{3,16}$") ? Text(hello, "board") : "europe";
                    if (house.World == "")
                    {
                        // the first guest's browser says which world this is and which of its rooms can be locked
                        string kept = WorldFor(code), asked = Text(hello, "world");
                        house.World = kept != "" ? kept : Regex.IsMatch(asked, "^[a-z0-9]{3,16}$") ? asked : "villa";
                    }
                    if (house.Doors.Count == 0 && Text(hello, "world") == house.World && hello["rooms"] is JsonArray rooms)
                        foreach (var r in rooms.Take(8)) if (r is JsonValue v && v.TryGetValue(out string key) && Regex.IsMatch(key, "^[a-z]{2,12}$")) house.Doors.TryAdd(key, new Door());
                    house.Guests[me.Id] = me;
                    if (house.HostKey == "") house.HostKey = me.Key;
                    me.Send(Json(new { t = "welcome", id = me.Id, game = house.GameId, board = house.Board, fog = house.Fog, last = house.LastYear, world = house.World, now = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds(), you = Card(me), party = PartyCard(house), guests = house.Guests.Values.Where(g => g != me).Select(Card), doors = DoorCard(house), ice = Ice(), music = MusicCard(house) }));
                    All(house, Json(new { t = "join", who = Card(me) }), me.Id);
                    TellParty(house); Count(house);
                }
                break;
            }
            var writing = Write(me);
            if (me.Id == 0) { me.Out.Writer.Complete(); await writing; return; }
            while (true)
            {
                var text = await Receive(socket, me.Gone.Token);
                if (text == null) break;
                if (!me.MaySpeak()) continue;
                var m = Parse(text); if (m == null) continue;
                lock (house) if (house.Guests.ContainsKey(me.Id)) Handle(house, me, m);
            }
        }
        catch (Exception e) when (e is OperationCanceledException or WebSocketException or IOException) { /* they are gone */ }
        finally
        {
            if (house != null && me != null && me.Id != 0) lock (house) Leave(house, me, true);
            if (me != null) { me.Gone.Cancel(); me.Out.Writer.TryComplete(); }
            try { if (socket.State is WebSocketState.Open or WebSocketState.CloseReceived) await socket.CloseOutputAsync(WebSocketCloseStatus.NormalClosure, "", new CancellationTokenSource(2000).Token); } catch { /* already closed */ }
        }
    }

    /// <summary>For the front door: who is already in, and which countries are taken.</summary>
    public object Who(string code)
    {
        if (!houses.TryGetValue(code, out var h)) return new { board = BoardFor(code), fog = GameFor(code)?.Fog ?? false, last = GameFor(code)?.G.Flow.lastYear ?? 0, world = WorldFor(code), names = Array.Empty<string>(), powers = Array.Empty<string>() };
        lock (h) return new { board = h.Board, fog = h.Fog, last = h.LastYear, world = h.World, names = h.Guests.Values.Select(g => g.Name).ToArray(), powers = h.Guests.Values.Select(g => g.Power).Where(p => p != "").ToArray() };
    }

    /// <summary>The unfinished game that is on the table of this villa, or null.</summary>
    private WebGame GameFor(string code) => code.StartsWith("game-") && lobby.Games.TryGetValue(code[5..], out var named) ? named : lobby.InVilla(code);

    /// <summary>What the browser calls the board of a map (wwwroot/villa/boards.js). Every map but the first two goes by its own id.</summary>
    public static string BoardOf(string mapId) => mapId switch { "standard" => "europe", "italy1454" => "italy", _ => mapId };

    /// <summary>A villa opened for a game has that game's board on its table; otherwise the first guest chooses ("").</summary>
    private string BoardFor(string code)
    {
        var g = GameFor(code);
        return g == null ? "" : BoardOf(g.G.Map.mapId);
    }

    /// <summary>A game goes on in the world where it was started ("" when it has none yet).</summary>
    private string WorldFor(string code) => GameFor(code)?.World ?? "";

    /// <summary>The game remembers its villa, also while everybody is away and across a restart.</summary>
    private void Keep(House h)
    {
        if (!lobby.Games.TryGetValue(h.GameId, out var wg)) return;
        lock (wg) { wg.Villa = h.Code; wg.World = h.World; lobby.Save(wg); }
    }

    private void Leave(House h, Guest g, bool close)
    {
        if (!h.Guests.Remove(g.Id)) return;
        All(h, Json(new { t = "left", id = g.Id }));
        foreach (var d in h.Doors.Values) { d.Knocking.Remove(g.Id); d.Pass.Remove(g.Id); }
        Emptied(h, g.Zone); TellDoors(h); TellParty(h); Count(h);
        if (close && h.Guests.Count == 0) { h.Closed = true; houses.TryRemove(new KeyValuePair<string, House>(h.Code, h)); }
    }

    /// <summary>A room with nobody in it is never locked: nobody could open it again.</summary>
    private static void Emptied(House h, string zone)
    {
        if (zone == "" || h.Guests.Values.Any(g => g.Zone == zone)) return;
        h.Doors[zone].Locked = false; h.Doors[zone].Knocking.Clear(); h.Doors[zone].Pass.Clear(); h.Scopes.Remove(zone); // and nobody learns what they looked at
    }

    private void Handle(House h, Guest me, JsonObject m)
    {
        switch (Text(m, "t"))
        {
            case "p": // where they stand, which way they look, how their mouth is
                if (m["d"] is not JsonArray d || d.Count == 0 || d.Count > MaxNumbers || !d.All(IsNumber)) return;
                me.Pose = d.DeepClone();
                All(h, "{\"t\":\"p\",\"id\":" + me.Id + ",\"d\":" + me.Pose.ToJsonString() + "}", me.Id);
                break;
            case "rtc": // introductions between two browsers, passed on unread
                if (Number(m, "to", out int to) && h.Guests.TryGetValue(to, out var other) && to != me.Id && m["d"] is JsonObject note)
                    other.Send("{\"t\":\"rtc\",\"from\":" + me.Id + ",\"d\":" + note.ToJsonString() + "}");
                break;
            case "me":
                if (m.ContainsKey("name")) me.Name = CleanName(Text(m, "name"));
                if (m.ContainsKey("token")) me.Token = Text(m, "token");
                if (m.ContainsKey("power")) me.Claim = Text(m, "power");
                me.Power = PowerFor(h, me);
                TellWho(h, me); Count(h);
                break;
            case "game": // the game on the table; once chosen it stays for as long as anyone is here
                string id = Text(m, "id");
                if (h.GameId == "" && lobby.Games.ContainsKey(id)) { h.GameId = id; Keep(h); All(h, Json(new { t = "game", id })); }
                break;
            case "fog": // how the next game here will be played; anyone may change it until there is one
                if (h.GameId == "" && m["on"] is JsonValue on && on.TryGetValue(out bool yes) && yes != h.Fog) { h.Fog = yes; All(h, Json(new { t = "fog", on = yes, by = me.Id })); }
                break;
            case "last": // the year after which the next game here ends, chosen the same way
                if (h.GameId == "" && Number(m, "year", out int year) && GoodYear(year) != h.LastYear) { h.LastYear = GoodYear(year); All(h, Json(new { t = "last", year = h.LastYear, by = me.Id })); }
                break;
            case "watch": // anybody for themselves: play, or only look on
                if (h.GameId == "") { me.Watch = Yes(m, "on"); TellParty(h); }
                break;
            case "host": // the host hands the part to somebody else
                if (h.GameId == "" && Host(h) == me && Number(m, "id", out int next) && h.Guests.TryGetValue(next, out var heir)) { h.HostKey = heir.Key; TellParty(h); }
                break;
            case "out": // the countries nobody plays; without a list, as suggested
                if (h.GameId == "" && Host(h) == me) { h.Out = Powers(m); h.OutFor = Players(h); TellParty(h); }
                break;
            case "lot": // drawn by lot, or what everybody asked for at the front door
                if (h.GameId == "" && Host(h) == me) { h.Lot = Yes(m, "on"); TellParty(h); }
                break;
            case "begin":
                if (h.GameId == "" && Host(h) == me && Begin(h, me, Powers(m) ?? Array.Empty<string>()) is { Length: > 0 } why) me.Send(Json(new { t = "cannot", why }));
                break;
            case "note": // a key of the piano, for everybody else out in the open
                if (me.Zone == "" && Number(m, "n", out int key) && key is >= 0 and <= 60) All(h, "{\"t\":\"note\",\"n\":" + key + "}", me.Id);
                break;
            case "music": // the gramophone: anybody out in the open may change the station, with no vote; everybody, the sender too, hears it begin at the same moment
                if (me.Zone == "" && Text(m, "st") is var st && (st == "off" || Regex.IsMatch(st, "^[a-z]{3,16}$")) && DateTime.UtcNow - me.LastMusic > TimeSpan.FromMilliseconds(700))
                {
                    me.LastMusic = DateTime.UtcNow; h.Music = st; h.MusicSeed = Random.Shared.Next(1, 1 << 30); h.MusicSince = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds(); h.MusicBy = me.Id;
                    All(h, Json(new { t = "music", st = h.Music, seed = h.MusicSeed, since = h.MusicSince, by = me.Id, now = h.MusicSince }));
                }
                break;
            case "scope": // a telescope: whoever stands at it turns it for everybody in the same room, and for nobody else, because it tells what they talk about
                if (Text(m, "at") is var spot && Regex.IsMatch(spot, "^[a-z]{2,4}$") && DateTime.UtcNow - me.LastScope > TimeSpan.FromMilliseconds(300))
                {
                    me.LastScope = DateTime.UtcNow; h.Scopes[me.Zone] = spot;
                    foreach (var g in h.Guests.Values) if (g.Zone == me.Zone) g.Send(Json(new { t = "scope", at = spot }));
                }
                break;
            case "here": me.Here = Yes(m, "on"); Count(h); break; // at the war table, or not
            case "door": Knob(h, me, Text(m, "door"), Text(m, "do"), m); break;
        }
    }

    private static string[] Powers(JsonObject m) => m["out"] is JsonArray a ? a.Take(40).Select(n => n is JsonValue v && v.TryGetValue(out string s) ? s : "").Where(s => PowerId.IsMatch(s)).Distinct().ToArray() : null;

    /// <summary>
    /// The lobby is over: a game with everybody who is here, each with a country, and it starts at once (the clock still waits
    /// until all have tapped that they are ready). Everybody is told who plays what, and only they themselves get their key to it.
    /// A country without a player keeps its pieces, which stand and defend (GameFlow). Returns why it cannot be done, or "".
    /// </summary>
    private string Begin(House h, Guest host, string[] skip)
    {
        var info = lobby.Maps.Values.FirstOrDefault(i => BoardOf(i.Map.mapId) == h.Board);
        if (info == null) return "This server does not have the board for it.";
        var people = h.Guests.Values.OrderBy(g => g.Id).ToList(); var play = people.Where(g => !g.Watch).ToArray();
        if (play.Length == 0) return "Everybody only wants to watch.";
        var wg = lobby.Create(info, host.Name + "\u2019s game"); var f = wg.G.Flow; var map = wg.G.Map;
        lock (wg)
        {
            var seats = Enumerable.Range(0, map.powerCount).Where(p => wg.G.Rules.Playable(p) && !skip.Contains(map.powerId[p])).ToArray();
            if (seats.Length == 0) { lobby.Remove(wg); return "No country is left to play."; }
            Lobby.ApplySettings(f, new[] { 1800, 1800, 900 }, 120, 180, h.Fog && Announce is not ("importance" or "slowest") ? "off" : Announce, true);
            f.waitForAbsent = false; f.lastYear = h.LastYear >= map.startYear ? h.LastYear : 0; wg.Fog = h.Fog;
            var given = new Dictionary<Guest, int>();
            if (!h.Lot) foreach (var g in play) { int want = Array.IndexOf(map.powerId, g.Power); if (g.Power != "" && seats.Contains(want)) given[g] = want; }
            var rest = play.Where(g => !given.ContainsKey(g)).ToArray(); var free = seats.Except(given.Values).ToArray();
            RandomNumberGenerator.Shuffle<Guest>(rest); RandomNumberGenerator.Shuffle<int>(free);
            for (int i = 0; i < Math.Min(rest.Length, free.Length); i++) given[rest[i]] = free[i];
            var names = new Dictionary<Guest, string>();
            foreach (var g in people)
            {
                string name = g.Name; for (int i = 2; names.ContainsValue(name); i++) name = (g.Name.Length > 20 ? g.Name[..20] : g.Name) + " " + i; // a seat is tied to a name
                names[g] = name; g.Token = Convert.ToHexString(RandomNumberGenerator.GetBytes(12)).ToLowerInvariant();
                wg.Players[g.Token] = new Player { Name = name, LastSeen = lobby.Now, JoinOrder = wg.Players.Count };
                if (given.TryGetValue(g, out int seat)) f.ClaimSeat(seat, name);
            }
            wg.HostToken = host.Token;
            f.readyMode = GameFlow.READY_EVERY; // whatever a board begins with (Machiavelli: raising its first troops), no clock runs while the countries are still being called out
            if (!f.StartGame(lobby.Now)) { lobby.Remove(wg); return "The game could not be started: " + f.error + "."; }
            f.readyMode = GameFlow.READY_MOVEMENT;
            h.GameId = wg.Id;
            foreach (var g in people) g.Send(Json(new { t = "dealt", id = wg.Id, token = g.Token }));
            All(h, Json(new { t = "deal", lot = h.Lot, seats = given.OrderBy(s => s.Value).Select(s => new { id = s.Key.Id, power = map.powerId[s.Value] }), idle = Enumerable.Range(0, map.powerCount).Where(p => wg.G.Rules.Playable(p) && !given.ContainsValue(p)).Select(p => map.powerId[p]) }));
        }
        foreach (var g in people) { g.Power = PowerFor(h, g); TellWho(h, g); }
        Keep(h); Count(h); All(h, Json(new { t = "game", id = h.GameId }));
        return "";
    }

    private static void Knob(House h, Guest me, string name, string act, JsonObject m)
    {
        if (!h.Doors.TryGetValue(name, out var door)) return;
        bool inside = me.Zone == name;
        switch (act)
        {
            case "enter":
                if (inside) return;
                if (door.Locked && !door.Pass.Contains(me.Id) || me.Zone != "") { TellWho(h, me); return; }
                Enter(h, me, name); break;
            case "leave":
                if (!inside) return;
                me.Zone = ""; door.Pass.Remove(me.Id); Emptied(h, name); TellWho(h, me); break;
            case "lock": if (!inside) return; door.Locked = true; break;
            case "unlock": if (!inside) return; door.Locked = false; door.Knocking.Clear(); door.Pass.Clear(); break;
            case "open": if (!inside || !door.Locked) return; door.Pass.Add(me.Id); break; // it opens for one person on their way out, and is locked again behind them
            case "knock": if (inside || !door.Locked || me.Zone != "") return; door.Knocking.Add(me.Id); break;
            case "stay": if (!inside) return; door.Pass.Remove(me.Id); break; // he changed his mind about going out
            case "stop": door.Knocking.Remove(me.Id); if (!inside) door.Pass.Remove(me.Id); break; // walked away
            case "admit": // only the people inside can open it
                if (!inside || !Number(m, "who", out int who) || !door.Knocking.Contains(who) || !h.Guests.ContainsKey(who)) return;
                door.Knocking.Remove(who); door.Pass.Add(who); break; // it opens for them, and they walk in
            case "refuse": if (!inside || !Number(m, "who", out int no)) return; door.Knocking.Remove(no); break;
            default: return;
        }
        TellDoors(h);
    }

    private static void Enter(House h, Guest g, string name)
    {
        foreach (var d in h.Doors.Values) { d.Knocking.Remove(g.Id); d.Pass.Remove(g.Id); }
        g.Zone = name; TellWho(h, g); g.Send(Json(new { t = "scope", at = h.Scopes.GetValueOrDefault(name, "") }));
    }

    /// <summary>In a game, the country is the seat they hold there; before one, whichever free country they ask for.</summary>
    private string PowerFor(House h, Guest g)
    {
        if (h.GameId != "" && lobby.Games.TryGetValue(h.GameId, out var wg))
            lock (wg)
            {
                if (g.Token == "" || !wg.Players.TryGetValue(g.Token, out var p)) return "";
                int seat = wg.G.Flow.SeatOf(p.Name);
                return seat < 0 ? "" : wg.G.Map.powerId[seat];
            }
        string want = PowerId.IsMatch(g.Claim) ? g.Claim : "";
        return h.Guests.Values.Any(o => o != g && o.Power == want) ? "" : want;
    }

    /// <summary>
    /// How browsers find each other. A STUN server tells a browser its own public address and is
    /// enough for most homes. A TURN server carries the sound when a network allows nothing else:
    /// PARLEY_TURN is its address and PARLEY_TURN_SECRET the secret it shares with us (coturn's
    /// use-auth-secret), from which each guest gets a password that expires after a day.
    /// </summary>
    private static object[] Ice()
    {
        var list = new List<object> { new { urls = Environment.GetEnvironmentVariable("PARLEY_STUN") ?? "stun:stun.cloudflare.com:3478" } };
        string turn = Environment.GetEnvironmentVariable("PARLEY_TURN"), secret = Environment.GetEnvironmentVariable("PARLEY_TURN_SECRET");
        if (!string.IsNullOrEmpty(turn) && !string.IsNullOrEmpty(secret))
        {
            string user = DateTimeOffset.UtcNow.AddHours(24).ToUnixTimeSeconds() + ":parley";
            string pass = Convert.ToBase64String(HMACSHA1.HashData(Encoding.UTF8.GetBytes(secret), Encoding.UTF8.GetBytes(user)));
            list.Add(new { urls = turn.Split(','), username = user, credential = pass });
        }
        return list.ToArray();
    }

    /// <summary>The shape of a chosen character; which costumes there are is the browser's business (villa/people/mix.js).</summary>
    private static string GoodLook(string s) => Regex.IsMatch(s ?? "", "^[a-z]{2,12}-[a-z]{2,12}-[a-z]{2,12}\\z") ? s : "";

    private static string CleanName(string s)
    {
        s = new string((s ?? "").Where(c => !char.IsControl(c)).ToArray()).Trim();
        return s.Length == 0 ? "Guest" : s.Length > 24 ? s[..24] : s;
    }

    private static JsonObject Parse(string text)
    {
        if (text == null) return null;
        try { return JsonNode.Parse(text, null, new JsonDocumentOptions { MaxDepth = 8 }) as JsonObject; } catch (JsonException) { return null; }
    }
    private static string Text(JsonObject m, string key) { try { return m?[key] is JsonValue v && v.TryGetValue(out string s) ? s : ""; } catch (Exception e) when (e is ArgumentException or InvalidOperationException) { return ""; } }
    private static readonly Regex PowerId = new("^[a-z][a-z-]{0,19}\\z");
    private static bool Yes(JsonObject m, string key) => m?[key] is JsonValue v && v.TryGetValue(out bool yes) && yes;
    private static bool Number(JsonObject m, string key, out int n) { n = 0; return m[key] is JsonValue v && v.TryGetValue(out n); }
    private static int GoodYear(int y) => y is > 0 and < 3000 ? y : 0;
    private static bool IsNumber(JsonNode n) => n is JsonValue v && v.TryGetValue(out double d) && double.IsFinite(d) && Math.Abs(d) < 1000;

    private static async Task<string> Receive(WebSocket s, CancellationToken stop)
    {
        var buffer = new byte[4096]; using var all = new MemoryStream();
        while (true)
        {
            var r = await s.ReceiveAsync(buffer, stop);
            if (r.MessageType != WebSocketMessageType.Text) return null;
            all.Write(buffer, 0, r.Count);
            if (all.Length > MaxMessage) return null;
            if (r.EndOfMessage) return Encoding.UTF8.GetString(all.GetBuffer(), 0, (int)all.Length);
        }
    }

    private static async Task Write(Guest g)
    {
        try
        {
            await foreach (var text in g.Out.Reader.ReadAllAsync(g.Gone.Token))
                await g.Socket.SendAsync(Encoding.UTF8.GetBytes(text), WebSocketMessageType.Text, true, g.Gone.Token);
        }
        catch (Exception e) when (e is OperationCanceledException or WebSocketException or IOException or ObjectDisposedException) { g.Gone.Cancel(); }
    }
}
