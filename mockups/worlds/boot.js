/* What happens when the live 3D cannot run: say why in plain words, and show the pictures instead. Loaded first, and kept free of anything new enough to fail. */
var Fail = { log: [], shown: false };
addEventListener('error', function (e) { Fail.log.push(e.target && e.target.src ? 'file did not load: ' + e.target.src.split('/').pop() : (e.message || 'error') + ' (' + (e.filename || '').split('/').pop() + ':' + e.lineno + ')'); }, true);
addEventListener('unhandledrejection', function (e) { Fail.log.push(String(e.reason && e.reason.message || e.reason)); });
Fail.pictures = [['tour_1.jpg', 'The main room and the war table'], ['tour_2.jpg', 'The fire pit'], ['tour_3.jpg', 'The hanging bench'], ['tour_4.jpg', 'Looking down from the balcony'], ['tour_5.jpg', 'The lookout, over its own little bridge'], ['tour_6.jpg', 'The garden, with the grotto behind the waterfall'], ['tour_7.jpg', 'Inside the grotto. These men are deaf.']];
Fail.why = function (e) {
  var m = String(e && e.message || e);
  if (/WebGL/i.test(m)) return 'This browser has 3D graphics (WebGL) switched off or unavailable. Turning on graphics acceleration in its settings usually brings the live version back.';
  if (/did not load|fetch|load failed|network|\b[45]\d\d\b/i.test(m)) return 'One of the page\u2019s files did not arrive. Try again on a steadier connection.';
  if (/context lost/i.test(m)) return 'The graphics chip ran out of memory or was taken over by something else. Try again with fewer tabs open.';
  return 'Something in the 3D code did not agree with this browser. The details below say what.';
};
Fail.show = function (stage, e) {
  if (Fail.shown) return; Fail.shown = true; if (window.console) console.error(e);
  var t = document.getElementById('tour'), el = function (n, s) { var x = document.createElement(n); if (s) x.textContent = s; return x; }, add = function (x, to) { (to || t).appendChild(x); return x; };
  add(el('h1', 'Diplomacy')); add(el('p', 'The live 3D version would not start in this browser, so here is ' + (Fail.place || 'the villa') + ' in pictures.'));
  var row = add(el('p')), b = add(el('button', 'Try the live version again'), row); b.type = 'button'; b.onclick = function () { location.reload(); };
  Fail.pictures.forEach(function (p) { var f = add(el('figure')), i = add(el('img'), f); i.src = p[0]; i.alt = p[1]; i.loading = 'lazy'; add(el('figcaption', p[1]), f); });
  var d = add(el('details')); d.open = true; add(el('summary', 'Why the 3D version did not start'), d); add(el('p', Fail.why(e)), d);
  add(el('p', 'Details: ' + stage + '; ' + String(e && e.name || '') + ' ' + String(e && e.message || e) + '; ' + Fail.log.slice(0, 4).join('; ') + '; ' + navigator.userAgent), d);
  t.hidden = false; var l = document.getElementById('load'); if (l) l.style.display = 'none';
};
