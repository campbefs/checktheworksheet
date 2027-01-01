/* Home page state map: point at or tap a square to read that state's amount above the map.
   Without JavaScript the line keeps showing Massachusetts, and every amount is still in the page. */
(function () {
  document.querySelectorAll('.state-map').forEach(function (map) {
    var out = map.querySelector('[data-readout]');
    var grid = map.querySelector('.state-map-grid');
    if (!out || !grid) return;
    var start = grid.querySelector('.is-ma');
    function show(tile) {
      grid.querySelectorAll('.is-on').forEach(function (t) { t.classList.remove('is-on'); });
      if (tile !== start) tile.classList.add('is-on');
      var name = document.createElement('strong');
      name.textContent = tile.dataset.state;
      out.replaceChildren(name, ' ' + tile.dataset.amount + ' a month');
    }
    function pick(e) {
      var tile = e.target.closest('li[data-state]');
      if (tile) show(tile);
    }
    grid.addEventListener('pointerover', pick);
    grid.addEventListener('click', pick);
    grid.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') show(start); });
  });
})();
