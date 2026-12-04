# Christmas set menu landing page (fashionistacafe.com/christmas-set-menu/)
Static page, served as a plain folder in the WordPress document root (WP rewrite rules skip existing directories, so the WP site is untouched).
Build: in a folder with `npm i three@0.160.0 esbuild@0.21.5`, put src/ and make.py, run
`npx esbuild src/main.js --bundle --minify --format=iife --target=es2019 --outfile=app.js && python3 make.py`
(make.py reads ../tpl2.html, ../logo.b64, ../logofull.b64, grain.b64, fonts.css; adjust paths). Output: site/ (index.html, app.js, fonts/, og.jpg).
