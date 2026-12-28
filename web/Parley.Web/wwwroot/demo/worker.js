// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The game server of the demo, off to one side so that it never holds up a picture: the real one
// (web/Parley.Demo), run by the browser itself.
import { dotnet } from './_framework/dotnet.js';

const early = []; let go = m => early.push(m); onmessage = e => go(e.data);
const { setModuleImports, getAssemblyExports, getConfig } = await dotnet.create();
setModuleImports('worker', { heard: (line, text) => postMessage({ line, text }), closed: line => postMessage({ line, closed: true }) });
const P = (await getAssemblyExports(getConfig().mainAssemblyName)).Parley.Demo.Program;
for (const [f, as] of [['standard.txt', 'standard.pmap'], ['standard_art.json', 'standard.art.json'], ['italy1454.txt', 'italy1454.pmap'], ['ancmed.txt', 'ancmed.pmap'], ['empire.txt', 'empire.pmap'], ['empire4.txt', 'empire4.pmap']]) { const r = await fetch(new URL('./maps/' + f, import.meta.url)); if (r.ok) P.AddMap(as, await r.text()); }
P.Open(); setInterval(() => P.Tick(), 1000);
const does = {
  call: async m => { const a = await P.Call(m.method, m.url, m.body || ''), i = a.indexOf(' '); postMessage({ answer: m.n, status: +a.slice(0, i), body: a.slice(i + 1) }); },
  dial: m => P.Dial(m.line, m.code), say: m => P.Say(m.line, m.text), hang: m => P.Hang(m.line),
  seat: m => postMessage({ answer: m.n, status: 200, body: P.Seat(m.game, m.who) }),
  drop: m => P.Drop(m.game, m.name, m.gone), ask: m => P.Ask(m.game, m.name, m.kind)
};
go = m => Promise.resolve(does[m.do](m)).catch(e => { console.error(e); if (m.n) postMessage({ answer: m.n, status: 500, body: JSON.stringify({ error: String(e.message || e) }) }); });
for (const m of early) go(m);
postMessage({ ready: true });
