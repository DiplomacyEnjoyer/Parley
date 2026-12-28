// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Parley web client: a small server that runs the same rules engine as the VR world
// and a single web page with a flat map and tap-style order entry. Meant for playing a
// real game with friends over Discord before the VR world exists.
using System.Security.Cryptography;
using System.Text.Json;
using Parley.Engine;
using Parley.Tools;
using Parley.Web;

string root = Game.RepoRoot();
// the page lives next to the program when published, or in the source tree when run with "dotnet run"
string webRoot = Path.Combine(AppContext.BaseDirectory, "wwwroot");
if (!Directory.Exists(webRoot)) webRoot = Path.Combine(root, "web", "Parley.Web", "wwwroot");
var builder = WebApplication.CreateBuilder(new WebApplicationOptions { Args = args, WebRootPath = webRoot });
builder.Logging.SetMinimumLevel(LogLevel.Warning);
builder.Services.AddResponseCompression(o => { o.EnableForHttps = true; o.MimeTypes = Microsoft.AspNetCore.ResponseCompression.ResponseCompressionDefaults.MimeTypes.Append("model/gltf-binary"); }); // the villa's model is large and shrinks well
var app = builder.Build();

string dataDir = Environment.GetEnvironmentVariable("PARLEY_DATA") ?? Path.Combine(root, "web", "data");
// PARLEY_MAPS: extra map folders (separated like PATH), e.g. the test boards in tests/purse
var mapDirs = new List<string> { Path.Combine(root, "maps"), Path.Combine(root, "maps-local") };
mapDirs.AddRange((Environment.GetEnvironmentVariable("PARLEY_MAPS") ?? "").Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries));
var lobby = new Lobby(mapDirs, dataDir);

app.UseResponseCompression();
// browsers keep their copy but ask whether it is still current, so an update never mixes old and new villa files
Action<Microsoft.AspNetCore.StaticFiles.StaticFileResponseContext> fresh = f => f.Context.Response.Headers.CacheControl = "no-cache";
// the villa's 3D models and pictures live with the mockups; a published copy has them next to the program
string worldDir = Path.Combine(AppContext.BaseDirectory, "world");
if (!Directory.Exists(worldDir)) worldDir = Path.Combine(root, "mockups", "worlds");
if (Directory.Exists(worldDir))
    app.UseStaticFiles(new StaticFileOptions { FileProvider = new Microsoft.Extensions.FileProviders.PhysicalFileProvider(Path.GetFullPath(worldDir)), RequestPath = "/world", OnPrepareResponse = fresh });
app.UseDefaultFiles();
var types = new Microsoft.AspNetCore.StaticFiles.FileExtensionContentTypeProvider(); types.Mappings[".glb"] = "model/gltf-binary"; // the characters
app.UseStaticFiles(new StaticFileOptions { OnPrepareResponse = fresh, ContentTypeProvider = types });

// people meeting in the villa (web/Parley.Web/Meet.cs)
app.UseWebSockets(new WebSocketOptions { KeepAliveInterval = TimeSpan.FromSeconds(20) });
var meet = new Meet(lobby);
app.Map("/meet", async (HttpContext ctx) =>
{
    string code = ctx.Request.Query["r"];
    if (!ctx.WebSockets.IsWebSocketRequest || !Meet.GoodCode(code)) { ctx.Response.StatusCode = 400; return; }
    using var socket = await ctx.WebSockets.AcceptWebSocketAsync();
    await meet.Run(socket, code);
});
app.MapGet("/meet/who", (string r) => Meet.GoodCode(r) ? Results.Json(meet.Who(r)) : Results.NotFound());

IResult Fail(string message) => Results.Json(new { error = message }, statusCode: 400);

