// Seite „Einträge“: nach Art filtern (Taufe, Trauung …).
(function () {
  document.querySelectorAll('button[data-k]').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('tr[data-kind]').forEach(function (tr) {
        tr.hidden = !!b.dataset.k && tr.dataset.kind !== b.dataset.k;
      });
    });
  });
})();
