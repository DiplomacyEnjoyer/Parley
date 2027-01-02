// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The demo: /villa/?demo. You are alone with simulated players, and everything runs in your own browser.
// The pages stay as they are: what they ask the server is answered by the worker next to this file
// (worker.js), and the line to the meeting place ends there too. Without ?demo this file does nothing.
(() => {
  try { if (parent !== window && parent.Demo) { window.Demo = parent.Demo; window.fetch = parent.Demo.fetch; return; } } catch { } // the map and order page inside the villa
  const page = window.DEMO_FILES; // set where the demo is a page of its own without a server (scripts/build-demo.mjs)
  if (!page && !new URLSearchParams(location.search).has('demo')) return;
  const here = document.currentScript.src, worker = new Worker(new URL('./worker.js', here), { type: 'module' }), wait = new Map(), lines = new Map(), web = window.fetch.bind(window), Real = window.WebSocket; let n = 0;
  const ask = m => new Promise(yes => { m.n = ++n; wait.set(n, yes); worker.postMessage(m); });
  worker.onmessage = e => { const m = e.data; if (m.answer) { wait.get(m.answer)(m); wait.delete(m.answer); } else if (m.line) { const l = lines.get(m.line); if (!l) return; if (m.closed) l.end(); else l.onmessage && l.onmessage({ data: m.text }); } else if (m.ready) Demo.ready = true; };
  addEventListener('pagehide', () => setTimeout(() => worker.terminate())); // after the villa has said goodbye
  worker.onerror = e => { console.error('demo worker', e.message); Demo.broken = e.message || 'it did not start'; };

  /** One end of a line to the meeting place in the worker. */
  class Line {
    constructor(url) { this.id = ++n; this.readyState = 0; lines.set(this.id, this); worker.postMessage({ do: 'dial', line: this.id, code: new URL(url).searchParams.get('r') }); setTimeout(() => { this.readyState = 1; this.onopen && this.onopen(); }); }
    send(text) { if (this.readyState !== 1) return; if (text.startsWith('{"t":"p"')) { Demo.moved && Demo.moved(this, JSON.parse(text).d); return; } worker.postMessage({ do: 'say', line: this.id, text }); } // steps and glances stay on this side
    close() { worker.postMessage({ do: 'hang', line: this.id }); }
    end() { this.readyState = 3; lines.delete(this.id); this.onclose && this.onclose(); }
  }
  window.WebSocket = function (url, ...more) { return new URL(url).pathname === '/meet' ? new Line(url) : new Real(url, ...more); };
  /** A character out of its text form (scripts/demo-page.mjs), as the .glb it was. */
  const model = async url => {
    const r = await web(url.replace(/glb$/, 'json')); if (!r.ok) return r; const j = await r.json(), bin = Uint8Array.from(atob(j.buffers[0].uri.split(',')[1]), c => c.charCodeAt(0)); delete j.buffers[0].uri;
    let t = JSON.stringify(j); const e = new TextEncoder(); while (e.encode(t).length % 4) t += ' '; const text = e.encode(t), all = new Uint8Array(28 + text.length + bin.length), v = new DataView(all.buffer);
    [0x46546C67, 2, all.length, text.length, 0x4E4F534A].forEach((n, i) => v.setUint32(i * 4, n, true)); all.set(text, 20); v.setUint32(20 + text.length, bin.length, true); v.setUint32(24 + text.length, 0x004E4942, true); all.set(bin, 28 + text.length); return new Response(all);
  };
  const fetchHere = async (what, o = {}) => {
    const url = String(what && what.url || what); if (page && /\.glb$/.test(url)) return model(url); if (!/^\/(api\/|meet\/who)/.test(url)) return web(what, o);
    const body = o.body;
    const a = await ask({ do: 'call', method: o.method || 'GET', url, body });
    return new Response(a.body, { status: a.status, headers: { 'Content-Type': 'application/json' } });
  };
  window.fetch = fetchHere;
  window.Demo = { fetch: fetchHere, Line, ask, tell: m => worker.postMessage(m), game: '', page: !!page,
    /** The address of the map and order page for a game. */
    board: id => { Demo.game = id; return page ? 'board.html' : '/?g=' + encodeURIComponent(id); },
    silent: { add() { }, drop() { }, signal() { }, clear() { }, update() { }, setMic() { }, lost: () => [] } }; // nobody here has a voice
  if (page) history.replaceState = () => { };
  /** Called once you are inside: the simulated players come in, and everybody waits in the lobby for you to begin. */
  Demo.enter = async (v, o) => {
    Demo.place = { world: o.world, board: o.board };
    const { company } = await import(new URL('./company.js', here)), $ = id => document.getElementById(id), until = async f => { while (!f()) await new Promise(r => setTimeout(r, 100)); };
    await until(() => v.me.id); const c = Demo.company = company(v, o);
    const said = (who, words) => v.tell(who ? words(who) : 'Everybody is busy just now. Try again in a moment.', 7);
    const tricks = [['Have someone come to me', () => said(c.come() && '…', () => 'Somebody is on the way to you.')], ['Have two lock a room', () => said(c.meet(), n => `${n}. They lock it once both are in, for about a minute.`)], ...(v.P.drift ? [v.P.drift.winch ? ['Have two go down in the sidecar', () => said(c.meet(v.P.drift.room), n => `${n}. Once both are in it goes down for about a minute. Ring at the gate by the hatch to visit them.`)] : ['Have two cast off in the lookout', () => said(c.meet(v.P.drift.room), n => `${n}. Once both are in it casts off for about a minute. Ring the bell at its gate to visit them.`)]] : []), ['Have a player leave the lobby', () => said(c.part(), n => `${n} has gone home. Your folder now suggests how to play with one fewer.`)], ['Have them all come back', async () => said(await c.back(), n => `Back again: ${n}.`)], ['Have a player drop out', async () => said(await c.drop(), n => `${n} has lost the connection, and is back in half a minute.`)],
      ['Have a player ask for 5 minutes', () => said(c.ask('time'), n => `${n} asks for five more minutes.`)], ['Have a player ask for a pause', () => said(c.ask('pause'), n => `${n} asks for a pause.`)], ['Have a player ask to go back a turn', () => said(c.ask('back'), n => `${n} says that something went wrong, and asks to go back a turn. You can do the same in your folder, under More, Something went wrong.`)]];
    { const T = v.P.tables && v.P.tables(), to = () => T.kind === 'gentle' ? 'short' : 'gentle'; if (T && v.S.A.names && v.S.A.names.short) tricks.unshift(['Change the war table', () => { T.set(v.S.board, v.S.A, to()); v.tell(T.kinds[T.kind].say, 5); }]); } // two tables to compare
    if (v.S.night) tricks.splice(1, 0, [v.S.night.kind === 'court' ? 'Shower room instead of the court' : 'Court instead of the shower room', () => { try { localStorage.setItem('parley-bath', v.S.night.kind === 'court' ? 'shower' : 'court'); } catch { } v.tell('One moment, the ship is set up again.', 3); setTimeout(() => location.reload(), 900); }]); // two rooms to compare
    if (v.S.front) { let now = 'after'; tricks.splice(1, 0, ['Change the smoke outside', () => { now = now === 'after' ? 'today' : 'after'; v.S.front.look(now); v.tell(now === 'after' ? 'Smoke only where the last turns were fought.' : 'The small lights and smoke from before.', 5); }]); } // and the war outside, before and now
    tricks.unshift(['Skip ahead', async () => { const s = v.table.state; if (!s) return v.tell('The game has not begun yet. Open your folder.', 5); if (s.stage === 1 && s.my && s.my.needs && !s.my.submitted) return v.tell('Submit your orders first.', 5); const r = await fetchHere(`/api/games/${v.table.id}/host`, { method: 'POST', body: JSON.stringify({ token: v.table.token, action: 'next' }) }); v.tell(r.ok ? 'Skipped ahead.' : 'There is nothing to skip just now.', 4); }]);
    const more = window.villaMore; window.villaMore = () => [...tricks.map(([t, f]) => ['Demo: ' + t[0].toLowerCase() + t.slice(1), f]), ...(more ? more() : [])];
    const bar = document.createElement('div'); bar.id = 'tricks'; const label = document.createElement('span'), less = document.createElement('button'); label.textContent = 'Demo:'; less.type = 'button'; less.className = 'less'; less.textContent = 'Demo'; less.onclick = () => bar.classList.toggle('open'); bar.append(label, less, ...[...tricks, ['Start again', () => location.reload()]].map(([t, f]) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => { bar.classList.remove('open'); f(); }; return b; })); $('tools').append(bar);
    await c.open();
  };
  document.documentElement.classList.add('demo');
  document.addEventListener('DOMContentLoaded', () => { const $ = id => document.getElementById(id); if (!$('door')) return;
    $('in').textContent = 'Walk in'; $('trying').hidden = false; });
})();
