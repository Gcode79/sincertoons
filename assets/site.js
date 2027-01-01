/* Sinceretoons — landing page behaviour.
   Progressive enhancement only: with JavaScript off, the CTA is a plain anchor
   to the signup section and every link still works.

   Sections:
     1. helpers (analytics + guards)
     2. signup CTA → jump to the one form and focus it
     3. sidebar "good reading" default state (desktop open / mobile closed)
     4. neighbourhood finder for the JustServe search
     5. outbound link + fallback-link analytics
     6. motion layer (scroll-conducted reveals, CTA nudge) — skipped for reduced motion
*/
(function () {
  'use strict';

  /* ---------------------------------------------------------------- 1. helpers */
  var FORM_URL = 'https://docs.google.com/forms/d/e/1FAIpQLSeDGFGQRoTuMdNJrGmc2e_qvjrtM3GI1VwPa0MGxisplNNPnQ/viewform';

  // Umami may be blocked, may not have loaded yet, or may not exist at all.
  // Never let analytics break the page.
  function track(name, data) {
    try {
      if (window.umami && typeof window.umami.track === 'function') {
        window.umami.track(name, data || {});
      }
    } catch (err) { /* analytics is best-effort, never load-bearing */ }
  }

  function byId(id) { return document.getElementById(id); }

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ------------------------------------- 2. signup CTA (anchor + focus handoff) */
  var cta = byId('sheetCta');
  var signup = byId('signup');
  var frame = byId('signupFrame');

  if (cta && signup) {
    cta.addEventListener('click', function () {
      track('cta-signup-jump', { surface: 'hero' });
      // The anchor already scrolled us here; move the caret into the form so
      // keyboard and screen-reader users land on the fields, not the heading.
      window.setTimeout(function () {
        if (frame && typeof frame.focus === 'function') { frame.focus(); }
      }, reduceMotion ? 0 : 420);
    });
  }

  /* -------------------------------------- 3. sidebar reading section defaults */
  var reading = byId('reading');
  var desktop = window.matchMedia('(min-width: 1024px)');
  if (reading) {
    if (desktop.matches) { reading.setAttribute('open', ''); }
    // Keep the default in step when the window crosses the breakpoint.
    var onBreakpoint = function (e) { reading.open = e.matches; };
    if (typeof desktop.addEventListener === 'function') {
      desktop.addEventListener('change', onBreakpoint);
    } else if (typeof desktop.addListener === 'function') {
      desktop.addListener(onBreakpoint); // Safari < 14
    }
  }

  /* ----------------------------------------------- 4. neighbourhood finder */
  var locForm = byId('locform');
  var locInput = byId('locinput');
  var hint = byId('fhint');
  var results = byId('fresults');
  var justserve = byId('aim-justserve');
  var justserveName = byId('aim-justserve-name');
  var status = byId('fstatus'); // persistent live region: always in the DOM, so its text is announced

  if (locForm && locInput && hint && results && justserve && justserveName && status) {
    locForm.addEventListener('submit', function (event) {
      event.preventDefault();
      // Normalise: strip control characters, cap the length, collapse whitespace.
      var loc = locInput.value.replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 80);

      if (!loc) {
        hint.classList.add('show');
        status.textContent = 'Type a city or ZIP first, then tap Find.';
        locInput.focus();
        return;
      }
      hint.classList.remove('show');

      justserve.href = 'https://www.justserve.org/projects?location=' + encodeURIComponent(loc);
      // textContent, never innerHTML: the visitor's text never becomes markup.
      justserveName.textContent = 'Volunteer projects — JustServe search for “' + loc + '”';
      results.classList.add('show');
      status.textContent = 'Search links are ready for ' + loc + '. Three options are listed below the box.';
      track('neighbourhood-search', {});

      if (!reduceMotion && typeof results.scrollIntoView === 'function') {
        results.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }
    });
  }

  /* ------------------------------------------- 5. outbound link measurement */
  // Events for the two things the site exists to do: hand over the sheet and
  // send people onward. Delegated so it survives future link edits.
  document.addEventListener('click', function (event) {
    var link = event.target && event.target.closest ? event.target.closest('a[href]') : null;
    if (!link) { return; }

    var href = link.getAttribute('href') || '';

    if (href === '#signup') { return; } // counted by the CTA handler above

    if (href.indexOf('docs.google.com') !== -1) {
      track('form-open-fallback', {});
      return;
    }
    if (href.indexOf('mailto:') === 0) {
      track('email-click', {});
      return;
    }
    if (link.target === '_blank' && /^https?:/i.test(href)) {
      track('outbound-click', { host: link.hostname || 'unknown' });
    }
  });

  /* --------------------------------------------------- 6. motion layer */
  // Everything below is decoration. Reduced motion returns before installing it.
  if (reduceMotion) { return; }

  document.documentElement.classList.add('js-motion');

  var supportsScrollTimeline = window.CSS && CSS.supports && CSS.supports('animation-timeline: view()');
  if (!supportsScrollTimeline && typeof IntersectionObserver === 'function') {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    document.querySelectorAll('[data-rv]').forEach(function (el) { io.observe(el); });
  }

  if (cta) {
    var demoTimer = window.setTimeout(function () { cta.classList.add('demo'); }, 1400);
    ['pointerdown', 'keydown', 'wheel', 'touchstart'].forEach(function (name) {
      window.addEventListener(name, function () {
        window.clearTimeout(demoTimer);
        cta.classList.remove('demo');
      }, { once: true, passive: true });
    });
  }
}());
