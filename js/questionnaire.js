/* ═══════════════════════════════════════════════════════════════════════════
   WYBE — Programme Questionnaire (questionnaire.html)
   ─────────────────────────────────────────────────────────────────────────
   - Follow-up questions appear only when they apply ([data-show-if]).
   - "None" options clear the other ticks in their group, and vice versa.
   - Any health "yes" or ticked condition shows the ePARmed-X+ notice.
   - Answers are saved on this device as the client types and cleared on
     a successful submit, so a long form survives a closed tab.
   - Submits to Web3Forms, which emails every answer, in page order and
     with the question as the label, to the WYBE inbox. A screening line
     and a programme-matching summary sit at the top of that email.
   ═══════════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var form = document.getElementById('wybe-questionnaire');
  if (!form) return;

  var ACCESS_KEY = '9dd51d8a-998b-4b71-bda2-fd22eb6a752a'; // same key js/main.js uses
  var STORE = 'wybe_questionnaire_v1';
  var errBox = form.querySelector('[data-error]');
  var flagNotice = form.querySelector('[data-flag-notice]');
  var bar = document.querySelector('[data-progress]');

  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function valueOf(name) {
    var els = form.elements[name];
    if (!els) return '';
    if (els.length !== undefined && !els.tagName) {
      var out = [];
      $all('[name="' + name + '"]', form).forEach(function (el) { if (el.checked) out.push(el.value); });
      return out.join(', ');
    }
    if (els.type === 'checkbox' || els.type === 'radio') return els.checked ? els.value : '';
    return (els.value || '').trim();
  }

  /* ── Conditional questions ─────────────────────────────────────────── */
  var conditionals = $all('[data-show-if]', form);
  function applyConditions() {
    conditionals.forEach(function (box) {
      var rule = box.getAttribute('data-show-if').split('=');
      var current = valueOf(rule[0]).split(', ');
      var show = current.indexOf(rule[1]) !== -1;
      box.hidden = !show;
      // Hidden questions are disabled, so they are neither required nor sent.
      $all('input, select, textarea', box).forEach(function (el) { el.disabled = !show; });
    });
  }

  /* ── "None" options are exclusive ──────────────────────────────────── */
  form.addEventListener('change', function (e) {
    var el = e.target;
    if (el.type !== 'checkbox' || !el.checked || el.name === 'botcheck') return;
    var group = $all('input[type=checkbox][name="' + el.name + '"]', form);
    if (el.hasAttribute('data-none')) {
      group.forEach(function (g) { if (g !== el) g.checked = false; });
    } else {
      group.forEach(function (g) { if (g.hasAttribute('data-none')) g.checked = false; });
    }
  });

  /* ── Health flag ───────────────────────────────────────────────────── */
  function healthFlags() {
    var flags = [];
    $all('input[data-flag]', form).forEach(function (el) {
      if (el.checked) flags.push('Q' + el.name.match(/^h(\d)/)[1] + ' yes');
    });
    $all('input[name="conditions"]', form).forEach(function (el) {
      if (el.checked && !el.hasAttribute('data-none')) flags.push(el.value.split(' (')[0]);
    });
    return flags;
  }
  function applyFlag() { if (flagNotice) flagNotice.hidden = healthFlags().length === 0; }

  /* ── Progress bar ──────────────────────────────────────────────────── */
  function requiredGroups() {
    var names = {};
    $all('[required]:not(:disabled)', form).forEach(function (el) { names[el.name] = true; });
    $all('[data-required-group]', form).forEach(function (fs) {
      var first = fs.querySelector('input'); if (first) names[first.name] = true;
    });
    return Object.keys(names);
  }
  function applyProgress() {
    if (!bar) return;
    var groups = requiredGroups();
    var done = groups.filter(function (n) { return valueOf(n) !== ''; }).length;
    bar.style.width = (groups.length ? Math.round(done / groups.length * 100) : 0) + '%';
  }

  /* ── Save and restore on this device ───────────────────────────────── */
  function save() {
    var data = {};
    $all('input, select, textarea', form).forEach(function (el) {
      if (!el.name || el.name === 'botcheck') return;
      if (el.type === 'checkbox' || el.type === 'radio') {
        if (el.checked) (data[el.name] = data[el.name] || []).push(el.value);
      } else if (el.value) data[el.name] = el.value;
    });
    try { localStorage.setItem(STORE, JSON.stringify(data)); } catch (_) {}
  }
  function restore() {
    var data;
    try { data = JSON.parse(localStorage.getItem(STORE) || 'null'); } catch (_) { data = null; }
    if (!data) return;
    $all('input, select, textarea', form).forEach(function (el) {
      if (!el.name || !(el.name in data)) return;
      var v = data[el.name];
      if (el.type === 'checkbox' || el.type === 'radio') el.checked = Array.isArray(v) && v.indexOf(el.value) !== -1;
      else el.value = v;
    });
  }

  /* ── Programme from the link (?plan=beginner|intermediate|advanced) ── */
  function presetPlan() {
    var plan = (new URLSearchParams(location.search).get('plan') || '').toLowerCase();
    var sel = form.elements.programme;
    if (!plan || !sel || sel.value) return;
    $all('option', sel).forEach(function (o) { if (o.value.toLowerCase().indexOf(plan) === 0) sel.value = o.value; });
  }

  function refresh() { applyConditions(); applyFlag(); applyProgress(); }
  form.addEventListener('input', function () { refresh(); save(); clearInvalid(); });
  form.addEventListener('change', function () { refresh(); save(); clearInvalid(); });

  restore();
  presetPlan();
  refresh();

  /* ── Validation ────────────────────────────────────────────────────── */
  function clearInvalid() {
    if (errBox) errBox.classList.remove('is-on');
    $all('.is-invalid', form).forEach(function (el) {
      var ok = true;
      $all('input, select, textarea', el).forEach(function (f) { if (!f.disabled && !f.checkValidity()) ok = false; });
      if (el.hasAttribute('data-required-group') && !el.querySelector('input:checked')) ok = false;
      if (ok) el.classList.remove('is-invalid');
    });
  }
  function validate() {
    var bad = [];
    $all('input, select, textarea', form).forEach(function (el) {
      if (el.disabled || el.name === 'botcheck') return;
      if (!el.checkValidity()) {
        var holder = el.closest('.q-yn, fieldset, .q-field');
        if (holder && bad.indexOf(holder) === -1) bad.push(holder);
      }
    });
    $all('[data-required-group]', form).forEach(function (fs) {
      if (!fs.querySelector('input:checked') && bad.indexOf(fs) === -1) bad.push(fs);
    });
    bad.sort(function (a, b) { return a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1; });
    bad.forEach(function (el) { el.classList.add('is-invalid'); });
    return bad;
  }

  /* ── Build the email ───────────────────────────────────────────────── */
  function labelFor(el) {
    var holder = el.closest('.q-yn');
    if (holder) {
      var q = holder.getAttribute('data-label').replace(/<[^>]+>/g, '');
      return /_details$/.test(el.name) ? 'Details for: ' + q : q;
    }
    if (el.type === 'checkbox' || el.type === 'radio') {
      var fs = el.closest('fieldset');
      if (fs && fs.classList.contains('q-matrix')) return 'Familiarity: ' + el.closest('[role=radiogroup]').getAttribute('aria-label');
      if (fs) return fs.getAttribute('data-label');
    }
    var lab = form.querySelector('label[for="' + el.id + '"]');
    return lab ? lab.textContent.replace(/\*|\(optional\)/g, '').trim() : el.name;
  }
  function buildPayload() {
    var p = {}, seen = {}, part = 0, n = 0;
    var first = valueOf('name').split(' ')[0];
    var flags = healthFlags();

    p.access_key = ACCESS_KEY;
    p.subject = 'Questionnaire: ' + valueOf('name') + ' | ' + (valueOf('programme') || 'Programme not set') + (flags.length ? ' | HEALTH FLAG' : '');
    p.from_name = 'WYBE Questionnaire';
    p.email = valueOf('email');           // Web3Forms uses this as the reply-to
    p.botcheck = form.elements.botcheck.checked;

    p['0.1 Health screening'] = flags.length ? 'FLAGGED: ' + flags.join('; ') : 'Clear: all seven answered no, no condition ticked';
    p['0.2 Matching summary'] = [
      valueOf('programme'), valueOf('training_status'), 'Diet: ' + valueOf('diet_type'),
      'Rules: ' + (valueOf('food_rules') || 'none given'), 'Allergies: ' + (valueOf('allergies') || 'none given'),
      'Trains at: ' + valueOf('equipment'), valueOf('days_available') + ' days/week'
    ].join(' | ');

    $all('.q-part', form).forEach(function (section) {
      part += 1; n = 0;
      $all('input, select, textarea', section).forEach(function (el) {
        if (el.disabled || !el.name || seen[el.name]) return;
        seen[el.name] = true;
        var v = valueOf(el.name);
        n += 1;
        p[part + '.' + (n < 10 ? '0' : '') + n + ' ' + labelFor(el)] = v || '(blank)';
      });
    });
    p['Submitted'] = new Date(Date.now() + 4 * 3600 * 1000).toISOString().replace('T', ' ').slice(0, 16) + ' UAE time';
    return { payload: p, first: first, flagged: flags.length > 0 };
  }

  /* ── Submit ────────────────────────────────────────────────────────── */
  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    applyConditions();
    var bad = validate();
    if (bad.length) {
      errBox.innerHTML = 'Please complete the ' + bad.length + (bad.length === 1 ? ' highlighted question' : ' highlighted questions') + ' before submitting.';
      errBox.classList.add('is-on');
      bad[0].scrollIntoView({ behavior: 'smooth', block: 'center' });
      var f = bad[0].querySelector('input:not([type=hidden]), select, textarea');
      if (f) setTimeout(function () { f.focus({ preventScroll: true }); }, 400);
      return;
    }
    if (form.elements.botcheck.checked) return;   // bots tick hidden boxes

    var btn = form.querySelector('.q-btn');
    var label = btn.textContent;
    btn.disabled = true; btn.textContent = 'Sending…';
    var built = buildPayload();

    try {
      var res = await fetch('https://api.web3forms.com/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify(built.payload)
      });
      var json = await res.json().catch(function () { return {}; });
      if (!res.ok || json.success === false) throw new Error(json.message || 'send failed');

      try { localStorage.removeItem(STORE); } catch (_) {}
      document.querySelector('[data-first-name]').textContent = built.first;
      document.querySelector('[data-done-email]').textContent = built.payload.email;
      document.querySelector('[data-done-flag]').hidden = !built.flagged;
      document.querySelector('[data-q-page]').hidden = true;
      document.querySelector('[data-q-done]').hidden = false;
      var pb = document.querySelector('.q-progress'); if (pb) pb.hidden = true;
      window.scrollTo(0, 0);
      try { document.dispatchEvent(new CustomEvent('wybe:form-success', { detail: { subject: 'Programme Questionnaire' } })); } catch (_) {}
    } catch (err) {
      btn.disabled = false; btn.textContent = label;
      errBox.innerHTML = 'Your questionnaire did not send. Your answers are still saved on this device, so please try again in a moment. '
        + 'If it keeps failing, <a href="https://wa.me/971527530530" target="_blank" rel="noopener">message Mansoor on WhatsApp</a> '
        + 'or email <a href="mailto:mansoor@wybe.fit">mansoor@wybe.fit</a>.';
      errBox.classList.add('is-on');
    }
  });
})();
