// Site events for the new design. Delegated listeners only; no personal data, no typed text.
(function () {
  'use strict';
  function send(name, params) {
    try { if (typeof gtag === 'function') gtag('event', name, params || {}); } catch (e) {}
  }
  var page = location.pathname;
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('a,button,[data-pet-name]');
    if (!t) return;
    if (t.matches('a[data-placement]')) {
      // The labeled store_click itself fires on /download/, which owns attribution.
      send('download_link_click', { placement: t.dataset.placement, store: t.dataset.store || '', page: page });
    } else if (t.matches('.watchDemo, .watch, .watch-circle') || t.closest('.watchDemo')) {
      send('demo_open', { page: page });
    } else if (t.matches('[data-pet-name]') || t.closest('.choose, .pick')) {
      var holder = t.closest('[data-pet-name]');
      send('pet_select', { pet: (holder && holder.dataset.petName) || t.dataset.pet || t.textContent.trim().slice(0, 20), page: page });
    } else if (t.closest('.print') && /blog\/bearded-dragon-daily-log/.test(page)) {
      send('guide_log_print', {});
    }
  }, true);
  var term = document.getElementById('term');
  if (term) {
    var fired = false;
    term.addEventListener('input', function () {
      if (!fired && term.value.length >= 3) { fired = true; send('blog_search', {}); }
    });
  }
  var film = document.getElementById('film');
  if (film) film.addEventListener('ended', function () { send('demo_complete', { page: page }); });
})();
