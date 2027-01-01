/* ---------- Estado ---------- */
const PUEBLOS=['Villarronca de Abajo','Bostezo de Arriba','Siesta del Monte','Valdechucho','Legaña Alta','Cabezada del Río','Sopor de la Vega','Villapijama','Almohada del Campo','Modorra la Real'];
const WEB='https://myrmidongames.es/el-pueblo-ronca/';
const $=i=>document.getElementById(i),app=$('app');
const LS={get(k){try{return JSON.parse(localStorage.getItem(k))}catch{return null}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}};
const NUEVO={v:'home',names:[],cfg:null,mode:'uno',narr:'',msg:'',join:null,seat:null,open:false,pass:0,G:null,H:[],net:null,quiero:null,nombre:'',pueblo:'',ronda:0,caras:{},paso:'',noventa:0,ab:{}};
let S,capa=null,MT=null,tRep=0;
const VELS=[[.5,'Tranquila'],[1,'Normal'],[2.5,'Rápida'],[6,'Turbo']],DEV={on:false,n:14,vel:1,pausa:false,id:0,antes:null};
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const G=()=>S.G,P=i=>S.G.pl[i],nom=i=>esc(P(i).name),vivos=()=>G().pl.map((p,i)=>i).filter(i=>P(i).alive),de=r=>vivos().filter(i=>P(i).role===r),esMalo=i=>!!R[P(i).role].malo;
const lista=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' y '+a[a.length-1];
const yo=()=>S.net&&RED.gente.find(p=>p.id===S.net.pid),soyNarr=()=>!!(S.net&&RED.g&&RED.g.narr===S.net.pid),nomId=id=>RED.g.nombres?.[id]||RED.gente.find(p=>p.id===id)?.name||'Alguien',avId=(id,m)=>av(RED.g.avs?.[id]??RED.gente.find(p=>p.id===id)?.a??0,m);
/* Aspecto de cada jugador con un solo teléfono: se le asigna uno libre al apuntarse y luego lo puede cambiar */
const caras=()=>{
 if(S.mode!=='uno')return S.names.map((_,i)=>i);
 const c=S.caras||(S.caras={}),u=new Set();
 S.names.forEach(n=>{if(c[n]!=null&&u.has(c[n]))delete c[n];if(c[n]!=null)u.add(c[n])});
 return S.names.map(n=>{if(c[n]==null){let k=0;while(u.has(k)&&k<NV-1)k++;c[n]=k;u.add(k)}return c[n]});
};
const cuantos=()=>S.v==='sala'?RED.gente.length-(RED.g?.narr?1:0):S.names.length;
const cfg=()=>S.cfg||recom(Math.max(MIN,Math.min(MAX,cuantos())));
const calma=matchMedia('(prefers-reduced-motion:reduce)').matches;
function toast(t){$('aviso').innerHTML=`<p>${esc(t)}</p>`;clearTimeout(toast.t);toast.t=setTimeout(()=>$('aviso').innerHTML='',3500)}
/* Bromas: la misma semilla en todos los móviles de la partida */
const semilla=()=>S.G&&!S.G.net?S.G.seed:(S.net?.code||'')+S.ronda;
const lugar=()=>(S.net?RED.g?.pueblo:S.pueblo)||'el pueblo';
const br=(tema,n=0,v={})=>broma(tema,n,semilla(),{P:lugar(),...v});
const brYo=(tema,n=0,v={})=>broma(tema,n,semilla()+S.net.pid,{P:lugar(),...v});
/* Prepara lo que se cuenta cuando alguien cae: a) la noticia, sin decir quién era; b) con la carta ya a la vista */
function cuenta(g,dia){
 g.rev=!g.news.length;g.k=g.k||{};const N=i=>g.pl[i].name,a=[],b=[],va=t=>g.k[t]=(g.k[t]??-1)+1;
 if(dia)a.push(br(g.news.length?'amanece':'amanecebien',g.noche));
 if(!g.news.length)a.push(dia?br('nadie',g.noche):br('noecha',g.noche));
 g.news.forEach(x=>{const n=va(x.por),rr=g.pl[x.i].role,otro=x.por==='pena'?N(g.love.find(y=>y!==x.i)):'';
  a.push(br(x.por,n,{N:N(x.i),O:otro}));
  b.push(`${N(x.i)} era ${rolG(x.i).n}. `+br(x.por==='voto'&&n%2===0?(R[rr].malo?'era_bien':'era_mal'):'era_'+rr,va('era')))});
 if(g.news.length){a.push(g.news.length>1?br('pidenvarios',va('pv')):br('pide',va('pide'),{N:N(g.news[0].i)}));b.push(br(g.tiros.length?'quedatiro':g.luego==='noche'?'adormir':'aldia',g.noche))}
 g.txt={a:a.join(' '),b:b.join(' ')};
}
const DIA=['news','alcalde','debate','voto','tiro','heredero','fin'];
function pinta_(arriba){
 const f=S.v==='game'?G().fase:S.v==='mesa'?RED.g?.pub?.fase:'';
 document.body.className=(DIA.includes(f)||S.v==='album'&&S.sol?'dia ':'')+(['home','cuento'].includes(S.v)?'portada':'');
 app.innerHTML=V[S.v]();if(arriba){app.querySelector('main')?.classList.add('in');scrollTo(0,0)}
 pintaCapa();pintaDev();
 if(S.net&&S.G&&S.G.net)publica(S.net.code,pubDe(S.G));
 if(!DEV.on)LS.set('ronca2',S);tic();
}
/* Elegir personaje: solo el aspecto; el papel siempre sale del sobre */
function elector(){
 const red=capa.elige==='red',l=red?RED.gente:caras().map((a,i)=>({a,id:i,name:S.names[i]})),mi=red?S.net.pid:capa.elige,a=l.find(p=>p.id===mi)?.a??0;
 return`<div class="full elector"><h2>${red?'¿Quién eres en el pueblo?':'¿Quién es '+esc(S.names[mi])+'?'}</h2><div class="yoSoy">${vecino(a)}<div><h3>${VECINOS[a]}</h3><p>Es solo tu aspecto. Tu papel saldrá del sobre, al azar.</p></div></div>
 <div class="trajes">${VECINOS.map((n,i)=>{const o=l.find(p=>p.a===i&&p.id!==mi);return btn('ponme',`${av(i)}<span>${o?esc(o.name):n}</span>`,'vec'+(i===a?' on':''),`data-i="${i}" aria-pressed="${i===a}" ${o?'disabled':''}`)}).join('')}</div><div class="bar">${btn('nocapa','Listo','b go')}</div></div>`;
}
function pintaCapa(){const y=capa?.elige!=null&&$('capa').firstChild?.scrollTop;$('capa').innerHTML=!capa?'':capa.elige!=null?elector():capa.r?`<div class="full"><div class="${capa.v?'':'voltea'}">${carta(capa.r,capa.quien,capa.el)}</div><div class="bar">${capa.ens?btn(capa.acc,capa.b,'b go')+btn(verTexto?'verfoto':'verrol',verTexto?'Volver a la foto':'Ver qué hace','plano'):barraCarta(capa.acc||'nocapa',capa.b||'Esconder',capa.el)}</div></div>`:`<div class="full"><h2 style="text-align:center">${capa.t}</h2><p style="text-align:center">${capa.p}</p>${capa.x}${btn('nocapa','Me quedo','plano')}</div>`;if(y)$('capa').firstChild.scrollTop=y}
function muta(fn){S.H.push(JSON.stringify(S.G));if(S.H.length>40)S.H.shift();fn(S.G);pinta_(true)}
function empezar(pl,net){
 S.G={pl,net:!!net,seed:azar(1e9),k:{},rev:true,txt:null,noche:0,fase:'',N:null,love:null,caldo:true,chupito:true,guard:null,yayo:false,alc:null,alcHecho:false,news:[],tiros:[],luego:'',votos:{},t:null,fin:null,_d:0};
 S.H=[];S.v='game';noche(S.G);pinta_(true);
}
/* Lo que ven los demás: nunca incluye nada secreto de la noche */
function pubDe(g){const t=g.t,c=['debate','voto'].includes(g.fase);const id=i=>g.pl[i].id;return{voto:g.fase==='voto'&&g.net?{k:claveVoto(g),c:g.cand?g.cand.map(id):null,ya:papeletas(g).map(x=>id(x.de))}:null,papeletas:g.papeletas?g.papeletas.map(x=>({de:id(x.de),a:id(x.a)})):null,luego:g.luego,fase:g.fase==='tiro'?'news':g.fase,noche:g.noche,muertos:g.pl.filter(p=>!p.alive).map(p=>({id:p.id,r:p.role})),rev:g.rev!==false,txt:g.txt||null,news:g.news.map(x=>({id:g.pl[x.i].id,por:x.por})),alc:g.alc==null?null:g.pl[g.alc].id,fin:g.fin,love:g.fase==='fin'&&g.love?g.love.map(i=>g.pl[i].id):null,t:c?{left:Math.round(t.left),run:!!t.end,k:t.k||0}:null}}

