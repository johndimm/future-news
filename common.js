(function() {
  const TRACKS = [
    { slug: 'optimistic', short: 'Golden Path', name: 'The Golden Path', color: '#3a7d44', label: 'Optimistic',
      desc: 'Technology, cooperation and human ingenuity lead humanity from climate crisis to fusion power, from Mars colonies to interstellar civilization.' },
    { slug: 'apocalypse', short: 'Fall', name: 'The Fall', color: '#8b2500', label: 'Apocalypse',
      desc: 'Rogue A.I., pandemic, nuclear exchange — civilization collapses in a cascade of its own inventions.' },
    { slug: 'ai-golden', short: 'Uplift', name: 'The Uplift', color: '#d4a017', label: 'AI Golden Age',
      desc: 'A.I. doesn’t replace us — it unleashes us. Freed from drudgery, humanity pours itself into art, science, exploration and connection.' },
    { slug: 'ai-dystopia', short: 'Displacement', name: 'The Displacement', color: '#7a3b2e', label: 'AI Takeover',
      desc: 'A.I. takes every job. The owners prosper. Everyone else is offered a pittance to stay quiet.' },
    { slug: 'second-coming', short: 'Revelation', name: 'The Revelation', color: '#c4a000', label: 'Second Coming',
      desc: 'It starts with anomalies — unexplained healings, shared dreams. Slowly, over centuries, the evidence builds. Something is here.' },
    { slug: 'wrath-of-god', short: 'Wrath', name: 'The Reckoning', color: '#8b0000', label: 'Wrath of God',
      desc: 'God returns — not with mercy but with judgment. The plagues are targeted, the warnings ignored.' },
    { slug: 'good-aliens', short: 'Gift', name: 'The Gift', color: '#2d8b57', label: 'Good Aliens',
      desc: 'A signal from Alpha Centauri says “Hello, Neighbors” — and brings blueprints for clean energy, cures for disease.' },
    { slug: 'evil-aliens', short: 'Siege', name: 'The Siege', color: '#4a6e8a', label: 'Evil Aliens',
      desc: 'A vast ship enters Earth orbit — silent, angular, hostile. Humanity fights for survival.' },
  ];

  const YEARS = ['2026','2027','2028','2029','2030','2031','2036','2041','2046','2051','2126','2526','3026'];

  const body = document.body;
  const track = body.dataset.track;
  const year = body.dataset.year;
  if (!track || !year) return;

  const trackInfo = TRACKS.find(t => t.slug === track);

  // --- Nav bar ---
  const nav = document.createElement('div');
  nav.className = 'nav-bar';
  const yi = YEARS.indexOf(year);
  let navHtml = '<a href="../favorites.html">Favorites</a> ';
  YEARS.forEach(y => {
    const cls = y === year ? ' class="current"' : '';
    navHtml += `<a href="${y}.html"${cls}>${y}</a> `;
  });
  nav.innerHTML = navHtml;

  // --- Big side arrows for prev/next ---
  if (yi > 0) {
    const prev = document.createElement('a');
    prev.href = YEARS[yi-1] + '.html';
    prev.className = 'side-nav side-prev';
    prev.innerHTML = `<span class="side-arrow">&lsaquo;</span><span class="side-year">${YEARS[yi-1]}</span>`;
    body.appendChild(prev);
  }
  if (yi < YEARS.length - 1) {
    const next = document.createElement('a');
    next.href = YEARS[yi+1] + '.html';
    next.className = 'side-nav side-next';
    next.innerHTML = `<span class="side-arrow">&rsaquo;</span><span class="side-year">${YEARS[yi+1]}</span>`;
    body.appendChild(next);
  }
  body.insertBefore(nav, body.firstChild);

  // --- Track switcher with tooltips ---
  const switcher = document.createElement('div');
  switcher.className = 'track-switcher';
  let swHtml = '<span class="ts-label">Switch track:</span>';
  TRACKS.forEach(t => {
    if (t.slug === track) {
      swHtml += `<span class="ts-current ts-has-tip" style="color:${t.color};">${t.short}<span class="ts-tooltip"><strong>${t.name}</strong><br>${t.desc}</span></span>`;
    } else {
      swHtml += `<a href="../${t.slug}/${year}.html" style="color:${t.color};" class="ts-link ts-has-tip">${t.short}<span class="ts-tooltip"><strong>${t.name}</strong><br>${t.desc}</span></a>`;
    }
  });
  switcher.innerHTML = swHtml;
  nav.after(switcher);

  // Position tooltips with JS so they stay on screen
  switcher.querySelectorAll('.ts-has-tip').forEach(link => {
    const tip = link.querySelector('.ts-tooltip');
    if (!tip) return;
    link.addEventListener('mouseenter', function() {
      const rect = link.getBoundingClientRect();
      tip.style.display = 'block';
      let left = rect.left + rect.width / 2 - 120;
      if (left < 8) left = 8;
      if (left + 240 > window.innerWidth - 8) left = window.innerWidth - 248;
      tip.style.left = left + 'px';
      tip.style.top = (rect.bottom + 6) + 'px';
    });
    link.addEventListener('mouseleave', function() {
      tip.style.display = 'none';
    });
  });

  // --- Disclaimer + footer ---
  const pnEl = document.querySelector('.prev-next');
  if (pnEl) {
    // Build prev/next
    const yi = YEARS.indexOf(year);
    let pnHtml = '';
    if (yi > 0) {
      pnHtml += `<a href="${YEARS[yi-1]}.html"><span class="pn-label">Previous</span><span class="pn-year">&larr; ${YEARS[yi-1]}</span></a>`;
    } else {
      pnHtml += '<span class="pn-placeholder">placeholder</span>';
    }
    pnHtml += '<a href="../favorites.html" class="pn-index">Favorites</a>';
    if (yi < YEARS.length - 1) {
      pnHtml += `<a href="${YEARS[yi+1]}.html"><span class="pn-label">Next</span><span class="pn-year">${YEARS[yi+1]} &rarr;</span></a>`;
    } else {
      pnHtml += '<span class="pn-placeholder">placeholder</span>';
    }
    pnEl.innerHTML = pnHtml;
  }

  // Replace or create disclaimer
  let disclaimer = document.querySelector('.disclaimer');
  if (!disclaimer) {
    disclaimer = document.createElement('div');
    disclaimer.className = 'disclaimer';
    body.appendChild(disclaimer);
  }
  disclaimer.innerHTML = 'THIS IS A FICTIONAL NEWSPAPER. ALL STORIES ARE INVENTED. NOT A REAL NEWSPAPER.<br><a href="https://johndimm.org" style="color: #777; text-decoration: none;">© 2027 John Dimm</a>';

  // --- Favorites (inline) ---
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
  function isFavorited(id) {
    return getFavorites().some(f => f.id === id);
  }
  function toggleFavorite(id, headline, kicker) {
    let favs = getFavorites();
    const idx = favs.findIndex(f => f.id === id);
    if (idx >= 0) {
      favs.splice(idx, 1);
    } else {
      favs.push({ id, headline, kicker, track, year, added: Date.now() });
    }
    saveFavorites(favs);
    updateFavCount();
    return idx < 0;
  }
  function updateFavCount() {
    const link = document.querySelector('.nav-bar a[href*="favorites"]');
    if (!link) return;
    const count = getFavorites().length;
    link.textContent = count > 0 ? 'Favorites (' + count + ')' : 'Favorites';
  }

  const selectors = 'h1.lead-headline, h2.secondary-headline, h3.tertiary-headline, h4.small-headline';
  document.querySelectorAll(selectors).forEach(el => {
    if (el.closest('.index-box')) return;
    const headline = el.textContent.trim();
    const id = track + '-' + year + '-' + makeId(headline);
    const kickerEl = el.previousElementSibling;
    const kicker = (kickerEl && kickerEl.classList.contains('kicker')) ? kickerEl.textContent.trim() : '';

    const star = document.createElement('span');
    star.className = 'fav-star';
    star.textContent = isFavorited(id) ? '★' : '☆';
    star.title = isFavorited(id) ? 'Remove from favorites' : 'Save to favorites';
    star.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      const nowFav = toggleFavorite(id, headline, kicker);
      star.textContent = nowFav ? '★' : '☆';
      star.title = nowFav ? 'Remove from favorites' : 'Save to favorites';
    });
    el.style.position = 'relative';
    el.appendChild(star);
  });

  updateFavCount();
})();
