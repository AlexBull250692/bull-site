/* bull.film — menu, project-card hover previews, showreel lightbox. No dependencies. */
(function () {
  var root = document.documentElement;

  /* ---- Menu (+ button) ---- */
  var menu = document.querySelector('.menu');
  var button = document.querySelector('.nav-button');
  var closeTimer;

  function setMenu(open) {
    clearTimeout(closeTimer);
    if (open) {
      menu.classList.add('is-visible');
      void menu.offsetWidth; // let the browser register the start state so it animates
      root.classList.add('menu-open');
    } else {
      root.classList.remove('menu-open');
      closeTimer = setTimeout(function () { menu.classList.remove('is-visible'); }, 500);
    }
    button.setAttribute('aria-expanded', open ? 'true' : 'false');
    button.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  }

  if (menu && button) {
    button.addEventListener('click', function () {
      setMenu(!root.classList.contains('menu-open'));
    });
  }

  /* ---- Project cards: Vimeo preview loop on hover (desktop only) ----
     The players are loaded quietly in the background as cards come near the screen, so by the
     time someone hovers the loop is ready. The thumbnail only fades once the video is actually
     playing, so there is never a black box. */
  var desktop = window.matchMedia('(min-width: 992px) and (hover: hover)');
  var VIMEO = 'https://player.vimeo.com';
  var saveData = navigator.connection && navigator.connection.saveData;
  var previews = [];          // one entry per card
  var loading = 0, queue = [];

  function send(p, method, value) {
    if (!p.frame || !p.frame.contentWindow) return;
    var msg = { method: method };
    if (value !== undefined) msg.value = value;
    p.frame.contentWindow.postMessage(JSON.stringify(msg), VIMEO);
  }

  function reveal(p) {
    clearTimeout(p.fallback);
    if (p.hover) p.card.classList.add('is-playing');
  }

  function load(p) {
    if (p.frame || !p.id) return;
    loading++;
    var f = document.createElement('iframe');
    f.src = VIMEO + '/video/' + p.id + '?background=1';
    f.title = p.card.getAttribute('data-title') || '';
    f.allow = 'autoplay; fullscreen';
    f.setAttribute('tabindex', '-1');
    f.setAttribute('aria-hidden', 'true');
    p.frame = f;
    p.card.classList.add('has-preview');
    p.holder.appendChild(f);
  }

  function pump() {
    while (loading < 2 && queue.length) load(queue.shift());
  }

  function want(p, first) {
    if (p.frame || p.queued || !p.id) return;
    p.queued = true;
    if (first) queue.unshift(p); else queue.push(p);
    pump();
  }

  window.addEventListener('message', function (e) {
    if (e.origin !== VIMEO) return;
    var d = e.data, p = null, i;
    try { if (typeof d === 'string') d = JSON.parse(d); } catch (x) { return; }
    for (i = 0; i < previews.length; i++) {
      if (previews[i].frame && previews[i].frame.contentWindow === e.source) { p = previews[i]; break; }
    }
    if (!p || !d) return;
    if (d.event === 'ready') {
      p.ready = true;
      loading = Math.max(0, loading - 1);
      send(p, 'addEventListener', 'playProgress');
      send(p, 'addEventListener', 'timeupdate');
      if (p.hover) send(p, 'play'); else send(p, 'pause');   // buffered and waiting
      pump();
    } else if ((d.event === 'playProgress' || d.event === 'timeupdate') && p.hover) {
      reveal(p);
    }
  });

  Array.prototype.forEach.call(document.querySelectorAll('.project-card[data-preview]'), function (card) {
    var p = { card: card, holder: card.querySelector('.video-embed'), id: card.getAttribute('data-preview') };
    previews.push(p);

    card.addEventListener('mouseenter', function () {
      if (!desktop.matches) return;
      p.hover = true;
      card.classList.add('is-hover');
      if (!p.frame) want(p, true);           // not preloaded yet: jump the queue
      else if (p.ready) send(p, 'play');
      // if the player never reports progress, show it anyway rather than leave the thumbnail stuck
      clearTimeout(p.fallback);
      p.fallback = setTimeout(function () { if (p.ready) reveal(p); }, 2500);
    });

    card.addEventListener('mouseleave', function () {
      p.hover = false;
      clearTimeout(p.fallback);
      card.classList.remove('is-hover', 'is-playing');
      if (p.ready) send(p, 'pause');
    });
  });

  // Preload: cards near the screen first, then the rest once the page is idle
  if (desktop.matches && !saveData && 'IntersectionObserver' in window) {
    var near = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        near.unobserve(en.target);
        for (var i = 0; i < previews.length; i++) if (previews[i].card === en.target) want(previews[i]);
      });
    }, { rootMargin: '600px 0px' });
    window.addEventListener('load', function () {
      setTimeout(function () { previews.forEach(function (p) { near.observe(p.card); }); }, 800);
    });
  }

  /* ---- Showreel lightbox ---- */
  var lightbox = document.querySelector('.lightbox');
  var trigger = document.querySelector('.showreel-link');
  var lightboxTimer;

  function setLightbox(open) {
    var frameBox = lightbox.querySelector('.lightbox-frame');
    clearTimeout(lightboxTimer);
    if (open) {
      frameBox.innerHTML = '<iframe src="https://player.vimeo.com/video/' + trigger.getAttribute('data-vimeo') +
        '?autoplay=1" title="Showreel" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe>';
      lightbox.classList.add('is-visible');
      void lightbox.offsetWidth;
      lightbox.classList.add('is-open');
      lightbox.querySelector('.lightbox-close').focus();
    } else {
      lightbox.classList.remove('is-open');
      lightboxTimer = setTimeout(function () {
        lightbox.classList.remove('is-visible');
        frameBox.innerHTML = ''; // stops playback
      }, 300);
      trigger.focus();
    }
  }

  if (lightbox && trigger) {
    trigger.addEventListener('click', function (e) { e.preventDefault(); setLightbox(true); });
    lightbox.addEventListener('click', function (e) {
      if (e.target === lightbox || e.target.closest('.lightbox-close')) setLightbox(false);
    });
  }

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (lightbox && lightbox.classList.contains('is-open')) setLightbox(false);
    else if (root.classList.contains('menu-open')) setMenu(false);
  });
})();