/* ---------- Partida en directo ---------- */
function fallo(e){return e&&e.code==='invalid_argument'?'Tu cuenta puede mirar, pero no jugar. Quien creó el juego tiene que invitarte con permiso de edición.':'No se ha podido conectar. Prueba otra vez en un momento.'}
async function entrar(code,name){
 S.msg='';S.ocupado=true;pinta_();
 const db=await abreRed();
 if(!db){S.ocupado=false;S.msg='sinred';return pinta_()}
 try{
  const pid=S.net?.code===code?S.net.pid:'p'+azar(4294967295).toString(36)+azar(4294967295).toString(36);
  if(!code){
   limpia();
   do code=Array.from({length:5},()=>AB[8+azar(24)]).join('');while(!db.conectada&&(await docP(code).get()).exists);
   await db.conectada?.(code);
   await docP(code).set({estado:'sala',narr:null,ronda:0,t:Date.now(),cartas:{},pueblo:S.pueblo,pub:{fase:''}});
  }else{
   const d=await docP(code).get();
   if(!d.exists){if(db.conectada)await db.conectada(code);db.cierra?.();S.ocupado=false;S.v='home';S.msg='No hay ninguna partida con ese código. Repásalo.';return pinta_(true)}
  }
  if(db.conectada)await espera(300);
  const gente=orden(await colG(code).get()),mio=gente.find(p=>p.id===pid);
  if(gente.some(p=>p.id!==pid&&p.name.toLowerCase()===name.toLowerCase())){S.ocupado=false;S.msg=`Ya hay alguien que se llama ${name}. Ponte un mote.`;return pinta_()}
  if(gente.length>MAX&&!mio){S.ocupado=false;S.msg='El pueblo está lleno: ya sois 19.';return pinta_()}
  const a=libre(gente,pid);
  await docP(code+'/gente/'+pid).set({name,at:mio?.at||Date.now(),a:mio?.a??a,visto:mio?.visto||0});
  S.net={code,pid,name};S.nombre=name;S.ronda=0;S.G=null;S.cfg=null;S.v='sala';S.ocupado=false;if(!mio)capa={elige:'red'};conecta();
 }catch(e){S.ocupado=false;S.msg=fallo(e);db.cierra?.();pinta_()}
}
const libre=(l,pid)=>{const f=VECINOS.map((_,i)=>i).filter(i=>!l.some(p=>p.id!==pid&&p.a===i));return f[azar(f.length)]??0};
async function limpia(){if(RED.db.conectada)return;try{const q=await RED.db.collection('partidas').where('t','<',Date.now()-2592e5).limit(10).get();for(const d of q.docs){for(const p of(await colG(d.id).get()).docs)await docP(d.id+'/gente/'+p.id).delete();await docP(d.id).delete()}}catch{}}
const vistos=new Set();
function conecta(){
 vistos.clear();let t=setTimeout(()=>toast('Tarda en conectar. Revisa la cobertura.'),10000);
 escucha(S.net.code,()=>{clearTimeout(t);evalua()},e=>{clearTimeout(t);toast(fallo(e))});
}
const ENRED=['sala','reparto','sobre','mesa','espera','game','cargando'];
function evalua(){
 if(!S.net||!ENRED.includes(S.v))return;const g=RED.g,antes=S.v+S.ronda+(g?.pub?.fase||'')+(g?.pub?.rev===false?1:'');
 if(!g||!yo()){if(RED.db.conectada&&!g){if(!evalua.t)evalua.t=setTimeout(()=>{evalua.t=0;if(S.net&&!RED.g){RED.g=null;evalua.ya=1;evalua();evalua.ya=0}},9000);if(!evalua.ya)return}const m=g?'Has salido de la partida.':'Esa partida ya no existe.';suelta();RED.db.cierra?.();S.net=null;S.G=null;S.v='home';S.msg=m;return pinta_(true)}
 if(g.estado==='sala'){S.v='sala';S.G=null;S.H=[];const m=yo();if(RED.gente.some(p=>p.id<m.id&&p.a===m.a)&&evalua.a!==m.a+m.id){evalua.a=m.a+m.id;toast('Ese personaje ya lo tiene otra persona. Te ha tocado otro.');envia(docP(S.net.code+'/gente/'+m.id).update({a:libre(RED.gente,m.id)}))}}
 else if(capa?.elige)capa=null;
 if(g.estado==='sala');
 else{
  if(S.ronda!==g.ronda){S.ronda=g.ronda;S.G=null;S.H=[];S.open=false;S.paso=g.cartas[S.net.pid]||soyNarr()?'reparto':'mesa';if(S.paso==='reparto')trasReparto(()=>{S.paso='sobre';evalua()})}
  if(S.paso==='reparto'){if(S.v==='reparto')return;S.v='reparto'}
  else if(soyNarr())S.v=S.G?'game':'espera';
  else{
   S.v=S.paso==='sobre'?'sobre':'mesa';
   const p=g.pub,k=p.noche+p.fase+p.t?.k;if(p.t&&MT?.k!==k)MT={k,left:p.t.left,end:p.t.run?Date.now()+p.t.left*1000:0};if(!p.t)MT=null;
  }
 }
 if(capa?.ens&&g.pub?.rev!==false)capa=null;
 if(S.v==='game'&&antes.startsWith('game')){if(S.G.fase==='news'&&!S.G.rev){const k=RED.gente.filter(p=>p.ens===S.ronda).map(p=>p.id).join();if(evalua.e!==k){evalua.e=k;pinta_()}}if(S.G.fase==='voto'){const k=JSON.stringify(papeletas(S.G));if(evalua.v!==k){evalua.v=k;pinta_()}}return}
 if(S.v==='sobre'&&antes.startsWith('sobre'))return;
 pinta_(antes!==S.v+S.ronda+(g.pub?.fase||'')+(g.pub?.rev===false?1:''));
 if(S.v==='sala')RED.gente.forEach(p=>vistos.add(p.id));
}
const trasReparto=fn=>{clearTimeout(tRep);tRep=setTimeout(fn,calma?600:3600/(DEV.on?DEV.vel:1))};
const envia=p=>p.catch(e=>toast(fallo(e)));
function repartirRed(){
 const j=RED.gente.filter(p=>p.id!==RED.g.narr),d=mezclar(baraja(j.length,cfg()),azar(4294967295)),c={},n={},a={};
 j.forEach((p,i)=>c[p.id]=d[i]);RED.gente.forEach(p=>{n[p.id]=p.name;a[p.id]=p.a});
 return envia(docP(S.net.code).set({...RED.g,estado:'juego',ronda:RED.g.ronda+1,t:Date.now(),cartas:c,nombres:n,avs:a,orden:j.map(p=>p.id),pub:{fase:'cartas'}}));
}

/* ---------- Piezas ---------- */
const btn=(a,t,c='b',x='')=>`<button data-a="${a}" class="${c}" ${x}>${t}</button>`;
const lee=t=>`<div class="say"><small>Lee en voz alta</small>${t}</div>`,dice=t=>`<div class="say">${t}</div>`,nota=t=>`<p class="nota">${t}</p>`;
const hero=(r,t,s='')=>`<div class="hero">${busto(r)}<div class="madera"><h2 style="font-size:27px">${t}</h2>${s?`<p>${s}</p>`:''}</div></div>`;
const madera=(t,s='')=>`<div class="madera"><h2>${t}</h2>${s?`<p>${s}</p>`:''}</div>`;
const mortal=['lobos','albino','chupito','tiro'];
const picks=(k,ids,no=[])=>`<div class="picks">${ids.map(i=>btn('pick',`${av(P(i).av)}${G().love?.includes(i)?CORAZON:''}<span>${nom(i)}</span>`,'vec'+(elegido(k,i)?' on'+(mortal.includes(k)?' x':''):''),`data-k="${k}" data-i="${i}" aria-pressed="${elegido(k,i)}" ${no.includes(i)?'disabled':''}`)).join('')}</div>`;
const elegido=(k,i)=>{const x=G().fase==='noche'?G().N.sel[k]:G().sel;return Array.isArray(x)?x.includes(i):x===i};
/* Si un papel se repite, cada uno tiene su mote, su dibujo y su chiste */
/* La misma carta, contada a otra persona */
const EL={lobo:['Cada noche se despierta con los demás chuchos y eligen a quién zamparse.','Con los chuchos. Ganan cuando el pueblo ya no puede con ellos.','De día disimula. Hay que echarlo votando.'],
 albino:['Caza con los chuchos y, una noche sí y otra no, puede zamparse a uno de ellos.','Con nadie. Gana solo si es el último en pie.','Es peligroso para todo el mundo, chuchos incluidos.'],
 cazurro:['Nada. No tiene poderes: duerme, opina y vota.','Con el pueblo. Ganan cuando no queda ningún chucho.','Es de fiar.'],
 cotilla:['Cada noche espía la carta de una persona.','Con el pueblo. Ganan cuando no queda ningún chucho.','Si los chuchos se enteran, irán a por ella.'],
 mistica:['Tiene un caldito que salva a la víctima de la noche y un chupito que elimina a quien quiera. Uno de cada.','Con el pueblo. Ganan cuando no queda ningún chucho.','Conviene tenerla contenta.'],
 escopetas:['Cuando lo eliminan, dispara y se lleva a alguien por delante.','Con el pueblo. Ganan cuando no queda ningún chucho.','Mejor no echarlo: siempre se va con compañía.'],
 celestino:['La primera noche enamora a dos personas. Si una cae, la otra cae de pena.','Con el pueblo. Ganan cuando no queda ningún chucho.','Sabe quiénes son los tortolitos.'],
 segurata:['Cada noche protege a una persona de los chuchos.','Con el pueblo. Ganan cuando no queda ningún chucho.','No puede proteger a la misma persona dos noches seguidas.'],
 yayo:['Aguanta el primer ataque de los chuchos. Al segundo, cae.','Con el pueblo. Ganan cuando no queda ningún chucho.','La votación, el chupito y la escopeta lo tumban a la primera.'],
 insomne:['Puede entreabrir los ojos y espiar mientras los chuchos eligen.','Con el pueblo. Ganan cuando no queda ningún chucho.','Quizá sepa más de lo que dice.']};
const MOTES={cazurro:[['El Cazurro de Toda la Vida','cazurro','No tienes poderes. Tienes boina, azada y una opinión sobre todo.'],['El Cazurro del Botijo','cazurro-1','No tienes poderes. Tienes un botijo, y con agua fresca se piensa mejor.'],['El Cazurro de la Siesta','cazurro-2','No tienes poderes. Tienes una almohada y nada de lo que pasa por la noche es asunto tuyo.'],['El Cazurro del Tractor','cazurro-3','No tienes poderes. Tienes un volante. El tractor te lo quitó tu mujer.'],['El Cazurro de la Gallina','cazurro-4','No tienes poderes. Tienes una gallina y te fías más de ella que de los vecinos.'],['El Cazurro Cuñado','cazurro-5','No tienes poderes, pero ya sabías quién era el chucho antes de empezar.'],['El Cazurro de las Migas','cazurro-6','No tienes poderes. Tienes una sartén y a todos comiendo de tu mano.'],['El Cazurro Sin Cobertura','cazurro-7','No tienes poderes ni cobertura. Te enteras de todo dos días tarde.']],
 lobo:[['El Chucho Hambriento','lobo'],['El Chucho Tragón','lobo-1'],['El Chucho Baboso','lobo-2'],['El Chucho Sin Cenar','lobo-3']]};
