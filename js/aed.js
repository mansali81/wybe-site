/* Show an approximate AED price next to USD prices for visitors in the UAE.
   Detection uses the browser's time zone only (no network call, no cookie).
   Stripe still charges in USD; turn on Stripe Adaptive Pricing so UAE buyers
   also see AED at checkout. The dirham is pegged at 3.6725 per US dollar. */
(function () {
  var tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  if (tz !== 'Asia/Dubai') return;
  var RATE = 3.6725;
  function apply(el) {
    if (el.querySelector('.wybe-aed')) return;
    var m = (el.textContent || '').replace(/,/g, '').match(/\$\s*(\d+(?:\.\d+)?)/);
    if (!m) return;
    var aed = Math.round(parseFloat(m[1]) * RATE);
    var span = document.createElement('span');
    span.className = 'wybe-aed';
    span.textContent = ' ≈ AED ' + aed;
    span.style.cssText = 'font-size:0.7em;opacity:0.7;font-weight:400;white-space:nowrap;margin-left:0.35em';
    el.appendChild(span);
  }
  var SEL = '.service-tier__now, [data-usd-price]';
  function applyAll() { document.querySelectorAll(SEL).forEach(apply); }
  applyAll();
  window.addEventListener('load', applyAll);
  // Some prices are rewritten by other scripts (e.g. the +$49 consultation
  // toggle). Re-apply whenever a price element's text changes.
  if ('MutationObserver' in window) {
    var mo = new MutationObserver(function (list) {
      list.forEach(function (m) {
        var el = m.target.nodeType === 1 ? m.target : m.target.parentElement;
        el = el && el.closest(SEL);
        if (el) apply(el);
      });
    });
    document.querySelectorAll(SEL).forEach(function (el) {
      mo.observe(el, { childList: true, characterData: true, subtree: true });
    });
  }
})();
