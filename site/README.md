# Fashionista Café website (static, no WordPress)

Static copy of fashionistacafe.com that keeps the current look, built from the live WordPress site.

- `tools/build.py` downloads every page and asset from the live site, removes WordPress-only code
  (REST/oEmbed/feeds, emoji, Contact Form 7, reCAPTCHA, Akismet, comment form) and writes `public/`.
- `src/` holds our own files copied into `public/`: reservation form script/CSS, `reservations/send.php`
  (PHP mailer), `.htaccess`, `robots.txt`, `sitemap.xml`.
- `public/` is the folder to upload as the document root. Same URLs as WordPress:
  `/`, `/a-la-carte-menu/`, `/set-menus/`, `/reservations/`, `/blog/`, `/category/restaurant/`, the blog post.
  `/christmas-set-menu/` is NOT in here: it is a separate static folder on the server and must be kept.

## Reservation form
The form (on Home, À la Carte, Set Menus, Reservations) posts to `/reservations/send.php`.
Spam protection: hidden honeypot field, minimum 3 s on page, JS token, 8 requests / IP / 10 min.
Every request is emailed and also saved to `<folder above web root>/fc-reservations/YYYY-MM.csv`.
Recipients: `<folder above web root>/fc-reserve-config.php` (not in git), e.g.
`<?php return ['to' => ['sales_fashionistacafe@enzo-leo.com'], 'subject_prefix' => '[Fashionista Café] Reservation'];`

## Rebuild
    python3 site/tools/build.py --requests requests.json   # requests.json optional (Playwright capture)
