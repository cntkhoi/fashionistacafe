/* Fashionista Café: reservation form (replaces Contact Form 7). Posts to /reservations/send.php
   Markup: site/tools/reserve_form.html. Field names are the ones send.php expects. */
(function () {
  var forms = document.querySelectorAll('form.fc-rf');
  if (!forms.length) return;
  var loadedAt = Date.now();
  var PHONE = '096 540 1488';
  var LEAD_MIN = 30; // a time slot must be at least this many minutes away

  // "now" in Saigon, whatever the visitor's own time zone
  function saigonNow() { return new Date(Date.now() + 7 * 3600 * 1000); }
  function ymd(d) { return d.getUTCFullYear() + '-' + ('0' + (d.getUTCMonth() + 1)).slice(-2) + '-' + ('0' + d.getUTCDate()).slice(-2); }
  function addDays(s, n) { var d = new Date(s + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return ymd(d); }
  function slotMinutes(v) { // "07:00 PM" -> 1140
    var m = /^(\d{2}):(\d{2}) (AM|PM)$/.exec(v); if (!m) return 0;
    var h = parseInt(m[1], 10) % 12 + (m[3] === 'PM' ? 12 : 0);
    return h * 60 + parseInt(m[2], 10);
  }
  function niceDate(s) {
    var d = new Date(s + 'T00:00:00Z');
    try { return d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' }); }
    catch (e) { return s; }
  }

  forms.forEach(function (form) {
    var body = form.querySelector('.fc-rf__body');
    var done = form.querySelector('.fc-rf__done');
    var msg = form.querySelector('.fc-rf__msg');
    var date = form.querySelector('[name="date_order"]');
    var guests = form.querySelector('[name="quantity_guest"]');
    var times = form.querySelectorAll('[name="time_order"]');
    var todayHint = form.querySelector('.fc-rf__hint--today');
    var steps = form.querySelectorAll('.fc-rf__step');

    /* ---- date and time slots ---- */
    function today() { return ymd(saigonNow()); }
    function nowMinutes() { var n = saigonNow(); return n.getUTCHours() * 60 + n.getUTCMinutes(); }
    function slotsLeftToday() {
      var cut = nowMinutes() + LEAD_MIN;
      return Array.prototype.some.call(times, function (r) { return slotMinutes(r.value) > cut; });
    }
    function refreshSlots() {
      var isToday = date.value === today(), cut = nowMinutes() + LEAD_MIN, any = false;
      times.forEach(function (r) {
        var past = isToday && slotMinutes(r.value) <= cut;
        r.disabled = past;
        if (past && r.checked) r.checked = false;
        if (past) any = true;
      });
      if (todayHint) todayHint.hidden = !any;
    }
    function initDate() {
      var t = today();
      date.min = slotsLeftToday() ? t : addDays(t, 1);
      date.max = addDays(t, 365);
      if (!date.value || date.value < date.min) date.value = date.min;
      refreshSlots();
    }
    initDate();
    date.addEventListener('change', function () { refreshSlots(); clearErr('date_order'); });
    date.addEventListener('focus', function () { if (date.min !== (slotsLeftToday() ? today() : addDays(today(), 1))) initDate(); });

    /* ---- guests stepper ---- */
    function clampGuests() {
      var n = parseInt(guests.value, 10);
      steps[0].disabled = !(n > 1);
      steps[1].disabled = n >= 200;
    }
    steps.forEach(function (b) {
      b.addEventListener('click', function () {
        var n = parseInt(guests.value, 10) || 0;
        n = Math.min(200, Math.max(1, n + parseInt(b.getAttribute('data-step'), 10)));
        guests.value = n; clampGuests(); clearErr('quantity_guest');
      });
    });
    guests.addEventListener('input', function () { clampGuests(); clearErr('quantity_guest'); });
    clampGuests();

    /* ---- validation ---- */
    function fieldBox(name) { return form.querySelector('[data-field="' + name + '"]'); }
    function setErr(name, text) {
      var box = fieldBox(name); if (!box) return;
      var e = box.querySelector('.fc-rf__err');
      box.classList.toggle('is-invalid', !!text);
      if (e) e.textContent = text || '';
      box.querySelectorAll('input, textarea').forEach(function (i) { if (i.type !== 'radio') i.setAttribute('aria-invalid', text ? 'true' : 'false'); });
    }
    function clearErr(name) { setErr(name, ''); if (!form.querySelector('.is-invalid')) msg.hidden = true; }
    form.querySelectorAll('input, textarea').forEach(function (i) {
      i.addEventListener(i.type === 'radio' ? 'change' : 'input', function () { clearErr(i.name); });
    });

    function val(name) {
      var f = form.querySelector('[name="' + name + '"]:checked') || form.querySelector('[name="' + name + '"]:not([type="radio"])');
      return f ? (f.value || '').trim() : '';
    }
    function validate() {
      var errs = {}, v;
      v = val('date_order');
      if (!v) errs.date_order = 'Please choose a date.';
      else if (v < date.min) errs.date_order = 'Please choose a date from today onwards.';
      v = parseInt(val('quantity_guest'), 10);
      if (!(v >= 1)) errs.quantity_guest = 'How many guests?';
      else if (v > 200) errs.quantity_guest = 'For more than 200 guests, please call us.';
      if (!val('time_order')) errs.time_order = 'Please pick a time.';
      if (!val('customer_name')) errs.customer_name = 'Please enter your name.';
      if (val('customer_phone').replace(/\D/g, '').length < 8) errs.customer_phone = 'Please enter a phone number we can call.';
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val('customer_email'))) errs.customer_email = 'Please enter a valid email address.';
      return errs;
    }
    function showErrs(errs) {
      ['date_order', 'quantity_guest', 'time_order', 'customer_name', 'customer_phone', 'customer_email'].forEach(function (n) { setErr(n, errs[n] || ''); });
      var first = form.querySelector('.is-invalid');
      if (first) {
        var target = first.querySelector('input:not([type="radio"]):not([disabled]), input[type="radio"]:not([disabled])');
        first.scrollIntoView({ behavior: 'smooth', block: 'center' });
        if (target) setTimeout(function () { target.focus({ preventScroll: true }); }, 250);
      }
    }

    function setState(state, text) {
      form.classList.remove('init', 'submitting', 'sent', 'invalid', 'failed');
      form.classList.add(state);
      form.setAttribute('data-status', state);
      msg.textContent = text || '';
      msg.hidden = !text;
    }

    /* ---- submit ---- */
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      refreshSlots();
      var errs = validate();
      if (Object.keys(errs).length) { setState('invalid', ''); showErrs(errs); return; }
      form.querySelector('[name="fc_t"]').value = String(Date.now() - loadedAt);
      form.querySelector('[name="fc_js"]').value = 'fc-' + (loadedAt % 9973);
      setState('submitting', '');
      var summary = val('quantity_guest') + (val('quantity_guest') === '1' ? ' guest' : ' guests') + ' · ' + niceDate(val('date_order')) + ' · ' +
        (form.querySelector('[name="time_order"]:checked').nextElementSibling.textContent);
      var fd = new FormData(form);
      fd.append('page', location.pathname);
      fetch(form.getAttribute('action'), { method: 'POST', body: fd, headers: { 'Accept': 'application/json' } })
        .then(function (r) { return r.json().catch(function () { return { status: 'failed' }; }); })
        .then(function (res) {
          if (res.status === 'sent') {
            setState('sent', '');
            form.querySelector('.fc-rf__done-summary').textContent = summary;
            body.hidden = true; done.hidden = false;
            done.scrollIntoView({ behavior: 'smooth', block: 'center' });
            done.focus({ preventScroll: true });
            if (window.gtag) gtag('event', 'generate_lead', { form: 'reservation', page: location.pathname });
          } else if (res.status === 'invalid' && res.fields) {
            setState('invalid', ''); showErrs(res.fields);
          } else if (res.reason === 'rate') {
            setState('failed', 'Too many requests from this connection. Please wait a few minutes, or call us at ' + PHONE + '.');
          } else {
            setState('failed', 'Sorry, your request could not be sent. Please try again, or call us at ' + PHONE + '.');
          }
        })
        .catch(function () { setState('failed', 'Sorry, your request could not be sent. Please check your connection, or call us at ' + PHONE + '.'); });
    });

    form.querySelector('.fc-rf__again').addEventListener('click', function () {
      var keep = { customer_name: val('customer_name'), customer_phone: val('customer_phone'), customer_email: val('customer_email') };
      form.reset();
      Object.keys(keep).forEach(function (k) { form.querySelector('[name="' + k + '"]').value = keep[k]; });
      guests.value = 2; clampGuests(); date.value = ''; initDate();
      loadedAt = Date.now();
      done.hidden = true; body.hidden = false; setState('init', '');
      date.focus();
    });
  });
})();
