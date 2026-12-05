(function () {
  var D = JSON.parse(document.getElementById('site-data').textContent);
  var q = document.getElementById('q');
  var chips = [].slice.call(document.querySelectorAll('.chip'));
  var cards = [].slice.call(document.querySelectorAll('.card'));
  var chapters = [].slice.call(document.querySelectorAll('.chapter'));
  var status = document.getElementById('filter-status');
  var none = document.getElementById('none');
  var dlg = document.getElementById('loupe');
  var cur = 0, filter = 'all', term = '';
  document.querySelectorAll('[data-year]').forEach(function (n) { n.textContent = new Date().getFullYear(); });

  function match(p) {
    if (filter !== 'all' && p.g !== filter) return false;
    if (!term) return true;
    var hay = (p.t + ' ' + p.l + ' ' + p.gl + ' ' + p.tags.join(' ') + ' ' + p.u).toLowerCase();
    return term.split(/\s+/).every(function (w) { return hay.indexOf(w) > -1; });
  }
  function visible() { return D.map(function (_, i) { return i; }).filter(function (i) { return match(D[i]); }); }
  function apply() {
    var n = 0;
    cards.forEach(function (c) { var ok = match(D[+c.dataset.i]); c.hidden = !ok; if (ok) n++; });
    chapters.forEach(function (c) { c.hidden = !c.querySelector('.card:not([hidden])'); });
    none.hidden = n > 0;
    status.textContent = (term || filter !== 'all') ? 'Showing ' + n + ' of ' + D.length + ' sites.' : 'Showing all ' + D.length + ' sites, A to Z in each chapter.';
  }
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      filter = c.dataset.filter;
      chips.forEach(function (x) { x.setAttribute('aria-pressed', x === c); });
      apply();
    });
  });
  q.addEventListener('input', function () {
    term = q.value.trim().toLowerCase(); apply();
    if (term) document.getElementById('atlas').scrollIntoView({ block: 'start' });
  });

  function show(i) {
    cur = i; var p = D[i];
    var img = document.getElementById('loupe-img');
    img.parentNode.hidden = !p.img;
    if (p.img) { img.src = 'images/work/' + p.s + '-1200.jpg'; img.alt = 'Screenshot of ' + p.t; }
    document.getElementById('loupe-t').textContent = p.t;
    document.getElementById('loupe-line').textContent = p.l;
    document.getElementById('loupe-group').textContent = p.gl;
    var t = document.getElementById('loupe-tags'); t.textContent = '';
    p.tags.forEach(function (x) { var li = document.createElement('li'); li.textContent = x; t.appendChild(li); });
    document.getElementById('loupe-host').textContent = p.u.replace(/^https?:\/\//, '');
    document.getElementById('loupe-visit').href = p.u;
    document.getElementById('loupe-count').textContent = (i + 1) + ' of ' + D.length;
  }
  function step(d) { show((cur + d + D.length) % D.length); }
  document.querySelector('.cabinet').addEventListener('click', function (ev) {
    var b = ev.target.closest('.tile'); if (!b) return;
    show(+b.dataset.i);
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
  });
  document.getElementById('loupe-prev').addEventListener('click', function () { step(-1); });
  document.getElementById('loupe-next').addEventListener('click', function () { step(1); });
  document.getElementById('loupe-close').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('click', function (ev) { if (ev.target === dlg) dlg.close(); });
  dlg.addEventListener('keydown', function (ev) {
    if (ev.key === 'ArrowLeft') { step(-1); ev.preventDefault(); }
    if (ev.key === 'ArrowRight') { step(1); ev.preventDefault(); }
  });
})();
