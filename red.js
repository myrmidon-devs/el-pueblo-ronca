/* Conexión en directo. Cada partida es un documento "partidas/CODIGO" y cada persona uno en "partidas/CODIGO/gente/ID". */
const RED={db:undefined,modo:'',g:null,gente:[],un:[],vista:0};
const espera=ms=>new Promise(r=>setTimeout(r,ms));
async function abreRed(){
 if(RED.modo==='falsa')return RED.db;
 if(!window.claude?.use)return RED.db||(RED.db=redMqtt());
 if(!RED.db)RED.db=await Promise.race([Promise.resolve(window.claude?.use?.('db')).catch(()=>null),espera(12000)])||null;
 return RED.db;
}
const docP=c=>RED.db.doc('partidas/'+c),colG=c=>RED.db.collection('partidas/'+c+'/gente');
const orden=q=>q.docs.map(d=>({id:d.id,...d.data()})).sort((a,b)=>a.at-b.at||(a.id<b.id?-1:1));
function escucha(c,alCambiar,alFallar){
 suelta();let a=0,b=0;const ya=()=>{if(a&&b)alCambiar()};
 RED.un=[docP(c).onSnapshot(s=>{if(!s.exists&&s.metadata.fromCache)return;RED.g=s.exists?s.data():null;a=1;ya()},alFallar),
  colG(c).onSnapshot(q=>{if(q.metadata.fromCache&&!q.size)return;RED.gente=orden(q);b=1;ya()},alFallar)];
}
function suelta(){RED.un.forEach(f=>f());RED.un=[];RED.g=null;RED.gente=[]}
/* Escrituras del estado público, de una en una y quedándose con la última */
let _pend=null,_ult='',_esc=false;
async function publica(c,pub){
 const j=JSON.stringify(pub);if(j===_ult)return;_ult=j;_pend=[c,pub];if(_esc)return;_esc=true;
 while(_pend){const[k,p]=_pend;_pend=null;try{await docP(k).update({pub:p})}catch(e){_ult='';toast('Sin conexión: los demás no ven el último cambio')}}
 _esc=false;
}
/* Base de datos de mentira, en memoria, para el modo desarrollador */
function redFalsa(){
 const D=new Map(),O=new Set(),avisa=p=>setTimeout(()=>O.forEach(o=>{if(o.p===p||o.col&&p.startsWith(o.p+'/')&&!p.slice(o.p.length+1).includes('/'))o.f()}));
 const ds=p=>({id:p.split('/').pop(),exists:D.has(p),data:()=>D.get(p),metadata:{fromCache:false}});
 const qs=p=>{const docs=[...D.keys()].filter(k=>k.startsWith(p+'/')&&!k.slice(p.length+1).includes('/')).map(ds);return{docs,size:docs.length,metadata:{fromCache:false}}};
 const sub=(p,col,f)=>{const o={p,col,f:()=>O.has(o)&&f(col?qs(p):ds(p))};O.add(o);setTimeout(o.f);return()=>O.delete(o)};
 return{doc:p=>({get:async()=>ds(p),set:async d=>{D.set(p,JSON.parse(JSON.stringify(d)));avisa(p)},update:async d=>{D.set(p,{...D.get(p),...JSON.parse(JSON.stringify(d))});avisa(p)},delete:async()=>{D.delete(p);avisa(p)},onSnapshot:f=>sub(p,false,f)}),
  collection:p=>({get:async()=>qs(p),onSnapshot:f=>sub(p,true,f)})};
}
