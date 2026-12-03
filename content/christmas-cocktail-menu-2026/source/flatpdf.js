// Flatten photo/background/line layers into one raster so every PDF viewer (incl. Apple Preview/iOS) shows identical colours; text stays vector.
const {chromium}=require('playwright');const fs=require('fs');
const jobs=[['menu','fc-christmas-cocktails_A5'],['menu_names','fc-christmas-cocktails_A5_names'],['menu_red','fc-christmas-cocktails_A5_red'],['menu_names_red','fc-christmas-cocktails_A5_names_red'],['menu_burgundy','fc-christmas-cocktails_A5_burgundy'],['menu_names_burgundy','fc-christmas-cocktails_A5_names_burgundy']];
(async()=>{const b=await chromium.launch();
for(const [base,out] of jobs) for(const bleed of [0,1]){
 const f=base+(bleed?'_bleed':'')+'.html', w=bleed?154:148, h=bleed?216:210, o=out+(bleed?'_bleed3mm':'');
 let p=await b.newPage({viewport:{width:Math.round(w/25.4*96),height:Math.round(h/25.4*96)},deviceScaleFactor:300/96});
 await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
 await p.addStyleTag({content:'.frame,.logo,.title,.promo,.price,.tag,.item,.foot{visibility:hidden!important}'});
 const art='art_'+base+(bleed?'_bleed':'')+'.png'; await p.screenshot({path:art}); await p.close();
 let html=fs.readFileSync(f,'utf8').replace('</style>','.bg,.gb,.gc,#back{display:none!important}.art{position:absolute;left:0;top:0;width:100%;height:100%}</style>').replace('<body>','<body><img class="art" src="'+art+'">');
 const ff=f.replace('.html','_flat.html'); fs.writeFileSync(ff,html);
 p=await b.newPage({viewport:{width:Math.round(w/25.4*96),height:Math.round(h/25.4*96)}});
 await p.goto('file://'+process.cwd()+'/'+ff);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
 await p.pdf({path:o+'.pdf',width:w+'mm',height:h+'mm',printBackground:true,preferCSSPageSize:true});await p.close();console.log(o)}
await b.close()})();