app.MapGet("/api/maps", () => lobby.Maps.Values.OrderBy(m => m.Map.powerCount).ThenBy(m => m.Map.mapName).Select(m => new
{
    id = m.Map.mapId, name = m.Map.mapName, powers = m.Map.powerCount, provinces = m.Map.provCount, centres = m.Map.scCount,
    credit = m.Map.credit, art = m.Art != null, isDefault = m.Map.mapId == DefaultMap(lobby), rules = m.Map.rulesId
}));

// Under fog of war the orders are not read aloud one by one: how long the reading takes would tell how many units there are.
static void Quiet(WebGame wg)
{
    if (!wg.Fog) return;
    var h = wg.G.History;
    Lobby.ApplySettings(wg.G.Flow, null, h.retreatSeconds, h.adjustSeconds, "off", wg.G.Flow.readyMode != GameFlow.READY_NEVER);
}

// the classic board is the default once it has been fetched; otherwise the first original map
static string DefaultMap(Lobby lobby) =>
    lobby.Maps.ContainsKey("standard") ? "standard" : lobby.Maps.Keys.OrderBy(k => k).FirstOrDefault() ?? "";

app.MapGet("/api/games", () => lobby.Games.Values.OrderByDescending(g => g.Created).Take(50).Select(g =>
{
    lock (g) return new { id = g.Id, title = g.Title, map = g.G.Map.mapName, phase = g.G.Flow.stage == GameFlow.STAGE_LOBBY ? "lobby" : g.G.State.PhaseLabel(), seats = g.G.Flow.SeatedCount(), powers = g.G.Map.powerCount };
}));

app.MapPost("/api/games", (CreateRequest req) =>
{
    if (req.MapId == null || !lobby.Maps.TryGetValue(req.MapId, out var m)) return Fail("unknown map");
    var wg = lobby.Create(m, string.IsNullOrWhiteSpace(req.Title) ? m.Map.mapName : req.Title.Trim());
    Lobby.ApplySettings(wg.G.Flow, req.MoveSchedule, req.RetreatSeconds, req.AdjustSeconds, req.Announce, req.ReadyUp);
    wg.G.Flow.waitForAbsent = req.WaitForEveryone;
    wg.Fog = req.Fog;
    Quiet(wg);
    lobby.Save(wg);
    return Results.Json(new { id = wg.Id });
});

app.MapPost("/api/games/import", (ImportRequest req) =>
{
    string text = (req.Text ?? "").Trim();
    if (text.Length == 0) return Fail("paste a game code or a game archive");
    bool isArchive = text.StartsWith(GameHistory.MAGIC + ";");
    var probe = lobby.Maps.Values.FirstOrDefault();
    if (probe == null) return Fail("no maps installed");
    string need = isArchive ? new GameHistory().PeekMap(text) : PeekCode(text);
    if (need == "") return Fail("that is neither a game code nor a game archive");
    string mapId = need.Split('.')[0];
    if (!lobby.Maps.TryGetValue(mapId, out var m)) return Fail("this save is for the map '" + mapId + "', which is not installed on this server");
    var wg = lobby.Create(m, m.Map.mapName + " (resumed)");
    bool ok = isArchive ? wg.G.Flow.LoadArchive(text, lobby.Now) : wg.G.Flow.LoadCode(text, lobby.Now);
    if (!ok) { string err = wg.G.Flow.error; lobby.Remove(wg); return Fail(err); }
    lobby.Save(wg);
    return Results.Json(new { id = wg.Id });
});

static string PeekCode(string code)
{
    var p = code.Split('.');
    return p.Length >= 4 && p[0] == GameCodec.MAGIC ? p[1] + "." + p[2] : "";
}

app.MapGet("/api/games/{id}/map", (string id) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    return Results.Json(wg.Info.Json);
});

