(function() {
  const STORAGE_KEY = 'fn_favorites';

  function getFavorites() {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
  }

  function saveFavorites(favs) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(favs));
  }

  function makeId(text) {
    return text.trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 80);
  }

  function getPageInfo() {
    const path = location.pathname;
    const match = path.match(/\/([^/]+)\/(\d{4})\.html/);
    if (!match) return null;
    return { track: match[1], year: match[2] };
  }

  function isFavorited(id) {
    return getFavorites().some(f => f.id === id);
  }

  function toggleFavorite(id, headline, kicker, track, year) {
    let favs = getFavorites();
    const idx = favs.findIndex(f => f.id === id);
    if (idx >= 0) {
      favs.splice(idx, 1);
    } else {
      favs.push({ id, headline, kicker, track, year, added: Date.now() });
    }
    saveFavorites(favs);
    return idx < 0;
  }

  function init() {
    const info = getPageInfo();
    if (!info) return;

    const selectors = 'h1.lead-headline, h2.secondary-headline, h3.tertiary-headline, h4.small-headline';
    document.querySelectorAll(selectors).forEach(el => {
      // Skip "Inside" box headlines
      if (el.closest('.index-box')) return;

      const headline = el.textContent.trim();
      const id = info.track + '-' + info.year + '-' + makeId(headline);

      const kickerEl = el.previousElementSibling;
      const kicker = (kickerEl && kickerEl.classList.contains('kicker')) ? kickerEl.textContent.trim() : '';

      const star = document.createElement('span');
      star.className = 'fav-star';
      star.textContent = isFavorited(id) ? '★' : '☆';
      star.title = isFavorited(id) ? 'Remove from favorites' : 'Save to favorites';
      star.addEventListener('click', function(e) {
        e.preventDefault();
        e.stopPropagation();
        const nowFav = toggleFavorite(id, headline, kicker, info.track, info.year);
        star.textContent = nowFav ? '★' : '☆';
        star.title = nowFav ? 'Remove from favorites' : 'Save to favorites';
      });

      el.style.position = 'relative';
      el.appendChild(star);
    });

    updateFavCount();
  }

  function updateFavCount() {
    const link = document.querySelector('.nav-bar a[href*="favorites"]');
    if (!link) return;
    const count = getFavorites().length;
    link.textContent = count > 0 ? 'Favorites (' + count + ')' : 'Favorites';
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
