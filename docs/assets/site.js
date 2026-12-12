/* Christian Party of America redesign concept: interaction layer.
   Everything here is progressive. With scripts off, every page still reads top to bottom. */
(function () {
  'use strict';
  window.CPA_READY = 1;
  var doc = document, root = doc.documentElement, body = doc.body;
  var CPA = window.CPA || { pages: {}, anchors: {}, route: [] };
  var page = body.dataset.page;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };

  /* ---------- Theme ---------- */
  var themeBtn = $('[data-theme-toggle]');
  function isDark() { return root.dataset.theme ? root.dataset.theme === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches; }
  function labelTheme() { if (themeBtn) themeBtn.setAttribute('aria-label', isDark() ? 'Dark mode is on. Switch to light' : 'Light mode is on. Switch to dark'); }
  if (themeBtn) themeBtn.addEventListener('click', function () {
    root.dataset.theme = isDark() ? 'light' : 'dark';
    try { localStorage.setItem('cpa-theme', root.dataset.theme); } catch (e) {}
    labelTheme();
  });
  labelTheme();

  /* ---------- Pause the looping decoration (ribbon, flag, shield) ---------- */
  var motionBtn = $('[data-motion-toggle]');
  function setMotion(paused) {
    root.classList.toggle('motion-paused', paused);
    if (motionBtn) { motionBtn.setAttribute('aria-pressed', String(paused)); motionBtn.textContent = paused ? 'Resume motion' : 'Pause motion'; }
  }
  setMotion(store.get('cpa-motion-paused', false) === true);
  if (motionBtn) motionBtn.addEventListener('click', function () {
    var p = !root.classList.contains('motion-paused'); setMotion(p); store.set('cpa-motion-paused', p);
  });

  /* ---------- Navigation ---------- */
  var head = $('.site-head'), navBtns = $$('.nav-btn'), menuBtn = $('.menu-btn');
  var routeBtn = $('.route-btn'), routePanel = $('#route-panel');
  var mqMobile = window.matchMedia('(max-width: 960px)'), mainEl = $('main'), footEl = $('.site-foot');
  function syncNav() {            // on phones the groups are plain headings, not buttons
    navBtns.forEach(function (b) {
      if (mqMobile.matches) { b.tabIndex = -1; b.removeAttribute('aria-expanded'); }
      else { b.removeAttribute('tabindex'); if (!b.hasAttribute('aria-expanded')) b.setAttribute('aria-expanded', 'false'); }
    });
  }
  function closeMenus(except) {
    if (mqMobile.matches) return;
    navBtns.forEach(function (b) { if (b !== except) b.setAttribute('aria-expanded', 'false'); });
  }
  function setRoute(open) {
    if (!routePanel) return;
    routePanel.hidden = !open;
    routeBtn.setAttribute('aria-expanded', String(open));
  }
  function setNav(open) {
    body.classList.toggle('nav-open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    [mainEl, footEl].forEach(function (n) { if (n) n.inert = open; });
    if (open) root.style.setProperty('--nav-top', head.getBoundingClientRect().bottom + 'px');
  }
  navBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.getAttribute('aria-expanded') === 'true';
      closeMenus(b); setRoute(false);
      b.setAttribute('aria-expanded', String(!open));
    });
  });
  if (menuBtn) menuBtn.addEventListener('click', function () { setRoute(false); setNav(!body.classList.contains('nav-open')); });
  if (routeBtn) routeBtn.addEventListener('click', function () { closeMenus(); setNav(false); setRoute(routePanel.hidden); });
  doc.addEventListener('click', function (e) {
    if (!e.target.closest('.nav-group')) closeMenus();
    if (routePanel && !routePanel.hidden && !e.target.closest('.route-panel, .route-btn')) setRoute(false);
  });
  doc.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var openBtn = navBtns.filter(function (b) { return b.getAttribute('aria-expanded') === 'true'; })[0];
    closeMenus(); hidePop();
    if (openBtn) openBtn.focus();
    if (routePanel && !routePanel.hidden) { setRoute(false); routeBtn.focus(); }
    if (body.classList.contains('nav-open')) { setNav(false); menuBtn.focus(); }
  });
  if (mqMobile.addEventListener) mqMobile.addEventListener('change', function () { setNav(false); syncNav(); });
  syncNav();

  /* ---------- Route tracker: which pages this visitor has read ---------- */
  var total = CPA.route.length;
  function visited() { var a = store.get('cpa-visited', []); return (Array.isArray(a) ? a : []).filter(function (s) { return CPA.pages[s]; }); }
  function paintRoute() {
    var v = visited();
    var fg = $('.ring-fg'), count = $('.route-count'), status = $('.route-status');
    if (fg) fg.style.strokeDasharray = (total ? Math.round(v.length / total * 100) : 0) + ' 100';
    if (count) count.textContent = v.length + '/' + total;
    $$('[data-route]').forEach(function (a) { a.classList.toggle('is-read', v.indexOf(a.dataset.route) > -1); });
    if (status) {
      var next = CPA.route.filter(function (s) { return v.indexOf(s) === -1; })[0];
      status.textContent = 'You have opened ' + v.length + ' of ' + total + ' pages.' +
        (next ? ' Next unopened: ' + CPA.pages[next].n + '.' : ' That is every page.');
    }
    if (routeBtn) routeBtn.querySelector('.sr').textContent = 'Your route: ' + v.length + ' of ' + total + ' pages opened';
  }
  if (CPA.pages[page]) {
    var v0 = visited();
    if (v0.indexOf(page) === -1) { v0.push(page); store.set('cpa-visited', v0); }
  }
  paintRoute();
  var reset = $('[data-route-reset]');
  if (reset) reset.addEventListener('click', function () { store.set('cpa-visited', CPA.pages[page] ? [page] : []); paintRoute(); });

  /* ---------- Reading progress bar ---------- */
  var bar = $('.progress span'), ticking = false;
  function paintBar() {
    ticking = false;
    var max = root.scrollHeight - window.innerHeight;
    bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, window.scrollY / max) : 0) + ')';
  }
  if (bar) {
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(paintBar); } }, { passive: true });
    window.addEventListener('resize', paintBar);
    paintBar();
  }

  /* ---------- Reveal on scroll ---------- */
  var reveals = $$('.reveal');
  // Stagger siblings that enter together.
  $$('.facts-grid, .initiative-cards, .doc-list, .cards-list, .strategy, .res-grid, .contact-grid, .steps, .timeline, .story-copy, .principles-head').forEach(function (g) {
    $$(':scope > .reveal, :scope > li > .reveal', g).forEach(function (el, i) { el.style.setProperty('--i', Math.min(i, 6)); });
  });
  function onShown(el) {
    el.classList.add('in');
    setTimeout(function () { el.classList.add('done'); }, 1500);   // hand hover transitions back to the component
    $$('[data-count]', el).forEach(countUp);
    if (el.hasAttribute('data-count')) countUp(el);
  }
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { onShown(en.target); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -7% 0px', threshold: 0.01 });
    reveals.forEach(function (el) { io.observe(el); });
    // Anything still hidden after a jump (hash link, find-in-page, print) is shown.
    window.addEventListener('beforeprint', function () { reveals.forEach(function (el) { el.classList.add('in'); }); });
  } else {
    reveals.forEach(function (el) { el.classList.add('in'); });
  }

  function countUp(el) {
    if (el.dataset.done) return; el.dataset.done = '1';
    var end = parseInt(el.dataset.count, 10); if (isNaN(end) || reduce) return;
    var start = end > 1000 ? end - 24 : 0, t0 = null, dur = 1300;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(start + (end - start) * e);
      if (p < 1) requestAnimationFrame(step);
    }
    el.textContent = start; requestAnimationFrame(step);
  }

  /* ---------- "On this page" scroll spy ---------- */
  var toc = $('.toc');
  if (toc) {
    if (window.matchMedia('(max-width: 960px)').matches) toc.removeAttribute('open');
    var links = {}, current = null;
    $$('a', toc).forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var secs = Object.keys(links).map(function (id) { return doc.getElementById(id); }).filter(Boolean);
    var setCurrent = function (id) {
      if (id === current) return; current = id;
      Object.keys(links).forEach(function (k) { if (k === id) links[k].setAttribute('aria-current', 'true'); else links[k].removeAttribute('aria-current'); });
    };
    if ('IntersectionObserver' in window) {
      var spy = new IntersectionObserver(function () {
        var line = window.innerHeight * 0.3, best = secs[0];
        secs.forEach(function (s) { if (!s.hidden && s.getBoundingClientRect().top <= line) best = s; });
        if (best) setCurrent(best.id);
      }, { rootMargin: '-30% 0px -69% 0px', threshold: 0 });
      secs.forEach(function (s) { spy.observe(s); });
    }
    if (secs[0]) setCurrent(secs[0].id);
    toc.addEventListener('click', function (e) {
      if (e.target.closest('a') && window.matchMedia('(max-width: 960px)').matches) toc.removeAttribute('open');
    });
  }

  /* ---------- Principles meter ---------- */
  var meter = $('.meter-n'), principles = $$('.principle');
  if (meter && principles.length && 'IntersectionObserver' in window) {
    var pio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        principles.forEach(function (p) { p.classList.remove('is-current'); });
        en.target.classList.add('is-current');
        meter.textContent = principles.indexOf(en.target) + 1;
      });
    }, { rootMargin: '-45% 0px -50% 0px', threshold: 0 });
    principles.forEach(function (p) { pio.observe(p); });
  }

  /* ---------- Pointer tilt on the hero shield ---------- */
  var tilt = $('[data-tilt]'), hero = $('.hero');
  if (tilt && hero && !reduce && window.matchMedia('(hover: hover)').matches) {
    var raf = null;
    hero.addEventListener('pointermove', function (e) {
      if (raf) return;
      raf = requestAnimationFrame(function () {
        raf = null;
        var r = hero.getBoundingClientRect();
        tilt.style.setProperty('--ry', ((e.clientX - r.left) / r.width - 0.5) * 14 + 'deg');
        tilt.style.setProperty('--rx', ((e.clientY - r.top) / r.height - 0.5) * -10 + 'deg');
      });
    });
    hero.addEventListener('pointerleave', function () { tilt.style.setProperty('--ry', '0deg'); tilt.style.setProperty('--rx', '0deg'); });
  }

  /* ---------- Pop-ups: glossary tips and document previews ---------- */
  var pop = $('#pop'), popFor = null, popTimer = null, NEW_TAB = ' (opens in a new tab)';
  function el(tag, cls, text) { var n = doc.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function previewFor(a) {
    if (a.dataset.pdf) return { kind: 'PDF hosted by the party', title: a.textContent.replace(NEW_TAB, '').trim(), sum: a.dataset.pdf };
    var raw = a.getAttribute('href') || '';
    if (/^(https?:|mailto:|tel:)/.test(raw) || raw.charAt(0) === '#') return null;
    var parts = raw.split('#'), slug = parts[0].replace(/\.html$/, ''), info = CPA.pages[slug];
    if (!info) return null;
    var anchor = parts[1] && CPA.anchors[parts[0] + '#' + parts[1]];
    var read = visited().indexOf(slug) > -1;
    return {
      kind: info.k + ' / ' + info.m + ' min read', read: read,
      title: anchor ? anchor.t : (slug === 'index' ? 'Christian Party of America' : info.t),
      sum: anchor ? anchor.s : info.s,
      inDoc: anchor ? 'In: ' + (slug === 'index' ? 'Home' : info.t) : (slug === page ? 'You are on this page' : '')
    };
  }
  function showPop(target) {
    if (!pop) return;
    var tip = target.dataset.tip || target.dataset.tipStatic, card = null;
    if (!tip && target.tagName === 'A') {
      card = previewFor(target);
      if (!card && /^https?:/.test(target.getAttribute('href') || '') && target.closest('main')) {
        try { tip = 'Opens ' + new URL(target.href).hostname.replace(/^www\./, '') + ' in a new tab'; } catch (e) {}
      }
    }
    if (!tip && !card) return;
    pop.textContent = '';
    pop.classList.toggle('is-card', !!card);
    if (card) {
      var k = el('div', 'pop-kind'); k.appendChild(el('span', '', card.kind)); if (card.read) k.appendChild(el('span', 'pop-read', 'Opened'));
      pop.appendChild(k); pop.appendChild(el('div', 'pop-title', card.title)); pop.appendChild(el('p', 'pop-sum', card.sum));
      if (card.inDoc) pop.appendChild(el('div', 'pop-in', card.inDoc));
    } else pop.textContent = tip;
    pop.hidden = false; popFor = target; target.setAttribute('aria-describedby', 'pop');
    var r = target.getBoundingClientRect(), pw = pop.offsetWidth, ph = pop.offsetHeight, m = 12;
    var x = Math.max(m, Math.min(window.innerWidth - pw - m, r.left + r.width / 2 - pw / 2));
    var below = r.bottom + 10, y = (below + ph > window.innerHeight - m && r.top - ph - 10 > m) ? r.top - ph - 10 : below;
    pop.style.left = x + 'px'; pop.style.top = y + 'px';
    requestAnimationFrame(function () { pop.classList.add('is-on'); });
  }
  function hidePop() {
    clearTimeout(popTimer);
    if (!pop || pop.hidden) return;
    pop.classList.remove('is-on'); pop.hidden = true; if (popFor) popFor.removeAttribute('aria-describedby'); popFor = null;
  }
  var POP_SEL = '.term, [data-tip-static], main a[href], .site-foot a[href]';
  function popTarget(node) {
    var t = node.closest && node.closest(POP_SEL);
    if (!t || t.closest('.toc, .step-card, .tile, .crumbs')) return null;
    if (t.classList.contains('step-card') || t.classList.contains('tile')) return null;
    return t;
  }
  doc.addEventListener('pointerover', function (e) {
    if (e.pointerType !== 'mouse') return;
    var t = popTarget(e.target);
    if (t && t === popFor) { clearTimeout(popTimer); return; }
    if (!t) return;
    clearTimeout(popTimer);
    popTimer = setTimeout(function () { showPop(t); }, 140);
  });
  doc.addEventListener('pointerout', function (e) {
    if (e.pointerType !== 'mouse') return;
    var t = popTarget(e.target);
    if (t && !t.contains(e.relatedTarget)) { clearTimeout(popTimer); popTimer = setTimeout(hidePop, 180); }
  });
  if (pop) {                                             // the pop-up itself can be hovered without closing
    pop.addEventListener('pointerenter', function () { clearTimeout(popTimer); });
    pop.addEventListener('pointerleave', function () { clearTimeout(popTimer); popTimer = setTimeout(hidePop, 180); });
  }
  /* Touch: press and hold a document link for its preview; a short tap still follows the link. */
  $$('main a[href], .site-foot a[href]').forEach(function (a) { if (popTarget(a) && previewFor(a)) a.classList.add('has-preview'); });
  var pressTimer = null, pressing = false, pressed = false;
  doc.addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'mouse') return;
    var t = e.target.closest && e.target.closest('.has-preview');
    pressed = false; clearTimeout(pressTimer); pressing = !!t;
    if (t) pressTimer = setTimeout(function () { pressed = true; showPop(t); }, 450);
  });
  ['pointerup', 'pointercancel'].forEach(function (ev) {
    doc.addEventListener(ev, function () { clearTimeout(pressTimer); pressing = false; });
  });
  doc.addEventListener('contextmenu', function (e) { if (pressing || pressed) e.preventDefault(); });
  doc.addEventListener('click', function (e) { if (pressed) { pressed = false; e.preventDefault(); e.stopPropagation(); } }, true);
  doc.addEventListener('focusin', function (e) {
    var t = popTarget(e.target);
    if (t && e.target.matches(':focus-visible')) showPop(t);
  });
  doc.addEventListener('focusout', hidePop);
  doc.addEventListener('keydown', function (e) {        // Enter or Space on a glossary term
    if ((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('term')) { e.preventDefault(); if (popFor === e.target) hidePop(); else showPop(e.target); }
  });
  doc.addEventListener('click', function (e) {          // tap a glossary term on a touch screen
    var t = e.target.closest('.term');
    if (t) { if (popFor === t) hidePop(); else showPop(t); }
    else if (popFor && !e.target.closest('#pop')) hidePop();
  });
  window.addEventListener('scroll', hidePop, { passive: true });

  /* ---------- External links open in a new tab ---------- */
  $$('main a[href^="http"]').forEach(function (a) { a.target = '_blank'; a.rel = 'noopener'; a.appendChild(el('span', 'sr', NEW_TAB)); });

  /* ---------- Objections: filter, open all, deep links ---------- */
  var qaFilter = $('#qa-filter'), qas = $$('details.qa'), qaCount = $('.qa-count'), qaToggle = $('[data-qa-toggle]');
  if (qaFilter) {
    qaFilter.addEventListener('input', function () {
      var q = qaFilter.value.trim().toLowerCase(), n = 0;
      qas.forEach(function (d) {
        var hit = !q || d.textContent.toLowerCase().indexOf(q) > -1;
        d.hidden = !hit; if (hit) { n++; d.classList.add('in'); }
      });
      qaCount.textContent = q ? (n ? n + ' of ' + qas.length + ' objections mention "' + qaFilter.value.trim() + '"' : 'No objection mentions "' + qaFilter.value.trim() + '". Try a shorter word.') : '';
      /* keep the first match from hiding under the pinned filter bar */
      var first = qas.filter(function (d) { return !d.hidden; })[0], bar = qaFilter.parentElement;
      if (first && first.getBoundingClientRect().top < bar.getBoundingClientRect().bottom) first.scrollIntoView({ behavior: 'auto', block: 'start' });
    });
  }
  if (qaToggle) qaToggle.addEventListener('click', function () {
    var open = qaToggle.textContent === 'Open all';
    qas.forEach(function (d) { d.open = open; });
    qaToggle.textContent = open ? 'Close all' : 'Open all';
  });
  function openHash() {
    var id = ''; try { id = decodeURIComponent(location.hash.slice(1)); } catch (e) {} if (!id) return;
    var t = doc.getElementById(id); if (!t) return;
    var d = t.closest('details');
    while (d) { d.open = true; d.hidden = false; d = d.parentElement && d.parentElement.closest('details'); }
    var sec = t.closest('.doc-section'); if (sec && sec.hidden) { var all = $('.chip[data-author="all"]'); if (all) all.click(); }
    $$('.reveal', t).concat(t.classList.contains('reveal') ? [t] : []).forEach(function (r) { r.classList.add('in'); });
    if (t.tagName === 'DETAILS') t.scrollIntoView();
  }
  window.addEventListener('hashchange', openHash); openHash();

  /* ---------- Heritage quotes: filter by author ---------- */
  var chips = $$('.chip[data-author]');
  chips.forEach(function (c) {
    c.setAttribute('aria-pressed', String(c.classList.contains('is-on')));
    c.addEventListener('click', function () {
      chips.forEach(function (o) { o.classList.toggle('is-on', o === c); o.setAttribute('aria-pressed', String(o === c)); });
      $$('.doc-section[data-author]').forEach(function (s) {
        s.hidden = c.dataset.author !== 'all' && s.dataset.author !== c.dataset.author;
        if (!s.hidden) $$('.reveal', s).forEach(function (r) { r.classList.add('in'); });
      });
      $$('.toc a').forEach(function (a) { var s = doc.getElementById(a.getAttribute('href').slice(1)); a.parentElement.hidden = !!(s && s.hidden); });
    });
  });

  /* ---------- Copy and print buttons ---------- */
  $$('[data-copy]').forEach(function (b) {
    var label = b.textContent;
    b.setAttribute('aria-live', 'polite');
    b.addEventListener('click', function () {
      var done = function (ok) { b.textContent = ok ? 'Copied' : 'Could not copy'; setTimeout(function () { b.textContent = label; }, 1800); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(b.dataset.copy).then(function () { done(true); }, function () { done(false); });
      else done(false);
    });
  });
  /* Print every answer, not only the open ones */
  var reopened = [];
  window.addEventListener('beforeprint', function () {
    $$('.reveal').forEach(function (r) { r.classList.add('in'); });
    reopened = $$('details:not([open])'); reopened.forEach(function (d) { d.open = true; });
  });
  window.addEventListener('afterprint', function () { reopened.forEach(function (d) { d.open = false; }); reopened = []; });
  $$('[data-print]').forEach(function (b) { b.addEventListener('click', function () { window.print(); }); });

  /* ---------- Conference call countdown (second Thursday, 8:30 PM Eastern) ---------- */
  function etParts(d) {
    var o = {};
    new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' })
      .formatToParts(d).forEach(function (p) { o[p.type] = parseInt(p.value, 10); });
    return o;
  }
  function callInstant(y, m) {            // m is 0-based; returns the Date of that month's call
    var first = new Date(Date.UTC(y, m, 1)).getUTCDay();
    var day = 1 + ((4 - first + 7) % 7) + 7;
    var guess = new Date(Date.UTC(y, m, day, 20 + 5, 30));     // assume UTC-5, then correct for daylight time
    var hour = etParts(guess).hour;
    return new Date(guess.getTime() + (20 - hour) * 3600000);
  }
  function nextCall(now) {
    var p = etParts(now), y = p.year, m = p.month - 1;
    for (var i = 0; i < 3; i++) {
      var c = callInstant(y + Math.floor((m + i) / 12), (m + i) % 12);
      if (c.getTime() + 90 * 60000 > now.getTime()) return c;
    }
  }
  var cds = $$('[data-countdown]');
  if (cds.length && window.Intl) {
    var paintCd = function () {
      var now = new Date(), c;
      try { c = nextCall(now); } catch (e) { return; }
      if (!c) return;
      var ms = c - now, live = ms <= 0;
      var when = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', weekday: 'long', month: 'long', day: 'numeric' }).format(c) + ', 8:30 PM Eastern';
      var local = new Intl.DateTimeFormat(undefined, { weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZoneName: 'short' }).format(c);
      cds.forEach(function (box) {
        $('[data-cd-date]', box).textContent = live ? 'The call is on now. Dial in.' : when;
        var units = $('[data-cd-units]', box); units.hidden = live;
        if (!live) {
          var mins = Math.floor(ms / 60000);
          $('[data-cd="d"]', box).textContent = Math.floor(mins / 1440);
          $('[data-cd="h"]', box).textContent = Math.floor(mins % 1440 / 60);
          $('[data-cd="m"]', box).textContent = mins % 60;
        }
        var loc = $('[data-cd-local]', box); if (loc) loc.textContent = 'In your time zone: ' + local;
      });
    };
    paintCd(); setInterval(paintCd, 30000);
  }
})();
