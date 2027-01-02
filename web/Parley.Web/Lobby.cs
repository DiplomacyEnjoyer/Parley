// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using System.Collections.Concurrent;
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;
using Parley.Engine;
using Parley.Tools;

namespace Parley.Web;

public sealed class Player
{
    public string Name = "";
    public float LastSeen;
    public int JoinOrder;
}

public sealed class MapInfo
{
    public MapData Map;
    public string Pmap = "";
    public object Json;
    public SvgArt.Art Art;
    public string File = "";
}

public sealed class WebGame
{
    /// <summary>A second copy of the engine, used only to replay past phases for the history view.</summary>
    public Game Replay;
    public string Id = "", Title = "";
    public DateTime Created = DateTime.UtcNow;
    public Game G;
    /// <summary>What the last correction of the board altered, shown to everyone until play starts ("" when nothing is pending).</summary>
    public string Setup = "";
    public MapInfo Info;
    public string HostToken;
    /// <summary>The villa it is played in ("" when none), so that friends who come back to the same link find it on the table.</summary>
    public string Villa = "";
    /// <summary>Which world that is ("" when none): villa, airship, ...</summary>
    public string World = "";
    /// <summary>Fog of war: every player is told only what their own power sees (Fog.cs).</summary>
    public bool Fog;
    public readonly Dictionary<int, Fog> Sights = new();
    /// <summary>Who hears what when, while the orders of a turn are read out (Aloud.cs).</summary>
    public Aloud.Turn Reading = new();
    /// <summary>Seats in the hands of the demo's simulated players, who do not listen to the orders: nobody waits for their reading to end. Null in real games.</summary>
    public HashSet<int> Deaf;
    /// <summary>Players who are in the villa just now, and how many of them are not at the war table (Meet.cs).</summary>
    public volatile int Guests, Away;
    /// <summary>When everybody should be back at the table, once the time for orders is up; -1 before that (Gather.cs).</summary>
    public float GatherBy = -1;
    public Dictionary<string, Player> Players = new();
    public Dictionary<int, (int serial, object value)> OptionCache = new();
    /// <summary>What the players ask each other: more time, a pause, letting somebody back in.</summary>
    public readonly Manners Manners = new();
}

/// <summary>All maps and games on this server, the shared clock, and saving games to disk.</summary>
public sealed class Lobby
{
    public readonly Dictionary<string, MapInfo> Maps = new();
    public readonly ConcurrentDictionary<string, WebGame> Games = new();
    private readonly string dataDir;
    private readonly Stopwatch clock = Stopwatch.StartNew();
    /// <summary>A player whose browser has not checked in for this long counts as away (PARLEY_AWAY_SECONDS).</summary>
    public static readonly float AwayAfterSeconds = float.TryParse(Environment.GetEnvironmentVariable("PARLEY_AWAY_SECONDS"), out var a) && a > 0 ? a : 45;

    public float Now => (float)clock.Elapsed.TotalSeconds;

    public Lobby(IEnumerable<string> mapDirs, string dataDirectory)
    {
        dataDir = dataDirectory;
        Directory.CreateDirectory(dataDir);
        foreach (var dir in mapDirs)
        {
            if (!Directory.Exists(dir)) continue;
            foreach (var file in Directory.GetFiles(dir, "*.pmap").OrderBy(f => f))
            {
                var text = File.ReadAllText(file);
                var map = new MapData();
                if (!map.Load(text)) { Console.WriteLine($"skipping {file}: {map.error}"); continue; }
                // a picture of the board, if one was imported next to the map (see scripts/fetch-reference-maps.sh)
                SvgArt.Art art = null;
                string artFile = Path.ChangeExtension(file, ".art.json");
                if (System.IO.File.Exists(artFile))
                {
                    try { art = SvgArt.Read(artFile); } catch (Exception ex) { Console.WriteLine($"ignoring {artFile}: {ex.Message}"); }
                }
                Maps[map.mapId] = new MapInfo { Map = map, Pmap = text, Art = art, File = file, Json = Views.MapJson(map, art) };
            }
        }
        foreach (var file in Directory.GetFiles(dataDir, "*.json"))
        {
            try { Load(file); } catch (Exception ex) { Console.WriteLine($"could not load saved game {file}: {ex.Message}"); }
        }
    }

    /// <summary>The unfinished game last put on the table of this villa, or null.</summary>
    public WebGame InVilla(string code) => Games.Values.Where(g => g.Villa == code && g.G.Flow.stage != GameFlow.STAGE_FINISHED).MaxBy(g => g.Created);

    /// <summary>The host is stopping us, or putting us to sleep: write down how much time every running phase has left.</summary>
    public void SaveRunning()
    {
        foreach (var wg in Games.Values) { try { lock (wg) if (wg.G.History.count > 0 && wg.G.Flow.stage != GameFlow.STAGE_FINISHED) Save(wg); } catch (Exception ex) { Console.WriteLine($"could not save game {wg.Id}: {ex.Message}"); } }
    }

