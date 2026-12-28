// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Stand-ins for the parts of the web server that Api.cs uses, so that the file runs unchanged inside a page.
global using ApiHost = Parley.Demo.Host;
global using IResult = Parley.Demo.Answer;
global using Results = Parley.Demo.Answers;

using System.Reflection;
using System.Text.Json;

namespace Parley.Demo;

public sealed record Answer(int Status, string Body);

public static class Answers
{
    public static readonly JsonSerializerOptions Web = new(JsonSerializerDefaults.Web);
    public static Answer Json(object o, int statusCode = 200) => new(statusCode, JsonSerializer.Serialize(o, Web));
    public static Answer NotFound() => new(404, "{}");
    public static Answer Text(string t) => new(200, t);
}

public sealed class Host
{
    private readonly List<(string method, string[] parts, Delegate f)> routes = new();
    public void MapGet(string path, Delegate f) => routes.Add(("GET", path.Trim('/').Split('/'), f));
    public void MapPost(string path, Delegate f) => routes.Add(("POST", path.Trim('/').Split('/'), f));

    public async Task<Answer> Call(string method, string url, string body)
    {
        int q = url.IndexOf('?'); var parts = (q < 0 ? url : url[..q]).Trim('/').Split('/'); var given = new Dictionary<string, string>();
        if (q >= 0) foreach (var kv in url[(q + 1)..].Split('&')) { int e = kv.IndexOf('='); if (e > 0) given[kv[..e]] = Uri.UnescapeDataString(kv[(e + 1)..]); }
        foreach (var (m, want, f) in routes)
        {
            if (m != method || want.Length != parts.Length) continue;
            var got = new Dictionary<string, string>(given); bool fits = true;
            for (int i = 0; i < want.Length && fits; i++)
                if (want[i].StartsWith('{')) got[want[i].Trim('{', '}').Split(':')[0]] = Uri.UnescapeDataString(parts[i]); else fits = want[i] == parts[i];
            if (!fits) continue;
            try
            {
                object r = f.DynamicInvoke(f.Method.GetParameters().Select(p => Bind(p, got, body)).ToArray());
                if (r is Task t) { await t; r = t.GetType().GetProperty("Result").GetValue(t); }
                return r as Answer ?? Answers.Json(r);
            }
            catch (TargetInvocationException e) { Console.WriteLine(e.InnerException); return Answers.Json(new { error = "the game stumbled: " + e.InnerException.Message }, 500); }
        }
        return Answers.NotFound();
    }

    private static object Bind(ParameterInfo p, Dictionary<string, string> got, string body) =>
        p.ParameterType == typeof(string) ? got.GetValueOrDefault(p.Name)
        : p.ParameterType == typeof(int) ? int.TryParse(got.GetValueOrDefault(p.Name), out int n) ? n : 0
        : JsonSerializer.Deserialize(string.IsNullOrEmpty(body) ? "{}" : body, p.ParameterType, Answers.Web);
}
