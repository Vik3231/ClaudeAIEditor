const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const http=require('http');
const root=__dirname;const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return;}r.writeHead(200,{'Content-Type':f.endsWith('.html')?'text/html':'font/woff2'});r.end(d);});}).listen(0);
(async()=>{const [a,b]=process.argv[2].split('-').map(Number);const out=process.argv[3]||'ov';fs.mkdirSync(root+'/'+out,{recursive:true});
 const br=await chromium.launch();const p=await br.newPage({viewport:{width:720,height:1280},deviceScaleFactor:1.5});
 await p.goto(`http://localhost:${srv.address().port}/comp.html`);await p.evaluate(w=>API.setWords(w),JSON.parse(fs.readFileSync(root+'/words.json')));await p.evaluate(()=>document.fonts.ready);
 let prev=null;for(let i=a;i<b;i++){const t=i/30;const key=await p.evaluate(t=>{API.render(t);return document.getElementById('cap').innerHTML;},t);
  const f=`${root}/${out}/${String(i).padStart(5,'0')}.png`;
  if(key===prev&&i>a){fs.copyFileSync(`${root}/${out}/${String(i-1).padStart(5,'0')}.png`,f);continue;}
  await p.screenshot({path:f,omitBackground:true});prev=key;}
 await br.close();srv.close();})();