    public WebGame Create(MapInfo m, string title)
    {
        string id;
        do { id = Convert.ToHexString(RandomNumberGenerator.GetBytes(4)).ToLowerInvariant(); } while (Games.ContainsKey(id));
        var wg = new WebGame { Id = id, Title = title, Info = m, G = Game.FromPmap(m.Pmap) };
        wg.G.Flow.Stir(Convert.ToHexString(RandomNumberGenerator.GetBytes(32))); // names each run of the game unpredictably (GameFlow.timeline)
        WebDefaults(wg.G.Flow);
        Games[id] = wg;
        return wg;
    }

    /// <summary>
    /// The web client always plays with sealed orders: the server never holds anybody's
    /// orders before every seal is frozen. Browsers poll every couple of seconds, so the
    /// closing and opening windows are a little longer than in VR.
    /// </summary>
    public static void WebDefaults(GameFlow f)
    {
        f.UseLiveSettings();
        f.closeGraceSeconds = 10; f.revealSeconds = 20;
        f.waitForAbsent = false;
    }

    /// <summary>Timer schedule (seconds), announcement speed ("normal", "fast", "off", or read aloud: "importance", "slowest") and ready-up.</summary>
    public static void ApplySettings(GameFlow f, int[] schedule, int retreat, int adjust, string announce, bool readyUp)
    {
        if (schedule != null && schedule.Length > 0) f.SetMoveSchedule(schedule, schedule.Length);
        f.history.retreatSeconds = Math.Max(0, retreat);
        f.history.adjustSeconds = Math.Max(0, adjust);
        f.readyMode = readyUp ? GameFlow.READY_MOVEMENT : GameFlow.READY_NEVER;
        SetAnnounce(f, announce);
    }

    public static void SetAnnounce(GameFlow f, string announce)
    {
        f.announcePace = announce == "importance" ? GameFlow.PACE_IMPORTANCE : announce == "slowest" ? GameFlow.PACE_SLOWEST : GameFlow.PACE_FIXED;
        switch (announce)
        {
            case "importance": case "slowest": f.announceLeadSeconds = 3; f.announcePowerSeconds = 1.5f; f.announceOrderSeconds = 3; f.announceResultSeconds = 12; break; // the results are the battles
            case "off": f.announceLeadSeconds = 0; f.announcePowerSeconds = 0; f.announceOrderSeconds = 0; f.announceResultSeconds = 0; break;
            case "fast": f.announceLeadSeconds = 1; f.announcePowerSeconds = 0.5f; f.announceOrderSeconds = 0.5f; f.announceResultSeconds = 2; break;
            default: f.announceLeadSeconds = 3; f.announcePowerSeconds = 1.5f; f.announceOrderSeconds = 3; f.announceResultSeconds = 6; break;
        }
    }

    public static string AnnounceName(GameFlow f) =>
        f.announcePace == GameFlow.PACE_IMPORTANCE ? "importance" : f.announcePace == GameFlow.PACE_SLOWEST ? "slowest" : f.announceOrderSeconds <= 0 ? "off" : f.announceOrderSeconds < 1 ? "fast" : "normal";

    public void Remove(WebGame wg)
    {
        Games.TryRemove(wg.Id, out _);
        var path = Path.Combine(dataDir, wg.Id + ".json");
        if (File.Exists(path)) File.Delete(path);
    }

    /// <summary>Updates who is here, and resolves the phase if it is time. Call with the game locked.</summary>
    public void Tick(WebGame wg)
    {
        var f = wg.G.Flow; var h = wg.G.History;
        float now = Now;
        for (int p = 0; p < wg.G.Map.powerCount; p++)
        {
            string name = h.seatName[p];
            if (name == "") { f.seatPresent[p] = false; continue; }
            f.seatPresent[p] = wg.Players.Values.Any(pl => pl.Name == name && now - pl.LastSeen < AwayAfterSeconds);
        }
        // the host role moves on if the host's browser has gone away, so a dropped host never stalls the game
        if (wg.HostToken == null || !wg.Players.TryGetValue(wg.HostToken, out var host) || now - host.LastSeen >= AwayAfterSeconds)
        {
            var next = wg.Players.Where(p => now - p.Value.LastSeen < AwayAfterSeconds)
                .OrderBy(p => f.SeatOf(p.Value.Name) < 0 ? 1 : 0).ThenBy(p => p.Value.JoinOrder).FirstOrDefault();
            if (next.Key != null && next.Key != wg.HostToken) { wg.HostToken = next.Key; Save(wg); }
        }
        bool changed = wg.Manners.Tick(wg, now);
        Gather.Step(wg, now); Aloud.Prepare(wg);
        while (f.Tick(now)) { changed = true; Gather.Step(wg, now); Aloud.Prepare(wg); }
        if (wg.Setup != "" && f.stage != GameFlow.STAGE_READY) { wg.Setup = ""; changed = true; }
        if (changed) Save(wg);
    }

