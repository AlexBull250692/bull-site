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

  /* ---- Project cards: play the Vimeo preview loop on hover (desktop only) ---- */
  var desktop = window.matchMedia('(min-width: 992px) and (hover: hover)');

  function vimeo(frame, method) {
    if (frame && frame.contentWindow) {
      frame.contentWindow.postMessage(JSON.stringify({ method: method }), 'https://player.vimeo.com');
    }
  }

  Array.prototype.forEach.call(document.querySelectorAll('.project-card[data-preview]'), function (card) {
    var holder = card.querySelector('.video-embed');
    var frame = null;

    card.addEventListener('mouseenter', function () {
      if (!desktop.matches) return;
      if (!frame) {
        frame = document.createElement('iframe');
        frame.src = 'https://player.vimeo.com/video/' + card.getAttribute('data-preview') + '?background=1';
        frame.title = card.getAttribute('data-title') || '';
        frame.allow = 'autoplay; fullscreen';
        frame.setAttribute('tabindex', '-1');
        holder.appendChild(frame);
      } else {
        vimeo(frame, 'play');
      }
      card.classList.add('is-hover');
    });

    card.addEventListener('mouseleave', function () {
      card.classList.remove('is-hover');
      vimeo(frame, 'pause');
    });
  });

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
