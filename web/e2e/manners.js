// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// More time, pauses, dropping out, coming back: what the players ask each other (web/Parley.Web/Manners.cs), on both boards.
// The waits must be short for this, so start the server with:
//   PARLEY_AWAY_SECONDS=4 PARLEY_ASK_SECONDS=6 PARLEY_DROP_SECONDS=8 PARLEY_PAUSE_PATIENCE=3 PARLEY_READY_PATIENCE=3 dotnet run --project web/Parley.Web
//   node web/e2e/manners.js http://localhost:5080
const base = process.argv[2] || 'http://localhost:5080'; let bad = 0;
const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; }, wait = s => new Promise(r => setTimeout(r, s * 1000));
const api = async (path, body) => { const r = await fetch(base + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}); return { ok: r.ok, ...await r.json().catch(() => ({})) }; };
const hash = s => require('crypto').createHash('sha256').update(s).digest('hex');
(async () => {
  for (const map of ['standard', 'italy1454']) {
    console.log(`--- ${map}`);
    const g = (await api('/api/games', { mapId: map, title: 'Manners', moveSchedule: [600], retreatSeconds: 120, adjustSeconds: 180, waitForEveryone: false, announce: 'off', readyUp: true })).id, P = {}, at = `/api/games/${g}/`;
    const see = async p => api(`${at}state?token=${p ? p.token : ''}`), say = (p, what) => api(at + 'ask', { token: p.token, do: what });
    const come = async name => { const t = (await api(at + 'join', { name })).token, p = { name, token: t, here: true }; p.beat = setInterval(() => p.here && see(p), 900); return p; };
    const seats = (await see()).seats.filter(s => s.playable).slice(0, 4).map(s => s.power);
    for (const [i, n] of ['Ann', 'Bo', 'Cy', 'Di'].entries()) { P[n] = await come(n); P[n].seat = seats[i]; await api(at + 'seat', { token: P[n].token, power: seats[i] }); }
    const { Ann, Bo, Cy, Di } = P; await api(at + 'host', { token: Ann.token, action: 'start' });
    let s = await see(Ann); if (s.stage === 7) { // tapping in before the clock starts
      for (const p of [Ann, Bo, Cy]) await api(at + 'ready', { token: p.token, value: true }); s = await see(Ann); ok('the round waits for the last one to tap in', s.stage === 7 && s.manners.waiting.join() === String(Di.seat) && !s.manners.goOn);
      await wait(3.3); s = await see(Ann); ok('after a while those who are ready may start', s.manners.goOn && !(await see(Di)).manners.goOn); await say(Ann, 'go'); s = await see(Ann); ok('and the clock runs', s.stage === 1, s.stage); }
    // more time
    const t0 = s.secondsLeft; ok('Bo asks for more time', (await say(Bo, 'time')).ok); s = await see(Ann); ok('Ann is asked', s.manners.asked.answer && s.manners.asked.by === 'Bo'); ok('Bo is not', !(await see(Bo)).manners.asked.answer); ok('a second question has to wait', !(await say(Cy, 'pause')).ok);
    await say(Ann, 'yes'); await say(Cy, 'yes'); s = await see(Ann); ok('three of four is not enough', Math.abs(s.secondsLeft - t0) < 5 && s.manners.asked.yes === 3); await say(Di, 'yes'); s = await see(Ann); ok('all four: five more minutes', s.secondsLeft - t0 > 290, Math.round(s.secondsLeft - t0)); ok('only once a turn', !(await say(Cy, 'time')).ok && !s.manners.time);
    // a pause
    await say(Cy, 'pause'); await say(Ann, 'no'); s = await see(Bo); ok('one no is enough, and nobody hears whose', s.stage === 1 && !s.manners.asked && /not everybody/.test(s.manners.news) && !/Ann/.test(s.manners.news), s.manners.news);
    ok('the host cannot pause alone', !(await api(at + 'host', { token: Ann.token, action: 'pause' })).ok);
    await say(Cy, 'pause'); for (const p of [Ann, Bo, Di]) await say(p, 'yes'); s = await see(Ann); const left = s.secondsLeft; ok('everybody agrees: paused', s.stage === 2); await wait(2); s = await see(Ann); ok('the clock stands still', s.secondsLeft === left);
    ok('the host cannot end it alone', !(await api(at + 'host', { token: Ann.token, action: 'resume' })).ok); for (const p of [Ann, Bo]) await say(p, 'ready'); ok('half ready: no going on without the rest', !(await see(Ann)).manners.goOn); await say(Cy, 'ready'); await wait(1.5); s = await see(Ann); ok('three ready, after a while: they may go on', s.stage === 2 && s.manners.goOn); await say(Di, 'ready'); s = await see(Ann); ok('all ready: it runs again', s.stage === 1);
    await say(Bo, 'pause'); await wait(6.6); s = await see(Ann); ok('a question nobody answers goes away', !s.manners.asked && s.stage === 1, s.manners.news);
    // somebody drops
    Di.here = false; await wait(5.6); s = await see(Ann); ok('Di drops: the clock waits', s.stage === 2 && s.manners.paused.why === 'drop' && s.manners.paused.name === 'Di', s.manners.news); Di.here = true; await wait(1.5); s = await see(Ann); ok('Di comes back: it runs again', s.stage === 1, s.manners.news);
    Di.here = false; await wait(5.6); s = await see(Ann); ok('it waits only once a turn for each player', s.stage === 1); ok('who is away does not hold up a vote', (await say(Bo, 'pause')).ok && (await say(Ann, 'yes')).ok && (await say(Cy, 'yes')).ok && (await see(Ann)).stage === 2); for (const p of [Ann, Bo, Cy]) await say(p, 'ready'); ok('nor going on', (await see(Ann)).stage === 1);
    // a stranger wants the seat
    const Eve = await come('Eve'); let r = await api(at + 'seat', { token: Eve.token, power: Bo.seat }); ok('a seat whose player is here cannot be asked for', !r.ok, r.error); r = await api(at + 'seat', { token: Eve.token, power: Di.seat }); s = await see(Eve); ok('an empty one is not simply taken', r.asked && s.me.power < 0); await say(Bo, 'yes'); ok('one of three is not enough', (await see(Eve)).me.power < 0); await say(Ann, 'no'); s = await see(Eve); ok('one no keeps Eve out', s.me.power < 0 && !s.manners.asked, s.manners.news);
    // Di herself, on a phone, without a code
    const oldDi = Di.token, phone = await come('Di 2'); r = await api(at + 'seat', { token: phone.token, power: Di.seat }); s = await see(Ann); ok('it says that it is Di', s.manners.asked.same && s.manners.asked.seat === 'Di'); await say(Ann, 'yes'); await say(Bo, 'yes'); s = await see(phone); ok('two of three say yes: she plays on', s.me.power === Di.seat && s.me.name === 'Di', s.manners.news); ok('the old device only watches', (await see({ token: oldDi })).manners.moved);
    // with a code
    const proof = hash('code' + g + map), kept = 'locked-sheet'; ok('Bo leaves a locked copy', (await api(at + 'keep', { token: Bo.token, key: proof, sheet: kept })).ok); ok('a wrong code is refused', !(await api('/api/return', { key: hash('wrong') })).ok); const oldBo = Bo.token; r = await api('/api/return', { key: proof }); ok('the right one brings seat and sheet, also while the old device is still on', r.ok && r.sheet === kept && r.game === g && r.name === 'Bo'); Bo.token = r.token; s = await see(Bo); ok('Bo plays on', s.me && s.me.power === Bo.seat && (await see({ token: oldBo })).manners.moved); ok('nobody else learns the copy or the code', !JSON.stringify(await see(Ann)).includes(kept) && !JSON.stringify(await see(Ann)).includes(proof));
    // everybody waits in vain
    await api(at + 'host', { token: Ann.token, action: 'next' }); for (let i = 0; i < 40 && (await see(Ann)).stage !== 7; i++) await wait(1); for (const p of [Ann, Bo, Cy, phone]) await api(at + 'ready', { token: p.token, value: true }); s = await see(Ann); const quiet = s.stage === 1; if (quiet) { ok('a new turn: more time may be asked for again', s.manners.time); Cy.here = false; await wait(5.6); s = await see(Ann); const p1 = s.stage === 2; await wait(8.5); s = await see(Ann); ok('nobody comes back: the clock goes on by itself', p1 && s.stage === 1, s.manners.news); } else console.log('      (the next turn did not start: stage ' + s.stage + ')');
    for (const p of [...Object.values(P), Eve, phone]) clearInterval(p.beat);
  }
  console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
