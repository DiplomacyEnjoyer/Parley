// The plan of both floors with the court and the shower room, and the steps one walks. node two_floors.js out.jpg [no-stair]
// Metres as agreed with the thread of the larger ship on 2 January 2027: x to starboard, y to the bow (the page's z is -y). In the picture the bow is on the left, starboard on top.
const { chromium } = require('playwright'), stair = process.argv[3] !== 'no-stair', S = 36, L = 60, STEP = .75;
const len = p => p.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - p[i][0], q[1] - p[i][1], (q[2] || 0) - (p[i][2] || 0)), 0), steps = (...ps) => Math.round(ps.reduce((s, p) => s + len(p), 0) / STEP);
const START = { saloon: [0, -14], table: [0, -2.4] }, UP = 3.95;
// ways on foot; the third number is the height
const front = [[5.6, 2.1, 0], [5.73, 1.5, 0], [5.73, -4.1, UP], [5.75, -6.5, UP], [5.75, -21.7, UP], [3.0, -22.0, UP], [.55, -22.2, UP], [.55, -24.9, UP]], back = [[4.4, -14.9, 0], [4.4, -15.5, 0], [4.4, -21.3, UP], [3.6, -22.05, UP], [.55, -22.1, UP], [.55, -24.9, UP]];
const down = to => ({ saloon: steps([START.saloon, [0, -21.4], ...to]), table: steps([START.table, [0, -21.4], ...to]) });
const D = { court: down([[0, -25.0], [-1.4, -25.63]]), bar: down([[0, -25.0], [1.5, -25.63]]), side: down([[0, -31.6]]),
  front: { saloon: steps([START.saloon, [0, -6.5], [3.2, -1.5], ...front]), table: steps([START.table, [3.2, -1.2], ...front]) }, back: { saloon: steps([START.saloon, ...back]), table: steps([START.table, [0, -6.5], ...back]) } };
