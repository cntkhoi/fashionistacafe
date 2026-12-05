#!/usr/bin/env python3
"""Snapshot the live WordPress site fashionistacafe.com into a static site.

Usage: python3 site/tools/build.py [--requests requests.json]
Output: site/public/  (deploy this folder as the document root)

What it does
 1. Downloads every live page (same URLs) and every asset it uses
    (theme/plugin CSS+JS, uploads, srcset sizes, CSS url() files).
 2. Removes WordPress-only parts: REST/oEmbed/feed links, emoji script,
    generator tags, Contact Form 7 + reCAPTCHA + Akismet, comment form.
 3. Turns the Contact Form 7 reservation form into a plain form that posts
    to /reservations/send.php (small PHP mailer, see site/src/).
 4. Keeps SEO tags (title, description, canonical, Open Graph, JSON-LD)
    with absolute URLs, and Google Analytics G-11JMKX35R9.
"""
import json, os, re, shutil, sys, urllib.parse as up, urllib.request, hashlib, time

ORIGIN = 'https://fashionistacafe.com'
HOST_RE = r'(?:https?:)?(?:\\?/\\?/)(?:www\.)?fashionistacafe\.com'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'public')
SRC = os.path.join(ROOT, 'src')
CACHE = os.path.join(ROOT, '.cache')

PAGES = [
    '/', '/reservations/', '/a-la-carte-menu/', '/set-menus/', '/blog/',
    '/category/restaurant/',
    '/2025/02/14/what-our-guests-say-about-fashionista-cafe-a-premier-dining-destination-in-saigon/',
]
ASSET_EXT = r'png|jpe?g|webp|gif|svg|ico|css|js|woff2?|ttf|otf|eot|mp4|webm|json'
# never copy these (WordPress-only features we remove)
SKIP = re.compile(r'/(wp-json|xmlrpc\.php|wp-admin|feed|comments/feed|wp-comments-post\.php)|'
                  r'contact-form-7/|akismet/|wpcf7_captcha/|wp-emoji|comment-reply')


def fetch(url, binary=True):
    key = hashlib.sha1(url.encode()).hexdigest()
    p = os.path.join(CACHE, key)
    if os.path.exists(p):
        data = open(p, 'rb').read()
    else:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 FC-static-builder'})
        for i in range(4):
            try:
                data = urllib.request.urlopen(req, timeout=60).read(); break
            except Exception as e:
                if getattr(e, 'code', None) == 404 or i == 3:
                    print('  ! fetch failed', url, e); return None
                time.sleep(2 * (i + 1))
        os.makedirs(CACHE, exist_ok=True)
        open(p, 'wb').write(data)
    return data if binary else data.decode('utf-8', 'replace')


def local_path(path):
    path = up.unquote(path.split('?')[0].split('#')[0])
    return os.path.join(OUT, path.lstrip('/'))


assets = set()


def collect(text):
    """Find same-site asset paths in HTML/CSS/JS text (also JSON-escaped)."""
    for m in re.finditer(HOST_RE + r'((?:\\?/)[^"\'\s\)<>,;]*?\.(?:' + ASSET_EXT + r'))(?=[?"\'\s\)<>,;#\\]|$)', text, re.I):
        assets.add(m.group(1).replace('\\/', '/'))
    for m in re.finditer(r'(?:src|href|data-[\w-]+|content)=["\'](/(?!/)[^"\'?#]+\.(?:' + ASSET_EXT + r'))', text, re.I):
        assets.add(m.group(1))
    for m in re.finditer(r'srcset=["\']([^"\']+)["\']', text):
        for part in m.group(1).split(','):
            u = part.strip().split(' ')[0]
            mm = re.match(HOST_RE + r'(/.*)', u)
            if mm: assets.add(mm.group(1))
            elif u.startswith('/') and not u.startswith('//'): assets.add(u)


