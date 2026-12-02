// Suche über alle Seiten – ohne Server, funktioniert auch per Doppelklick. Der Index steht in suchindex.js
// (window.SUCHINDEX = [[titel, adresse, art, text], …]), erzeugt von tools/website.py.
(function () {
  var feld = document.querySelector('.suche-feld');
  var liste = document.querySelector('.treffer');
  var info = document.querySelector('.suche-info');
  var index = window.SUCHINDEX || [];
  var wurzel = document.body.dataset.wurzel || '';
  if (!feld) return;
  var norm = function (t) {
    return t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/ß/g, 'ss');
  };
  var esc = function (v) { return String(v).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  var eintraege = index.map(function (e) { return { titel: e[0], url: e[1], art: e[2], text: e[3], n: norm(e[0] + ' ' + e[3]), nt: norm(e[0]) }; });

  // Ausschnitt um den ersten Treffer, Suchwörter markiert (Positionen auf dem normalisierten Text – gleiche Länge ohne ß)
  var ausschnitt = function (text, woerter) {
    var nt = norm(text), pos = -1;
    for (var i = 0; i < woerter.length && pos < 0; i++) pos = nt.indexOf(woerter[i]);
    var von = Math.max(0, pos - 70), bis = Math.min(text.length, (pos < 0 ? 0 : pos) + 160);
    if (von > 0) { var leer = text.indexOf(' ', von); if (leer >= 0 && leer < pos) von = leer + 1; }   // nicht mitten im Wort beginnen
    var teil = (von > 0 ? '… ' : '') + text.slice(von, bis) + (bis < text.length ? ' …' : '');
    var h = esc(teil);
    woerter.forEach(function (w) {
      if (w.length < 2) return;
      var re = new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
      h = h.replace(re, '<mark>$1</mark>');
    });
    return h;
  };

  var suche = function () {
    var q = norm(feld.value.trim());
    var woerter = q.split(/\s+/).filter(Boolean);
    liste.innerHTML = '';
    if (!woerter.length) { info.textContent = index.length + ' Seiten durchsuchbar.'; return; }
    var treffer = eintraege.filter(function (e) {
      return woerter.every(function (w) { return e.n.indexOf(w) >= 0; });
    }).map(function (e) {
      var p = woerter.reduce(function (s, w) { return s + (e.nt.indexOf(w) >= 0 ? 10 : 0); }, 0) + (e.art === 'Person' ? 3 : 0);
      return { e: e, p: p };
    }).sort(function (a, b) { return b.p - a.p || a.e.titel.localeCompare(b.e.titel, 'de'); });
    info.textContent = treffer.length ? treffer.length + ' Treffer' + (treffer.length > 50 ? ' (die ersten 50)' : '') : 'Nichts gefunden für „' + feld.value.trim() + '“.';
    treffer.slice(0, 50).forEach(function (t) {
      var li = document.createElement('li');
      li.innerHTML = '<a href="' + esc(wurzel + t.e.url) + '">' + esc(t.e.titel) + '</a><span class="art">' + esc(t.e.art) + '</span>' +
        '<div class="small muted">' + ausschnitt(t.e.text, woerter) + '</div>';
      liste.appendChild(li);
    });
  };
  feld.addEventListener('input', suche);
  var q = new URLSearchParams(location.search).get('q');
  if (q) feld.value = q;
  suche();
  feld.focus();
})();
