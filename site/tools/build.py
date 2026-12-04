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
    """Small text fixes: keep short phrases on one line (no lonely last word)."""
    html = html.replace('Fashionista Café. All rights reserved.',
                        '<span class="fc-nw">Fashionista Café.</span> <span class="fc-nw">All rights reserved.</span>')
    html = html.replace('href="/en/reservation">fashionistacafe.com/en/reservation<', 'href="/reservations/">fashionistacafe.com/reservations<')  # dead link on live
    html = re.sub(r'(<h3 class="qodef-m-title">\s*)(À la Carte)(\s*</h3>)', r'\1<span class="fc-nw">\2</span>\3', html)
    html = re.sub(r'<p\b[^>]*>.*?</p>', lambda m: re.sub(r'(?<=\w)—(?=\w)', '—<wbr>', m.group(0)), html, flags=re.S)  # allow a line break after an em dash, never inside a word
    html = html.replace('</head>', '<link rel="stylesheet" href="/assets/fc/fc.css?v=1" media="all">\n</head>', 1)
    return html


def convert_forms(html):
    """Contact Form 7 -> plain form posting to /reservations/send.php."""
    def fix(m):
        f = m.group(0)
        f = re.sub(r'<form [^>]*class="wpcf7-form[^"]*"[^>]*>',
                   '<form action="/reservations/send.php" method="post" class="wpcf7-form fc-reserve-form init" aria-label="Reservation form" novalidate="novalidate" data-status="init">', f)
        f = re.sub(r'<fieldset class="hidden-fields-container">.*?</fieldset>',
                   '<fieldset class="hidden-fields-container"><input type="hidden" name="fc_t" value=""><input type="hidden" name="fc_js" value=""></fieldset>', f, flags=re.S)
        # captcha image row -> honeypot (hidden from people, bots fill it)
        f = re.sub(r'<!-- Captcha -->\s*<div class="qodef-grid-item form-group">.*?</span>\s*</div>\s*</div>',
                   '<div class="fc-hp" aria-hidden="true" style="position:absolute!important;left:-9999px!important;height:1px;overflow:hidden">'
                   '<label>Leave this field empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>', f, flags=re.S)
        return f
    html = re.sub(r'<form [^>]*wpcf7-form.*?</form>', fix, html, flags=re.S)
    if 'fc-reserve-form' in html:
        html = html.replace('</body>', '<script src="/assets/fc/reserve.js?v=1" defer></script>\n</body>')
        # keep CF7's look for messages: small local copy of its CSS
        html = html.replace('</head>', '<link rel="stylesheet" href="/assets/fc/reserve.css?v=1" media="all">\n</head>')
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
