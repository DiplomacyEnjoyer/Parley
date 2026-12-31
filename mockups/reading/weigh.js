/* How much an order matters to the people round the table, worked out from the orders alone. Nobody tells the game what was promised,
   so it looks at what players DID: who helped whom, who attacked whom, who left whom in peace.
   Two rules keep it from giving anything away:
   - it uses only what stood on the table before the turn, earlier turns, and the orders already read out this turn. A pause never hints at an order still to come;
   - in fog of war it is given only the lines this player hears and heard, so a pause never hints at something hidden either.
   orders: the turn in reading order, each { p: country, at: place, k: 'H' | 'M' | 'S' | 'C', a, b }  (M: to a. S: the piece in a, into b if there is a b. C: the army in a, to b)
   past:   earlier movement turns, the latest first, each { orders, owner: { place: country } }
   sees:   is this place in sight (fog of war)?
   owner:  who owns each supply center now;  neutral centers are simply missing */
(root => {
  const LEVEL = { quiet: 0, small: 1, pressed: 2, attack: 3, first: 4, broken: 5 }, BACK = 3, HELP = 2; // how many movement turns count for peace, and for help
  const into = o => o.k === 'M' ? o.a : o.k === 'S' || o.k === 'C' ? o.b || null : null;
  const stands = (orders, c) => orders.find(x => x.at === c);
  /** Whom an order is aimed at, judged by the board as it stood: whoever is in the place, or else owns the center there. */
  const aimedAt = (o, orders, owner, gone = []) => {
    const c = into(o); if (!c) return null;
    const u = stands(orders, c), p = u && !gone.includes(c) ? u.p : owner[c]; if (!p || p === o.p) return null;
    if (o.k !== 'M') { const f = stands(orders, o.a); if (f && f.p === p) return null; } // it helps the very country whose place this is
    return p;
  };
  const helped = (o, orders) => { if (o.k !== 'S' && o.k !== 'C') return null; const f = stands(orders, o.a); return f && f.p !== o.p ? f.p : null; };
  /** What two countries did to each other lately: { war, help: who helped whom, turns: how many turns there are to judge by }. */
  const between = (p, q, past) => {
    let war = false, help = null; past.slice(0, BACK).forEach((t, n) => { for (const o of t.orders) { const other = o.p === p ? q : o.p === q ? p : null; if (!other) continue; if (aimedAt(o, t.orders, t.owner || {}) === other) war = true; if (n < HELP && helped(o, t.orders) === other) help ||= { by: o.p, to: other, ago: n + 1 }; } });
    return { war, help, turns: Math.min(BACK, past.length) };
  };
  const weigh = (all, i, { past = [], owner = {}, sees = () => true } = {}) => {
    const o = all[i], read = all.slice(0, i), orders = all.filter((x, j) => j <= i || sees(x.at)), /* a piece out of sight is known only once its order is read */ gone = read.filter(x => x.k === 'M').map(x => x.at), out = { level: LEVEL.quiet, why: null };
    const is = (level, why, more) => { if (level > out.level) Object.assign(out, { level, why, who: null, by: null, place: null, turns: null }, more); };
    const q = aimedAt(o, orders, owner, gone);
    if (q) {
      const r = between(o.p, q, past), before = read.filter(x => x.p === o.p && x.k === o.k && aimedAt(x, orders, owner) === q).length, self = o.k === 'M' || helped(o, orders);
      // help this very turn counts too, if it has been read: England supports Russia, and Russia turns on England
      const now = read.find(x => x.p === q && helped(x, orders) === o.p), help = now ? { by: q, to: o.p, ago: 0 } : r.help;
      if (!before && help && (!r.war || !help.ago)) is(LEVEL.broken, 'broken', { who: q, by: help.by, ago: help.ago });
      else if (!before && !r.war && r.turns >= 2) is(LEVEL.first, 'first', { who: q, turns: r.turns });
      else is(self ? LEVEL.attack : LEVEL.small, 'attack', { who: q });
    }
    // two countries want the same place
    if (o.k === 'M') { const rival = read.find(x => x.k === 'M' && x.a === o.a && x.p !== o.p); if (rival) is(LEVEL.pressed, 'race', { who: rival.p, place: o.a }); }
    // what others planned with this piece, and what it does instead
    const plan = read.find(x => (x.k === 'S' || x.k === 'C') && x.a === o.at && (x.b ? !(o.k === 'M' && o.a === x.b) : o.k === 'M')); if (plan) is(plan.p === o.p ? LEVEL.pressed : LEVEL.attack, plan.b ? 'notgoing' : 'leaves', { who: plan.p, place: plan.b || o.at });
    if (o.k === 'S' || o.k === 'C') { const u = read.find(x => x.at === o.a); if (u && (o.b ? !(u.k === 'M' && u.a === o.b) : u.k === 'M')) is(u.p === o.p ? LEVEL.pressed : LEVEL.attack, 'invain', { who: u.p, place: o.a }); }
    // standing still under attack is a decision; so is leaving, or helping somebody else
    { const foe = read.find(x => x.p !== o.p && x.k === 'M' && x.a === o.at); if (foe) is(LEVEL.pressed, o.k === 'M' ? 'escapes' : 'pressed', { who: foe.p, place: o.at }); }
    const f = helped(o, orders); if (f) is(LEVEL.pressed, 'helps', { who: f });
    return out;
  };
  const N = ['', 'one turn', 'two turns', 'three turns'];
  /** The line under the order. me: the country of whoever reads it. */
  const words = (o, w, name, place, me) => {
    const n = p => p === me ? 'you' : name[p], N1 = p => p === me ? 'You' : name[p], at = c => place[c] || c, are = p => p === me ? 'are' : 'is';
    const when = w.ago ? (w.ago === 1 ? 'last turn' : 'two turns ago') : 'this very turn';
    switch (w.why) {
      case 'broken': return w.by === o.p ? `Against ${n(w.who)}, ${w.who === me ? 'whom' : 'which'} ${n(o.p)} helped ${when}.` : `Against ${n(w.who)}, ${w.who === me ? 'who' : 'which'} helped ${n(o.p)} ${when}.`;
      case 'first': return `Against ${n(w.who)}, after ${N[w.turns]} of peace.`;
      case 'attack': return `Against ${n(w.who)}.`;
      case 'race': return `${N1(w.who)} ${w.who === me ? 'want' : 'wants'} it too.`;
      case 'notgoing': return `${N1(w.who)} had counted on it going to ${at(w.place)}.`;
      case 'leaves': return `${N1(w.who)} had counted on it staying.`;
      case 'invain': return `In vain: ${at(w.place)} has other plans.`;
      case 'pressed': case 'escapes': return `${N1(w.who)} ${are(w.who)} coming for it.`;
      case 'helps': return `In aid of ${n(w.who)}.`;
      default: return '';
    }
  };
  root.Weigh = { LEVEL, weigh, words, between, aimedAt };
})(typeof window === 'undefined' ? globalThis : window);
