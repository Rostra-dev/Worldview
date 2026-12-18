// Local static server for testing: serves site/, and sends index.html for page paths like /tesla.
const http=require('http'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..','site'),port=+process.env.PORT||8788;
const T={'.html':'text/html','.json':'application/json','.js':'text/javascript','.css':'text/css','.jpg':'image/jpeg','.png':'image/png','.svg':'image/svg+xml'};
http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u==='/'||!path.extname(u))u='/index.html';
  const f=path.join(root,path.normalize(u));if(!f.startsWith(root)){r.statusCode=403;return r.end()}
  fs.readFile(f,(e,d)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',T[path.extname(f)]||'application/octet-stream');r.end(d)})}).listen(port,()=>console.log('serving',root,'on',port));
