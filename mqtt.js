/* Partida en directo fuera de Claude (web y APK), sin cuentas ni servidor propio.
   Cada móvil guarda una copia de la partida y manda sus cambios a los demás a través de un servidor MQTT
   público y gratuito. Todo viaja cifrado con una clave que sale del código. Si se pierde un mensaje, los
   móviles lo notan al comparar resúmenes y se ponen al día solos.
   La conexión MQTT y el cifrado vienen de La Urna, también de Myrmidon Games. */
const SERVIDORES=['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt'];
const U8=new TextEncoder();
function paquete(tipo,...p){const n=p.reduce((s,x)=>s+x.length,0),h=[tipo];let k=n;do{h.push(k%128|(k>=128?128:0));k=Math.floor(k/128)}while(k>0);const o=new Uint8Array(h.length+n);o.set(h);let a=h.length;for(const x of p){o.set(x,a);a+=x.length}return o}
const txt=s=>{const b=U8.encode(s);return Uint8Array.of(b.length>>8,b.length&255,...b)};
function abreMqtt(url,tema,alLlegar,alEstado){
 let ws=null,listo=false,fin=false,int=0,re,oido=0;
 function conecta_(){
  if(fin)return;clearTimeout(re);const s=new WebSocket(url,'mqtt');ws=s;oido=Date.now();s.binaryType='arraybuffer';let buf=new Uint8Array(0);
  s.onopen=()=>s.send(paquete(0x10,txt('MQTT'),Uint8Array.of(4,2,0,30),txt('ronca-'+Math.random().toString(36).slice(2,14))));
  s.onmessage=e=>{
   oido=Date.now();const m=new Uint8Array(e.data),t=new Uint8Array(buf.length+m.length);t.set(buf);t.set(m,buf.length);buf=t;
   for(;;){
    let n=0,a=1,d=0,b=128;while(b&128){if(a>=buf.length||a>4)return;b=buf[a++];n+=(b&127)<<d;d+=7}
    if(buf.length<a+n)return;
    const tipo=buf[0]>>4,q=buf[0]>>1&3,c=buf.slice(a,a+n);buf=buf.slice(a+n);
    if(tipo===2)c[1]===0?s.send(paquete(0x82,Uint8Array.of(0,1),txt(tema),Uint8Array.of(0))):s.close();
    else if(tipo===9){listo=true;int=0;alEstado(true)}
    else if(tipo===3)alLlegar(new TextDecoder().decode(c.subarray(2+(c[0]<<8|c[1])+(q?2:0))));
   }};
  s.onclose=()=>{if(ws!==s)return;listo=false;if(fin)return;int++;alEstado(false);re=setTimeout(conecta_,Math.min(8000,500*2**int))};
  s.onerror=()=>s.close();
 }
 const otra=()=>{const v=ws;ws=null;listo=false;v?.close();conecta_()};
 const ping=setInterval(()=>{if(listo)ws?.send(paquete(0xc0));if(ws&&Date.now()-oido>25000)otra()},10000);
 const despierta=()=>{if(!document.hidden&&(!ws||ws.readyState>1||Date.now()-oido>12000))otra()};
 document.addEventListener('visibilitychange',despierta);addEventListener('online',despierta);conecta_();
 return{listo:()=>listo,manda:m=>{if(listo&&ws?.readyState===1)ws.send(paquete(0x30,txt(tema),U8.encode(m)))},
  cierra(){fin=true;clearInterval(ping);clearTimeout(re);document.removeEventListener('visibilitychange',despierta);removeEventListener('online',despierta);ws?.close()}};
}
async function cifra(cod){
 const base=await crypto.subtle.importKey('raw',U8.encode(cod),'PBKDF2',false,['deriveBits','deriveKey']),p=s=>({name:'PBKDF2',hash:'SHA-256',iterations:150000,salt:U8.encode(s)});
 const k=await crypto.subtle.deriveKey(p('el-pueblo-ronca/clave'),base,{name:'AES-GCM',length:256},false,['encrypt','decrypt']);
 const id=new Uint8Array(await crypto.subtle.deriveBits(p('el-pueblo-ronca/sala'),base,80));
 return{sala:Array.from(id,b=>b.toString(16).padStart(2,'0')).join(''),
  async cierra(t){const iv=crypto.getRandomValues(new Uint8Array(12)),d=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},k,U8.encode(t)));let s='';for(const b of iv)s+=String.fromCharCode(b);for(const b of d)s+=String.fromCharCode(b);return btoa(s)},
  async abre(t){const b=Uint8Array.from(atob(t),c=>c.charCodeAt(0));return new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:b.subarray(0,12)},k,b.subarray(12)))}};
}
/* Misma forma que la base de datos de Claude (doc, collection, onSnapshot), para que el juego no note la diferencia */
function redMqtt(){
 const salas=new Map(),yo_=Math.random().toString(36).slice(2,10),clave=c=>'ronca-sala-'+c;
 function sala(c){
  if(salas.has(c))return salas.get(c);
  const D=new Map(),O=new Set(),s={D,O,sabe:false,link:null,cif:null,cola:Promise.resolve(),ult:0,avisado:false};salas.set(c,s);
  const g=LS.get(clave(c));if(g&&Date.now()-g.t<432e5)g.d.forEach(([p,x])=>D.set(p,x));
  const guarda=()=>LS.set(clave(c),{t:Date.now(),d:[...D]});
  const huella=()=>{let h=5381;for(const x of[...D].map(([p,x])=>p+x.v+x.a).sort())for(let i=0;i<x.length;i++)h=h*33+x.charCodeAt(i)|0;return h};
  s.manda=m=>{s.cola=s.cola.then(async()=>{if(s.cif)s.link?.manda(await s.cif.cierra(JSON.stringify({...m,de:yo_})))}).catch(()=>{})};
  s.todo=()=>{if(D.size&&Date.now()-s.ult>1200){s.ult=Date.now();s.manda({t:'todo',d:[...D]})}};
  const toca=ps=>O.forEach(o=>{if(ps.some(p=>o.p===p||o.col&&p.startsWith(o.p+'/')&&!p.slice(o.p.length+1).includes('/')))o.f()});
  const mete=l=>{const n=[];for(const[p,x]of l){const m=D.get(p);if(typeof p!=='string'||!p.startsWith('partidas/'+c)||typeof x?.v!=='number')continue;if(!m||x.v>m.v||x.v===m.v&&x.a>m.a){D.set(p,x);n.push(p)}}if(n.length){guarda();toca(n)}};
  s.pon=(p,d)=>{if(!p.includes('/gente/')&&!D.has(p))s.sabe=true;const x={v:(D.get(p)?.v||0)+1,a:yo_,d};D.set(p,x);guarda();setTimeout(()=>toca([p]));s.manda({t:'uno',d:[[p,x]]})};
  s.lista=(async()=>{
   s.cif=await cifra(c);if(s.fin)return;
   s.link=abreMqtt(SERVIDORES[AB.indexOf(c[0])%SERVIDORES.length],'ronca/1/'+s.cif.sala,async t=>{
    let m;try{m=JSON.parse(await s.cif.abre(t))}catch{return}if(m.de===yo_)return;
    if(m.t==='hola')setTimeout(s.todo,Math.random()*500);
    if(m.t==='uno'||m.t==='todo'){if(m.t==='todo'){s.sabe=true;s.ult=Math.max(s.ult,Date.now()-900)}mete(m.d)}
    if(m.t==='pulso'&&m.h!==huella())setTimeout(s.todo,Math.random()*700);
   },on=>{if(on){s.manda({t:'hola'});s.todo();s.avisado=false}else if(!s.avisado&&s.link){s.avisado=true;toast('Sin conexión. Reintentando…')}});
   s.pulso=setInterval(()=>s.manda({t:'pulso',h:huella()}),5000+Math.random()*2000);
  })();
  return s;
 }
 const cod=p=>p.split('/')[1],vivo=(s,p)=>s.D.get(p)?.d,copia_=x=>JSON.parse(JSON.stringify(x));
 const ds=(s,p)=>({id:p.split('/').pop(),exists:!!vivo(s,p),data:()=>vivo(s,p)||undefined,metadata:{fromCache:false}});
 const qs=(s,p)=>{const docs=[...s.D.keys()].filter(k=>k.startsWith(p+'/')&&!k.slice(p.length+1).includes('/')&&vivo(s,k)).map(k=>ds(s,k));return{docs,size:docs.length,metadata:{fromCache:false}}};
 const sabe=async s=>{await s.lista;for(let i=0;i<40&&!s.sabe;i++){if(i&&i%8===0)s.manda({t:'hola'});await espera(200)}};
 const sub=(p,col,f)=>{const s=sala(cod(p)),o={p,col,f:()=>s.O.has(o)&&f(col?qs(s,p):ds(s,p))};s.O.add(o);setTimeout(o.f);return()=>s.O.delete(o)};
 return{
  async conectada(c){const s=sala(c);await s.lista;for(let i=0;i<40;i++){if(s.link?.listo())return;await espera(200)}throw{code:'unavailable'}},
  cierra(){for(const s of salas.values())setTimeout(()=>{s.fin=true;clearInterval(s.pulso);s.link?.cierra()},700);salas.clear()},
  doc:p=>({get:async()=>{const s=sala(cod(p));if(!vivo(s,p))await sabe(s);return ds(s,p)},set:async d=>sala(cod(p)).pon(p,copia_(d)),
   update:async d=>{const s=sala(cod(p)),x=vivo(s,p);if(!x)throw{code:'unavailable'};s.pon(p,{...x,...copia_(d)})},delete:async()=>sala(cod(p)).pon(p,null),onSnapshot:f=>sub(p,false,f)}),
  collection:p=>({get:async()=>{const s=sala(cod(p));await sabe(s);return qs(s,p)},onSnapshot:f=>sub(p,true,f)})};
}