const rol=(r,k=-1)=>{const v=k>=0&&MOTES[r];if(!v)return{...R[r],f:r};const x=v[k%v.length],n=Math.floor(k/v.length);return{...R[r],n:x[0]+(n?' (el primo)':''),f:x[1],que:x[2]||R[r].que}};
const puesto=(ids,de,yo)=>{const l=ids.filter(x=>de(x)===de(yo));return l.length>1?l.indexOf(yo):-1};
const rolG=i=>rol(P(i).role,puesto(G().pl.map((_,x)=>x),x=>P(x).role,i));
const rolR=id=>rol(RED.g.cartas[id],puesto(RED.g.orden,x=>RED.g.cartas[x],id));
const rolU=i=>rol(S.join.cartas[i],puesto(S.join.cartas.map((_,x)=>x),x=>S.join.cartas[x],i));
const TORTO=`<em class="ins amor">${CORAZON}Tortolito</em>`,ALCA='<em class="ins vara">Alcalde</em>';
const equipo=r=>`<span class="eq ${R[r].malo?'malo':''}">${r==='albino'?'Va por libre':R[r].malo?'Equipo chuchos':'Equipo pueblo'}</span>`;
const datos=x=>`<dl><div><dt>Qué haces</dt><dd>${x.que}</dd></div><div><dt>Cuándo te llaman</dt><dd>${x.cuando}</dd></div><div><dt>Cómo ganas</dt><dd>${x.gana}</dd></div><div><dt>Consejo del ayuntamiento</dt><dd>${x.tip}</dd></div></dl>`;
const datosEl=x=>{const k=Object.keys(R).find(r=>R[r].cuando===x.cuando&&R[r].tip===x.tip),e=EL[k];return`<dl><div><dt>Qué hace</dt><dd>${e[0]}</dd></div><div><dt>Con quién va</dt><dd>${e[1]}</dd></div><div><dt>Ojo</dt><dd>${e[2]}</dd></div></dl>`};
const ficha=r=>`<div class="ficha">${naipe(r,R[r].n)}<div class="papel">${datos(R[r])}</div></div>`;
/* La carta de cada uno: primero el naipe y, al pedirlo, el papel con el dibujo de fondo */
let verTexto=false;
const clase=x=>EQ(x.f)[0];
const carta=(x,t='Eres…',el)=>verTexto?`<div class="carta rol ${clase(x)}"><div class="marco"><div class="velo">${ill(x.f)}</div><div class="tit"><h2>${x.n}</h2><span class="eq ${x.malo?'malo':''}">${EQ(x.f)[1]}</span></div>${el?datosEl(x):datos(x)}</div></div>`:`<div class="foto"><p>${t}</p><button class="toca" data-a="verrol" aria-label="${x.n}. Toca para ver qué ${el?'hace':'haces'}">${naipe(x.f,x.n)}<span class="dedo">${lam('0 0 44 52',im('dedo',44,52))}<b>Toca la carta:<br>verás qué ${el?'hace':'haces'}</b></span></button></div>`;
const barraCarta=(a,t,el)=>verTexto?btn(a,t,'b go')+btn('verfoto','Volver a la foto','plano'):btn('verrol',el?'Ver qué hace':'Ver qué hace mi papel','b go')+btn(a,t,'plano');
const sobre=t=>`<button class="sobre" data-a="abrir" aria-label="Abrir el sobre">${CUERPO(t)}<div class="hoja"></div><svg class="solapa" viewBox="0 0 320 236">${SOLAPA}</svg><svg class="lacre" viewBox="-40 -40 80 80">${SELLO()}</svg></button>`;
const ICO={Salir:'<path d="M9 3H4v14h5M8 10h10M14 6l4 4-4 4"/>',Volver:'<path d="M17 10H3M8 4l-6 6 6 6"/>'};
const TUERCA='<svg viewBox="0 0 13 13" aria-hidden="true" shape-rendering="crispEdges"><path fill="#fff3d6" d="M5 0h3v1H5zM1 1h2v1H1zM5 1h3v1H5zM10 1h2v1H10zM1 2h11v1H1zM2 3h9v1H2zM2 4h3v1H2zM8 4h3v1H8zM0 5h4v1H0zM9 5h4v1H9zM0 6h4v1H0zM9 6h4v1H9zM0 7h4v1H0zM9 7h4v1H9zM2 8h3v1H2zM8 8h3v1H8zM2 9h9v1H2zM1 10h11v1H1zM1 11h2v1H1zM5 11h3v1H5zM10 11h2v1H10zM5 12h3v1H5z"/></svg>';
const top_=(t,a='home',l='Salir')=>`<div class="top">${btn(a,`<svg viewBox="0 0 20 20" aria-hidden="true">${ICO[l==='Salir'?'Salir':'Volver']}</svg>${l}`,'salida'+(l==='Salir'?' fuera':''))}<b>${t}</b></div>`;
const det=(id,t,x,c='papel')=>`<details class="${c}" id="${id}"${S.ab[id]?' open':''}><summary>${t}</summary>${x}</details>`;
function chuleta(){const g=G();return det('chu','Chuleta del narrador (que no la vean)',g.pl.map(p=>p).map((p,i)=>`<div class="${p.alive?'':'dead'}">${av(p.av,!p.alive)}<b>${esc(p.name)}</b><span>${rolG(i).n}${g.love&&g.love.includes(i)?TORTO:''}${g.alc===i?ALCA:''}</span></div>`).join(''),'papel sheet')}
const amorNota=()=>{const g=G();return g.love&&g.pl[g.love[0]].alive?`<p class="nota amor">${CORAZON}<span>Tortolitos: ${nom(g.love[0])} y ${nom(g.love[1])}. Si cae uno, cae el otro.</span></p>`:''};
const reloj=m=>`<div class="reloj"><div class="clock" id="clk" role="timer">0:00</div>${m?`<div class="row">${btn('menos','−30 s')}${btn('play',G().t.end?'Pausa':'Empezar')}${btn('mas','+30 s')}</div>`:''}</div>`;
const corro=a=>`<div class="corro">${a.join('')}</div>`;
/* El voto ya mandado: sobre lacrado y acuse de recibo del narrador */
const votado=(id,vo)=>{const ok=vo.ya?.includes(S.net.pid);return`<div class="votado papel">${SOBRE('Para el narrador')}<p>Has votado para echar a</p><div class="quien">${avId(id)}<b>${esc(nomId(id))}</b></div><p class="acuse ${ok?'ok':''}" role="status">${ok?'✓ El narrador ya tiene tu voto':'Entregando tu voto al narrador…'}</p></div>`+dice(ok?'Ya no se puede cambiar. Ahora, cara de no haber roto un plato.':'Un momento, que el cartero va en zapatillas.')};
const foco=l=>`<div class="foco">${l.map(p=>`<div><span class="luz"></span>${av(p.av)}<b>${esc(p.name)}</b>${p.i?`<i>${p.i}</i>`:''}</div>`).join('')}</div>`;
const urna=(l,n,a)=>l?.length?det('urna','Quién ha votado a quién',l.map(x=>`<div>${a(x.de)}<b>${n(x.de)}</b><span>${n(x.a)}</span></div>`).join(''),'papel sheet'):'';
const confeti=`<div class="conf">${Array.from({length:26},(_,i)=>`<i style="left:${(i*37)%100}%;background:${ROPA[i%9]};animation-delay:-${(i*.53)%3.4}s"></i>`).join('')}</div>`;
const pareja=(a,b)=>`<div class="par">${av(a)}${CORAZON}${av(b)}</div>`;
const finLista=l=>`<div class="papel lista"><h3>Quién era quién</h3>${l.map(p=>`<div class="${p.m?'dead':''}">${av(p.av,p.m)}<b>${esc(p.name)}</b><span>${p.n}${p.t?TORTO:''}</span></div>`).join('')}</div>`;
const fichas=(n,c)=>{const d=baraja(Math.max(n,MIN),c);return`<div class="fichas">${Object.keys(R).map(r=>[r,d.filter(x=>x===r).length]).filter(x=>x[1]).map(([r,k])=>`<span><span class="mini">${mini(r)}</span>${k>1?`Los ${k} ${r==='lobo'?'Chuchos':'Cazurros'}`:R[r].n}</span>`).join('')}</div>`};
function panelCfg(n){const c=cfg(),ok=cfgOk(Math.max(n,MIN),c);return`<div class="papel"><h3>${n<MIN?`Reparto para ${MIN}, el mínimo`:S.cfg?`Vuestro reparto para ${n}`:`Reparto recomendado para ${n}`}</h3>${fichas(n,c)}${n>=MIN&&!ok?'<p class="err">Así no cuadra: sobran papeles o los chuchos llegan a la mitad.</p>':''}</div>`+(n>=MIN?det('cfg','Cambiar los papeles',`<div class="row"><b class="f">Chuchos</b>${btn('lob','−','b redondo','data-d="-1" aria-label="Un chucho menos"')}<b>${c.lobos}</b>${btn('lob','+','b redondo','data-d="1" aria-label="Un chucho más"')}</div>${ESP.map(r=>`<div class="row"><b class="f">${R[r].n}</b>${btn('esp',c.esp.includes(r)?'Quitar':'Añadir','b',`data-r="${r}" aria-label="${c.esp.includes(r)?'Quitar':'Añadir'} ${R[r].n}"`)}</div>`).join('')}${S.cfg?btn('reco','Volver al recomendado','plano'):''}`):'')}
const vuelo=n=>`<div class="vuelo">${Array.from({length:n},(_,i)=>`<i style="--x:${(i%5-2)*72}px;--y:${70+Math.floor(i/5)*46}px;--r:${(i*47)%60-30}deg;animation-delay:${i*.13}s">${SOBRE('')}</i>`).join('')}</div>`;
/* Los adornos van a los lados de la última fila si sobra sitio y, si no, debajo de la gente */
const gentio=l=>{const q=l.length%5,lado=l.length>5&&q>0&&q<4;return`<div class="gentio">${l.map(p=>`<div class="${p.nuevo?'nuevo':''}">${p.b||''}${vecino(p.a)}<span class="${p.i==='Narrador'?'jefe':p.i?'yo':''}">${esc(p.name)}${p.i==='Narrador'?'<i>Narrador</i>':''}</span></div>`).join('')}${lado?`<div class="adornos lado">${ADORNO(0)}${ADORNO(l.length%2?1:2)}</div>`:`<div class="adornos">${[0,1,2].map(ADORNO).join('')}</div>`}</div>`};
const plaza=(l,x='')=>`<div class="plaza">${l.map(p=>`<div class="vec ${p.nuevo?'nuevo':''}">${p.b||''}${av(p.a)}<span>${esc(p.name)}</span>${p.i?`<i>${p.i}</i>`:''}</div>`).join('')}${x}</div>`;

