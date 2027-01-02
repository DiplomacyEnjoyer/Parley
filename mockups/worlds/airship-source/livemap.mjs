// Draws the game's own live flat map (flatmap.js in the folder's dress) for the pictures of the airship. node livemap.mjs -> /tmp/bld/livemap.png
import { createServer } from 'http'; import { readFileSync, writeFileSync } from 'fs'; import { createRequire } from 'module';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
const root = new URL('../../../web/Parley.Web/wwwroot/', import.meta.url).pathname, st = JSON.parse(readFileSync('/tmp/bld/state.json'));
const P = ['austria', 'england', 'france', 'germany', 'italy', 'russia', 'turkey'], HOME = { austria: 'vie bud tri', england: 'lon edi lvp', france: 'par bre mar', germany: 'ber kie mun', italy: 'rom ven nap', russia: 'mos war stp sev', turkey: 'con ank smy' }, owners = {};
P.forEach((p, i) => { for (const c of [...HOME[p].split(' '), ...(st.gain[p] || [])]) owners[c] = i; });
const view = { powers: P.map(id => ({ id })), owners, units: st.units.map(([p, k, c]) => ({ type: k, at: c.slice(0, 3), pw: P.indexOf(p) })) };
const type = { js: 'text/javascript', json: 'application/json', woff2: 'font/woff2', html: 'text/html' };
const s = createServer((q, r) => { if (q.url === '/') return r.writeHead(200, { 'content-type': 'text/html' }).end('<!doctype html>'); try { const f = readFileSync(root + q.url.slice(1).split('?')[0]); r.writeHead(200, { 'content-type': type[q.url.split('.').pop()] || 'application/octet-stream' }).end(f); } catch { r.writeHead(404).end(); } }).listen(8123);
const b = await chromium.launch(), p = await b.newPage(); p.on('console', m => console.log(m.text())); p.on('pageerror', e => console.log(String(e))); await p.goto('http://localhost:8123/');
const u = await p.evaluate(async view => { const { createFlatMap } = await import('/villa/flatmap.js'), { MAP_STYLE, folderFonts } = await import('/villa/folder.js'); await folderFonts(); const data = await (await fetch('/villa/flat_europe.json')).json(), m = createFlatMap({ data, width: 3400, style: MAP_STYLE }); m.draw(view); return m.canvas.toDataURL('image/png'); }, view);
writeFileSync('/tmp/bld/livemap.png', Buffer.from(u.split(',')[1], 'base64')); await b.close(); s.close();
