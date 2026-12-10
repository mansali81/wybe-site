/* Show prices in AED instead of USD for visitors in the UAE.
   Detection uses the browser's time zone only (no network call, no cookie).
   Everyone else keeps seeing USD. Stripe Adaptive Pricing shows the matching
   local currency at checkout. The dirham is pegged at 3.6725 per US dollar. */
(function () {
  var tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  if (tz !== 'Asia/Dubai') return;

  var RATE = 3.6725;
  var SEL = '.service-tier__now, .service-tier__was, .service-addon__price, [data-usd-price]';
  var busy = false;

  function convert(el) {
    if (busy || el.querySelector('.wybe-aed-cur')) return;
    if (!/\$\s*\d/.test(el.textContent || '')) return;
    busy = true;
    // Small "AED" prefix keeps each price close to the width of "$39".
    el.innerHTML = el.innerHTML.replace(/\$\s*(\d[\d,]*(?:\.\d+)?)/g, function (_, n) {
      return '<span class="wybe-aed-cur" style="font-size:0.6em;letter-spacing:0.02em;margin-right:0.15em">AED</span>' +
        Math.round(parseFloat(n.replace(/,/g, '')) * RATE);
    });
    busy = false;
  }

  // If a price row still does not fit its card, drop the struck-through
  // "was" price in that row so nothing spills outside the card.
  function fit() {
    document.querySelectorAll('.service-tier').forEach(function (row) {
      var was = row.querySelector('.service-tier__was');
      if (!was) return;
      was.style.display = '';
      var box = row.getBoundingClientRect().right;
      var right = 0;
      row.querySelectorAll('*').forEach(function (k) { right = Math.max(right, k.getBoundingClientRect().right); });
      if (right > box + 0.5) was.style.display = 'none';
    });
  }

  function applyAll() { document.querySelectorAll(SEL).forEach(convert); fit(); }
  applyAll();
  window.addEventListener('load', applyAll);
  window.addEventListener('resize', fit);

  // Some prices are rewritten by other scripts (e.g. the +$49 consultation
  // toggle). Convert again whenever a price element's text changes.
  if ('MutationObserver' in window) {
    var mo = new MutationObserver(function (list) {
      list.forEach(function (m) {
        var el = m.target.nodeType === 1 ? m.target : m.target.parentElement;
        el = el && el.closest(SEL);
        if (el) { convert(el); fit(); }
      });
    });
    document.querySelectorAll(SEL).forEach(function (el) {
      mo.observe(el, { childList: true, characterData: true, subtree: true });
    });
  }
})();
