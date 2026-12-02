// Karte der Orte, an denen die Vorfahren lebten (Leaflet + OpenStreetMap); ein Punkt je (Ort, Linie).
// Daten stehen im Attribut data-map; Links darin sind relativ zur Startseite, data-wurzel am <body> ergänzt den Weg dorthin.
(function () {
  if (!window.L) return;
  var wurzel = document.body.dataset.wurzel || '';
  // Namen stammen aus den Daten (auch aus importiertem GEDCOM) – ins Popup und Tooltip nur als Text
  var esc = function (v) { return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };

  document.querySelectorAll('.fmap').forEach(function (el) {
    var d = JSON.parse(el.dataset.map);
    var places = d.places, lines = d.lines, names = d.names, compact = d.compact;
    // Seite scrollt weiter mit dem Mausrad; Zoomen mit Strg/⌘ + Mausrad, auf dem Handy mit zwei Fingern verschieben
    var touch = window.matchMedia('(pointer: coarse)').matches;
    var map = L.map(el, { scrollWheelZoom: false, dragging: !touch, tap: false });
    var hint = L.DomUtil.create('div', 'fmap-hint', el);
    hint.textContent = touch ? 'Karte mit zwei Fingern verschieben' : 'Zum Zoomen ' + (/Mac|iPhone|iPad/.test(navigator.platform) ? '⌘' : 'Strg') + ' halten und Mausrad drehen';
    var hintTimer = 0;
    var showHint = function () { hint.classList.add('on'); clearTimeout(hintTimer); hintTimer = setTimeout(function () { hint.classList.remove('on'); }, 1200); };
    el.addEventListener('wheel', function (e) {
      if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
        map.setZoomAround(map.mouseEventToContainerPoint(e), map.getZoom() + (e.deltaY < 0 ? 1 : -1));
      } else showHint();
    }, { passive: false });
    if (touch) {
      el.addEventListener('touchstart', function (e) { if (e.touches.length > 1) map.dragging.enable(); else map.dragging.disable(); }, { passive: true });
      el.addEventListener('touchmove', function (e) { if (e.touches.length === 1) showHint(); }, { passive: true });
      el.addEventListener('touchend', function () { map.dragging.disable(); }, { passive: true });
    }
    if (location.protocol === 'file:') {
      // Per Doppelklick geöffnet: OpenStreetMap liefert ohne Referer keine Kacheln (Nutzungsregeln von tile.openstreetmap.org).
      el.style.background = '#eef1ea';
      var note = L.DomUtil.create('div', 'fmap-offline', el);
      note.textContent = 'Kartenhintergrund nur über einen lokalen Server (siehe LIESMICH.txt) – Punkte und Namen funktionieren.';
    } else {
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
      }).addTo(map);
    }
    var groups = {}, bounds = [];
    places.forEach(function (pl) {
      var n = pl.lines.length;
      pl.lines.forEach(function (ln, i) {
        var a = (2 * Math.PI * i) / Math.max(n, 1);
        var dd = n > 1 ? 0.006 : 0;
        var pos = [pl.lat + dd * Math.cos(a), pl.lon + (dd * Math.sin(a)) / Math.cos((pl.lat * Math.PI) / 180)];
        var line = lines[ln.k] || lines[0];
        var count = ln.people.length;
        var marker = L.circleMarker(pos, {
          radius: compact ? 5 + Math.sqrt(count) * 1.6 : 7 + Math.sqrt(count) * 2.2,
          color: '#3b2e22', weight: 1, fillColor: line.color,
          fillOpacity: pl.hypothesis ? 0.35 : 0.9, dashArray: pl.hypothesis ? '3 3' : undefined
        });
        var who = ln.people.map(function (s) {
          var p = names[s];
          return '<a href="' + esc(wurzel + p[2]) + '">' + esc(p[0]) + '</a>' + (p[1] ? ' <span class="y">' + esc(p[1]) + '</span>' : '');
        }).join('<br>');
        var head = line.href ? '<a href="' + esc(wurzel + line.href) + '">' + esc(line.name) + '</a>' : esc(line.name);
        marker.bindPopup(
          '<strong>' + esc(pl.name) + '</strong>' + (pl.years ? ' <span class="y">' + pl.years[0] + '–' + pl.years[1] + '</span>' : '') + '<br>' +
          '<span class="pl" style="--c:' + esc(line.color) + '">' + head + '</span><br>' +
          (pl.hypothesis ? 'Hypothese – Verbindung noch nicht belegt' : who),
          { maxHeight: 260 }
        );
        marker.bindTooltip(esc(pl.name) + ' · ' + esc(line.name) + (count ? ' (' + count + ')' : ''));
        (groups[ln.k] = groups[ln.k] || L.layerGroup().addTo(map)).addLayer(marker);
        bounds.push(pos);
      });
    });
    if (bounds.length) map.fitBounds(L.latLngBounds(bounds), { padding: [20, 20], maxZoom: 11 });
    else map.setView([51.2, 10.4], 6);
    if (el.parentElement) el.parentElement.querySelectorAll('.fmap-legend input').forEach(function (cb) {
      cb.addEventListener('change', function () {
        var g = groups[cb.dataset.line];
        if (g) { if (cb.checked) g.addTo(map); else g.remove(); }
      });
    });
  });
})();
