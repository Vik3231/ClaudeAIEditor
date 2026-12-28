const {chromium}=require('playwright');const fs=require('fs');const http=require('http');const path=require('path');
const root=__dirname;
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return;}
 r.writeHead(200,{'Content-Type':f.endsWith('.html')?'text/html':f.endsWith('.png')?'image/png':f.endsWith('.woff2')?'font/woff2':f.endsWith('.js')?'text/javascript':'image/jpeg'});r.end(d);});}).listen(0);
(async()=>{
 const port=srv.address().port;
 const arg=process.argv[2]; const outdir=process.argv[3]||'out';
 let list; if(arg&&arg.includes(',')) list=arg.split(',').map(Number); else {const [a,b]=(arg||'0-1252').split('-').map(Number);list=[];for(let i=a;i<b;i++)list.push(i/30);}
 const br=await chromium.launch();const p=await br.newPage({viewport:{width:720,height:1282}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CERR',m.text())});
 await p.goto(`http://localhost:${port}/comp.html`);
 await p.evaluate(([s,w])=>{API.build(s);API.setWords(w);},[JSON.parse(fs.readFileSync(root+'/states.json')),JSON.parse(fs.readFileSync(root+'/words.json'))]);
 await p.evaluate(()=>document.fonts.ready);
 fs.mkdirSync(root+'/'+outdir,{recursive:true});
 for(const t of list){const n=Math.min(1252,Math.round(t*30)+1);
  await p.evaluate(async([n,t])=>{await API.setFrame(n,t);API.render(t);},[n,t]);
  await p.screenshot({path:`${root}/${outdir}/${String(Math.round(t*30)).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});}
 await br.close();srv.close();})();