/* ---------- Turnos de noche ---------- */
const es=r=>`Es ${lista(de(r).map(nom))}`;
const T_={
 dormir:g=>({t:`<div class="hero esc">${PORTADA}<div class="madera"><h2>Noche ${g.noche}</h2><p>en ${esc(S.net?RED.g?.pueblo||'el pueblo':S.pueblo||'el pueblo')}</p></div></div>`+lee(esc(br(g.noche===1?'dormir1':'dormir',g.noche)))+nota('Espera a que haya silencio antes de seguir.'),ok:1,b:'Ya roncan todos'}),
 celestino:g=>({t:hero('celestino',R.celestino.n,es('celestino'))+lee(esc(br('celestino',g.noche)))+picks('celestino',vivos()),ok:(g.N.sel.celestino||[]).length===2,b:'Celestino, a roncar'}),
 tortolitos:g=>({t:pareja(P(g.love[0]).av,P(g.love[1]).av)+madera('Los tortolitos',`${nom(g.love[0])} y ${nom(g.love[1])}`)+lee(esc(br('tortolitos',g.noche)))+nota('Tócales la cabeza. No se enseñan la carta.')+(esMalo(g.love[0])!==esMalo(g.love[1])?nota('Son de equipos distintos: ganan si acaban siendo los dos últimos en pie.'):''),ok:1,b:'Tortolitos, a roncar'}),
 cotilla:g=>{const s=g.N.sel.cotilla;return{t:hero('cotilla',R.cotilla.n,es('cotilla'))+lee(esc(br('cotilla',g.noche)))+picks('cotilla',vivos().filter(i=>P(i).role!=='cotilla'))+(s!=null?btn('show',`Enseñarle la carta de ${nom(s)}`,'b',`data-i="${s}"`):''),ok:s!=null,b:'Cotilla, a roncar'}},
 segurata:g=>({t:hero('segurata',R.segurata.n,es('segurata'))+lee(esc(br('segurata',g.noche)))+picks('segurata',vivos(),g.guard!=null?[g.guard]:[])+(g.guard!=null&&P(g.guard).alive?nota(`No puede repetir con ${nom(g.guard)}.`):''),ok:g.N.sel.segurata!=null,b:'Segurata, a roncar'}),
 lobos:g=>{const l=vivos().filter(esMalo);return{t:hero('lobo',l.length>1?'Los chuchos':'El chucho',`${l.length>1?'Son':'Es'} ${lista(l.map(nom))}`)+lee(esc(br('lobos',g.noche)))+picks('lobos',vivos().filter(i=>!esMalo(i)))+(de('insomne').length?nota(`La Insomne (${nom(de('insomne')[0])}) puede estar espiando. No la delates.`):''),ok:1,b:g.N.sel.lobos==null?'No se zampan a nadie':'Chuchos, a roncar'}},
 albino:g=>({t:hero('albino',R.albino.n,es('albino'))+lee(esc(br('albino',g.noche)))+(de('lobo').length?picks('albino',de('lobo')):nota('Ya no quedan más chuchos. Léelo igual para despistar.')),ok:1,b:g.N.sel.albino==null?'No se zampa a nadie':'Rubio, a roncar'}),
 mistica:g=>{const v=g.N.sel.lobos,salvo=v!=null&&v===g.N.sel.segurata;return{t:hero('mistica',R.mistica.n,es('mistica'))+lee(esc(br('mistica',g.noche)))+
  (v==null?nota('Esta noche no hay víctima. Díselo con un gesto.'):salvo?nota(`Atacaron a ${nom(v)}, pero el Segurata lo protegía. Dile que no hay víctima.`):nota(`Señálale a ${nom(v)}.`)+(g.caldo?btn('cura',g.N.cura?`Caldito servido: ${nom(v)} se salva`:`Dar el caldito a ${nom(v)}`,g.N.cura?'b go':'b',`aria-pressed="${g.N.cura}"`):''))+
  (g.caldo?'':nota('El caldito ya está gastado.'))+(g.chupito?`<h3>Chupito chungo para…</h3>`+picks('chupito',vivos().filter(i=>P(i).role!=='mistica')):nota('El chupito ya está gastado.')),ok:1,b:g.N.cura||g.N.sel.chupito!=null?'Mística, a roncar':'No usa nada, a roncar'}}
};
const POR={chuchos:'a bocados de los chuchos',chupito:'por un chupito chungo',pena:'de pena, por su tortolito',tiro:'de un escopetazo',voto:'por votación del pueblo'};
const FIN={pueblo:['¡Gana el pueblo!','No queda ni un chucho. Verbena esta noche en la plaza.','cazurro'],chuchos:['¡Ganan los chuchos!','El pueblo ya no puede con ellos. Barriga llena y siesta.','lobo'],albino:['¡Gana el Rubio de Bote!','Se los ha merendado a todos, amigos incluidos.','albino'],amor:['¡Ganan los tortolitos!','Se quedan el pueblo entero para ellos dos.','celestino'],nadie:['No gana nadie','El pueblo queda vacío. Se alquila.','yayo']};
const caidos=(l,x)=>l.length?`<div class="picks" style="grid-template-columns:repeat(${Math.min(3,l.length)},minmax(0,1fr))">${l.map(p=>`<div class="vec dead" style="--k:1">${av(p.av,1).replace('<svg','<svg style="width:92px"')}<b>${esc(p.name)}</b><i>${p.n}</i></div>`).join('')}</div>`:x;