app.MapPost("/api/games/{id}/join", (string id, JoinRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    string name = (req.Name ?? "").Trim();
    if (name.Length == 0 || name.Length > 24) return Fail("enter a name (up to 24 characters)");
    lock (wg)
    {
        // a seat is tied to a name; reusing the name of somebody who is in the game needs their link
        if (wg.Players.Values.Any(p => p.Name == name)) return Fail("that name is already in this game. If it is you, use the personal link you were given (or ask the host to free the seat).");
        string token = Convert.ToHexString(RandomNumberGenerator.GetBytes(12)).ToLowerInvariant();
        wg.Players[token] = new Player { Name = name, LastSeen = lobby.Now, JoinOrder = wg.Players.Count };
        if (wg.HostToken == null) wg.HostToken = token;
        lobby.Save(wg);
        return Results.Json(new { token });
    }
});

app.MapGet("/api/games/{id}/state", (string id, string token) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        wg.Players.TryGetValue(token ?? "", out var me);
        if (me != null) { me.LastSeen = lobby.Now; }
        lobby.Tick(wg);
        return Results.Json(Views.State(wg, me, token, lobby.Now));
    }
});

app.MapPost("/api/games/{id}/seat", (string id, SeatRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (!wg.Players.TryGetValue(req.Token ?? "", out var me)) return Fail("join the game first");
        var f = wg.G.Flow;
        if (req.Power < 0) { int cur = f.SeatOf(me.Name); if (cur >= 0 && f.stage == GameFlow.STAGE_LOBBY) f.ReleaseSeat(cur); }
        else
        {
            // a seat whose player is only away is theirs: the others decide who may have it
            string holder = req.Power < wg.G.Map.powerCount ? wg.G.History.seatName[req.Power] : "";
            bool theirs = holder != "" && wg.Players.Values.Any(p => p.Name == holder);
            // under fog of war a free seat is a pair of eyes, so that needs their yes too
            if (f.stage != GameFlow.STAGE_LOBBY && holder != me.Name && f.SeatOf(me.Name) < 0 && (theirs || Fog.On(wg) && Manners.Voters(wg).Count > 0))
            {
                string no = wg.Manners.AskSeat(wg, req.Power, req.Token, me.Name, lobby.Now);
                return no != "" ? Fail(no) : Results.Json(new { ok = true, asked = true });
            }
            if (!f.ClaimSeat(req.Power, me.Name)) return Fail(f.error);
        }
        lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

// Sealed orders: the browser keeps its order sheet to itself and sends only a seal
// (a SHA-256 fingerprint mixed with a secret salt). Flipping submit on = sending a seal.
app.MapPost("/api/games/{id}/seal", (string id, SealRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (!wg.Players.TryGetValue(req.Token ?? "", out var me)) return Fail("join the game first");
        var f = wg.G.Flow;
        int power = f.SeatOf(me.Name);
        if (power < 0) return Fail("you do not play a power in this game");
        if (req.SealKey != f.SealKey()) return Fail("the phase has changed; your screen was out of date");
        if (!f.SetSeal(power, req.Seal ?? "")) return Fail(f.error);
        lobby.Tick(wg); lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

// Submit toggle off: withdraws the seal so the sheet can be edited again.
app.MapPost("/api/games/{id}/unsubmit", (string id, TokenRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (!wg.Players.TryGetValue(req.Token ?? "", out var me)) return Fail("join the game first");
        var f = wg.G.Flow;
        int power = f.SeatOf(me.Name);
        if (power < 0) return Fail("you do not play a power in this game");
        if (!f.SetSubmitted(power, false)) return Fail(f.error);
        lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

// Once every seal is frozen, each browser opens its own sheet; the server checks it against the seal.
app.MapPost("/api/games/{id}/open", (string id, OpenRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (!wg.Players.TryGetValue(req.Token ?? "", out var me)) return Fail("join the game first");
        var f = wg.G.Flow;
        int power = f.SeatOf(me.Name);
        if (power < 0) return Fail("you do not play a power in this game");
        if (!f.Open(power, req.Salt ?? "", req.Orders ?? "")) return Fail(f.error);
        lobby.Tick(wg); lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

app.MapPost("/api/games/{id}/ready", (string id, DrawRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (!wg.Players.TryGetValue(req.Token ?? "", out var me)) return Fail("join the game first");
        var f = wg.G.Flow;
        int power = f.SeatOf(me.Name);
        if (power < 0) return Fail("you do not play a power in this game");
        if (!f.SetReady(power, req.Value)) return Fail(f.error);
        lobby.Tick(wg); lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

app.MapPost("/api/games/{id}/draw", (string id, DrawRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (!wg.Players.TryGetValue(req.Token ?? "", out var me)) return Fail("join the game first");
        int power = wg.G.Flow.SeatOf(me.Name);
        if (power < 0) return Fail("you do not play a power in this game");
        wg.G.Flow.VoteDraw(power, req.Value);
        lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

// what the players ask each other: more time, a pause, going on again (Manners.cs)
app.MapPost("/api/games/{id}/ask", (string id, AskRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (!wg.Players.TryGetValue(req.Token ?? "", out var me)) return Fail("join the game first");
        int power = wg.G.Flow.SeatOf(me.Name);
        if (power < 0) return Fail("you do not play a power in this game");
        me.LastSeen = lobby.Now; lobby.Tick(wg);
        var m = wg.Manners;
        string no = req.Do switch
        {
            "time" or "pause" => m.Ask(wg, req.Do, power, lobby.Now),
            "yes" or "no" => m.Answer(wg, power, req.Do == "yes", lobby.Now),
            "ready" or "wait" => m.SetBack(wg, power, req.Do == "ready", lobby.Now),
            "go" => m.GoOn(wg, power, lobby.Now),
            _ => "unknown question"
        };
        if (no != "") return Fail(no);
        lobby.Tick(wg); lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

// a player's own locked copy of their sheet, for carrying on from another device. We cannot read it.
app.MapPost("/api/games/{id}/keep", (string id, KeepRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (!wg.Players.TryGetValue(req.Token ?? "", out var me)) return Fail("join the game first");
        string no = wg.Manners.Keep(me.Name, req.Key, req.Sheet); if (no != "") return Fail(no);
        lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

// the code typed on the new device finds the game by itself
int misses = 0; long missMinute = 0;
app.MapPost("/api/return", async (KeepRequest req) =>
{
    long minute = Environment.TickCount64 / 60000; if (Interlocked.Exchange(ref missMinute, minute) != minute) misses = 0;
    if (misses > 120) return Fail("too many wrong codes just now; try again in a minute");
    foreach (var wg in lobby.Games.Values.OrderByDescending(g => g.Created))
        lock (wg)
        {
            if (wg.Manners.Return(wg, req.Key, lobby.Now) is not { } r) continue;
            lobby.Tick(wg); lobby.Save(wg);
            return Results.Json(new { game = wg.Id, r.token, r.sheet, r.name, villa = wg.Villa, world = wg.World, board = wg.G.Map.mapId == "italy1454" ? "italy" : "europe" });
        }
    Interlocked.Increment(ref misses); await Task.Delay(400);
    return Fail("that code does not fit any game here. Check it, or come in with the invite link and ask the others to let you back in");
});
app.MapGet("/back", () => Results.Redirect("/villa/?back"));

app.MapPost("/api/games/{id}/host", (string id, HostRequest req) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        if (req.Token == null || req.Token != wg.HostToken) return Fail("only the host can do that");
        var f = wg.G.Flow; float now = lobby.Now;
        switch (req.Action)
        {
            case "start": if (!f.StartGame(now)) return Fail(f.error); break;
            // the host's own stop and go are for a table with nobody else at it, and for a game that was just loaded
            case "pause":
                if (Manners.Voters(wg).Any(p => p != f.SeatOf(wg.Players[req.Token].Name))) return Fail("a pause needs everybody's yes: ask for one");
                f.Pause(now); wg.Manners.HostPaused(now); break;
            case "resume":
                if (wg.Manners.Why != "" && Manners.Voters(wg).Count > 1) return Fail("the clock runs again when everybody is ready");
                f.Resume(now); break;
            case "next": f.ForceNext(now); if (f.error != "") return Fail(f.error); break;
            case "rollback": if (!f.RollBack(req.Index, now)) return Fail(f.error); break;
            case "timers": Lobby.ApplySettings(f, req.MoveSchedule, req.RetreatSeconds, req.AdjustSeconds, req.Announce, req.ReadyUp); Quiet(wg); break;
            case "wait": f.waitForAbsent = req.Value; break;
            case "setboard":
            case "loadcode":
            {
                if (wg.Fog) return Fail("in fog of war the board cannot be changed by hand");
                // agreed board setup: the page only describes a position; the server builds, checks and loads it
                string code = req.Text ?? "";
                if (req.Action == "setboard" && !BoardEdit.Build(wg.G, req.Board, out code, out string why)) return Fail(why);
                if (!BoardEdit.Load(wg.G, code, now, out string summary, out string err)) return Fail(err);
                wg.Setup = summary;
                break;
            }
            case "free":
                if (req.Index >= 0 && req.Index < wg.G.Map.powerCount)
                {
                    string holder = wg.G.History.seatName[req.Index];
                    f.ReleaseSeat(req.Index);
                    // their personal link stops working, so the seat can really be handed on
                    foreach (var k in wg.Players.Where(p => p.Value.Name == holder && p.Key != wg.HostToken).Select(p => p.Key).ToList()) wg.Players.Remove(k);
                }
                break;
            default: return Fail("unknown action");
        }
        lobby.Save(wg);
        return Results.Json(new { ok = true });
    }
});

app.MapGet("/api/games/{id}/history/{index:int}", (string id, int index, string token) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg)
    {
        int power = wg.Players.TryGetValue(token ?? "", out var me) ? wg.G.Flow.SeatOf(me.Name) : -1;
        var v = Views.HistoryEntry(wg, index, power);
        return v == null ? Results.NotFound() : Results.Json(v);
    }
});

app.MapGet("/api/games/{id}/archive", (string id) =>
{
    if (!lobby.Games.TryGetValue(id, out var wg)) return Results.NotFound();
    lock (wg) return Results.Text(wg.G.History.count == 0 || Fog.On(wg) ? "" : wg.G.Flow.Archive());
});

// the clock: resolve phases whose time has run out even if nobody is looking
var timer = new System.Threading.Timer(_ =>
{
    foreach (var wg in lobby.Games.Values) { try { lock (wg) lobby.Tick(wg); } catch { /* keep the clock alive */ } }
}, null, 1000, 1000);
app.Lifetime.ApplicationStopping.Register(() => { timer.Dispose(); lobby.SaveRunning(); });

// hosting services say which port they want in PORT
string url = Environment.GetEnvironmentVariable("PARLEY_URL") ?? "http://0.0.0.0:" + (Environment.GetEnvironmentVariable("PORT") ?? "5080");
Console.WriteLine($"Parley web client: {lobby.Maps.Count} maps, {lobby.Games.Count} saved games. Listening on {url}");
app.Run(url);

public record CreateRequest(string MapId, string Title, int[] MoveSchedule, int RetreatSeconds, int AdjustSeconds, bool WaitForEveryone, string Announce, bool ReadyUp, bool Fog = false);
public record ImportRequest(string Text);
public record JoinRequest(string Name);
public record SeatRequest(string Token, int Power);
public record SealRequest(string Token, string SealKey, string Seal);
public record OpenRequest(string Token, string Salt, string Orders);
public record TokenRequest(string Token);
public record DrawRequest(string Token, bool Value);
public record HostRequest(string Token, string Action, int Index, int[] MoveSchedule, int RetreatSeconds, int AdjustSeconds, bool Value, string Announce, bool ReadyUp, BoardSpec Board = null, string Text = null);
public record AskRequest(string Token, string Do);
public record KeepRequest(string Token, string Key, string Sheet);
