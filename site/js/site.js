(function () {
  var D = JSON.parse(document.getElementById('site-data').textContent);
  var wall = document.getElementById('wall');
  var chips = [].slice.call(document.querySelectorAll('.chip'));
  var status = document.getElementById('filter-status');
  var dlg = document.getElementById('loupe');
  var cur = 0, filter = 'all';
  document.querySelectorAll('[data-year]').forEach(function (n) { n.textContent = new Date().getFullYear(); });

  // phone summary: "See all" button after the wall
  var more = document.createElement('button');
  more.type = 'button'; more.className = 'btn ghost more'; more.setAttribute('aria-expanded', 'false');
  more.textContent = 'See all ' + D.length + ' sites';
  wall.parentNode.insertBefore(more, wall.nextSibling);
  more.addEventListener('click', function () {
    var open = wall.classList.toggle('open');
    more.setAttribute('aria-expanded', open);
    more.textContent = open ? 'Show fewer' : 'See all ' + D.length + ' sites';
  });

  function visible() { return D.map(function (_, i) { return i; }).filter(function (i) { return filter === 'all' || D[i].g === filter; }); }

  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      filter = c.dataset.filter;
      chips.forEach(function (x) { x.setAttribute('aria-pressed', x === c); });
      [].forEach.call(wall.children, function (li, i) { li.hidden = !(filter === 'all' || D[i].g === filter); });
      wall.classList.toggle('filtered', filter !== 'all');
      more.hidden = filter !== 'all';
      status.textContent = filter === 'all' ? 'Showing all ' + D.length + ' sites.' : 'Showing ' + visible().length + ' sites.';
    });
  });

  function show(i) {
    cur = i; var p = D[i];
    var img = document.getElementById('loupe-img');
    img.parentNode.hidden = !p.img;
    if (p.img) { img.src = 'images/work/' + p.s + '-1200.jpg'; img.alt = 'Screenshot of ' + p.t; }
    document.getElementById('loupe-t').textContent = p.t;
    document.getElementById('loupe-line').textContent = p.l;
    document.getElementById('loupe-group').textContent = p.gl;
    var g = document.getElementById('loupe-grade');
    g.textContent = p.gr; g.hidden = !p.gr;
    var t = document.getElementById('loupe-tags'); t.textContent = '';
    p.tags.forEach(function (x) { var li = document.createElement('li'); li.textContent = x; t.appendChild(li); });
    document.getElementById('loupe-host').textContent = p.u.replace(/^https?:\/\//, '');
    document.getElementById('loupe-visit').href = p.u;
    var v = visible();
    document.getElementById('loupe-count').textContent = (v.indexOf(i) + 1) + ' of ' + v.length;
  }
  var ro = document.getElementById('readout'), roDef = ro.textContent;
  function say(ev) { var b = ev.target.closest && ev.target.closest('.tile'); if (!b) return; var p = D[+b.dataset.i]; ro.textContent = p.t + ' · ' + p.gl + (p.gr ? ' · grade ' + p.gr : ' · not yet graded'); }
  function unsay() { ro.textContent = roDef; }
  wall.addEventListener('mouseover', say); wall.addEventListener('focusin', say);
  wall.addEventListener('mouseleave', unsay); wall.addEventListener('focusout', unsay);
  function step(d) { var v = visible(), k = v.indexOf(cur); show(v[(k + d + v.length) % v.length]); }

  wall.addEventListener('click', function (ev) {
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