/* ---------- Pantallas ---------- */
const ES_CODIGO='maxlength="9" autocomplete="off" autocapitalize="characters" spellcheck="false" style="font:400 26px/1 \'Young Serif\',serif;text-align:center;text-transform:uppercase;letter-spacing:.08em"';
const V={
 home:()=>`<main class="port"><div class="esce"><h1>El pueblo ronca</h1>${btn('ajustes',TUERCA,'tuerca','aria-label="Ajustes"')}${PORTADA.replace("<svg",'<svg preserveAspectRatio="xMidYMid slice"')}</div><section>
  ${S.msg?`<p class="err">${esc(S.msg)}</p>`:''}
  ${S.net&&!DEV.on?btn('volver',`Volver a la partida ${esc(S.net.code)}`,'b go'):S.G&&S.G.fase!=='fin'?btn('seguir','Seguir la partida a medias','b go'):''}
  <div class="dos">${btn('crearred',`${CUADRILLA}<b>Crear partida</b><span>Cada uno con su móvil</span>`,'b modo')}
  ${btn('crear',`${SOBRE('')}<b>Un solo teléfono</b><span>De mano en mano</span>`,'b modo')}</div>
  <form id="fc"><div class="row"><input class="f" id="code" placeholder="¿TIENES CÓDIGO?" aria-label="Código de la partida" ${ES_CODIGO}><button class="b go" style="width:auto;min-height:54px">Entrar</button></div></form></section></main>`,
 ajustes:()=>`${top_('Ajustes','home','Volver')}<main class="ajustes">${[['papeles','lobo','Papeles y reglas','Qué hace cada carta y cómo se juega'],['album','insomne','Modo desarrollador','Una partida que se juega sola, para probar']].map(([a,c,t,p])=>btn(a,`${mini(c)}<div><b>${t}</b><span>${p}</span></div>`,'b ajuste')).join('')}</main>`,
 papeles:()=>`${top_('Papeles y reglas','ajustes','Volver')}<main><div class="papel"><h2>Cómo se juega</h2><p>De noche, los chuchos eligen a quién se zampan y los papeles con poderes hacen lo suyo. De día, el pueblo debate, vota y echa a alguien. El narrador no juega: dirige con el guion de su móvil.</p><p>El primer día se elige Alcalde. Su voto vale doble y, si cae, nombra heredero.</p></div>${Object.keys(R).map(r=>`<div>${ficha(r)}<p style="text-align:center;padding-top:12px;font-weight:800">En el juego clásico: ${R[r].c}</p></div>`).join('')}</main>`,
 cuento:()=>`${top_('Un pueblo nuevo','home','Volver')}<main class="cuento"><div class="lamina">${PUEBLO}</div>
  <div class="papel"><h2>Algo pasa por las noches…</h2><p>En este pueblo se duerme a pierna suelta. Pero cada mañana <b>falta un vecino</b> y sobran pelos de chucho.</p><p>Los culpables viven entre vosotros. ¿Sobreviviréis a las noches y los descubriréis a tiempo?</p></div>
  <form id="fp" class="cajon"><label for="pueblo">Primero, ponedle nombre al pueblo</label><div class="row"><input class="f" id="pueblo" maxlength="22" placeholder="Villarronca de Abajo" autocomplete="off" value="${esc(S.pueblo)}" enterkeyhint="go">${btn('dado',`<svg viewBox="0 0 40 40" width="30" height="30" aria-hidden="true"><rect x="4" y="4" width="32" height="32" rx="8" fill="${K}"/><g fill="#fff3d6"><circle cx="13" cy="13" r="3.500"/><circle cx="27" cy="13" r="3.500"/><circle cx="20" cy="20" r="3.500"/><circle cx="13" cy="27" r="3.500"/><circle cx="27" cy="27" r="3.500"/></g></svg>`,'b dado','type="button" aria-label="Proponer un nombre"')}</div><button class="b go">Fundar el pueblo</button></form></main>`,
 alta:()=>`${top_(S.quiero?'Partida '+esc(S.quiero):esc(S.pueblo),S.quiero?'home':'cuento','Volver')}<main class="cuento"><div class="lamina">${OFICINA}</div>${madera('Oficina de empadronamiento','Ayuntamiento, ventanilla 1 de 1')}
  <div class="papel" style="gap:6px"><p><b>Soy el alcalde.</b> ${S.quiero?'Te han invitado a un pueblo donde cada noche desaparece alguien. Buen momento para mudarse.':`Enhorabuena, ${esc(S.pueblo)} ya es oficial. Falta apuntar a los vecinos, antes de que falte alguno.`}</p><p>Dime tu nombre. Después pasarás a la plaza, con los demás.</p></div>
  <form id="fa" class="cajon"><label for="nombre">¿Cómo te llamas?</label><input id="nombre" maxlength="14" placeholder="Tu nombre o mote" autocomplete="off" value="${esc(S.nombre)}" enterkeyhint="go">${S.msg==='sinred'?`<div class="err">Este móvil no tiene acceso a la partida en directo. Hace falta haber iniciado sesión en Claude y tener permiso para usar este juego.</div>`:S.msg?`<p class="err">${esc(S.msg)}</p>`:''}<button class="b go" ${S.ocupado?'disabled':''}>${S.ocupado?'Buscando el sello…':'Empadronarme'}</button></form>${S.msg==='sinred'&&!S.quiero?btn('sinred','Jugar con código sin conexión'):''}</main>`,
 cargando:()=>`${top_('Volviendo al pueblo','dejar','Salir')}<main>${madera('Llamando al ayuntamiento…')}</main>`,
 sala:()=>{const g=RED.g,l=RED.gente,nr=l.find(p=>p.id===g.narr),soy=soyNarr(),n=l.length-(nr?1:0),falta=MIN-n;
  return`${top_(esc(g.pueblo||'Plaza del pueblo'),'salirred')}<main class="sala"><div class="placa"><span>Código<br>para entrar</span><b>${esc(S.net.code)}</b>${btn('copiared',window.claude?.use?'Copiar':'Invitar')}</div>
  <div class="escena">${PLAZA(S.net?RED.g?.pueblo:S.pueblo)}${gentio([...l].sort((a,b)=>(b.id===S.net.pid)-(a.id===S.net.pid)).map(p=>({...p,nuevo:!vistos.has(p.id),i:p.id===g.narr?'Narrador':p.id===S.net.pid?'Tú':'',b:p.id===S.net.pid?btn('cambiame','Cambiar','cambia'):soy?btn('echafuera','×','kick',`data-i="${esc(p.id)}" aria-label="Quitar a ${esc(p.name)}"`):''})))}</div>
  ${soy?`<div class="abajo">${panelCfg(n)}</div>`:''}</main>
  <div class="bar"><div class="madera fina"><h3>${soy?'Tú eres el narrador':nr?`El narrador es ${esc(nr.name)}`:'Se busca narrador'}</h3><p>${falta>0?`Ya sois ${n}. ${falta===1?'Falta 1 vecino':`Faltan ${falta} vecinos`} para empezar.`:!nr?`Ya sois ${l.length}. No juega, pero lo sabe todo.`:soy?`Sois ${n}. Los papeles, más abajo.`:'Repartirá los sobres tras el almuerzo.'}</p></div>
  ${soy?btn('repartired',n<MIN?'Esperando vecinos…':n>MAX?'Sobra gente: máximo 18':'Repartir los sobres','b go',n>=MIN&&n<=MAX&&cfgOk(n,cfg())?'':'disabled')+btn('nonarro','Dejar de ser narrador','plano'):nr?'':btn('narro','Yo seré el narrador','b go')}</div>`},
 reparto:()=>{const l=S.net?RED.g.orden.map(id=>({name:nomId(id),a:RED.g.avs[id]})):caras().map((a,i)=>({name:S.names[i],a}));
  return`<main class="sala" style="padding-top:20px">${madera('Reparto de sobres','El ayuntamiento abre la ventanilla. Milagro.')}<div class="escena">${PLAZA(S.net?RED.g?.pueblo:S.pueblo)}${vuelo(l.length)}${gentio(l)}</div></main>`},
 sobre:()=>{const r=S.open&&rolR(S.net.pid);return S.open?`<main style="padding-top:16px"><div class="voltea">${carta(r)}</div></main><div class="bar">${barraCarta('visto','Entendido, guardar el sobre')}</div>`:
  `<main style="padding-top:22px">${madera('Abre tu sobre del ayuntamiento')}<div class="grande" style="animation-delay:.1s">${sobre('Para '+esc(S.net.name))}</div>${dice(esc(brYo('sobre')))}${nota('Ábrelo sin que mire nadie. Ni tu madre.')}</main>`},
 espera:()=>{const g=RED.g,l=g.orden.map(id=>RED.gente.find(p=>p.id===id)).filter(Boolean),k=l.filter(p=>p.visto===g.ronda).length;
  return`${top_('Partida '+esc(S.net.code),'salirred')}<main><div class="hero">${busto('alcalde')}<div class="madera"><h2 style="font-size:27px">Eres el narrador</h2><p>${k} de ${l.length} sobres abiertos</p></div></div>${dice('Tú no tienes sobre: tienes poder. Cuando todos hayan leído el suyo, manda a dormir al pueblo.')}<div>${plaza(l.map(p=>({...p,i:p.visto===g.ronda?'Ya sabe':'Leyendo…'}))).replace('class="plaza"','class="plaza" style="margin:0;border-radius:24px"')}</div></main><div class="bar">${btn('jugarred',k<l.length?'Empezar sin esperar más':'Empezar la primera noche','b go')}</div>`},
 mesa:()=>{const g=RED.g,p=g.pub,r=g.cartas[S.net.pid],m=(p.muertos||[]).find(x=>x.id===S.net.pid),mu=id=>(p.muertos||[]).some(x=>x.id===id),viv=g.orden.filter(id=>!mu(id));let t='',urne='';
  const f=p.fase;
  if(f==='cartas')t=madera('Todos leyendo su sobre')+dice(`Cara de póker. ${esc(nomId(g.narr))} empezará en cuanto acabéis.`);
  if(f==='noche')t=`<div class="hero esc">${PORTADA}<div class="madera"><h2>Noche ${p.noche}</h2><p>en ${esc(g.pueblo||'el pueblo')}</p></div></div>`+dice(esc(brYo(m?'fantasma':'ronca',p.noche)));
  const pend=f==='news'&&p.rev===false,cae=pend&&p.news.find(x=>x.id===S.net.pid);
  if(cae){const n=p.muertos.length-1,ya=yo()?.ens===g.ronda,u=p.noche===1,c=r==='cazurro'&&u;
   t=madera(ya?'Ya te han visto':'Te han eliminado',ya?'Ahora manda el narrador':'Enséñales quién eres')+foco([{av:g.avs[S.net.pid],name:S.net.name}])+dice(ya?'Todo el pueblo sabe ya quién eras. En cuanto el narrador continúe, serás un fantasma.':esc([brYo('tu_'+cae.por,n),u&&!c?brYo('tu1'):'',brYo(c?'tu_cazurro1':'tu_'+r,n)].filter(Boolean).join(' ')))+(ya?'':nota('El pueblo entero está mirándote. Pulsa el botón y gira el móvil para que vean tu carta.'))}
  else if(pend){const l=p.news.map(x=>({av:g.avs[x.id],name:nomId(x.id)})),v=l.length>1;t=madera(v?'Han caído…':'Ha caído '+esc(l[0].name),v?lista(l.map(x=>esc(x.name))):'')+foco(l)+dice(esc(p.txt?.a||''))+nota(v?'Todos atentos: van a enseñar sus cartas.':`Todos mirando a ${esc(l[0].name)}: va a enseñar su carta.`)}
  else if(f==='news'){const l=p.news.map(x=>({name:nomId(x.id),av:g.avs[x.id],n:rolR(x.id).n}));t=madera(l.length?(l.length>1?'Han caído':'Ha caído'):p.txt&&p.noche&&p.luego==='noche'?'Hoy no se va nadie':'Hoy no falta nadie')+caidos(l,corro(viv.slice(0,10).map(id=>avId(id))))+dice(esc((l.length?p.txt?.b:p.txt?.a)||''))+urna(p.papeletas,id=>esc(nomId(id)),id=>avId(id))}
  if(f==='alcalde'||f==='heredero')t=hero('alcalde',f==='alcalde'?'Elegid Alcalde':'El Alcalde ha caído')+dice(f==='alcalde'?'Su voto valdrá doble. Prometed lo que haga falta, como siempre.':'Está nombrando heredero. Es el momento de hacerle la pelota.');
  if(f==='debate')t=madera('A debatir')+reloj()+corro(viv.slice(0,12).map(id=>avId(id)))+dice(esc(brYo('debate',p.noche)));
  if(f==='voto'){const vo=p.voto,mio=vo&&yo()?.vk===vo.k?yo().voto:null,ya=vo?RED.gente.filter(x=>x.vk===vo.k&&x.voto&&viv.includes(x.id)).length:0,puede=vo&&r&&!m,op=viv.filter(id=>id!==S.net.pid&&(!vo?.c||vo.c.includes(id))),pienso=puede&&!mio&&S.pienso?.k===vo.k&&op.includes(S.pienso.i)?S.pienso.i:null;
   if(puede&&!mio)urne=btn('mandavoto',pienso?'Enviar mi voto: '+esc(nomId(pienso)):'Elige a quién echas','b go',pienso?'':'disabled');
   t=madera(mio?'Voto enviado':vo?.c?'Desempate':'A votar',`Han votado ${ya} de ${viv.length}`)+reloj()+(puede?(mio?votado(mio,vo):dice(esc(brYo('votamovil',p.noche)))+`<div class="picks">${op.map(id=>btn('mivoto',`${avId(id)}<span>${esc(nomId(id))}</span>`,'vec'+(pienso===id?' on':''),`data-i="${esc(id)}" aria-pressed="${pienso===id}"`)).join('')}</div>`)+(p.alc===S.net.pid?nota('Tienes la vara de mando: tu voto vale doble.'):''):corro(viv.slice(0,12).map(id=>avId(id)))+dice('El pueblo está votando en sus móviles.'))}
  if(f==='fin'){const F=FIN[p.fin];t=confeti+hero(F[2],F[0])+dice(esc(br('fin_'+p.fin)))+finLista(g.orden.map(id=>({name:nomId(id),av:g.avs[id],n:rolR(id).n,t:p.love?.includes(id),m:mu(id)})))}
  if(!r)t=nota('Has llegado con la partida empezada. Mira, aprende y entra en la siguiente.')+t;else if(m&&!pend&&f!=='fin')t=nota('Has caído. Ahora eres un fantasma: puedes mirar, pero no chivarte.')+t;
  return`${top_('Narra '+esc(nomId(g.narr)),'salirred')}<main>${t}${f==='fin'?'':det('pue',`El pueblo: ${viv.length} en pie`,g.orden.map(id=>{const x=(p.muertos||[]).find(y=>y.id===id);return`<div class="${x?'dead':''}">${avId(id,!!x)}<b>${esc(nomId(id))}</b><span>${x?(pend&&p.news.some(y=>y.id===id)?'¿…?':rolR(x.id).n):''}${p.alc===id?ALCA:''}</span></div>`}).join(''),'papel sheet')}</main>${cae?`<div class="bar">${btn('ensenar',yo()?.ens===g.ronda?'Enseñarla otra vez':'Enseñar quién soy',yo()?.ens===g.ronda?'plano':'b go')}</div>`:r&&f!=='fin'?`<div class="bar">${urne}${btn('micartared','Ver mi carta',f==='voto'?'plano':'b go')}</div>`:''}`},
 crear:()=>{const n=S.names.length,ok=n>=MIN&&cfgOk(n,cfg());
  return`${top_(S.mode==='uno'?'Un solo teléfono':'Sin conexión','cuento','Volver')}<main>${madera('¿Quién vive en '+esc(S.pueblo||'el pueblo')+'?')}
  <form class="row" id="fn"><input class="f" id="name" maxlength="14" placeholder="Nombre" aria-label="Nombre del jugador" autocomplete="off" enterkeyhint="done"><button class="b go" style="width:auto;min-height:54px">Añadir</button></form>
  ${S.msg?`<p class="err">${esc(S.msg)}</p>`:''}
  ${n?`<div class="plaza caras">${caras().map((a,i)=>`<div class="vec">${btn('quita','×','kick',`data-i="${i}" aria-label="Quitar a ${esc(S.names[i])}"`)}${S.mode==='uno'?btn('cara',`${av(a)}<span>${esc(S.names[i])}</span><i>Cambiar</i>`,'traje',`data-i="${i}" aria-label="Cambiar el personaje de ${esc(S.names[i])}"`):`${av(a)}<span>${esc(S.names[i])}</span>`}</div>`).join('')}</div>`:''}
  ${S.narr?nota(`Narra ${esc(S.narr)}: se queda con este móvil y no recibe sobre.`):dice(n?'El narrador no se apunta. ¿No sabéis quién narra? Apuntaos todos y que decida la suerte.':'Apunta a los jugadores en el orden en que estáis sentados. El narrador no se apunta.')}
  ${n>MIN&&!S.narr?btn('sorteo','Sortear el narrador'):S.narr?btn('devuelve',`Que ${esc(S.narr)} juegue`,'plano'):''}${panelCfg(n)}</main>
  <div class="bar">${btn('repartir',n<MIN?`Faltan ${MIN-n} jugadores`:'Repartir los sobres','b go',ok?'':'disabled')}</div>`},
 codigo:()=>`${top_('Sin conexión','atras','Atrás')}<main>${madera('Que todos pongan este código')}<div class="papel"><div class="codigo" style="font-size:clamp(38px,12vw,56px)">${pinta(S.join.code)}</div></div>${dice('Lo escriben en la portada y luego cada uno toca su número. Díselos en voz alta:')}<div class="papel lista">${S.names.map((x,i)=>`<div><h2 style="width:40px">${i+1}</h2>${av(i)}<b>${esc(x)}</b></div>`).join('')}</div></main><div class="bar">${btn('jugar','Todos tienen carta: empezar','b go')}</div>`,
 numero:()=>`${top_(pinta(S.join.code),'home','Volver')}<main>${madera('¿Qué número te ha dado el narrador?')}${nota('Elige bien: este móvil solo puede abrir un sobre en cada partida.')}<div class="picks">${Array.from({length:S.join.n},(_,i)=>btn('num',`${av(i)}<span style="font-size:22px">${i+1}</span>`,'vec'+(S.seat===i?' on':''),`data-i="${i}"`)).join('')}</div></main><div class="bar">${btn('coger',S.seat==null?'Toca tu número':`Soy el ${S.seat+1}, dame mi sobre`,'b go',S.seat==null?'disabled':'')}</div>`,
 micarta:()=>`${top_('Jugador '+(S.seat+1))}<main>${S.open?`<div class="voltea">${carta(rolU(S.seat))}</div>`:madera('Abre tu sobre del ayuntamiento')+sobre('Para el vecino '+(S.seat+1))+dice('Aquí descubrirás tu función en el pueblo. No se admiten reclamaciones ni sobornos de menos de 50 euros.')}</main>${S.open?`<div class="bar">${barraCarta('cerrar','Esconder mi carta')}</div>`:''}`,
 pasar:()=>{const i=S.pass,x=esc(S.names[i]);return`${top_(`Sobre ${i+1} de ${S.names.length}`,'atras','Atrás')}<main>${S.open?`<div class="voltea">${carta(rolU(i))}</div>`:`<div class="row madera" style="justify-content:center">${av(caras()[i]).replace('<svg','<svg style="width:64px;flex:none"')}<h2>Pásale el móvil a ${x}</h2></div>`+sobre('Para '+x)+dice(esc(broma('sobre',i,S.join.code)))+nota('Los demás, a mirar al techo.')}</main>${S.open?`<div class="bar">${barraCarta('siguiente',i+1<S.names.length?'Visto, esconder y pasar':'Visto, esconder')}</div>`:''}`},
 alnarrador:()=>`${top_('Sobres repartidos','atras','Atrás')}<main>${hero('alcalde',`Dadle el móvil ${S.narr?'a '+esc(S.narr):'al narrador'}`)}${lee('Todos tenéis ya vuestra carta. Acordaos de quién sois y no se lo digáis a nadie.')}${nota('A partir de aquí el móvil enseña los papeles de todos.')}</main><div class="bar">${btn('jugar','Soy el narrador, empezar','b go')}</div>`,
 album:()=>`${top_('Modo desarrollador','ajustes','Volver')}<main><div class="papel"><h2>Ver una partida rápida</h2><p>Unos vecinos inventados juegan solos de principio a fin. Tú solo miras.</p><div class="row"><b class="f">Jugadores</b>${btn('devn','−','b redondo','data-d="-1" aria-label="Un jugador menos"')}<b>${DEV.n}</b>${btn('devn','+','b redondo','data-d="1" aria-label="Un jugador más"')}</div><p>${DEV.n>=14?'Salen todos los personajes.':'Con 14 o más salen todos los personajes.'}</p><b>¿A qué velocidad la ves?</b><div class="vels">${VELS.map(([v,t])=>btn('devvel',t,'b'+(DEV.vel===v?' on':''),`data-v="${v}" aria-pressed="${DEV.vel===v}"`)).join('')}</div>${btn('devini','Empezar la partida rápida','b go')}</div>
  ${madera('Todas las ilustraciones','Toca una carta para verla entera')}<div class="album">${[...Object.keys(R).filter(r=>r!=='cazurro'&&r!=='lobo').map(r=>[r,R[r].n]),...MOTES.lobo.map(x=>[x[1],x[0]]),...MOTES.cazurro.map(x=>[x[1],x[0]])].map(([f,n])=>btn('vercarta',naipe(f,n),'',`data-r="${f}" data-n="${n}" aria-label="${n}"`)).join('')}<div>${naipe('alcalde','El Alcalde')}</div></div>
  ${btn('sol',S.sol?'Ver el cielo de noche':'Ver el cielo de día')}<div class="hero esc">${PORTADA}</div><div class="hero esc">${AYTO}</div><div>${SOBRE('Sobre oficial')}</div><div class="gentio suelto">${Array.from({length:18},(_,i)=>`<div>${vecino(i)}</div>`).join('')}</div><h3>Los mismos, ya de fantasmas</h3>${corro(Array.from({length:18},(_,i)=>av(i,1)))}</main>`,
 game:()=>{const g=G();let t='',b='',cab='Noche '+g.noche;
  if(g.fase==='noche'){const x=T_[g.N.s[g.N.i]](g);t=x.t+amorNota();b=btn('paso',x.b,'b go',x.ok?'':'disabled')}
  else{cab='Día '+g.noche;const viv=vivos();
  if(g.fase==='news'&&!g.rev){const l=g.news.map(x=>x.i),v=l.length>1,ya=i=>g.net&&RED.gente.find(p=>p.id===P(i).id)?.ens===S.ronda,k=l.filter(ya).length;
   t=madera(v?'Han caído…':`Ha caído ${nom(l[0])}`,v?lista(l.map(nom)):'')+foco(l.map(i=>({av:P(i).av,name:P(i).name,i:ya(i)?'Ya la ha enseñado':''})))+lee(esc(g.txt.a))+(g.aviso?nota('Solo para ti: '+esc(g.aviso)):'')
    +(g.net?nota(k===l.length?'Carta enseñada. Cuando se acaben los comentarios, continúa.':v?'En sus móviles tienen el botón para enseñar la carta. Espera a que lo hagan.':`En su móvil, ${nom(l[0])} tiene el botón «Enseñar quién soy». Espera a que lo haga.`):'')
    +l.map(i=>btn('show',`Enseñar ${g.net?'aquí ':''}la carta de ${nom(i)}`,g.net?'plano':'b',`data-i="${i}" data-era="1"`)).join('');
   b=btn('revela',g.luego==='dia'?'Ya la hemos visto: continúa el día':'Ya la hemos visto: continúa','b '+(!g.net||k===l.length?'go':''))}
  else if(g.fase==='news'){const h=g.news.length;
   t=madera(h?(h>1?'Han caído':'Ha caído'):g.luego==='noche'?'Hoy no se va nadie':'Hoy no falta nadie')+caidos(g.news.map(x=>({...P(x.i),n:rolG(x.i).n})),corro(viv.slice(0,10).map(i=>av(P(i).av))))+lee(esc(h?g.txt.b:g.txt.a))+(!h&&g.aviso?nota('Solo para ti: '+esc(g.aviso)):'')+(h?nota('Los que han caído ya no hablan ni votan.'):'')+urna(g.papeletas,nom,i=>av(P(i).av));b=btn('sigue',g.tiros.length?'Turno del Escopetas':g.luego==='noche'?'Mandar al pueblo a dormir':'Continuar con el día','b go')}
  if(g.fase==='tiro'){const i=g.tiros[0];t=hero('escopetas',R.escopetas.n,'Es '+nom(i))+lee(`${nom(i)}, eras el Escopetas. Antes de irte, dispara. ¿A quién te llevas?`)+picks('tiro',viv);b=btn('tiro','¡Pum!','b go',g.sel==null&&viv.length?'disabled':'')}
  if(g.fase==='heredero'){t=hero('alcalde','El Alcalde ha caído','Era '+nom(g.alc))+lee(`${nom(g.alc)} ha caído. ${esc(br('heredero',g.noche))}`)+picks('h',viv);b=btn('hereda','Nombrar heredero','b go',g.sel==null?'disabled':'')}
  if(g.fase==='alcalde'){t=hero('alcalde','Elegid Alcalde')+lee(esc(br('alcalde',g.noche)))+picks('a',viv)+nota('El voto del Alcalde vale doble todo el juego.');b=btn('alcalde','Nombrar Alcalde','b go',g.sel==null?'disabled':'')+btn('sinalc','Jugar sin Alcalde','plano')}
  if(g.fase==='debate'){t=madera('A debatir')+reloj(1)+corro(viv.slice(0,12).map(i=>av(P(i).av)))+lee(esc(br('debaten',g.noche)))+amorNota();b=btn('avotar','Pasar a la votación','b go')}
  if(g.fase==='voto'){const l=lider(g),tot=recuento(g),pap=papeletas(g),faltan=viv.filter(i=>!pap.some(x=>x.de===i)),op=g.cand?g.cand.filter(i=>P(i).alive):viv;
   t=madera(g.cand?'Desempate':'A votar',g.net?`Han votado ${pap.length} de ${viv.length}`:'')+lee(esc(br(g.net?'votadmovil':'votad',g.noche)))+reloj(1)
    +(g.net?nota(faltan.length?`Falta${faltan.length>1?'n':''}: ${lista(faltan.map(nom))}.`:'Ya han votado todos.'):'')
    +`<p style="font-weight:800">${g.net?'Los votos entran solos. Si alguien no puede votar en su móvil, súmalo tú tocando el nombre.':'Toca un nombre por cada voto que reciba.'}${g.alc!=null?(g.net?` El de ${nom(g.alc)} ya cuenta doble.`:` El del Alcalde (${nom(g.alc)}) suma dos.`):''}</p><div class="voto">${op.map(i=>`<div>${btn('voto',`${av(P(i).av)}<span>${nom(i)}${pap.some(x=>x.a===i)?`<small>${lista(pap.filter(x=>x.a===i).map(x=>nom(x.de)))}</small>`:''}</span><i>${tot[i]||0}</i>`,'b n'+(l.i===i||(l.empate||[]).includes(i)?' max':''),`data-i="${i}" data-d="1"`)}${btn('voto','−','b redondo',`data-i="${i}" data-d="-1" aria-label="Quitar un voto a ${nom(i)}" ${g.votos[i]?'':'disabled'}`)}</div>`).join('')}</div>`+(l.empate?nota('Hay empate. Repetid la votación solo entre los empatados o no echéis a nadie.'):'')+amorNota();
   b=(l.i!=null?btn('echar','Echar a '+nom(l.i),g.net&&faltan.length?'b':'b go'):l.empate?btn('desempate','Desempatar',g.net&&faltan.length?'b':'b go'):'')+btn('nadie','Hoy no se echa a nadie',l.i!=null||l.empate?'plano':'b')}
  if(g.fase==='fin'){const f=FIN[g.fin];cab='Fin';t=confeti+hero(f[2],f[0])+lee(esc(br('fin_'+g.fin)))+finLista(g.pl.map((p,i)=>({...p,n:rolG(i).n,t:g.love?.includes(i),m:!p.alive})));b=btn('otra',g.net?'Otra: volver todos a la sala':'Otra con los mismos','b go')}
  }
  return`${top_(cab,g.net?'salirred':'home')}<main>${t}${g.fase==='fin'?'':chuleta()}</main><div class="bar">${b}${S.H.length&&g.fase!=='fin'?btn('undo','Deshacer el último paso','plano'):''}</div>`}
};

