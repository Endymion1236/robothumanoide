// Planche de contrôle de Câlin v2 : rend calin_v2.glb avec three.js (comme la tablette)
// et assemble sortie/calin_v2_poses.png. Usage :
//   THREE_DIR=<dossier du paquet three 0.170> node planche_calin_v2.js
// (Playwright et Chromium doivent être installés.)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const http=require('http');
const ICI=__dirname, THREE_DIR=process.env.THREE_DIR;
const srv=http.createServer((q,s)=>{let u=decodeURIComponent(q.url.split('?')[0]);
  const f=u.startsWith('/three/')?path.join(THREE_DIR,u.slice(7)):path.join(ICI,u);
  fs.readFile(f,(e,b)=>{if(e){s.writeHead(404);s.end();return}
    s.writeHead(200,{'Content-Type':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream'});s.end(b)})});
const TUILES=[
 ['Animations',[['repos',{anim:'repos',t:0.3}],['écoute',{anim:'ecoute'}],['réflexion',{anim:'reflexion'}],['parle (voix)',{anim:'parle',t:0.4,bouche:1}],
   ['joie',{anim:'joie'}],['rire',{anim:'rire',t:0.3}],['étonné',{anim:'etonne'}],['désolé',{anim:'desole',t:0.6}],
   ['clin',{anim:'clin'}],['boude',{anim:'boude'}],['content de lui',{anim:'content_de_lui'}],['dodo',{anim:'dodo'}]]],
 ['Formes du visage à 1 (vue rapprochée, sur l’animation repos)',[['neutre',{haut:0.47,dist:1.0,}],['bouche',{haut:0.47,dist:1.0,formes:{bouche:1}}],['bouche_O',{haut:0.47,dist:1.0,formes:{bouche_O:1}}],['bouche_M',{haut:0.47,dist:1.0,formes:{bouche_M:1}}],
   ['sourire',{haut:0.47,dist:1.0,formes:{sourire:1}}],['triste',{haut:0.47,dist:1.0,formes:{triste:1}}],['sourcils_haut',{haut:0.47,dist:1.0,formes:{sourcils_haut:1}}],['sourcils_bas',{haut:0.47,dist:1.0,formes:{sourcils_bas:1}}],
   ['sourcils_triste',{haut:0.47,dist:1.0,formes:{sourcils_triste:1}}],['naseaux',{haut:0.47,dist:1.0,formes:{naseaux:1}}],['bouche+sourire+sourcils_haut',{haut:0.47,dist:1.0,formes:{bouche:1,sourire:1,sourcils_haut:1}}],
   ['« o » : bouche 0,5 + bouche_O',{haut:0.47,dist:1.0,formes:{bouche:0.5,bouche_O:1}}]]],
 ['Regard (os oeil.G / oeil.D) et paupières, vue rapprochée',[['droite 30°',{haut:0.58,dist:0.75,regard:[30,0]}],['gauche 30°',{haut:0.58,dist:0.75,regard:[-30,0]}],['haut 20°',{haut:0.58,dist:0.75,regard:[0,20]}],['bas 20°',{haut:0.58,dist:0.75,regard:[0,-20]}],
   ['coin 30° / 20°',{haut:0.58,dist:0.75,regard:[30,20]}],['bas + paupières mi-closes',{haut:0.58,dist:0.75,anim:'content_de_lui',regard:[0,-20]}],['dodo + regard à droite',{haut:0.58,dist:0.75,anim:'dodo',regard:[30,0]}],
   ['clin (œil fermé)',{anim:'clin',t:0.45,haut:0.58,dist:0.75}],['profil',{anim:'repos',t:0.3,angle:1.3}],['trois quarts',{anim:'repos',t:0.3,angle:0.6}]]]];
(async()=>{await new Promise(r=>srv.listen(8766,r));
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:2000,height:1400}});
 p.on('pageerror',e=>console.log('erreur',e.message));
 await p.goto('http://127.0.0.1:8766/planche_calin_v2.html');await p.waitForFunction(()=>window.pret,null,{timeout:120000});
 const info=JSON.parse(await p.evaluate(()=>window.pret));console.log(JSON.stringify(info));
 const rangs=[];for(const [titre,l] of TUILES){const im=[];for(const [nom,o] of l)im.push([nom,await p.evaluate(o=>window.tuile(o),o)]);rangs.push([titre,im])}
 const tab=await p.evaluate(()=>window.tuile({tablette:true}));
 const png=await p.evaluate(async([rangs,tab,info])=>{const T=240,C=5,cv=document.createElement('canvas');
   const lignes=rangs.reduce((n,[,im])=>n+Math.ceil(im.length/C),0);cv.width=C*T;cv.height=60+rangs.length*30+lignes*(T+22)+380;
   const x=cv.getContext('2d');x.fillStyle='#fffdf8';x.fillRect(0,0,cv.width,cv.height);x.fillStyle='#333';
   x.font='bold 24px sans-serif';x.fillText('Câlin v2 (prototype) : '+info.triangles+' triangles, '+info.animations.length+' animations',10,34);
   const charge=u=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=u});let y=60;
   for(const [titre,im] of rangs){x.font='bold 20px sans-serif';x.fillText(titre,10,y+20);y+=30;
     for(let k=0;k<im.length;k++){const [nom,u]=im[k],cx=(k%C)*T,cy=y+Math.floor(k/C)*(T+22);x.drawImage(await charge(u),cx,cy,T,T);
       x.font='14px sans-serif';x.fillText(nom,cx+6,cy+T+16)}
     y+=Math.ceil(im.length/C)*(T+22)}
   x.font='bold 20px sans-serif';x.fillText('Vue « camera_tablette » (16/10)',10,y+20);x.drawImage(await charge(tab),10,y+30,480,300);
   return cv.toDataURL('image/png')},[rangs,tab,info]);
 fs.mkdirSync(path.join(ICI,'sortie'),{recursive:true});
 fs.writeFileSync(path.join(ICI,'sortie','calin_v2_poses.png'),Buffer.from(png.split(',')[1],'base64'));
 await b.close();srv.close();})();
