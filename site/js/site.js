(function () {
  var PAGE = 12;
  var list = document.getElementById('works');
  var items = [].slice.call(list.children);
  var pills = [].slice.call(document.querySelectorAll('.pill'));
  var more = document.getElementById('more');
  var status = document.getElementById('filter-status');
  var filter = 'all', shown = PAGE;
  document.querySelectorAll('[data-year]').forEach(function (n) { n.textContent = new Date().getFullYear(); });

  function render(announce) {
    var match = items.filter(function (li) { return filter === 'all' || li.dataset.g === filter; });
    items.forEach(function (li) { li.hidden = true; });
    match.forEach(function (li, i) { li.hidden = i >= shown; });
    var left = match.length - shown;
    more.hidden = left <= 0;
    more.textContent = 'Show ' + Math.min(left, PAGE) + ' more (' + left + ' left)';
    if (announce) status.textContent = 'Showing ' + Math.min(shown, match.length) + ' of ' + match.length + ' sites.';
  }
  pills.forEach(function (b) {
    b.addEventListener('click', function () {
      filter = b.dataset.filter; shown = PAGE;
      pills.forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      render(true);
    });
  });
  more.addEventListener('click', function () {
    var first = items.filter(function (li) { return !li.hidden; }).length;
    shown += PAGE; render(true);
    var vis = items.filter(function (li) { return !li.hidden; });
    var a = vis[first] && vis[first].querySelector('a'); if (a) a.focus();
  });
  render(false);
})();