/* ---------- Acciones ---------- */
const cambiaCarta=v=>{verTexto=v;if(capa){capa.v=1;pintaCapa();$('capa').firstChild?.scrollTo(0,0)}else{pinta_();scrollTo(0,0)}};
const ir=v=>{verTexto=false;S.v=v;S.msg='';S.open=false;capa=null;pinta_(true)};
const editaCfg=fn=>{S.cfg=JSON.parse(JSON.stringify(cfg()));fn(S.cfg);pinta_()};
const cambiaN=()=>{S.cfg=null;S.msg=''};
const copia=(t,b)=>navigator.clipboard?.writeText(t).then(()=>b.textContent='Copiado',()=>b.textContent='No se ha podido: díctalo');
const Acc={
 home:()=>DEV.on?finDev():ir('home'),ajustes:()=>ir('ajustes'),papeles:()=>ir('papeles'),album:()=>ir('album'),seguir:()=>ir('game'),sol:()=>{S.sol=!S.sol;pinta_()},
 crearred:()=>{S.quiero=null;S.mode='red';ir('cuento')},crear:()=>{S.mode='uno';ir('cuento')},cuento:()=>ir('cuento'),dado:()=>{let n;do n=PUEBLOS[azar(PUEBLOS.length)];while(n===$('pueblo').value);$('pueblo').value=S.pueblo=n},sinred:()=>{S.mode='multi';ir('crear')},atras:()=>{clearTimeout(tRep);ir('crear')},
 volver:()=>{S.v='cargando';S.msg='';pinta_(true);reconecta()},
 narro:()=>{if(!RED.g.narr)envia(docP(S.net.code).update({narr:S.net.pid}))},nonarro:()=>envia(docP(S.net.code).update({narr:null})),
 echafuera:d=>envia(docP(S.net.code+'/gente/'+d.i).delete()),repartired:repartirRed,copiared:(d,b)=>{if(window.claude?.use||DEV.on)return copia(S.net.code,b);const url=(location.protocol==='https:'?location.origin+location.pathname:WEB)+'#'+S.net.code;if(navigator.share)navigator.share({title:'El pueblo ronca',text:'Entra en el pueblo con el código '+S.net.code,url}).catch(()=>{});else copia(url,b)},
 visto:()=>{S.open=false;verTexto=false;S.paso='mesa';const p=yo();envia(docP(S.net.code+'/gente/'+S.net.pid).update({visto:RED.g.ronda}));evalua()},
 micartared:()=>{verTexto=false;capa={r:rolR(S.net.pid),b:'Esconder mi carta'};pintaCapa()},
 jugarred:()=>{const g=RED.g;empezar(g.orden.map(id=>({id,name:nomId(id),av:g.avs[id],role:g.cartas[id],alive:true})),1)},
 salirred:()=>{if(DEV.on)return finDev();capa={t:'¿Te vas del pueblo?',p:soyNarr()?'Eres el narrador: sin ti la partida se queda parada.':'Puedes volver al inicio y entrar otra vez, o dejar la partida del todo.',x:btn('alinicio','Ir al inicio y volver luego','b')+btn('dejar','Dejar la partida','b go')};pintaCapa()},
 alinicio:()=>{suelta();RED.db?.cierra?.();ir('home')},
 dejar:async()=>{const n=S.net,s=soyNarr();if(n&&RED.db){try{if(s&&RED.g.estado==='sala')await docP(n.code).update({narr:null});await docP(n.code+'/gente/'+n.pid).delete()}catch{}}suelta();RED.db?.cierra?.();S.net=null;S.G=null;ir('home')},
 verrol:()=>cambiaCarta(true),verfoto:()=>cambiaCarta(false),nocapa:()=>{capa=null;verTexto=false;pintaCapa()},vercarta:d=>{verTexto=false;capa={r:{...R[d.r.split('-')[0]],...(d.n?{n:d.n}:{}),f:d.r},b:'Volver al álbum',el:1,quien:'Este es…'};pintaCapa()},
 cambiame:()=>{capa={elige:'red'};pintaCapa()},cara:d=>{capa={elige:+d.i};pintaCapa()},
 ponme:d=>{const i=+d.i;if(capa?.elige==='red')envia(docP(S.net.code+'/gente/'+S.net.pid).update({a:i}));else if(capa){S.caras={...S.caras,[S.names[capa.elige]]:i};pinta_()}},
 quita:d=>{delete S.caras?.[S.names[d.i]];S.names.splice(d.i,1);cambiaN();pinta_()},
 sorteo:()=>{S.narr=S.names.splice(azar(S.names.length),1)[0];cambiaN();pinta_()},
 devuelve:()=>{if(S.names.length>=MAX)S.msg='Ya sois 18, el máximo.';else{S.names.push(S.narr);S.narr='';cambiaN()}pinta_()},
 lob:d=>editaCfg(c=>c.lobos=Math.max(1,Math.min(6,c.lobos+ +d.d))),esp:d=>editaCfg(c=>c.esp=c.esp.includes(d.r)?c.esp.filter(x=>x!==d.r):[...c.esp,d.r]),reco:()=>{S.cfg=null;pinta_()},
 repartir:()=>{S.join=leerCodigo(hacerCodigo(S.names.length,cfg(),azar(4096)));S.pass=0;S.net=null;if(S.mode!=='uno')return ir('codigo');ir('reparto');trasReparto(()=>S.v==='reparto'&&ir('pasar'))},
 num:d=>{S.seat=+d.i;pinta_()},
 coger:()=>{const k='silla-'+S.join.code;if(LS.get(k)==null)LS.set(k,S.seat);ir('micarta')},
 abrir:(d,b)=>{if(b.classList.contains('abre'))return;b.classList.add('abre');setTimeout(()=>{if(['sobre','pasar','micarta'].includes(S.v)){verTexto=false;S.open=true;pinta_(true)}},calma?50:1050/(DEV.on?DEV.vel:1))},cerrar:()=>{S.open=false;verTexto=false;pinta_(true)},
 siguiente:()=>{S.pass++;ir(S.pass<S.names.length?'pasar':'alnarrador')},
 jugar:()=>empezar(S.names.map((name,i)=>({name,av:caras()[i],role:S.join.cartas[i],alive:true}))),
 show:d=>{verTexto=false;capa={r:rolG(+d.i),b:'Tapar',el:1,quien:esc(P(+d.i).name)+(d.era?' era…':' es…')};pintaCapa()},
 ensenar:()=>{verTexto=false;capa={r:rolR(S.net.pid),b:'Ya me ha visto todo el pueblo',acc:'ensenado',el:1,ens:1,quien:esc(S.net.name)+' era…'};pintaCapa()},
 ensenado:()=>{capa=null;verTexto=false;envia(docP(S.net.code+'/gente/'+S.net.pid).update({ens:RED.g.ronda}));pinta_(true)},
 revela:()=>{capa=null;verTexto=false;muta(g=>{g.rev=true})},
 undo:()=>{S.G=JSON.parse(S.H.pop());pinta_(true)},
 pick:d=>{const g=G(),i=+d.i,k=d.k;if(g.fase!=='noche')g.sel=g.sel===i?null:i;
  else if(k==='celestino'){const a=g.N.sel[k]||[];g.N.sel[k]=a.includes(i)?a.filter(x=>x!==i):[...a,i].slice(-2)}
  else{g.N.sel[k]=g.N.sel[k]===i?null:i;if(k==='lobos')g.N.cura=false}pinta_()},
 cura:()=>{G().N.cura=!G().N.cura;pinta_()},
 paso:()=>muta(g=>{if(g.N.s[g.N.i]==='celestino')g.love=g.N.sel.celestino;if(++g.N.i>=g.N.s.length){g.desp=false;amanece(g)}}),
 sigue:()=>muta(g=>{g.desp=true;sigue(g)}),
 tiro:()=>muta(g=>{g.papeletas=null;g.tiros.shift();g.news=[];g.aviso='';if(g.sel!=null){mata(g,g.sel,'tiro');g.fase='news';cuenta(g)}else sigue(g)}),
 hereda:()=>muta(g=>{g.alc=g.sel;sigue(g)}),alcalde:()=>muta(g=>{g.alc=g.sel;g.alcHecho=true;debate(g)}),sinalc:()=>muta(g=>{g.alcHecho=true;debate(g)}),
 avotar:()=>muta(g=>votar(g)),desempate:()=>muta(g=>votar(g,lider(g).empate)),
 mivoto:d=>{const v=RED.g.pub.voto;if(!v)return;S.pienso={k:v.k,i:d.i};pinta_()},
 mandavoto:()=>{const v=RED.g.pub.voto;if(!v||S.pienso?.k!==v.k||yo()?.vk===v.k)return;envia(docP(S.net.code+'/gente/'+S.net.pid).update({voto:S.pienso.i,vk:v.k}))},
 voto:d=>{const v=G().votos;v[d.i]=Math.max(0,(v[d.i]||0)+ +d.d);pinta_()},
 echar:()=>muta(g=>{const x=lider(g).i;g.papeletas=papeletas(g);g.news=[];g.aviso='';mata(g,x,'voto');g.luego='noche';g.fase='news';cuenta(g)}),
 nadie:()=>muta(g=>{g.papeletas=papeletas(g);g.news=[];g.aviso='';g.luego='noche';g.fase='news';cuenta(g)}),
 otra:()=>{const n=S.G.net;S.G=null;S.H=[];if(!n)return ir('crear');envia(docP(S.net.code).set({...RED.g,estado:'sala',narr:null,cartas:{},t:Date.now(),pub:{fase:''}}))},
 play:()=>{const t=G().t;if(t.end){t.left=Math.max(0,(t.end-Date.now())/1000);t.end=0}else{if(t.left<=0)t.left=30;t.end=Date.now()+t.left*1000;sonido()}t.k=(t.k||0)+1;pinta_()},
 menos:()=>tiempo(-30),mas:()=>tiempo(30),
 devn:d=>{DEV.n=Math.max(MIN,Math.min(MAX,DEV.n+ +d.d));pinta_()},devini:()=>iniciaDev(),devpausa:()=>{DEV.pausa=!DEV.pausa;pintaDev()},devpaso:()=>{DEV.pausa=true;pasoDev();pintaDev()},devvel:d=>{DEV.vel=+d.v;if(DEV.on){pintaDev();clearTimeout(DEV.id);bucle()}else pinta_()},
 devver:()=>{capa=null;verTexto=false;S.net.pid=S.net.pid==='b0'?'b1':'b0';S.net.name=nomId(S.net.pid);S.paso='mesa';S.v=S.net.pid==='b0'?(S.G?'game':'espera'):'mesa';evalua();pinta_(true)},devfin:()=>finDev()
};
const tiempo=d=>{const t=G().t;let r=t.end?(t.end-Date.now())/1000:t.left;r=Math.max(0,r+d);t.left=r;if(t.end)t.end=Date.now()+r*1000;t.k=(t.k||0)+1;pinta_()};
let ac;const sonido=()=>{if(DEV.on)return;try{ac=ac||new(window.AudioContext||window.webkitAudioContext)();ac.resume()}catch{}};
const pita=()=>{try{navigator.vibrate?.([200,100,200])}catch{}if(!ac||DEV.on)return;[0,.25,.5].forEach(d=>{const o=ac.createOscillator(),v=ac.createGain();o.frequency.value=660;v.gain.value=.15;o.connect(v).connect(ac.destination);o.start(ac.currentTime+d);o.stop(ac.currentTime+d+.15)})};
function tic(){
 const e=$('clk'),mio=S&&S.v==='game',t=mio?S.G.t:MT;if(!e||!t)return;
 let s=t.end?(t.end-Date.now())/1000:t.left;
 if(t.end&&s<=0){t.left=0;t.end=0;pita();if(mio){t.k=(t.k||0)+1;pinta_()}return}
 s=Math.max(0,Math.ceil(s));e.textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0');e.classList.toggle('fin',s<=10&&!!t.end);
}

