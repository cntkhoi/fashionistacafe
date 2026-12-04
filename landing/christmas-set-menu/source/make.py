import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('../tpl2.html').read()
import base64 as _b
LACE=_b.b64encode(open('../../lace/lace.webp','rb').read()).decode();HOLLY=_b.b64encode(open('../../lace/holly.webp','rb').read()).decode()
s=s.replace('__LOGO__',open('../logo.b64').read()).replace('__LOGOFULL__',open('../logofull.b64').read()).replace('__GRAIN__',open('grain.b64').read())
app=open('app.js').read()
# artifact version: google fonts link already in tpl, app inline
open('../christmas-dinner.html','w').write(s.replace('__LACE__','data:image/webp;base64,'+LACE).replace('__HOLLY__','data:image/webp;base64,'+HOLLY).replace('__APP__','<script>'+app.replace('</script','<\\/script')+'</script>'))
# site version
head_old=s[:s.index('<style>')]
fonts=open('fonts.css').read()
head='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#2a070e">
<title>Christmas Dinner | Fashionista Café</title>
<meta name="description" content="Christmas Dinner at Fashionista Café: a six-course menu served throughout December at 22B Phùng Khắc Khoan, Sài Gòn. 2.400.000++ VND per guest.">
<link rel="canonical" href="https://fashionistacafe.com/christmas-set-menu/">
<meta property="og:type" content="website">
<meta property="og:title" content="Christmas Dinner at Fashionista Café">
<meta property="og:description" content="A six-course menu, served throughout December.">
<meta property="og:url" content="https://fashionistacafe.com/christmas-set-menu/">
<meta property="og:image" content="https://fashionistacafe.com/christmas-set-menu/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://fashionistacafe.com/wp-content/uploads/2025/01/cropped-Logo_Fashionista_Cafe_Circle_Light@4x-32x32.png" sizes="32x32">
<link rel="apple-touch-icon" href="https://fashionistacafe.com/wp-content/uploads/2025/01/cropped-Logo_Fashionista_Cafe_Circle_Light@4x-180x180.png">
<link rel="preload" href="fonts/SlGUmQSNjdsmc35JDF1K5GR1SDk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/6xKpdSJbL9-e9LuoeQiDRQR8WOXaOg.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="app.js?v=4" as="script">
<style>
'''+fonts+'\n</style>\n'
body=s.replace('__LACE__','lace.webp?v=1').replace('__HOLLY__','holly.webp?v=1')[s.index('<style>'):].replace('data:image/png;base64,'+open('grain.b64').read(),'grain.png')
body=body.replace('__APP__','<script src="app.js?v=4" defer></script>')
os.makedirs('site',exist_ok=True)
open('site/index.html','w').write(head+'</head>\n<body>\n'.join([''])+body.replace('<style>','<style>',1).replace('</style>','</style>\n</head>\n<body>',1)+'\n</body>\n</html>\n')
import shutil,base64;shutil.copy('app.js','site/app.js');shutil.copy('../../lace/lace.webp','site/lace.webp');shutil.copy('../../lace/holly.webp','site/holly.webp');open('site/grain.png','wb').write(base64.b64decode(open('grain.b64').read()))
print(os.path.getsize('../christmas-dinner.html'),os.path.getsize('site/index.html'))
# classic list-menu variant at /christmas-set-menu/classic/ (shares assets with the main page)
L=open('../tpl_list.html').read().replace('__LOGO__',open('../logo.b64').read()).replace('__LOGOFULL__',open('../logofull.b64').read()).replace('__GRAIN__',open('grain.b64').read())
lb=L[L.index('<style>'):].replace('data:image/png;base64,'+open('grain.b64').read(),'../grain.png').replace('__APP__','<script src="../app.js?v=4" defer></script>')
lh=head.replace('href="fonts/','href="../fonts/').replace('href="app.js?v=4"','href="../app.js?v=4"').replace('url(fonts/','url(../fonts/').replace("url('fonts/","url('../fonts/").replace('url("fonts/','url("../fonts/')
os.makedirs('site/classic',exist_ok=True)
open('site/classic/index.html','w').write(lh+lb.replace('</style>','</style>\n</head>\n<body>',1)+'\n</body>\n</html>\n')
print('classic',os.path.getsize('site/classic/index.html'))
