const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const http=require('http');
const root=__dirname;const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return;}r.writeHead(200,{'Content-Type':f.endsWith('.html')?'text/html':'font/woff2'});r.end(d);});}).listen(0);
(async()=>{const v=process.argv[2];const arg=process.argv[3];const out=process.argv[4];fs.mkdirSync(root+'/'+out,{recursive:true});
 let list;if(arg.includes(','))list=arg.split(',').map(x=>Math.round(+x*25));else{const [a,b]=arg.split('-').map(Number);list=[];for(let i=a;i<b;i++)list.push(i);}
 const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
 await p.goto(`http://localhost:${srv.address().port}/comp.html?v=${v}&state=${encodeURIComponent(process.env.STATE||'Pennsylvania')}`);await p.evaluate(w=>API.setWords(w),JSON.parse(fs.readFileSync(root+'/words.json')));await p.evaluate(()=>document.fonts.ready);
 let prev=null,pf=null;for(const i of list){const key=await p.evaluate(t=>API.render(t),i/25);const f=`${root}/${out}/${String(i).padStart(5,'0')}.png`;
  if(key===prev&&pf){fs.copyFileSync(pf,f);}else{await p.screenshot({path:f,omitBackground:true});}prev=key;pf=f;}
 await br.close();srv.close();})();