/* ---------- Modo desarrollador: una partida que se juega sola ---------- */
const BOTS=['Pepito','Carmen','Manolo','Lucía','Abuela Pili','Javi','Rocío','Paco','Nerea','Tomás','Irene','Dani','Vera','Hugo','Lola','Nico','Marta','Quique','Sara'];
function pintaDev(){
 const cambia=RED.g?.estado==='juego'&&!['reparto','sobre'].includes(S.v);
 $('dev').innerHTML=!DEV.on?'':btn('devpausa',DEV.pausa?'Seguir':'Pausa','go')+btn('devpaso','Un paso','')+btn('devver',S.net.pid==='b0'?'Ver jugador':'Ver narrador','',cambia?'':'disabled')+btn('devfin','Cerrar','')+`<div class="vels">${VELS.map(([v,t])=>btn('devvel',t,DEV.vel===v?'on':'',`data-v="${v}" aria-pressed="${DEV.vel===v}"`)).join('')}</div>`;
}
async function iniciaDev(){
 suelta();clearTimeout(tRep);_ult='';_pend=null;DEV.antes=DEV.antes||{S,db:RED.db};DEV.on=true;DEV.pausa=false;DEV.w=0;RED.modo='falsa';RED.db=redFalsa();
 S={...NUEVO,ab:{},net:{code:'DEMO',pid:'b1',name:BOTS[1]},v:'sala'};
 await docP('DEMO').set({estado:'sala',narr:null,ronda:0,t:0,cartas:{},pueblo:PUEBLOS[0],pub:{fase:''}});
 for(const i of[1,0])await colG_set(i);
 conecta();clearTimeout(DEV.id);bucle();
}
const colG_set=i=>RED.db.doc('partidas/DEMO/gente/b'+i).set({name:BOTS[i],a:i,at:i===1?0:i+1,visto:0});
function bucle(){DEV.id=setTimeout(()=>{if(!DEV.on)return;if(!DEV.pausa)pasoDev();bucle()},(RED.g?.estado==='sala'?600:1900)/DEV.vel)}
function finDev(){clearTimeout(DEV.id);clearTimeout(tRep);suelta();DEV.on=false;S=DEV.antes.S;RED.db=DEV.antes.db;RED.modo='';DEV.antes=null;_ult='';ir('album')}
const uno_=a=>a[azar(a.length)];
function pasoDev(){
 const r=RED.g;if(!r)return;
 if(r.estado==='sala'){const n=RED.gente.length;if(n<=DEV.n)return colG_set(n);if(!r.narr)return docP('DEMO').update({narr:'b0'});if(DEV.w++<3)return;DEV.w=0;return repartirRed()}
 if(S.v==='reparto')return;
 if(S.v==='sobre'){if(!S.open)return app.querySelector('.sobre')?.click();if(!verTexto){if(DEV.w++<1)return;return Acc.verrol()}if(DEV.w++<4)return;DEV.w=0;return Acc.visto()}
 const g=S.G;
 if(!g){const f=RED.gente.filter(p=>p.id!=='b0'&&p.visto!==r.ronda);if(S.net.pid==='b1')return Acc.devver();if(f.length)return f.slice(0,3).forEach(p=>RED.db.doc('partidas/DEMO/gente/'+p.id).update({visto:r.ronda}));return Acc.jugarred()}
 const guion=[],pon=fn=>guion.push(()=>{fn();pinta_()}),v=vivos();
 if(g.fase==='noche'){
  const k=g.N.s[g.N.i],sel=g.N.sel;
  if(k==='celestino'){pon(()=>sel[k]=[uno_(v)]);pon(()=>sel[k]=[sel[k][0],uno_(v.filter(i=>i!==sel[k][0]))])}
  if(k==='cotilla'){pon(()=>sel[k]=uno_(v.filter(i=>P(i).role!=='cotilla')));guion.push(()=>{if(S.v==='game')Acc.show({i:sel[k]})})}
  if(k==='segurata')pon(()=>sel[k]=uno_(v.filter(i=>i!==g.guard)));
  if(k==='lobos')pon(()=>sel[k]=uno_(v.filter(i=>!esMalo(i))));
  if(k==='albino'&&de('lobo').length>1)pon(()=>sel[k]=uno_(de('lobo')));
  if(k==='mistica'){if(g.caldo&&sel.lobos!=null&&sel.lobos!==sel.segurata&&azar(2))pon(()=>g.N.cura=true);else if(g.chupito&&g.noche>1)pon(()=>sel.chupito=uno_(v.filter(i=>P(i).role!=='mistica')))}
  guion.push(Acc.paso)
 }
 if(g.fase==='news'&&!g.rev)guion.push(()=>{},()=>g.news.forEach(x=>RED.db.doc('partidas/DEMO/gente/'+P(x.i).id).update({ens:r.ronda})),()=>{if(S.v==='game')Acc.show({i:g.news[0].i,era:1})},()=>{},Acc.revela);
 else if(g.fase==='news')guion.push(()=>{},Acc.sigue);
 if(['tiro','heredero','alcalde'].includes(g.fase)){if(v.length)pon(()=>g.sel=uno_(v));guion.push(Acc[{tiro:'tiro',heredero:'hereda',alcalde:'alcalde'}[g.fase]])}
 if(g.fase==='debate')guion.push(Acc.play,()=>{},Acc.avotar);
 if(g.fase==='voto'){const m=v.filter(esMalo),c=g.cand||v,x=g._x??=azar(3)&&m.some(i=>c.includes(i))?uno_(m.filter(i=>c.includes(i))):uno_(c),k=claveVoto(g),n=Math.ceil(v.length/3);guion.push(Acc.play);
  for(let i=0;i<3;i++)guion.push(()=>v.slice(i*n,(i+1)*n).forEach((j,q)=>{const o=j===x||(q===1&&v.length>5)?uno_(c.filter(y=>y!==j)):x;if(o!=null)RED.db.doc('partidas/DEMO/gente/'+P(j).id).update({voto:P(o).id,vk:k})}));
  guion.push(()=>{},()=>{const l=lider(g);l.i!=null?Acc.echar():l.empate&&g.cand==null?Acc.desempate():Acc.nadie()})}
 if(g.fase==='fin'){DEV.pausa=true;return pintaDev()}
 capa=null;const i=Math.min(g._d||0,guion.length-1);
 if(i===guion.length-1){g._d=0;if(g.fase==='voto')delete g._x;guion[i]()}else{g._d=i+1;guion[i]()}
}

