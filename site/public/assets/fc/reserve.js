/* Fashionista Café: reservation form. Posts to /reservations/send.php (field names match it). */
(function () {
  var wraps = document.querySelectorAll('.fcr-wrap');
  if (!wraps.length) return;
  var loadedAt = Date.now();
  var DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  var DAYS_LONG = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var LEAD_MIN = 60; // same-day slots need at least 1 hour notice

  function saigonNow() { var n = new Date(); return new Date(n.getTime() + (420 + n.getTimezoneOffset()) * 60000); } // restaurant time (UTC+7)
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function fromIso(s) { var p = s.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function slotMinutes(v) { // "07:00 PM" -> minutes from midnight
    var m = /^(\d{2}):(\d{2}) (AM|PM)$/.exec(v); if (!m) return 0;
    var h = +m[1] % 12 + (m[3] === 'PM' ? 12 : 0); return h * 60 + +m[2];
  }
  function niceDate(s) { var d = fromIso(s); return DAYS_LONG[d.getDay()] + ', ' + d.getDate() + ' ' + MONTHS[d.getMonth()]; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  wraps.forEach(function (wrap) {
    var form = wrap.querySelector('form.fcr');
    var done = wrap.querySelector('.fcr-done');
    var msg = form.querySelector('.fcr-msg');
    var dateInput = form.querySelector('[name="date_order"]');
    var datesBox = form.querySelector('.fcr-dates');
    var otherLabel = form.querySelector('.fcr-other-date');
    var picker = form.querySelector('.fcr-date-pick');
    var guests = form.querySelector('[name="quantity_guest"]');
    var today = saigonNow(); today.setHours(0, 0, 0, 0);
    var todayIso = iso(today);

    /* date strip: next 14 days */
    for (var i = 0; i < 14; i++) {
      var d = new Date(today); d.setDate(today.getDate() + i);
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'fcr-date'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', 'false');
      b.dataset.date = iso(d);
      b.setAttribute('aria-label', niceDate(iso(d)));
      b.innerHTML = '<i>' + (i === 0 ? 'Today' : DAYS[d.getDay()]) + '</i><b>' + d.getDate() + '</b><small>' + MONTHS[d.getMonth()] + '</small>';
      datesBox.appendChild(b);
    }
    picker.min = todayIso;
    var max = new Date(today); max.setFullYear(today.getFullYear() + 1); picker.max = iso(max);

    function setDate(v, fromPicker) {
      dateInput.value = v;
      var inStrip = false;
      datesBox.querySelectorAll('.fcr-date').forEach(function (el) {
        var on = el.dataset.date === v; el.setAttribute('aria-checked', on ? 'true' : 'false'); if (on) inStrip = true;
      });
      if (fromPicker && !inStrip) { otherLabel.classList.add('is-set'); otherLabel.firstChild.nodeValue = niceDate(v) + ' '; }
      else { otherLabel.classList.remove('is-set'); otherLabel.firstChild.nodeValue = 'Another date '; }
      if (inStrip) { var sel = datesBox.querySelector('[aria-checked="true"]'); if (sel && fromPicker) sel.scrollIntoView({ inline: 'center', block: 'nearest' }); }
      updateSlots(); clearErr('date_order');
    }
    datesBox.addEventListener('click', function (e) { var b = e.target.closest('.fcr-date'); if (b) setDate(b.dataset.date); });
    picker.addEventListener('change', function () { if (picker.value && picker.value >= todayIso) setDate(picker.value, true); });

    /* time slots: disable past ones for today */
    function updateSlots() {
      var now = saigonNow(), nowMin = now.getHours() * 60 + now.getMinutes();
      form.querySelectorAll('[name="time_order"]').forEach(function (r) {
        var past = dateInput.value === todayIso && slotMinutes(r.value) < nowMin + LEAD_MIN;
        r.disabled = past; if (past && r.checked) r.checked = false;
      });
    }
    form.addEventListener('change', function (e) { if (e.target.name === 'time_order') clearErr('time_order'); });

    /* guests stepper */
    function clampGuests() {
      var n = parseInt(guests.value, 10); if (!(n >= 1)) n = 1; if (n > 50) n = 50; guests.value = n;
      form.querySelector('[data-step="-1"]').disabled = n <= 1;
      form.querySelector('[data-step="1"]').disabled = n >= 50;
    }
    form.querySelectorAll('.fcr-step-btn').forEach(function (btn) {
      btn.addEventListener('click', function () { guests.value = (parseInt(guests.value, 10) || 0) + +btn.dataset.step; clampGuests(); });
    });
    guests.addEventListener('change', clampGuests);
    clampGuests();

    /* notes: grow with text */
    var notes = form.querySelector('textarea');
    notes.addEventListener('input', function () { notes.style.height = 'auto'; notes.style.height = notes.scrollHeight + 'px'; });

    /* default: today if a slot is still open, else tomorrow */
    setDate(todayIso);
    if (!form.querySelector('[name="time_order"]:not(:disabled)')) { var t = new Date(today); t.setDate(today.getDate() + 1); setDate(iso(t)); }

    /* validation */
    function fieldBox(name) { var el = form.querySelector('[name="' + name + '"]'); return el && (el.closest('.fcr-field') || el.parentNode); }
    function clearErr(name) { var f = fieldBox(name); if (!f) return; f.classList.remove('is-invalid'); var e = f.querySelector('.fcr-err'); if (e) e.remove(); }
    function setErr(name, text) {
      var f = fieldBox(name); if (!f) return; clearErr(name); f.classList.add('is-invalid');
      var e = document.createElement('span'); e.className = 'fcr-err'; e.textContent = text; f.appendChild(e);
    }
    ['customer_name', 'customer_phone', 'customer_email'].forEach(function (n) {
      form.querySelector('[name="' + n + '"]').addEventListener('input', function () { clearErr(n); });
    });
    function validate() {
      var errs = {};
      var v = function (n) { return (form.querySelector('[name="' + n + '"]').value || '').trim(); };
      if (!dateInput.value) errs.date_order = 'Please choose a date.';
      if (!form.querySelector('[name="time_order"]:checked')) errs.time_order = 'Please choose a time.';
      if (!v('customer_name')) errs.customer_name = 'Please enter your name.';
      if (v('customer_phone').replace(/\D/g, '').length < 8) errs.customer_phone = 'Please enter a phone number we can call.';
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v('customer_email'))) errs.customer_email = 'Please enter a valid email address.';
      return errs;
    }
    function showErrs(errs) {
      var first = null;
      Object.keys(errs).forEach(function (n) { setErr(n, errs[n]); if (!first) first = fieldBox(n); });
      if (first) { first.scrollIntoView({ behavior: 'smooth', block: 'center' }); var inp = first.querySelector('input:not([type=hidden]),textarea'); if (inp && inp.type !== 'radio') setTimeout(function () { inp.focus({ preventScroll: true }); }, 350); }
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
      msg.textContent = '';
      var errs = validate();
      if (Object.keys(errs).length) { showErrs(errs); return; }
      form.querySelector('[name="fc_t"]').value = String(Date.now() - loadedAt);
      form.querySelector('[name="fc_js"]').value = 'fc-' + (loadedAt % 9973);
      form.classList.add('is-sending');
      var data = new FormData(form); data.append('page', location.pathname);
      fetch(form.getAttribute('action'), { method: 'POST', body: data, headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json().catch(function () { return { status: 'failed' }; }); })
        .then(function (res) {
          form.classList.remove('is-sending');
          if (res.status === 'sent') {
            var tv = form.querySelector('[name="time_order"]:checked').value, tm = slotMinutes(tv); var time = pad(Math.floor(tm / 60)) + ':' + pad(tm % 60);
            var g = guests.value;
            var name = form.querySelector('[name="customer_name"]').value.trim().split(/\s+/).pop();
            done.querySelector('.fcr-done-text').innerHTML = 'We have received your request for <strong class="fc-nw">' + esc(g) + (g === '1' ? ' guest' : ' guests') +
              '</strong> on <strong class="fc-nw">' + esc(niceDate(dateInput.value)) + '</strong> at <strong class="fc-nw">' + esc(time) +
              '</strong>. Our team will contact you shortly to confirm, ' + esc(name) + '.';
            form.hidden = true; done.hidden = false; done.focus({ preventScroll: true });
            wrap.scrollIntoView({ behavior: 'smooth', block: 'center' });
            if (window.gtag) gtag('event', 'generate_lead', { form: 'reservation', page: location.pathname });
          } else if (res.status === 'invalid' && res.fields) {
            showErrs(res.fields);
          } else {
            msg.innerHTML = 'Sorry, your request could not be sent. Please call us at <a href="tel:0965401488" class="fc-nw">096 540 1488</a> or try again in a moment.';
          }
        })
        .catch(function () {
          form.classList.remove('is-sending');
          msg.innerHTML = 'Sorry, your request could not be sent. Please call us at <a href="tel:0965401488" class="fc-nw">096 540 1488</a> or try again in a moment.';
        });
    });

    done.querySelector('.fcr-again').addEventListener('click', function () {
      form.reset(); clampGuests(); setDate(todayIso);
      if (!form.querySelector('[name="time_order"]:not(:disabled)')) { var t = new Date(today); t.setDate(today.getDate() + 1); setDate(iso(t)); }
      done.hidden = true; form.hidden = false;
    });
  });
})();