const X = y => L + (7.4 - y) * S, rect = (x0, x1, y0, y1, Y, c, extra = '') => `<rect x="${X(Math.max(y0, y1))}" y="${Y(Math.max(x0, x1))}" width="${Math.abs(y1 - y0) * S}" height="${Math.abs(x1 - x0) * S}" fill="${c}" ${extra}/>`;
const path = (p, Y) => p.map((q, i) => (i ? 'L' : 'M') + X(q[1]).toFixed(1) + ' ' + Y(q[0]).toFixed(1)).join('');
const t = (x, y, Y, s, size = 24, w = 600, c = '#2c2620', a = 'middle') => `<text x="${X(y)}" y="${Y(x) + size * .35}" font-size="${size}" font-weight="${w}" fill="${c}" text-anchor="${a}">${s}</text>`;
const treads = (x0, x1, y0, y1, n, Y, c = '#6d5b45') => rect(x0, x1, y0, y1, Y, '#fff8ea', `stroke="${c}" stroke-width="2.5"`) + Array.from({ length: n - 1 }, (_, i) => { const y = y0 + (y1 - y0) * (i + 1) / n; return `<path d="M${X(y)} ${Y(x0)}V${Y(x1)}" stroke="${c}" stroke-width="1.6"/>`; }).join('');
const door = (x0, y0, x1, y1, Y) => `<path d="M${X(y0)} ${Y(x0)}L${X(y1)} ${Y(x1)}" stroke="#fff8ea" stroke-width="9"/><path d="M${X(y0)} ${Y(x0)}L${X(y1)} ${Y(x1)}" stroke="#b5651d" stroke-width="5"/>`;
const hull = Y => `<path d="M${X(-6.5)} ${Y(6.7)}H${X(-29.9)}C${X(-34)} ${Y(7.2)} ${X(-37.1)} ${Y(4)} ${X(-37.1)} ${Y(0)}S${X(-34)} ${Y(-7.2)} ${X(-29.9)} ${Y(-7.3)}H${X(-21.4)}V${Y(-6.7)}H${X(-6.5)}L${X(-.4)} ${Y(-6.2)}C${X(4)} ${Y(-6.2)} ${X(6.3)} ${Y(-3.4)} ${X(6.3)} ${Y(0)}S${X(4)} ${Y(6.2)} ${X(-.4)} ${Y(6.2)}Z" fill="#f3e8d2" stroke="#4a3d2e" stroke-width="5"/>`;
const wall = 'stroke="#4a3d2e" stroke-width="3.5"', A = x => 400 - x * S, B = x => 1060 - x * S, way = (p, Y, c, dash = '2 11') => `<path d="${path(p, Y)}" fill="none" stroke="${c}" stroke-width="5" stroke-dasharray="${dash}" stroke-linecap="round" stroke-linejoin="round"/>`;
const ell = (x, y, rx, ry, Y, c, e = '') => `<ellipse cx="${X(y)}" cy="${Y(x)}" rx="${rx * S}" ry="${ry * S}" fill="${c}" ${e}/>`;
const RED = '#b23a1e', GREEN = '#2f6b57';
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1720" height="1500" font-family="Georgia,serif"><rect width="1720" height="1500" fill="#fffdf8"/>
<text x="60" y="58" font-size="36" font-weight="700" fill="#2c2620">Where the engine room and the shower room go</text><text x="60" y="94" font-size="22" fill="#5b5044">The bow is on the left. One step is 75 cm. Steps are counted to each room's door.</text>
<text x="60" y="138" font-size="26" font-weight="700" fill="#2c2620">LOWER FLOOR</text>
${hull(A)}${rect(-7.2, -1.45, -21.5, -29.75, A, '#efb48c', wall)}${rect(1.5, 6.7, -21.5, -29.75, A, '#e9d3a4', wall)}${rect(3.4, 6.1, -29.9, -33.6, A, '#dfe3d2', wall)}
<path d="M${X(-6.5)} ${A(6.5)}V${A(2)}M${X(-6.5)} ${A(-2)}V${A(-6.5)}M${X(-21.4)} ${A(6.7)}V${A(1.4)}M${X(-21.4)} ${A(-1.4)}V${A(-6.7)}" ${wall} fill="none"/>
${treads(5.2, 6.15, 1.5, -4.1, 15, A)}${treads(-5.2, -6.15, 1.5, -4.1, 15, A)}${ell(0, 0, 1.55, 2.3, A, '#8a5a34')}${t(0, 0, A, 'War', 22, 600, '#fff')}${t(-.75, 0, A, 'table', 22, 600, '#fff')}${t(-3.5, 1.0, A, 'MAP ROOM')}
${rect(-5.2, -6.2, -8.2, -18.9, A, '#a9774a')}${t(-5.7, -13.5, A, 'Dinner over the war', 20, 400, '#fff')}${t(2.6, -11.3, A, 'SALOON', 30, 700)}${t(1.75, -11.3, A, '13.4 m wide, 14.7 m long', 19, 400)}
${stair ? treads(3.85, 4.95, -15.5, -21.3, 16, A, RED) + t(3.1, -18.4, A, 'New stair up', 21, 700, RED) : ''}
${ell(-3.64, -25.63, 3.98, 2.3, A, '#5c3322')}${ell(-3.64, -25.63, 1.0, 1.0, A, '#ff8a4c')}${t(-2.15, -25.63, A, 'ENGINE ROOM', 22, 700, '#ffe9d2')}${t(-5.25, -25.63, A, 'the court: 15 men', 19, 400, '#ffe9d2')}
${t(4.9, -25.63, A, 'BAR')}${t(5.1, -31.7, A, 'Pigeons', 19)}${ell(0, -33.5, 1.9, 1.9, A, '#d5c3a0', wall)}${t(.3, -33.5, A, 'Sidecar', 20)}${t(-.45, -33.5, A, 'hatch', 20)}
<path d="M${X(-37.1)} ${A(3.4)}H${X(-38.5)}V${A(-3.4)}H${X(-37.1)}" fill="none" stroke="#8d8272" stroke-width="3" stroke-dasharray="9 8"/><text transform="translate(${X(-37.8) + 7} ${A(0)}) rotate(90)" font-size="19" fill="#6f6557" text-anchor="middle">Deck, still open</text>
<path d="${path([[-4.2, -29.9], [-4.1, -31.4], [-3.5, -33], [-2.7, -34.5], [-1.7, -35.6]], A)}" fill="none" stroke="#6d5b45" stroke-width="30"/><path d="${path([[-4.2, -29.9], [-4.1, -31.4], [-3.5, -33], [-2.7, -34.5], [-1.7, -35.6]], A)}" fill="none" stroke="#fff8ea" stroke-width="25" stroke-dasharray="8 3"/>
${way([START.saloon, [0, -25.0], [-1.1, -25.63]], A, RED)}${way([[0, -25], [1.2, -25.63]], A, RED)}${way([[0, -25], [0, -31.5]], A, RED)}<circle cx="${X(-14)}" cy="${A(0)}" r="9" fill="${RED}"/>${t(-.85, -14, A, 'start: middle of the saloon', 19, 400, RED)}
${door(-1.45, -25.1, -1.45, -26.15, A)}${door(1.5, -25.1, 1.5, -26.15, A)}
<text x="60" y="798" font-size="26" font-weight="700" fill="#2c2620">UPPER FLOOR</text>
${hull(B)}${rect(-5, 5, -6.9, -21.3, B, '#fffdf8', 'stroke="#4a3d2e" stroke-width="2.5"')}<path d="M${X(-4.1)} ${B(4.6)}C${X(-2.6)} ${B(3)} ${X(-2.6)} ${B(-3)} ${X(-4.1)} ${B(-4.6)}L${X(-.4)} ${B(-6.1)}C${X(4)} ${B(-6.1)} ${X(6.2)} ${B(-3.4)} ${X(6.2)} ${B(0)}S${X(4)} ${B(6.1)} ${X(-.4)} ${B(6.1)}Z" fill="#fffdf8" stroke="#4a3d2e" stroke-width="2.5"/>
${t(0, .9, B, 'open above the map room', 20, 400, '#6f6557')}${t(.5, -12.5, B, 'open above the saloon', 20, 400, '#6f6557')}${t(0, -5.1, B, 'Balcony', 19)}${t(-5.85, -13.5, B, 'Gallery', 20)}${t(6.25, -11.5, B, 'Gallery', 20)}
${treads(5.2, 6.15, 1.5, -4.1, 15, B)}${treads(-5.2, -6.15, 1.5, -4.1, 15, B)}${stair ? treads(3.85, 4.95, -15.5, -21.3, 16, B, RED) : ''}${t(-3.4, -23.4, B, 'LANDING', 22)}
${rect(1.07, 2.65, -22.7, -24.6, B, '#d5c3a0', wall)}${t(1.86, -23.63, B, 'Lift', 19)}
${rect(-3.2, 6.7, -25.55, -29.85, B, '#dfe8e0', wall)}${ell(.6, -27.7, 2.09, 3.8, B, '#3f6d60')}${t(1.1, -27.75, B, 'SHOWER', 22, 700, '#eefaf2')}${t(.35, -27.75, B, 'ROOM', 22, 700, '#eefaf2')}${t(-.55, -27.75, B, '8 men', 19, 400, '#eefaf2')}
${rect(-3.3, -5.1, -25.5, -29.7, B, '#e9dcc2', wall)}${t(-4.2, -27.6, B, 'Cabins', 19)}
${way([[5.73, -4.3], [5.75, -21.75], [5.2, -22.2], [.35, -22.2], [.35, -25]], B, GREEN)}${stair ? way([[4.4, -21.4], [3.9, -21.8], [.7, -21.8], [.7, -25]], B, RED) : ''}${door(.1, -25.55, 1.1, -25.55, B)}
<g font-size="23" fill="#2c2620"><text x="60" y="1362" font-weight="700">Steps to the door</text><text x="60" y="1396">from the middle of the saloon</text><text x="60" y="1430">from the war table</text>
${[['Engine room', D.court, 470, '#2c2620'], ['Bar', D.bar, 650, '#2c2620'], ['Sidecar', D.side, 770, '#2c2620'], ['Shower room, by the front stairs', D.front, 1030, GREEN], ...(stair ? [['Shower room, by the new stair', D.back, 1420, RED]] : [])].map(([n, d, x, c]) => `<g text-anchor="middle" fill="${c}"><text x="${x}" y="1362" font-weight="700">${n}</text><text x="${x}" y="1396">${d.saloon}</text><text x="${x}" y="1430">${d.table}</text></g>`).join('')}</g>
<text x="60" y="1474" font-size="19" fill="#6f6557">Calculated from the agreed measurements. Red stair: my proposal, not yet decided.</text></svg>`;
(async () => { console.log(JSON.stringify(D)); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1720, height: 1500 }, deviceScaleFactor: 1.5 }); await p.setContent(`<body style="margin:0">${svg}</body>`); await p.screenshot({ path: process.argv[2], type: 'jpeg', quality: 90 }); await b.close(); })();