def css_urls(css, css_path):
    base = ORIGIN + css_path
    found = []
    for m in re.finditer(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', css):
        u = m.group(1).strip()
        if u.startswith('data:') or u.startswith('#'): continue
        full = up.urljoin(base, u)
        pu = up.urlparse(full)
        if re.match(r'(www\.)?fashionistacafe\.com$', pu.netloc):
            found.append(pu.path)
    for m in re.finditer(r'@import\s+["\']([^"\']+)["\']', css):
        pu = up.urlparse(up.urljoin(base, m.group(1)))
        if 'fashionistacafe.com' in pu.netloc: found.append(pu.path)
    return found


def relativize(html):
    """Absolute same-site URLs -> root-relative, except SEO tags (kept absolute)."""
    keep = {}
    def protect(m):
        k = '\x00%d\x00' % len(keep); keep[k] = m.group(0); return k
    html = re.sub(r'<link[^>]+rel=["\']canonical["\'][^>]*>', protect, html)
    html = re.sub(r'<meta[^>]+(?:property=["\']og:|name=["\']twitter:)[^>]*>', protect, html)
    html = re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>', protect, html, flags=re.S)
    html = re.sub(r'https?:\\/\\/(?:www\.)?fashionistacafe\.com(?=\\/|["\'])', '', html)
    html = re.sub(r'(?:https?:)?//(?:www\.)?fashionistacafe\.com(?=/|["\'])', '', html)
    html = re.sub(r'(href|action)=(["\'])\2', r'\1=\2/\2', html)  # bare home links
    for k, v in keep.items(): html = html.replace(k, v)
    return html


def strip_wp(html):
    rm = [
        r'<link[^>]+rel=["\']alternate["\'][^>]+(?:rss\+xml|oembed|application/json)[^>]*>\s*',
        r'<link[^>]+rel=["\'](?:https://api\.w\.org/|EditURI|shortlink|pingback)["\'][^>]*>\s*',
        r'<meta name="generator"[^>]*>\s*',
        r'<style id="wp-emoji-styles-inline-css">.*?</style>\s*',
        r'<script id="wp-emoji-settings"[^>]*>.*?</script>\s*',
        r'<script type="module">\s*/\*! This file is auto-generated \*/\s*var e="script#wp-emoji-settings".*?</script>\s*',
        r'<script type="speculationrules">.*?</script>\s*',
        r'<link[^>]+id=["\']contact-form-7-css["\'][^>]*>\s*',
        r'<script[^>]+id="(?:swv-js|contact-form-7-js|contact-form-7-js-before|google-recaptcha-js|wpcf7-recaptcha-js|wpcf7-recaptcha-js-before|akismet-frontend-js|comment-reply-js)"[^>]*>.*?</script>\s*',
        r'<p class="fc-recaptcha-note">.*?</p>',
        r'<p style="display: none !important;" class="akismet-fields-container".*?</p>',
    ]
    for pat in rm: html = re.sub(pat, '', html, flags=re.S | re.I)
    # remove the blog comment form (WordPress comments are gone)
    html = re.sub(r'<div id="qodef-page-comments">.*?</form>\s*</div><!-- #respond -->\s*</div>\s*</div>', '', html, flags=re.S)
    return html


def polish(html):
    """Small fixes. Text: keep short phrases on one line (no lonely last word)."""
    # Home hero (Slider Revolution) has ONE slide but its slideshow restarts every 3 s,
    # so the hero text fades in again and again. Stop the slideshow on that slide.
    html = html.replace('"slideshow":{"stop":false,"len":"default"', '"slideshow":{"stop":true,"len":"default"')
    html = html.replace('Fashionista Café. All rights reserved.',
                        '<span class="fc-nw">Fashionista Café.</span> <span class="fc-nw">All rights reserved.</span>')
    html = html.replace('href="/en/reservation">fashionistacafe.com/en/reservation<', 'href="/reservations/">fashionistacafe.com/reservations<')  # dead link on live
    html = re.sub(r'(<h3 class="qodef-m-title">\s*)(À la Carte)(\s*</h3>)', r'\1<span class="fc-nw">\2</span>\3', html)
    html = re.sub(r'<p\b[^>]*>.*?</p>', lambda m: re.sub(r'(?<=\w)—(?=\w)', '—<wbr>', m.group(0)), html, flags=re.S)  # allow a line break after an em dash, never inside a word
    html = html.replace('</head>', '<link rel="stylesheet" href="/assets/fc/fc.css?v=2" media="all">\n</head>', 1)
    return html


FORM_N = [0]


def form_html():
    """New reservation form (replaces the old Contact Form 7 markup). Field names match send.php."""
    FORM_N[0] += 1
    k = 'r%d' % FORM_N[0]
    slots = [('Morning &amp; lunch', ['09:00 AM', '10:00 AM', '11:00 AM', '12:00 PM', '01:00 PM', '02:00 PM', '03:00 PM', '04:00 PM']),
             ('Evening', ['05:00 PM', '06:00 PM', '07:00 PM', '08:00 PM', '09:00 PM'])]

    def h24(t):
        h, m = int(t[:2]) % 12 + (12 if t.endswith('PM') else 0), t[3:5]
        return '%02d:%s' % (h, m)
    groups = ''
    for name, times in slots:
        chips = ''.join(
            '<label class="fcr-chip"><input type="radio" name="time_order" value="%s"><span>%s</span></label>'
            % (t, h24(t)) for t in times)
        groups += '<div class="fcr-slot-group"><span class="fcr-slot-name">%s</span><div class="fcr-chips">%s</div></div>' % (name, chips)
    return f'''<div class="fcr-wrap">
<form class="fcr" action="/reservations/send.php" method="post" novalidate aria-label="Reservation request">
  <input type="hidden" name="fc_t" value=""><input type="hidden" name="fc_js" value="">
  <div class="fcr-hp" aria-hidden="true"><label>Leave this field empty <input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
  <div class="fcr-step">
    <div class="fcr-head"><span class="fcr-num">01</span><span class="fcr-title">Your visit</span></div>
    <div class="fcr-field">
      <span class="fcr-label" id="{k}-gl">Guests</span>
      <div class="fcr-stepper" role="group" aria-labelledby="{k}-gl">
        <button type="button" class="fcr-step-btn" data-step="-1" aria-label="Fewer guests">&minus;</button>
        <input type="number" name="quantity_guest" value="2" min="1" max="50" inputmode="numeric" aria-labelledby="{k}-gl">
        <button type="button" class="fcr-step-btn" data-step="1" aria-label="More guests">+</button>
      </div>
    </div>
    <div class="fcr-field" data-field="date_order">
      <span class="fcr-label" id="{k}-dl">Date</span>
      <input type="hidden" name="date_order" value="">
      <div class="fcr-dates" role="radiogroup" aria-labelledby="{k}-dl"></div>
      <div class="fcr-other">
        <button type="button" class="fcr-other-date" aria-haspopup="dialog" aria-expanded="false">Another date</button>
        <div class="fcr-cal" role="dialog" aria-label="Choose a date" hidden></div>
      </div>
    </div>
    <div class="fcr-field" data-field="time_order">
      <span class="fcr-label">Time</span>
      <div class="fcr-slots" role="radiogroup" aria-label="Time">{groups}</div>
    </div>
  </div>
  <div class="fcr-step">
    <div class="fcr-head"><span class="fcr-num">02</span><span class="fcr-title">Your details</span></div>
    <div class="fcr-grid">
      <div class="fcr-field fcr-span2"><label class="fcr-label" for="{k}-n">Full name</label><input id="{k}-n" type="text" name="customer_name" autocomplete="name" maxlength="120" required></div>
      <div class="fcr-field"><label class="fcr-label" for="{k}-p">Phone</label><input id="{k}-p" type="tel" name="customer_phone" autocomplete="tel" inputmode="tel" maxlength="30" required></div>
      <div class="fcr-field"><label class="fcr-label" for="{k}-e">Email</label><input id="{k}-e" type="email" name="customer_email" autocomplete="email" inputmode="email" maxlength="200" required><span class="fcr-hint">We will send your confirmation here.</span></div>
      <div class="fcr-field fcr-span2"><label class="fcr-label" for="{k}-m">Notes <em>optional</em></label><textarea id="{k}-m" name="ghi_chu" rows="2" maxlength="2000" placeholder="Occasion, allergies, seating"></textarea></div>
    </div>
  </div>
  <div class="fcr-foot">
    <button type="submit" class="fcr-submit"><span>Request a table</span></button>
    <p class="fcr-note">We will confirm your table by phone or email. For groups of more than 20, or if you prefer to call: <a href="tel:0965401488" class="fc-nw">096 540 1488</a></p>
    <p class="fcr-msg" role="status" aria-live="polite"></p>
  </div>
</form>
<div class="fcr-done" hidden tabindex="-1">
  <span class="fcr-num">&#10003;</span>
  <p class="fcr-done-title">Thank you</p>
  <p class="fcr-done-text"></p>
  <button type="button" class="fcr-again">Make another request</button>
</div>
</div>'''


def convert_forms(html):
    """Contact Form 7 block -> new reservation form posting to /reservations/send.php."""
    html, n = re.subn(r'<div class="wpcf7 no-js".*?</form>\s*</div>', lambda m: form_html(), html, flags=re.S)
    if n:
        html = html.replace('</body>', '<script src="/assets/fc/reserve.js?v=5" defer></script>\n</body>')
        html = html.replace('</head>', '<link rel="stylesheet" href="/assets/fc/reserve.css?v=5" media="all">\n</head>')
    return html


def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    extra = sys.argv[sys.argv.index('--requests') + 1] if '--requests' in sys.argv else None
    if extra and os.path.exists(extra):
        for r in json.load(open(extra)):
            pu = up.urlparse(r['u'])
            if r['m'] == 'GET' and 'fashionistacafe.com' in pu.netloc and re.search(r'\.(' + ASSET_EXT + r')$', pu.path, re.I):
                assets.add(pu.path)
    pages = {}
    for p in PAGES:
        print('page', p)
        html = fetch(ORIGIN + p, binary=False)
        collect(html)
        pages[p] = html
    html404 = None
    try:
        urllib.request.urlopen(ORIGIN + '/khong-ton-tai-fc-404/')
    except Exception as e:
        html404 = e.read().decode('utf-8', 'replace') if hasattr(e, 'read') else None
    if html404:
        collect(html404); pages['/404'] = html404

    done = set()
    while True:
        todo = sorted(a for a in assets - done if not SKIP.search(a))
        if not todo: break
        for a in todo:
            done.add(a)
            data = fetch(ORIGIN + a)
            if data is None: continue
            dst = local_path(a)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if a.endswith('.css') or a.endswith('.js'):
                txt = data.decode('utf-8', 'replace')
                if a.endswith('.css'):
                    for u in css_urls(txt, a): assets.add(u)
                    txt = re.sub(r'(?:https?:)?//(?:www\.)?fashionistacafe\.com/', '/', txt)
                else:
                    collect(txt)
                data = txt.encode('utf-8')
            open(dst, 'wb').write(data)
    print('assets', len(done))

    for p, html in pages.items():
        html = strip_wp(html)
        html = convert_forms(html)
        html = relativize(html)
        html = polish(html)
        dst = os.path.join(OUT, '404.html') if p == '/404' else os.path.join(OUT, p.strip('/'), 'index.html')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(html)

    # our own files (form script/css, PHP mailer, .htaccess, robots, sitemap)
    for dirpath, _, files in os.walk(SRC):
        for fn in files:
            s = os.path.join(dirpath, fn)
            d = os.path.join(OUT, os.path.relpath(s, SRC))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)
    print('done ->', OUT)


if __name__ == '__main__':
    main()
