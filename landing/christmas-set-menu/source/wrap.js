const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const path of ['/','/classic/'])for(const w of [320,360,375,390,414,430,768,1024,1440]){const p=await b.newPage({viewport:{width:w,height:800},deviceScaleFactor:1});await p.goto('http://localhost:8765'+path);await p.waitForTimeout(1200);
const r=await p.evaluate(()=>{const out=[];const FW=/^(a|an|the|to|of|and|or|for|in|on|at|by|with|is|our|your|we|you|&)$/i;
document.querySelectorAll('p,h1,h2,h3,li,a.btn,.when,.k1,.k2').forEach(el=>{if(!el.offsetParent&&getComputedStyle(el).position!=='fixed')return;const tw=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);const words=[];let n;while(n=tw.nextNode()){const re=/\S+/g;let m;while(m=re.exec(n.data)){const rg=document.createRange();rg.setStart(n,m.index);rg.setEnd(n,m.index+m[0].length);const rr=rg.getClientRects()[0];if(rr)words.push([m[0],Math.round(rr.top)])}}
if(words.length<3)return;const lines=[];words.forEach(([t,y])=>{const L=lines[lines.length-1];if(L&&Math.abs(L.y-y)<4)L.w.push(t);else lines.push({y,w:[t]})});if(lines.length<2)return;
const iss=[];if(lines[lines.length-1].w.length==1)iss.push('orphan "'+lines[lines.length-1].w[0]+'"');lines.slice(0,-1).forEach(l=>{const last=l.w[l.w.length-1];if(FW.test(last))iss.push('line ends "'+last+'"')});
if(iss.length)out.push(el.tagName+'.'+el.className+': '+iss.join(', ')+' | '+lines.map(l=>l.w.join(' ')).join(' / '))});return out});
if(r.length)console.log(path,w,'\n  '+r.join('\n  '));await p.close()}await b.close()})();
