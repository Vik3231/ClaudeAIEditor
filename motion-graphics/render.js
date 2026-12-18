const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const times=process.argv[2]?process.argv[2].split(',').map(Number):null;
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:1282}});
 await p.goto('file://'+__dirname+'/overlay.html');
 await p.evaluate(w=>window.setWords(w),JSON.parse(fs.readFileSync(__dirname+'/words.json')));
 await p.evaluate(()=>document.fonts.ready);
 const dir=__dirname+(times?'/prev':'/frames');fs.mkdirSync(dir,{recursive:true});
 const list=times||[...Array(Math.ceil(43.14*30)).keys()].map(i=>i/30);
 for(let i=0;i<list.length;i++){await p.evaluate(t=>window.render(t),list[i]);
  await p.screenshot({path:`${dir}/${String(i).padStart(5,'0')}.png`,omitBackground:true});}
 await b.close();})();
