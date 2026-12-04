/* Fashionista Café: reservation form (replaces Contact Form 7). Posts to /reservations/send.php */
(function () {
  var forms = document.querySelectorAll('form.fc-reserve-form');
  if (!forms.length) return;
  var loadedAt = Date.now();
  var REQUIRED = ['customer_name', 'customer_phone', 'customer_email', 'quantity_guest', 'date_order', 'time_order'];
  var MSG = {
    sent: 'Thank you. Your reservation request has been received. Our team will contact you shortly to confirm.',
    invalid: 'Please complete the highlighted fields and try again.',
    failed: 'Sorry, your request could not be sent. Please call us at 096 540 1488 or try again later.'
  };

  // date: no past days
  var d = new Date(), today = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);

  forms.forEach(function (form) {
    var out = form.querySelector('.wpcf7-response-output');
    var date = form.querySelector('[name="date_order"]');
    if (date) { date.min = today; date.required = true; }
    var guests = form.querySelector('[name="quantity_guest"]');
    if (guests) { guests.min = 1; guests.max = 200; }

    function setState(state, text) {
      form.classList.remove('init', 'submitting', 'sent', 'invalid', 'failed', 'spam');
      form.classList.add(state);
      form.setAttribute('data-status', state);
      if (out) { out.textContent = text || ''; out.setAttribute('aria-hidden', text ? 'false' : 'true'); out.setAttribute('role', 'status'); }
    }
    function tip(field, text) {
      var wrap = field.closest('.wpcf7-form-control-wrap') || field.parentNode;
      var t = wrap.querySelector('.wpcf7-not-valid-tip');
      if (!text) { if (t) t.remove(); field.setAttribute('aria-invalid', 'false'); field.classList.remove('wpcf7-not-valid'); return; }
      if (!t) { t = document.createElement('span'); t.className = 'wpcf7-not-valid-tip'; t.setAttribute('aria-hidden', 'true'); wrap.appendChild(t); }
      t.textContent = text; field.setAttribute('aria-invalid', 'true'); field.classList.add('wpcf7-not-valid');
    }
    function validate() {
      var ok = true;
      REQUIRED.forEach(function (n) {
        var f = form.querySelector('[name="' + n + '"]'); if (!f) return;
        var v = (f.value || '').trim(), msg = '';
        if (!v) msg = 'Please fill out this field.';
        else if (n === 'customer_email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) msg = 'Please enter a valid email address.';
        else if (n === 'customer_phone' && v.replace(/\D/g, '').length < 8) msg = 'Please enter a valid phone number.';
        else if (n === 'quantity_guest' && !(parseInt(v, 10) >= 1)) msg = 'Please enter the number of guests.';
        else if (n === 'date_order' && v < today) msg = 'Please choose a date from today onwards.';
        tip(f, msg); if (msg) ok = false;
      });
      return ok;
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!validate()) { setState('invalid', MSG.invalid); return; }
      form.querySelector('[name="fc_t"]').value = String(Date.now() - loadedAt);
      form.querySelector('[name="fc_js"]').value = 'fc-' + (loadedAt % 9973);
      setState('submitting', '');
      var body = new FormData(form);
      body.append('page', location.pathname);
      fetch(form.getAttribute('action'), { method: 'POST', body: body, headers: { 'Accept': 'application/json' } })
        .then(function (r) { return r.json().catch(function () { return { status: 'failed' }; }); })
        .then(function (res) {
          if (res.status === 'sent') {
            setState('sent', MSG.sent); form.reset();
            if (window.gtag) gtag('event', 'generate_lead', { form: 'reservation', page: location.pathname });
          } else if (res.status === 'invalid' && res.fields) {
            Object.keys(res.fields).forEach(function (n) { var f = form.querySelector('[name="' + n + '"]'); if (f) tip(f, res.fields[n]); });
            setState('invalid', MSG.invalid);
          } else setState('failed', MSG.failed);
        })
        .catch(function () { setState('failed', MSG.failed); });
    });
  });
})();
