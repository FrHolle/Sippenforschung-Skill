// Ahnenfächer bildschirmfüllend: zoomen (Mausrad, Knöpfe, zwei Finger), verschieben (ziehen), Vorfahren suchen.
(function () {
  var stage = document.querySelector('.fan-stage');
  if (!stage) return;
  var svg = stage.querySelector('svg');
  var full = svg.viewBox.baseVal;
  var home = { x: full.x, y: full.y, w: full.width, h: full.height };
  var vb = Object.assign({}, home);
  var apply = function () { svg.setAttribute('viewBox', vb.x + ' ' + vb.y + ' ' + vb.w + ' ' + vb.h); };
  var toSvg = function (cx, cy) {
    var r = svg.getBoundingClientRect();
    var s = Math.max(vb.w / r.width, vb.h / r.height);
    var ox = (r.width * s - vb.w) / 2, oy = (r.height * s - vb.h) / 2;
    return { x: vb.x - ox + (cx - r.left) * s, y: vb.y - oy + (cy - r.top) * s, s: s };
  };
  var zoomAt = function (f, cx, cy) {
    var r = svg.getBoundingClientRect();
    var p = toSvg(cx == null ? r.left + r.width / 2 : cx, cy == null ? r.top + r.height / 2 : cy);
    var w = Math.min(home.w * 1.2, Math.max(home.w / 40, vb.w / f));
    var k = w / vb.w;
    vb = { x: p.x - (p.x - vb.x) * k, y: p.y - (p.y - vb.y) * k, w: w, h: vb.h * k };
    apply();
  };
  // Zoom proportional zur Bewegung: Mausrad ~1,25×, Touchpad fein; Zwei-Finger-Zoom (ctrlKey) empfindlicher
  stage.addEventListener('wheel', function (e) {
    e.preventDefault();
    var d = e.deltaY;
    if (e.deltaMode === 1) d *= 33; else if (e.deltaMode === 2) d *= 300;
    d = Math.max(-120, Math.min(120, d));
    zoomAt(Math.exp(-d * (e.ctrlKey ? 0.012 : 0.0022)), e.clientX, e.clientY);
  }, { passive: false });

  var pts = new Map(), moved = 0, pinch = 0;
  stage.addEventListener('pointerdown', function (e) { pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved = 0; });
  stage.addEventListener('pointermove', function (e) {
    var prev = pts.get(e.pointerId);
    if (!prev) return;
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pts.size === 2) {
      var v = Array.from(pts.values()), a = v[0], b = v[1];
      var dist = Math.hypot(a.x - b.x, a.y - b.y);
      if (pinch) zoomAt(dist / pinch, (a.x + b.x) / 2, (a.y + b.y) / 2);
      pinch = dist; moved += 10;
      return;
    }
    var s = toSvg(e.clientX, e.clientY).s;
    var dx = e.clientX - prev.x, dy = e.clientY - prev.y;
    moved += Math.abs(dx) + Math.abs(dy);
    if (moved > 4) { stage.setPointerCapture(e.pointerId); vb.x -= dx * s; vb.y -= dy * s; apply(); }
  });
  var up = function (e) { pts.delete(e.pointerId); if (pts.size < 2) pinch = 0; };
  stage.addEventListener('pointerup', up);
  stage.addEventListener('pointercancel', up);
  stage.addEventListener('click', function (e) { if (moved > 4) { e.preventDefault(); e.stopPropagation(); } }, true);

  document.querySelectorAll('.fan-btns button').forEach(function (b) {
    b.addEventListener('click', function () { var z = Number(b.dataset.z); if (z) zoomAt(z); else { vb = Object.assign({}, home); apply(); } });
  });

  var norm = function (t) { return t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); };
  var form = document.querySelector('.fan-search');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var q = norm(form.querySelector('input').value.trim());
    if (!q) return;
    svg.querySelectorAll('.fan-links a.hit').forEach(function (a) { a.classList.remove('hit'); });
    var hits = Array.from(svg.querySelectorAll('.fan-links a')).filter(function (a) {
      var t = a.querySelector('title');
      return norm(t ? t.textContent : '').indexOf(q) >= 0;
    });
    if (!hits.length) return;
    hits.forEach(function (a) { a.classList.add('hit'); });
    var bb = hits[0].lastElementChild.getBBox();
    var w = Math.max(bb.width, bb.height) * 7;
    vb = { x: bb.x + bb.width / 2 - w / 2, y: bb.y + bb.height / 2 - w / 2, w: w, h: w };
    apply();
  });
})();
