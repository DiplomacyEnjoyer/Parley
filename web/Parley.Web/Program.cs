// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Parley web client: a small server that runs the same rules engine as the VR world
// and a single web page with a flat map and tap-style order entry. Meant for playing a
// real game with friends over Discord before the VR world exists.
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

Api.Map(app, lobby);
app.MapGet("/back", () => Results.Redirect("/villa/?back"));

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