    private sealed class Saved
    {
        public string Id { get; set; }
        public string Title { get; set; }
        public string MapId { get; set; }
        public DateTime Created { get; set; }
        public string Host { get; set; }
        public Dictionary<string, string> Players { get; set; }
        public bool WaitForAbsent { get; set; }
        public int[] Schedule { get; set; }
        public int[] Timers { get; set; }
        public string Announce { get; set; }
        public bool ReadyUp { get; set; }
        public string[] Seals { get; set; }   // older saves only; Live replaces it
        public string Live { get; set; }
        public string[] JoinOrder { get; set; }
        public string[] Seats { get; set; }
        public string Archive { get; set; }
        public bool Running { get; set; }
        public string Setup { get; set; }
        public string Villa { get; set; }
        public string World { get; set; }
        public bool Fog { get; set; }
        public int LastYear { get; set; }
        public Dictionary<string, Manners.Box> Boxes { get; set; }
        public Manners.Kept Before { get; set; }
        public int? Fixer { get; set; }
        public Aloud.Kept Reading { get; set; }
    }

    public void Save(WebGame wg)
    {
        var f = wg.G.Flow; var h = wg.G.History;
        var s = new Saved
        {
            Id = wg.Id, Title = wg.Title, MapId = wg.G.Map.mapId, Created = wg.Created, Host = wg.HostToken,
            Players = wg.Players.ToDictionary(p => p.Key, p => p.Value.Name),
            WaitForAbsent = f.waitForAbsent,
            Schedule = h.moveSchedule.Take(h.moveScheduleCount).ToArray(),
            Timers = new[] { 0, h.retreatSeconds, h.adjustSeconds },
            Announce = AnnounceName(f), ReadyUp = f.readyMode != GameFlow.READY_NEVER,
            Seats = h.seatName.ToArray(),
            Archive = h.count > 0 ? f.Archive() : "",
            Setup = wg.Setup, Villa = wg.Villa, World = wg.World, Fog = wg.Fog, LastYear = f.lastYear, Boxes = wg.Manners.Boxes, Before = wg.Manners.Before, Fixer = wg.Manners.Fixer,
            Running = f.stage != GameFlow.STAGE_PAUSED && f.stage != GameFlow.STAGE_LOBBY && f.stage != GameFlow.STAGE_FINISHED,
            Live = h.count > 0 ? f.LiveState(Now) : "", Reading = Aloud.Keep(wg, Now),
        };
        string path = Path.Combine(dataDir, wg.Id + ".json");
        File.WriteAllText(path + ".tmp", JsonSerializer.Serialize(s));
        File.Move(path + ".tmp", path, true);
    }

    private void Load(string file)
    {
        var s = JsonSerializer.Deserialize<Saved>(File.ReadAllText(file));
        if (s == null || !Maps.TryGetValue(s.MapId, out var m)) { Console.WriteLine($"saved game {file}: map '{s?.MapId}' is not installed"); return; }
        var wg = new WebGame { Id = s.Id, Title = s.Title, Created = s.Created, Info = m, G = Game.FromPmap(m.Pmap), HostToken = s.Host, Villa = s.Villa ?? "", World = s.World ?? "", Fog = s.Fog };
        foreach (var (name, box) in s.Boxes ?? new()) wg.Manners.Boxes[name] = box;
        wg.Manners.Before = s.Before; wg.Manners.Fixer = s.Fixer ?? -1;
        int order = 0;
        // Everybody counts as here until their browsers have had time to check in again. Otherwise the
        // first browser back after a restart would be "everyone present", and if it had already
        // submitted, the phase would close before the others reconnected.
        foreach (var (token, name) in s.Players) wg.Players[token] = new Player { Name = name, LastSeen = Now, JoinOrder = order++ };
        var f = wg.G.Flow; var h = wg.G.History;
        f.Stir(Convert.ToHexString(RandomNumberGenerator.GetBytes(32)));
        WebDefaults(f);
        ApplySettings(f, s.Schedule, s.Timers?[1] ?? 0, s.Timers?[2] ?? 0, s.Announce, s.ReadyUp);
        if (!string.IsNullOrEmpty(s.Archive))
        {
            if (!f.LoadArchive(s.Archive, Now)) { Console.WriteLine($"saved game {file}: {f.error}"); return; }
            // The phase carries on exactly where the server stopped: same run of the game, so
            // seals that were published still count (the browsers kept the sheets), and the
            // clock shows what was left. A save without live state comes back as a new run.
            if (string.IsNullOrEmpty(s.Live) || !f.LoadLiveState(s.Live, Now))
            {
                if (s.Running) f.Resume(Now);
            }
            else Aloud.PickUp(wg, s.Reading, Now);
        }
        else
        {
            for (int p = 0; p < h.seatName.Length && p < s.Seats.Length; p++) h.seatName[p] = s.Seats[p];
        }
        f.waitForAbsent = s.WaitForAbsent; f.lastYear = s.LastYear;
        if (f.stage == GameFlow.STAGE_READY) wg.Setup = s.Setup ?? "";
        Games[wg.Id] = wg;
    }
}
