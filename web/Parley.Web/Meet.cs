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

namespace Parley.Web;

public sealed class Meet
{
    public const int MaxPeople = 24, MaxMessage = 32 * 1024, MaxNumbers = 24;

    private sealed class Guest
    {
        public int Id;
        public string Name = "", Key = "", Token = "", Claim = "", Zone = "";
        public string Power = "", Look = ""; // Look: the character they chose, as costume-head-tone
        public JsonNode Pose;
        public WebSocket Socket;
        public readonly CancellationTokenSource Gone = new();
        public readonly Channel<string> Out = Channel.CreateBounded<string>(new BoundedChannelOptions(3000) { SingleReader = true });
        public double Allowance = 800; public DateTime Checked = DateTime.UtcNow;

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
        public readonly Dictionary<int, Guest> Guests = new();
        public readonly Dictionary<string, Door> Doors = new();
        public bool Closed;
    }

    private readonly ConcurrentDictionary<string, House> houses = new();
    private readonly Lobby lobby;
    public Meet(Lobby lobby) { this.lobby = lobby; }

    public static bool GoodCode(string code) => code != null && Regex.IsMatch(code, "^[a-z0-9-]{4,40}$");

    private static string Json(object o) => JsonSerializer.Serialize(o);
    private static void All(House h, string text, int except = 0) { foreach (var g in h.Guests.Values) if (g.Id != except) g.Send(text); }
    private static object Card(Guest g) => new { id = g.Id, name = g.Name, power = g.Power, look = g.Look, zone = g.Zone, d = g.Pose };
    private static object DoorCard(House h) => h.Doors.ToDictionary(d => d.Key, d => new { locked = d.Value.Locked, knocking = d.Value.Knocking.ToArray(), pass = d.Value.Pass.ToArray() });
    private static void TellDoors(House h) => All(h, Json(new { t = "doors", doors = DoorCard(h) }));
    private static void TellWho(House h, Guest g) => All(h, Json(new { t = "who", who = Card(g) }));

    public async Task Run(WebSocket socket, string code)
    {
        Guest me = null; House house = null;
        try
        {
            using var hurry = new CancellationTokenSource(TimeSpan.FromSeconds(15));
            var hello = Parse(await Receive(socket, hurry.Token));
            if (Text(hello, "t") != "hello") return;
            me = new Guest { Socket = socket, Name = CleanName(Text(hello, "name")), Key = Text(hello, "key"), Token = Text(hello, "token"), Claim = Text(hello, "power"), Look = GoodLook(Text(hello, "look")) };
            while (true)
            {
                house = houses.GetOrAdd(code, c => new House { Code = c, GameId = lobby.InVilla(c)?.Id ?? "" }); // an unfinished game is still on the table
                lock (house)
                {
                    if (house.Closed) continue; // the last guest left a moment ago; open it afresh
                    // the same browser coming back replaces its old, perhaps half-dead, connection
                    var old = me.Key == "" ? null : house.Guests.Values.FirstOrDefault(g => g.Key == me.Key);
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
                    me.Send(Json(new { t = "welcome", id = me.Id, game = house.GameId, board = house.Board, fog = house.Fog, last = house.LastYear, world = house.World, now = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds(), you = Card(me), guests = house.Guests.Values.Where(g => g != me).Select(Card), doors = DoorCard(house), ice = Ice() }));
                    All(house, Json(new { t = "join", who = Card(me) }), me.Id);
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
        Emptied(h, g.Zone); TellDoors(h);
        if (close && h.Guests.Count == 0) { h.Closed = true; houses.TryRemove(new KeyValuePair<string, House>(h.Code, h)); }
    }

    /// <summary>A room with nobody in it is never locked: nobody could open it again.</summary>
    private static void Emptied(House h, string zone)
    {
        if (zone == "" || h.Guests.Values.Any(g => g.Zone == zone)) return;
        h.Doors[zone].Locked = false; h.Doors[zone].Knocking.Clear(); h.Doors[zone].Pass.Clear();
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
                TellWho(h, me);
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
            case "door": Knob(h, me, Text(m, "door"), Text(m, "do"), m); break;
        }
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
        g.Zone = name; TellWho(h, g);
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
        string want = Regex.IsMatch(g.Claim, "^[a-z]{1,20}$") ? g.Claim : "";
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
