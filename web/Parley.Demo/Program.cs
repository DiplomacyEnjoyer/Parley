// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// What the page's worker calls (wwwroot/demo/worker.js).
using System.Net.WebSockets;
using System.Runtime.InteropServices.JavaScript;
using System.Text;
using System.Threading.Channels;
using Parley.Web;

namespace Parley.Demo;

public static partial class Program
{
    static Lobby lobby; static Meet meet; static readonly Host host = new(); static Company company;
    static readonly Dictionary<int, PageSocket> lines = new();

    public static void Main() { }

    [JSExport] public static void AddMap(string file, string text) { Directory.CreateDirectory("/maps"); File.WriteAllText("/maps/" + file, text); }

    [JSExport]
    public static int Open()
    {
        lobby = new Lobby(new[] { "/maps" }, "/games"); meet = new Meet(lobby) { Announce = "importance" }; company = new Company(lobby);
        host.MapGet("/meet/who", (string r) => Meet.GoodCode(r) ? Answers.Json(meet.Who(r)) : Answers.NotFound());
        Api.Map(host, lobby);
        return lobby.Maps.Count;
    }

    /// <summary>One question to the server; the answer is its status, a space and its text.</summary>
    [JSExport] public static async Task<string> Call(string method, string url, string body) { var a = await host.Call(method, url, body); return a.Status + " " + a.Body; }

    /// <summary>The clock, once a second. Returns what the simulated players have to say about it ("" for nothing).</summary>
    [JSExport]
    public static void Tick() { foreach (var wg in lobby.Games.Values) { lobby.Tick(wg); company.Act(wg); } }

    /// <summary>Hands the simulated players over to Company.cs: their keys to the game, in one list.</summary>
    [JSExport] public static string Seat(string game, string who) => company.Seat(game, who);
    [JSExport] public static void Drop(string game, string name, bool gone) => company.Drop(game, name, gone);

    [JSExport] public static void Ask(string game, string name, string kind) => company.Ask(game, name, kind);

    /* ---- a line to the meeting place ---- */
    [JSExport] public static void Dial(int line, string code) { var s = lines[line] = new PageSocket(line); _ = Talk(s, line, code); }
    static async Task Talk(PageSocket s, int line, string code) { try { await meet.Run(s, code); } catch (Exception e) { Console.WriteLine(e); } lines.Remove(line); Closed(line); }
    [JSExport] public static void Say(int line, string text) { if (lines.TryGetValue(line, out var s)) s.In.Writer.TryWrite(text); }
    [JSExport] public static void Hang(int line) { if (lines.TryGetValue(line, out var s)) s.In.Writer.TryComplete(); }
    [JSImport("heard", "worker")] internal static partial void Heard(int line, string text);
    [JSImport("closed", "worker")] internal static partial void Closed(int line);
}

/// <summary>A WebSocket whose other end is a page in the same browser.</summary>
public sealed class PageSocket : WebSocket
{
    private readonly int line; private byte[] rest; private int at; private WebSocketState state = WebSocketState.Open;
    public readonly Channel<string> In = Channel.CreateUnbounded<string>();
    public PageSocket(int line) { this.line = line; }
    public override WebSocketCloseStatus? CloseStatus => null;
    public override string CloseStatusDescription => null;
    public override string SubProtocol => null;
    public override WebSocketState State => state;
    public override void Abort() { state = WebSocketState.Aborted; In.Writer.TryComplete(); }
    public override void Dispose() { state = WebSocketState.Closed; }
    public override Task CloseAsync(WebSocketCloseStatus s, string d, CancellationToken c) { state = WebSocketState.Closed; return Task.CompletedTask; }
    public override Task CloseOutputAsync(WebSocketCloseStatus s, string d, CancellationToken c) => CloseAsync(s, d, c);
    public override Task SendAsync(ArraySegment<byte> b, WebSocketMessageType t, bool end, CancellationToken c) { Program.Heard(line, Encoding.UTF8.GetString(b)); return Task.CompletedTask; }
    public override async Task<WebSocketReceiveResult> ReceiveAsync(ArraySegment<byte> to, CancellationToken stop)
    {
        if (rest == null)
        {
            if (!await In.Reader.WaitToReadAsync(stop) || !In.Reader.TryRead(out string text)) { state = WebSocketState.CloseReceived; return new WebSocketReceiveResult(0, WebSocketMessageType.Close, true); }
            rest = Encoding.UTF8.GetBytes(text); at = 0;
        }
        int n = Math.Min(to.Count, rest.Length - at); rest.AsSpan(at, n).CopyTo(to); at += n; bool end = at >= rest.Length; if (end) rest = null;
        return new WebSocketReceiveResult(n, WebSocketMessageType.Text, end);
    }
}