/* ---------- Arranque ---------- */
document.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b&&!b.disabled)Acc[b.dataset.a](b.dataset,b)});
app.addEventListener('toggle',e=>{if(e.target.id)S.ab[e.target.id]=e.target.open},true);
app.addEventListener('submit',e=>{
 e.preventDefault();const f=e.target.id,v=e.target.querySelector('input').value.trim();
 if(f==='fn'){
  if(!v)S.msg='Escribe un nombre.';else if(S.names.some(x=>x.toLowerCase()===v.toLowerCase()))S.msg=`Ya hay alguien que se llama ${v}.`;else if(S.names.length>=MAX)S.msg='Ya sois 18, el máximo.';else{S.names.push(v);cambiaN()}
  pinta_();$('name').focus();
 }else if(f==='fp'){S.pueblo=v||PUEBLOS[0];ir(S.mode==='uno'?'crear':'alta')
 }else if(f==='fa'){if(S.ocupado)return;S.nombre=v;if(!v){S.msg='Sin nombre no hay padrón.';return pinta_()}entrar(S.quiero,v)}
 else{
  const c=v.toUpperCase().replace(/[^0-9A-Z]/g,'');
  if(c.length===5){S.quiero=c;return ir('alta')}
  const j=leerCodigo(c);if(!j){S.msg='Ese código no existe. Repásalo con quien creó la partida.';pinta_();$('code').value=v;$('code').focus();return}
  S.join=j;S.seat=LS.get('silla-'+j.code);ir(S.seat==null?'numero':'micarta');
 }
});
async function reconecta(){if(!await abreRed()){S.v='home';S.msg='No se ha podido volver a conectar con la partida.';return pinta_(true)}if(S.net)conecta()}
function arranca(d){
 $('cielo').innerHTML=CIELO+`<svg class="astro luna" viewBox="-95 -95 190 190">${LUNA}</svg><svg class="astro sol" viewBox="-95 -95 190 190">${SOL}</svg>`;
 S={...NUEVO,...(d&&d.v?d:LS.get('ronca2')||{})};S.open=false;S.ocupado=false;
 if(S.v==='game'&&S.G&&!S.G.net);
 else if(S.net&&ENRED.includes(S.v)){if(S.paso==='reparto')S.paso='sobre';S.v='cargando';reconecta()}
 else if(!V[S.v]||S.v==='game'||S.v==='reparto'||ENRED.includes(S.v))S.v='home';
 const inv=!window.claude?.use&&location.hash.slice(1).toUpperCase();
 if(inv&&/^[A-HJ-NP-Z]{5}$/.test(inv)&&S.net?.code!==inv){history.replaceState(null,'',location.pathname);S.quiero=inv;S.v='alta'}
 pinta_();
}
const hot=window.claude?.hot;hot?.snapshot?.(()=>DEV.on?DEV.antes.S:S);
if(hot?.ready)hot.ready(arranca);else arranca(hot?.data);
setInterval(tic,250);
