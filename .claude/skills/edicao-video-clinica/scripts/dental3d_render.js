// node r.js cena ss saida t1,t2.. | node r.js cena ss dir a b fps
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [,,c,ss,out,a,b]=process.argv;(async()=>{
const s=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':'text/html'});fs.createReadStream(f).pipe(r)}).listen(0);
const B=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await B.newPage({viewport:{width:1080,height:900}});p.on('console',m=>{if(m.type()=='error')console.log(m.text().slice(0,400))});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${s.address().port}/dental3d.html?c=${c}&ss=${ss}`);await p.waitForFunction('window.pronto',null,{timeout:60000});
const K=+(process.argv[7]||1),O=+(process.argv[8]||0);const T=b?[...Array(b-a)].map((_,i)=>[O+K*(+a+i)/30,String(+a+i).padStart(4,'0')]):a.split(',').map((t,i)=>[+t,'s'+i]);const t0=Date.now();
for(const [t,n] of T){const d=await p.evaluate(t=>{quadro(t);return document.querySelector('canvas').toDataURL('image/jpeg',.96)},t);fs.writeFileSync(`${out}/${c}_${n}.jpg`,Buffer.from(d.split(',')[1],'base64'))}
console.log(c,T.length,'quadros',((Date.now()-t0)/T.length|0)+'ms/q');await B.close();s.close()})()
