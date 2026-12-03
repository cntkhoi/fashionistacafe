const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for (const v of ['burgundyglow','burgundy']) for (const nm of ['one','one_names']) for (const bl of [0,1]){
 const f=`${nm}_${v}${bl?'_bleed':''}.html`, w=bl?154:148, h=bl?216:210;
 const out=`fc-christmas-cocktails_A5_${nm==='one'?'onepage':'onepage_names'}_${v}${bl?'_bleed3mm':''}`;
 const p=await b.newPage({viewport:{width:Math.round(w/25.4*96),height:Math.round(h/25.4*96)},deviceScaleFactor:300/96});
 await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
 if(!bl) await p.screenshot({path:out+'.png'});
 await p.close()}
await b.close()})();
