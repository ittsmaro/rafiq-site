/* =========================================================
   Rafiq landing page — vanilla JS, no dependencies.
   Two things you may want to edit:
   1) APK_URL       — the release file the download buttons point to.
   2) CONTACT_EMAIL — the address the contact buttons open.
   Nothing else; all copy lives in index.html.
   ========================================================= */
(function () {
  'use strict';

  /* ---- 1. the download target ------------------------------------
     Leave this empty ("") and the buttons keep the href written in
     index.html. Set it once here and every .js-apk button follows.
     Expected shape:
     https://github.com/ittsmaro/rafiq-site/releases/latest/download/rafiq.apk
  ------------------------------------------------------------------ */
  var APK_URL = 'https://github.com/ittsmaro/rafiq-site/releases/latest/download/rafiq.apk';

  /* ---- 2. the contact address ------------------------------------
     Every .js-contact link opens this address. It is already written
     into the hrefs in index.html, so the page works with JS off;
     change it here and the links follow. Leave it empty ("") and the
     contact links stay hidden instead of opening a dead mailto.
  ------------------------------------------------------------------ */
  var CONTACT_EMAIL = 'ammarmahmoud0101@gmail.com';

  var root = document.documentElement;
  var KEY_THEME = 'rafiq:theme';
  var KEY_LANG = 'rafiq:lang';
  var shotBoxes = [];   // filled in by the screens module below

  function store(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* private mode */ }
  }
  function read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }

  /* ---- download links ---- */
  if (APK_URL) {
    var links = document.querySelectorAll('.js-apk');
    for (var i = 0; i < links.length; i++) links[i].setAttribute('href', APK_URL);
  }

  /* ---- contact links ---- */
  if (CONTACT_EMAIL) {
    var cLinks = document.querySelectorAll('.js-contact');
    for (var c = 0; c < cLinks.length; c++) {
      cLinks[c].setAttribute('href', 'mailto:' + CONTACT_EMAIL);
      cLinks[c].removeAttribute('hidden');
    }
  }

  /* ---- theme: auto -> light -> dark -> auto ---- */
  var themeBtn = document.getElementById('themeBtn');
  var mq = window.matchMedia('(prefers-color-scheme: dark)');
  var LABELS = {
    ar: { auto: 'المظهر: يتبع الجهاز', light: 'المظهر: نهاري', dark: 'المظهر: ليلي' },
    en: { auto: 'Theme: follows device', light: 'Theme: light', dark: 'Theme: dark' }
  };
  var state = read(KEY_THEME) || 'auto';
  if (['auto', 'light', 'dark'].indexOf(state) === -1) state = 'auto';

  function resolved(value) {
    if (value === 'auto') return mq.matches ? 'dark' : 'light';
    return value;
  }

  function paintTheme(animate) {
    if (animate) {
      root.classList.add('theme-anim');
      window.setTimeout(function () { root.classList.remove('theme-anim'); }, 460);
    }
    root.setAttribute('data-theme', resolved(state));
    refreshShots();
    if (themeBtn) {
      themeBtn.setAttribute('data-theme-state', state);
      themeBtn.setAttribute('aria-label', LABELS[lang][state]);
      themeBtn.setAttribute('title', LABELS[lang][state]);
    }
  }

  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      state = state === 'auto' ? 'light' : state === 'light' ? 'dark' : 'auto';
      store(KEY_THEME, state);
      paintTheme(true);
    });
  }

  var onSchemeChange = function () { if (state === 'auto') paintTheme(true); };
  if (mq.addEventListener) mq.addEventListener('change', onSchemeChange);
  else if (mq.addListener) mq.addListener(onSchemeChange);

  /* ---- language: ar (default) / en ---- */
  var TITLES = {
    ar: 'رفيق — مكتبتك وسجلّ قراءتك في مكان واحد',
    en: 'Rafiq — Your library and your reading log, in one place'
  };
  var DESCS = {
    ar: 'رفيق تطبيق أندرويد لمتابعة القراءة: يسجّل صفحاتك اليومية، ويعرض تقدّمك في كل كتاب، ويحافظ على سلسلة أيامك. بلا حساب، ويعمل دون إنترنت، وبياناتك على جهازك.',
    en: 'Rafiq is an Android reading tracker: log your daily pages, see your progress in every book, and keep your streak alive. No account, works offline, your data stays on your device.'
  };

  function detectLang() {
    // ?lang=ar / ?lang=en wins, so a link can pin the language
    var forced = (location.search.match(/[?&]lang=(ar|en)\b/) || [])[1];
    if (forced) return forced;
    var saved = read(KEY_LANG);
    if (saved === 'ar' || saved === 'en') return saved;
    var list = navigator.languages || [navigator.language || 'ar'];
    for (var i = 0; i < list.length; i++) {
      var tag = String(list[i] || '').toLowerCase();
      if (tag.indexOf('ar') === 0) return 'ar';
      if (tag.indexOf('en') === 0) return 'en';
    }
    return 'ar';
  }

  var lang = detectLang();

  function paintLang(next, animate) {
    lang = next;
    var apply = function () {
      root.setAttribute('lang', lang);
      root.setAttribute('dir', lang === 'ar' ? 'rtl' : 'ltr');
      document.title = TITLES[lang];
      var meta = document.querySelector('meta[name="description"]');
      if (meta) meta.setAttribute('content', DESCS[lang]);
      paintTheme(false);
    };

    if (animate) {
      document.body.classList.add('lang-swapping');
      window.setTimeout(apply, 130);
      window.setTimeout(function () { document.body.classList.remove('lang-swapping'); }, 300);
    } else {
      apply();
    }
  }

  var langBtn = document.getElementById('langBtn');
  if (langBtn) {
    langBtn.addEventListener('click', function () {
      var next = lang === 'ar' ? 'en' : 'ar';
      store(KEY_LANG, next);
      if (history.replaceState) history.replaceState(null, '', location.pathname + location.hash);
      paintLang(next, true);
    });
  }

  paintLang(lang, false);

  /* ---- screens: one image per tab, chosen by theme + language ----
     Files live at assets/img/shots/<tab>-<theme>-<lang>.webp.
     A missing combination falls back to the other language, then to the
     light render, so a gap never leaves a broken image on the page. */
  var SHOT_BASE = 'assets/img/shots/';
  var SHOT_MAP = window.__SHOT_MAP__ || null;   // filled in by the single-file preview
  var SHOT_ALT = {
    ar: { today: 'شاشة اليوم', library: 'شاشة المكتبة', quotes: 'شاشة الاقتباسات', insights: 'شاشة الإحصاءات', settings: 'شاشة الإعدادات' },
    en: { today: 'Today screen', library: 'Library screen', quotes: 'Quotes screen', insights: 'Insights screen', settings: 'Settings screen' }
  };

  function shotUrl(key) {
    if (SHOT_MAP) return SHOT_MAP[key] || '';
    return SHOT_BASE + key + '.webp';
  }

  function shotCandidates(tab) {
    var theme = root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
    var language = lang === 'en' ? 'en' : 'ar';
    var order = [theme + '-' + language, theme + '-ar', 'light-' + language, 'light-ar'];
    var out = [];
    for (var i = 0; i < order.length; i++) {
      var key = tab + '-' + order[i];
      if (out.indexOf(key) < 0) out.push(key);
    }
    return out;
  }

  function paintShot(box) {
    var tab = box.getAttribute('data-tab');
    var list = shotCandidates(tab);
    var want = list.join('|');
    if (box.__want === want) return;
    if (!box.__want && box.__front && box.__front.getAttribute('data-key') === list[0]) {
      box.__want = want;
      return;
    }
    box.__want = want;

    var front = box.__front;
    var back = box.__layers[0] === front ? box.__layers[1] : box.__layers[0];
    var i = 0;

    function swap() {
      back.onload = null;
      back.onerror = null;
      back.setAttribute('alt', (SHOT_ALT[lang === 'en' ? 'en' : 'ar'] || {})[tab] || '');
      back.classList.add('is-front');
      front.classList.remove('is-front');
      box.__front = back;
      box.classList.add('is-loaded');
    }

    function next() {
      if (i >= list.length) return;
      var url = shotUrl(list[i++]);
      if (!url) { next(); return; }
      if (back.getAttribute('src') === url && back.complete && back.naturalWidth) { swap(); return; }
      back.onload = swap;
      back.onerror = function () { back.onerror = null; next(); };
      back.src = url;
    }
    next();
  }

  function refreshShots() {
    for (var i = 0; i < shotBoxes.length; i++) paintShot(shotBoxes[i]);
  }

  var shotEls = document.querySelectorAll('.shot-img[data-tab]');
  for (var s = 0; s < shotEls.length; s++) {
    (function (box) {
      var imgs = box.querySelectorAll('img');
      if (imgs.length < 2) return;
      box.__layers = [imgs[0], imgs[1]];
      box.__front = box.querySelector('img.is-front') || imgs[0];
      shotBoxes.push(box);

      /* the first image is already in the HTML: retire the placeholder as soon as it paints */
      var first = box.__front;
      if (first.complete && first.naturalWidth) box.classList.add('is-loaded');
      else first.addEventListener('load', function () { box.classList.add('is-loaded'); });
    })(shotEls[s]);
  }
  refreshShots();

  /* ---- scroll reveal ---- */
  var targets = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && targets.length) {
    var io = new IntersectionObserver(function (entries) {
      for (var e = 0; e < entries.length; e++) {
        if (entries[e].isIntersecting) {
          entries[e].target.classList.add('in');
          io.unobserve(entries[e].target);
        }
      }
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });
    for (var t = 0; t < targets.length; t++) io.observe(targets[t]);
  } else {
    for (var u = 0; u < targets.length; u++) targets[u].classList.add('in');
  }

  /* ---- header hairline on scroll ---- */
  var head = document.querySelector('.site-head');
  if (head) {
    var ticking = false;
    var onScroll = function () {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () {
        head.classList.toggle('is-scrolled', window.scrollY > 8);
        ticking = false;
      });
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }
  /* ---- motion: a few pixels of float on the screen cards, plus a tilt
     under the cursor. Both are off under prefers-reduced-motion. ---- */
  var mqReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var mqHover = window.matchMedia('(hover: hover)');

  (function screenFloat() {
    var cards = [].slice.call(document.querySelectorAll('.shot'));
    if (!cards.length || mqReduce.matches) return;
    var queued = false;
    function paint() {
      queued = false;
      var vh = window.innerHeight;
      for (var i = 0; i < cards.length; i++) {
        var r = cards[i].getBoundingClientRect();
        if (r.bottom < -160 || r.top > vh + 160) continue;
        var d = (r.top + r.height / 2) - vh / 2;
        var v = Math.max(-8, Math.min(8, d * -0.028));
        cards[i].style.setProperty('--par', v.toFixed(1) + 'px');
      }
    }
    function queue() {
      if (queued) return;
      queued = true;
      window.requestAnimationFrame(paint);
    }
    window.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue, { passive: true });
    paint();
  })();

  (function screenTilt() {
    if (!mqHover.matches || mqReduce.matches) return;
    var boxes = document.querySelectorAll('.shot-img');
    for (var i = 0; i < boxes.length; i++) {
      (function (box) {
        box.addEventListener('pointermove', function (ev) {
          var r = box.getBoundingClientRect();
          var dx = (ev.clientX - r.left) / r.width - 0.5;
          var dy = (ev.clientY - r.top) / r.height - 0.5;
          box.style.setProperty('--ry', (dx * 4).toFixed(2) + 'deg');
          box.style.setProperty('--rx', (-dy * 3).toFixed(2) + 'deg');
        });
        box.addEventListener('pointerleave', function () {
          box.style.setProperty('--ry', '0deg');
          box.style.setProperty('--rx', '0deg');
        });
      })(boxes[i]);
    }
  })();


})();
