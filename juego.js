/* ---------- Estado ---------- */
const WEB='https://myrmidongames.es/el-pueblo-ronca/';
const $=i=>document.getElementById(i),app=$('app');
const LS={get(k){try{return JSON.parse(localStorage.getItem(k))}catch{return null}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}};
const NUEVO={v:'home',names:[],cfg:null,mode:'uno',narr:'',msg:'',join:null,seat:null,open:false,pass:0,G:null,H:[],net:null,quiero:null,nombre:'',ronda:0,paso:'',noventa:0,ab:{}};
let S,capa=null,MT=null,tRep=0;
const DEV={on:false,n:10,vel:1,pausa:false,id:0,antes:null};
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const G=()=>S.G,P=i=>S.G.pl[i],nom=i=>esc(P(i).name),vivos=()=>G().pl.map((p,i)=>i).filter(i=>P(i).alive),de=r=>vivos().filter(i=>P(i).role===r),esMalo=i=>!!R[P(i).role].malo;
const lista=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' y '+a[a.length-1];
const yo=()=>S.net&&RED.gente.find(p=>p.id===S.net.pid),soyNarr=()=>!!(S.net&&RED.g&&RED.g.narr===S.net.pid),nomId=id=>RED.g.nombres?.[id]||RED.gente.find(p=>p.id===id)?.name||'Alguien',avId=(id,m)=>av(RED.g.avs?.[id]??RED.gente.find(p=>p.id===id)?.a??0,m);
const cuantos=()=>S.v==='sala'?RED.gente.length-(RED.g?.narr?1:0):S.names.length;
const cfg=()=>S.cfg||recom(Math.max(MIN,Math.min(MAX,cuantos())));
const calma=matchMedia('(prefers-reduced-motion:reduce)').matches;
function toast(t){$('aviso').innerHTML=`<p>${esc(t)}</p>`;clearTimeout(toast.t);toast.t=setTimeout(()=>$('aviso').innerHTML='',3500)}
const DIA=['news','alcalde','debate','voto','tiro','heredero','fin'];
function pinta_(arriba){
 const f=S.v==='game'?G().fase:S.v==='mesa'?RED.g?.pub?.fase:'';
 document.body.className=(DIA.includes(f)||S.v==='album'&&S.sol?'dia ':'')+(S.v==='home'?'portada':'');
 app.innerHTML=V[S.v]();if(arriba){app.querySelector('main')?.classList.add('in');scrollTo(0,0)}
 pintaCapa();pintaDev();
 if(S.net&&S.G&&S.G.net)publica(S.net.code,pubDe(S.G));
 if(!DEV.on)LS.set('ronca2',S);tic();
}
function pintaCapa(){$('capa').innerHTML=!capa?'':capa.r?`<div class="full"><div class="voltea">${carta(capa.r)}</div>${btn('nocapa',capa.b||'Esconder','b go')}</div>`:`<div class="full"><h2 style="text-align:center">${capa.t}</h2><p style="text-align:center">${capa.p}</p>${capa.x}${btn('nocapa','Me quedo','plano')}</div>`}
function muta(fn){S.H.push(JSON.stringify(S.G));if(S.H.length>40)S.H.shift();fn(S.G);pinta_(true)}
function empezar(pl,net){
 S.G={pl,net:!!net,noche:0,fase:'',N:null,love:null,caldo:true,chupito:true,guard:null,yayo:false,alc:null,alcHecho:false,news:[],tiros:[],luego:'',votos:{},t:null,fin:null,_d:0};
 S.H=[];S.v='game';noche(S.G);pinta_(true);
}
/* Lo que ven los demás: nunca incluye nada secreto de la noche */
function pubDe(g){const t=g.t,c=['debate','voto'].includes(g.fase);return{fase:g.fase==='tiro'?'news':g.fase,noche:g.noche,muertos:g.pl.filter(p=>!p.alive).map(p=>({id:p.id,r:p.role})),news:g.news.map(x=>({id:g.pl[x.i].id,por:x.por})),alc:g.alc==null?null:g.pl[g.alc].id,fin:g.fin,t:c?{left:Math.round(t.left),run:!!t.end,k:t.k||0}:null}}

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
   await docP(code).set({estado:'sala',narr:null,ronda:0,t:Date.now(),cartas:{},pub:{fase:''}});
  }else{
   const d=await docP(code).get();
   if(!d.exists){if(db.conectada)await db.conectada(code);db.cierra?.();S.ocupado=false;S.v='home';S.msg='No hay ninguna partida con ese código. Repásalo.';return pinta_(true)}
  }
  if(db.conectada)await espera(300);
  const gente=orden(await colG(code).get()),mio=gente.find(p=>p.id===pid);
  if(gente.some(p=>p.id!==pid&&p.name.toLowerCase()===name.toLowerCase())){S.ocupado=false;S.msg=`Ya hay alguien que se llama ${name}. Ponte un mote.`;return pinta_()}
  if(gente.length>MAX&&!mio){S.ocupado=false;S.msg='El pueblo está lleno: ya sois 19.';return pinta_()}
  let a=0;while(gente.some(p=>p.id!==pid&&p.a===a))a++;
  await docP(code+'/gente/'+pid).set({name,at:mio?.at||Date.now(),a:mio?.a??a,visto:mio?.visto||0});
  S.net={code,pid,name};S.nombre=name;S.ronda=0;S.G=null;S.cfg=null;S.v='sala';S.ocupado=false;conecta();
 }catch(e){S.ocupado=false;S.msg=fallo(e);db.cierra?.();pinta_()}
}
async function limpia(){if(RED.db.conectada)return;try{const q=await RED.db.collection('partidas').where('t','<',Date.now()-2592e5).limit(10).get();for(const d of q.docs){for(const p of(await colG(d.id).get()).docs)await docP(d.id+'/gente/'+p.id).delete();await docP(d.id).delete()}}catch{}}
const vistos=new Set();
function conecta(){
 vistos.clear();let t=setTimeout(()=>toast('Tarda en conectar. Revisa la cobertura.'),10000);
 escucha(S.net.code,()=>{clearTimeout(t);evalua()},e=>{clearTimeout(t);toast(fallo(e))});
}
const ENRED=['sala','reparto','sobre','mesa','espera','game','cargando'];
function evalua(){
 if(!S.net||!ENRED.includes(S.v))return;const g=RED.g,antes=S.v+S.ronda+(g?.pub?.fase||'');
 if(!g||!yo()){if(RED.db.conectada&&!g){if(!evalua.t)evalua.t=setTimeout(()=>{evalua.t=0;if(S.net&&!RED.g){RED.g=null;evalua.ya=1;evalua();evalua.ya=0}},9000);if(!evalua.ya)return}const m=g?'Has salido de la partida.':'Esa partida ya no existe.';suelta();RED.db.cierra?.();S.net=null;S.G=null;S.v='home';S.msg=m;return pinta_(true)}
 if(g.estado==='sala'){S.v='sala';S.G=null;S.H=[]}
 else{
  if(S.ronda!==g.ronda){S.ronda=g.ronda;S.G=null;S.H=[];S.open=false;S.paso=g.cartas[S.net.pid]||soyNarr()?'reparto':'mesa';if(S.paso==='reparto')trasReparto(()=>{S.paso='sobre';evalua()})}
  if(S.paso==='reparto'){if(S.v==='reparto')return;S.v='reparto'}
  else if(soyNarr())S.v=S.G?'game':'espera';
  else{
   S.v=S.paso==='sobre'?'sobre':'mesa';
   const p=g.pub,k=p.noche+p.fase+p.t?.k;if(p.t&&MT?.k!==k)MT={k,left:p.t.left,end:p.t.run?Date.now()+p.t.left*1000:0};if(!p.t)MT=null;
  }
 }
 if(S.v==='game'&&antes.startsWith('game'))return;
 if(S.v==='sobre'&&antes.startsWith('sobre'))return;
 pinta_(antes!==S.v+S.ronda+(g.pub?.fase||''));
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
const picks=(k,ids,no=[])=>`<div class="picks">${ids.map(i=>btn('pick',`${av(P(i).av)}<span>${nom(i)}</span>`,'vec'+(elegido(k,i)?' on'+(mortal.includes(k)?' x':''):''),`data-k="${k}" data-i="${i}" aria-pressed="${elegido(k,i)}" ${no.includes(i)?'disabled':''}`)).join('')}</div>`;
const elegido=(k,i)=>{const x=G().fase==='noche'?G().N.sel[k]:G().sel;return Array.isArray(x)?x.includes(i):x===i};
const equipo=r=>`<span class="eq ${R[r].malo?'malo':''}">${r==='albino'?'Va por libre':R[r].malo?'Equipo chuchos':'Equipo pueblo'}</span>`;
const carta=r=>{const x=R[r];return`<div class="carta"><div class="marco">${ill(r)}<div class="tit"><h2>${x.n}</h2>${equipo(r)}</div><dl><div><dt>Qué haces</dt><dd>${x.que}</dd></div><div><dt>Cuándo te llaman</dt><dd>${x.cuando}</dd></div><div><dt>Cómo ganas</dt><dd>${x.gana}</dd></div><div><dt>Consejo del ayuntamiento</dt><dd>${x.tip}</dd></div></dl></div></div>`};
const sobre=t=>`<button class="sobre" data-a="abrir" aria-label="Abrir el sobre">${SOBRE(t)}<div class="hoja"></div><svg class="solapa" viewBox="0 0 320 220"><path d="M8 0h304q12 4 4 14L174 124q-14 10-28 0L4 14Q-4 4 8 0z" fill="#f7e4b8" stroke="#d8bd82" stroke-width="3"/></svg><svg class="lacre" viewBox="-40 -40 80 80">${SELLO()}</svg></button>`;
const top_=(t,a='home',l='Salir')=>`<div class="top">${btn(a,l,'plano')}<b>${t}</b></div>`;
const det=(id,t,x,c='papel')=>`<details class="${c}" id="${id}"${S.ab[id]?' open':''}><summary>${t}</summary>${x}</details>`;
function chuleta(){const g=G();return det('chu','Chuleta del narrador (que no la vean)',g.pl.map(p=>p).map((p,i)=>`<div class="${p.alive?'':'dead'}">${av(p.av,!p.alive)}<b>${esc(p.name)}</b><span>${R[p.role].n}${g.alc===i?'<br>Alcalde':''}${g.love&&g.love.includes(i)?'<br>Tortolito':''}</span></div>`).join(''),'papel sheet')}
const amorNota=()=>{const g=G();return g.love&&g.pl[g.love[0]].alive?nota(`Recuerda, tortolitos: ${nom(g.love[0])} y ${nom(g.love[1])}. Si cae uno, cae el otro.`):''};
const reloj=m=>`<div class="reloj"><div class="clock" id="clk" role="timer">0:00</div>${m?`<div class="row">${btn('menos','−30 s')}${btn('play',G().t.end?'Pausa':'Empezar')}${btn('mas','+30 s')}</div>`:''}</div>`;
const corro=a=>`<div class="corro">${a.join('')}</div>`;
const confeti=`<div class="conf">${Array.from({length:26},(_,i)=>`<i style="left:${(i*37)%100}%;background:${ROPA[i%9]};animation-delay:-${(i*.53)%3.4}s"></i>`).join('')}</div>`;
const pareja=(a,b)=>`<div class="par">${av(a)}<svg class="cor" viewBox="-32 -28 64 60">${cor(0,0,1,'#ff5d47')}</svg>${av(b)}</div>`;
const finLista=l=>`<div class="papel lista"><h3>Quién era quién</h3>${l.map(p=>`<div class="${p.m?'dead':''}">${av(p.av,p.m)}<b>${esc(p.name)}</b><span>${R[p.role].n}</span></div>`).join('')}</div>`;
const fichas=(n,c)=>{const d=baraja(Math.max(n,MIN),c);return`<div class="fichas">${Object.keys(R).map(r=>[r,d.filter(x=>x===r).length]).filter(x=>x[1]).map(([r,k])=>`<span><span class="mini">${ill(r)}</span>${k} × ${R[r].n}</span>`).join('')}</div>`};
function panelCfg(n){const c=cfg(),ok=cfgOk(Math.max(n,MIN),c);return`<div class="papel"><h3>${n<MIN?`Reparto para ${MIN}, el mínimo`:S.cfg?`Vuestro reparto para ${n}`:`Reparto recomendado para ${n}`}</h3>${fichas(n,c)}${n>=MIN&&!ok?'<p class="err">Así no cuadra: sobran papeles o los chuchos llegan a la mitad.</p>':''}</div>`+(n>=MIN?det('cfg','Cambiar los papeles',`<div class="row"><b class="f">Chuchos Hambrientos</b>${btn('lob','−','b redondo','data-d="-1" aria-label="Un chucho menos"')}<b>${c.lobos}</b>${btn('lob','+','b redondo','data-d="1" aria-label="Un chucho más"')}</div>${ESP.map(r=>`<div class="row"><b class="f">${R[r].n}</b>${btn('esp',c.esp.includes(r)?'Quitar':'Añadir','b',`data-r="${r}" aria-label="${c.esp.includes(r)?'Quitar':'Añadir'} ${R[r].n}"`)}</div>`).join('')}${S.cfg?btn('reco','Volver al recomendado','plano'):''}`):'')}
const vuelo=n=>`<div class="vuelo">${Array.from({length:n},(_,i)=>`<i style="--x:${(i%5-2)*72}px;--y:${70+Math.floor(i/5)*46}px;--r:${(i*47)%60-30}deg;animation-delay:${i*.13}s">${SOBRE('')}</i>`).join('')}</div>`;
const plaza=(l,x='')=>`<div class="plaza">${l.map(p=>`<div class="vec ${p.nuevo?'nuevo':''}">${p.b||''}${av(p.a)}<span>${esc(p.name)}</span>${p.i?`<i>${p.i}</i>`:''}</div>`).join('')}${x}</div>`;

/* ---------- Turnos de noche ---------- */
const es=r=>`Es ${lista(de(r).map(nom))}`;
const T_={
 dormir:g=>({t:`<div class="hero esc">${PORTADA}<div class="madera"><h2>Noche ${g.noche}</h2></div></div>`+lee(g.noche===1?'Se hace de noche. Todo el pueblo cierra los ojos y se pone a roncar. No vale mirar.':'Vuelve la noche. Los que seguís en pie, ojos cerrados y a roncar.')+nota('Espera a que haya silencio antes de seguir.'),ok:1,b:'Ya roncan todos'}),
 celestino:g=>({t:hero('celestino',R.celestino.n,es('celestino'))+lee('Se despierta el Celestino. Señala a las dos personas que van a ser tortolitos.')+picks('celestino',vivos()),ok:(g.N.sel.celestino||[]).length===2,b:'Celestino, a roncar'}),
 tortolitos:g=>({t:pareja(P(g.love[0]).av,P(g.love[1]).av)+madera('Los tortolitos',`${nom(g.love[0])} y ${nom(g.love[1])}`)+lee('El Celestino se duerme. Voy a tocar la cabeza a los dos tortolitos. Abrid los ojos, miraos y volved a dormir.')+nota('Tócales la cabeza. No se enseñan la carta.')+(esMalo(g.love[0])!==esMalo(g.love[1])?nota('Son de equipos distintos: ganan si acaban siendo los dos últimos en pie.'):''),ok:1,b:'Tortolitos, a roncar'}),
 cotilla:g=>{const s=g.N.sel.cotilla;return{t:hero('cotilla',R.cotilla.n,es('cotilla'))+lee('Se despierta la Cotilla y pega el ojo a la mirilla. Señala a quién quieres espiar.')+picks('cotilla',vivos().filter(i=>P(i).role!=='cotilla'))+(s!=null?btn('show',`Enseñarle la carta de ${nom(s)}`,'b',`data-i="${s}"`):''),ok:s!=null,b:'Cotilla, a roncar'}},
 segurata:g=>({t:hero('segurata',R.segurata.n,es('segurata'))+lee('Se despierta el Segurata. Señala a quién proteges esta noche.')+picks('segurata',vivos(),g.guard!=null?[g.guard]:[])+(g.guard!=null&&P(g.guard).alive?nota(`No puede repetir con ${nom(g.guard)}.`):''),ok:g.N.sel.segurata!=null,b:'Segurata, a roncar'}),
 lobos:g=>{const l=vivos().filter(esMalo);return{t:hero('lobo',l.length>1?'Los chuchos':'El chucho',`${l.length>1?'Son':'Es'} ${lista(l.map(nom))}`)+lee('Se despiertan los chuchos. En silencio, poneos de acuerdo y señalad a quién os zampáis.')+picks('lobos',vivos().filter(i=>!esMalo(i)))+(de('insomne').length?nota(`La Insomne (${nom(de('insomne')[0])}) puede estar espiando. No la delates.`):''),ok:1,b:g.N.sel.lobos==null?'No se zampan a nadie':'Chuchos, a roncar'}},
 albino:g=>({t:hero('albino',R.albino.n,es('albino'))+lee('Se despierta solo el Chucho Rubio de Bote. Señala a otro chucho si te lo quieres zampar.')+(de('lobo').length?picks('albino',de('lobo')):nota('Ya no quedan más chuchos. Léelo igual para despistar.')),ok:1,b:g.N.sel.albino==null?'No se zampa a nadie':'Rubio, a roncar'}),
 mistica:g=>{const v=g.N.sel.lobos,salvo=v!=null&&v===g.N.sel.segurata;return{t:hero('mistica',R.mistica.n,es('mistica'))+lee('Se despierta la Mística. Esta es la víctima de esta noche. ¿Usas el caldito? ¿Usas el chupito chungo?')+
  (v==null?nota('Esta noche no hay víctima. Díselo con un gesto.'):salvo?nota(`Atacaron a ${nom(v)}, pero el Segurata lo protegía. Dile que no hay víctima.`):nota(`Señálale a ${nom(v)}.`)+(g.caldo?btn('cura',g.N.cura?`Caldito servido: ${nom(v)} se salva`:`Dar el caldito a ${nom(v)}`,g.N.cura?'b go':'b',`aria-pressed="${g.N.cura}"`):''))+
  (g.caldo?'':nota('El caldito ya está gastado.'))+(g.chupito?`<h3>Chupito chungo para…</h3>`+picks('chupito',vivos().filter(i=>P(i).role!=='mistica')):nota('El chupito ya está gastado.')),ok:1,b:g.N.cura||g.N.sel.chupito!=null?'Mística, a roncar':'No usa nada, a roncar'}}
};
const POR={chuchos:'a bocados de los chuchos',chupito:'por un chupito chungo',pena:'de pena, por su tortolito',tiro:'de un escopetazo',voto:'por votación del pueblo'};
const FIN={pueblo:['¡Gana el pueblo!','No queda ni un chucho. Verbena esta noche en la plaza.','cazurro'],chuchos:['¡Ganan los chuchos!','El pueblo ya no puede con ellos. Barriga llena y siesta.','lobo'],albino:['¡Gana el Rubio de Bote!','Se los ha merendado a todos, amigos incluidos.','albino'],amor:['¡Ganan los tortolitos!','Se quedan el pueblo entero para ellos dos.','celestino'],nadie:['No gana nadie','El pueblo queda vacío. Se alquila.','yayo']};
const caidos=(l,x)=>l.length?`<div class="picks" style="grid-template-columns:repeat(${Math.min(3,l.length)},minmax(0,1fr))">${l.map(p=>`<div class="vec dead" style="--k:1">${av(p.av,1).replace('<svg','<svg style="width:92px"')}<b>${esc(p.name)}</b><i>${R[p.role].n}</i></div>`).join('')}</div>`:x;

/* ---------- Pantallas ---------- */
const ES_CODIGO='maxlength="9" autocomplete="off" autocapitalize="characters" spellcheck="false" style="font:400 26px/1 \'Lilita One\',sans-serif;text-align:center;text-transform:uppercase;letter-spacing:.08em"';
const V={
 home:()=>`<main class="port"><h1>El pueblo ronca</h1>${PORTADA}<section>
  ${S.msg?`<p class="err">${esc(S.msg)}</p>`:''}
  ${S.net&&!DEV.on?btn('volver',`Volver a la partida ${esc(S.net.code)}`,'b go'):S.G&&S.G.fase!=='fin'?btn('seguir','Seguir la partida a medias','b go'):''}
  ${btn('crearred',`<svg viewBox="60 -34 280 304">${AYTO.replace(/^<svg[^>]*>|<\/svg>$/g,'')}</svg><span><b>Crear partida</b><span>Cada uno con su móvil. Entráis en el pueblo con un código.</span></span>`,'b modo')}
  ${btn('crear',`<svg viewBox="0 0 320 220">${SOBRE('').replace(/^<svg[^>]*>|<\/svg>$/g,'')}<g transform="translate(160 112) scale(1.3)">${SELLO()}</g></svg><span><b>Un solo teléfono</b><span>Se pasa de mano en mano para ver las cartas.</span></span>`,'b modo')}
  <form id="fc" class="papel"><h3>¿Te han pasado un código?</h3><div class="row"><input class="f" id="code" placeholder="CÓDIGO" aria-label="Código de la partida" ${ES_CODIGO}><button class="b go" style="width:auto;min-height:54px">Entrar</button></div></form>
  <div class="row" style="justify-content:center;flex-wrap:wrap">${btn('papeles','Papeles y reglas','plano')}${btn('album','Modo desarrollador','plano')}</div></section></main>`,
 papeles:()=>`${top_('Papeles','home','Volver')}<main><div class="papel"><h2>Cómo se juega</h2><p>De noche, los chuchos eligen a quién se zampan y los papeles con poderes hacen lo suyo. De día, el pueblo debate, vota y echa a alguien. El narrador no juega: dirige con el guion de su móvil.</p><p>El primer día se elige Alcalde. Su voto vale doble y, si cae, nombra heredero.</p></div>${Object.keys(R).map(r=>`<div>${carta(r)}<p style="text-align:center;padding-top:12px;font-weight:800">En el juego clásico: ${R[r].c}</p></div>`).join('')}</main>`,
 alta:()=>`${top_(S.quiero?'Partida '+esc(S.quiero):'Nueva partida','home','Volver')}<main><div class="hero">${busto('alcalde')}<div class="madera"><h2 style="font-size:27px">Oficina de empadronamiento</h2></div></div>${dice(S.quiero?'¿A quién tengo el disgusto de apuntar en el pueblo?':'¿Quién funda el pueblo? Nombre, y sin apellidos raros.')}
  <form id="fa" style="display:grid;gap:14px"><input id="nombre" maxlength="14" placeholder="Tu nombre o mote" aria-label="Tu nombre" autocomplete="off" value="${esc(S.nombre)}" enterkeyhint="go">${S.msg==='sinred'?`<div class="err">Este móvil no tiene acceso a la partida en directo. Hace falta haber iniciado sesión en Claude y tener permiso para usar este juego.</div>`:S.msg?`<p class="err">${esc(S.msg)}</p>`:''}<button class="b go" ${S.ocupado?'disabled':''}>${S.ocupado?'Buscando el sello…':S.quiero?'Empadronarme':'Fundar el pueblo'}</button></form>${S.msg==='sinred'&&!S.quiero?btn('sinred','Jugar con código sin conexión'):''}</main>`,
 cargando:()=>`${top_('Volviendo al pueblo','dejar','Salir')}<main>${madera('Llamando al ayuntamiento…')}</main>`,
 sala:()=>{const g=RED.g,l=RED.gente,nr=l.find(p=>p.id===g.narr),soy=soyNarr(),n=l.length-(nr?1:0);
  return`${top_('Sala del pueblo','salirred')}<main><div class="papel" style="gap:4px;justify-items:center"><b>Código para entrar</b><div class="codigo">${esc(S.net.code)}</div>${btn('copiared',window.claude?.use?'Copiar':'Invitar con un enlace','plano')}</div>
  ${nr?`<div class="madera"><h2 style="font-size:27px">${soy?'Tú eres el narrador':`El narrador es ${esc(nr.name)}`}</h2>${soy?btn('nonarro','Dejar de ser narrador','plano'):'<p>Hacedle caso, que manda mucho.</p>'}</div>`:`<div class="madera" style="display:grid;gap:8px"><h2 style="font-size:27px">Se busca narrador</h2><p>No juega, pero lo sabe todo.</p>${btn('narro','Yo seré el narrador','b go')}</div>`}
  <div>${AYTO}${plaza(l.map(p=>({...p,nuevo:!vistos.has(p.id),i:p.id===g.narr?'Narrador':p.id===S.net.pid?'Tú':'',b:soy&&p.id!==S.net.pid?btn('echafuera','×','kick',`data-i="${esc(p.id)}" aria-label="Quitar a ${esc(p.name)}"`):''})))}</div>
  ${soy?panelCfg(n):dice(l.length<MIN+1?`Somos ${l.length}. Hacen falta ${MIN} jugadores y un narrador. Id cogiendo número, que esto es un ayuntamiento.`:nr?`Ya somos ${n} jugadores. ${esc(nr.name)} repartirá los sobres cuando le parezca. Paciencia, que está almorzando.`:'Ya somos bastantes, pero falta alguien que narre. No os peleéis todos a la vez.')}</main>
  ${soy?`<div class="bar">${btn('repartired',n<MIN?`Faltan ${MIN-n} jugadores`:n>MAX?'Sobra gente: máximo 18':'Repartir los sobres','b go',n>=MIN&&n<=MAX&&cfgOk(n,cfg())?'':'disabled')}</div>`:''}`},
 reparto:()=>{const l=S.net?RED.g.orden.map(id=>({name:nomId(id),a:RED.g.avs[id]})):S.names.map((name,a)=>({name,a}));
  return`<main style="padding-top:20px">${madera('Reparto de sobres','El ayuntamiento abre la ventanilla. Milagro.')}<div>${AYTO}${vuelo(l.length)}${plaza(l)}</div></main>`},
 sobre:()=>{const r=RED.g.cartas[S.net.pid];return S.open?`<main style="padding-top:16px"><div class="voltea">${carta(r)}</div></main><div class="bar">${btn('visto','Entendido, guardar el sobre','b go')}</div>`:
  `<main style="padding-top:22px">${madera('Abre tu sobre del ayuntamiento')}<div class="grande" style="animation-delay:.1s">${sobre('A la atención de '+esc(S.net.name))}</div>${dice('Aquí descubrirás tu función en el pueblo. No se admiten reclamaciones, cambios ni sobornos de menos de 50 euros.')}${nota('Ábrelo sin que mire nadie. Ni tu madre.')}</main>`},
 espera:()=>{const g=RED.g,l=g.orden.map(id=>RED.gente.find(p=>p.id===id)).filter(Boolean),k=l.filter(p=>p.visto===g.ronda).length;
  return`${top_('Partida '+esc(S.net.code),'salirred')}<main><div class="hero">${busto('alcalde')}<div class="madera"><h2 style="font-size:27px">Eres el narrador</h2><p>${k} de ${l.length} sobres abiertos</p></div></div>${dice('Tú no tienes sobre: tienes poder. Cuando todos hayan leído el suyo, manda a dormir al pueblo.')}<div>${plaza(l.map(p=>({...p,i:p.visto===g.ronda?'Ya sabe':'Leyendo…'}))).replace('class="plaza"','class="plaza" style="margin:0;border-radius:24px"')}</div></main><div class="bar">${btn('jugarred',k<l.length?'Empezar sin esperar más':'Empezar la primera noche','b go')}</div>`},
 mesa:()=>{const g=RED.g,p=g.pub,r=g.cartas[S.net.pid],m=(p.muertos||[]).find(x=>x.id===S.net.pid),mu=id=>(p.muertos||[]).some(x=>x.id===id),viv=g.orden.filter(id=>!mu(id));let t='';
  const f=p.fase;
  if(f==='cartas')t=madera('Todos leyendo su sobre')+dice(`Cara de póker. ${esc(nomId(g.narr))} empezará en cuanto acabéis.`);
  if(f==='noche')t=`<div class="hero esc">${PORTADA}<div class="madera"><h2>Noche ${p.noche}</h2></div></div>`+dice(m?'Los fantasmas no duermen. Puedes mirar, pero ni mu.':'A roncar. Cierra los ojos y ábrelos solo si te llama el narrador.');
  if(f==='news'){const l=p.news.map(x=>({name:nomId(x.id),av:g.avs[x.id],role:p.muertos.find(y=>y.id===x.id).r}));t=madera(l.length?(l.length>1?'Han caído':'Ha caído'):'Hoy no falta nadie')+caidos(l,corro(viv.slice(0,10).map(id=>avId(id))))+dice(l.length?p.news.map(x=>`${esc(nomId(x.id))}, ${POR[x.por]}.`).join(' '):'Nadie ha caído. Milagro.')}
  if(f==='alcalde'||f==='heredero')t=hero('alcalde',f==='alcalde'?'Elegid Alcalde':'El Alcalde ha caído')+dice(f==='alcalde'?'Su voto valdrá doble. Prometed lo que haga falta, como siempre.':'Está nombrando heredero. Es el momento de hacerle la pelota.');
  if(f==='debate')t=madera('A debatir')+reloj()+corro(viv.slice(0,12).map(id=>avId(id)))+dice('Acusa, defiéndete y miente lo justo.');
  if(f==='voto')t=madera('A votar')+reloj()+corro(viv.slice(0,12).map(id=>avId(id)))+dice('A la de tres, señala a quien quieres echar.');
  if(f==='fin'){const F=FIN[p.fin];t=confeti+hero(F[2],F[0])+dice(F[1])+finLista(g.orden.map(id=>({name:nomId(id),av:g.avs[id],role:g.cartas[id],m:mu(id)})))}
  if(!r)t=nota('Has llegado con la partida empezada. Mira, aprende y entra en la siguiente.')+t;else if(m&&f!=='fin')t=nota('Has caído. Ahora eres un fantasma: puedes mirar, pero no chivarte.')+t;
  return`${top_('Narra '+esc(nomId(g.narr)),'salirred')}<main>${t}${f==='fin'?'':det('pue',`El pueblo: ${viv.length} en pie`,g.orden.map(id=>{const x=(p.muertos||[]).find(y=>y.id===id);return`<div class="${x?'dead':''}">${avId(id,!!x)}<b>${esc(nomId(id))}</b><span>${x?R[x.r].n:p.alc===id?'Alcalde':''}</span></div>`}).join(''),'papel sheet')}</main>${r&&f!=='fin'?`<div class="bar">${btn('micartared','Ver mi carta','b go')}</div>`:''}`},
 crear:()=>{const n=S.names.length,ok=n>=MIN&&cfgOk(n,cfg());
  return`${top_(S.mode==='uno'?'Un solo teléfono':'Sin conexión','home','Volver')}<main>${madera('¿Quién vive en el pueblo?')}
  <form class="row" id="fn"><input class="f" id="name" maxlength="14" placeholder="Nombre" aria-label="Nombre del jugador" autocomplete="off" enterkeyhint="done"><button class="b go" style="width:auto;min-height:54px">Añadir</button></form>
  ${S.msg?`<p class="err">${esc(S.msg)}</p>`:''}
  <div class="fichas">${S.names.map((x,i)=>btn('quita',`${av(i)}${esc(x)} ×`,'av',`data-i="${i}" aria-label="Quitar a ${esc(x)}"`)).join('')}</div>
  ${S.narr?nota(`Narra ${esc(S.narr)}: se queda con este móvil y no recibe sobre.`):dice(n?'El narrador no se apunta. ¿No sabéis quién narra? Apuntaos todos y que decida la suerte.':'Apunta a los jugadores en el orden en que estáis sentados. El narrador no se apunta.')}
  ${n>MIN&&!S.narr?btn('sorteo','Sortear el narrador'):S.narr?btn('devuelve',`Que ${esc(S.narr)} juegue`,'plano'):''}${panelCfg(n)}</main>
  <div class="bar">${btn('repartir',n<MIN?`Faltan ${MIN-n} jugadores`:'Repartir los sobres','b go',ok?'':'disabled')}</div>`},
 codigo:()=>`${top_('Sin conexión','atras','Atrás')}<main>${madera('Que todos pongan este código')}<div class="papel"><div class="codigo" style="font-size:clamp(38px,12vw,56px)">${pinta(S.join.code)}</div></div>${dice('Lo escriben en la portada y luego cada uno toca su número. Díselos en voz alta:')}<div class="papel lista">${S.names.map((x,i)=>`<div><h2 style="width:40px">${i+1}</h2>${av(i)}<b>${esc(x)}</b></div>`).join('')}</div></main><div class="bar">${btn('jugar','Todos tienen carta: empezar','b go')}</div>`,
 numero:()=>`${top_(pinta(S.join.code),'home','Volver')}<main>${madera('¿Qué número te ha dado el narrador?')}${nota('Elige bien: este móvil solo puede abrir un sobre en cada partida.')}<div class="picks">${Array.from({length:S.join.n},(_,i)=>btn('num',`${av(i)}<span style="font-size:22px">${i+1}</span>`,'vec'+(S.seat===i?' on':''),`data-i="${i}"`)).join('')}</div></main><div class="bar">${btn('coger',S.seat==null?'Toca tu número':`Soy el ${S.seat+1}, dame mi sobre`,'b go',S.seat==null?'disabled':'')}</div>`,
 micarta:()=>`${top_('Jugador '+(S.seat+1))}<main>${S.open?`<div class="voltea">${carta(S.join.cartas[S.seat])}</div>`:madera('Abre tu sobre del ayuntamiento')+sobre('Al vecino número '+(S.seat+1))+dice('Aquí descubrirás tu función en el pueblo. No se admiten reclamaciones ni sobornos de menos de 50 euros.')}</main>${S.open?`<div class="bar">${btn('cerrar','Esconder mi carta','b go')}</div>`:''}`,
 pasar:()=>{const i=S.pass,x=esc(S.names[i]);return`${top_(`Sobre ${i+1} de ${S.names.length}`,'atras','Atrás')}<main>${S.open?`<div class="voltea">${carta(S.join.cartas[i])}</div>`:`<div class="row madera" style="justify-content:center">${av(i).replace('<svg','<svg style="width:64px;flex:none"')}<h2>Pásale el móvil a ${x}</h2></div>`+sobre('A la atención de '+x)+dice(['Abre tu sobre: aquí descubrirás tu función en el pueblo. Sin reclamaciones.','El ayuntamiento te ha buscado ocupación. Ya era hora.','Sobre oficial. Si sale chucho, disimula.','Tu destino, sellado y con dos copias. La otra la hemos perdido.'][i%4])+nota('Los demás, a mirar al techo.')}</main>${S.open?`<div class="bar">${btn('siguiente',i+1<S.names.length?'Visto, esconder y pasar':'Visto, esconder','b go')}</div>`:''}`},
 alnarrador:()=>`${top_('Sobres repartidos','atras','Atrás')}<main>${hero('alcalde',`Dadle el móvil ${S.narr?'a '+esc(S.narr):'al narrador'}`)}${lee('Todos tenéis ya vuestra carta. Acordaos de quién sois y no se lo digáis a nadie.')}${nota('A partir de aquí el móvil enseña los papeles de todos.')}</main><div class="bar">${btn('jugar','Soy el narrador, empezar','b go')}</div>`,
 album:()=>`${top_('Modo desarrollador','home','Volver')}<main><div class="papel"><h2>Partida simulada</h2><p>Unos vecinos inventados juegan solos una partida entera. Puedes pausar, ir paso a paso y cambiar entre lo que ve el narrador y lo que ve un jugador.</p><div class="row"><b class="f">Jugadores</b>${btn('devn','−','b redondo','data-d="-1" aria-label="Un jugador menos"')}<b>${DEV.n}</b>${btn('devn','+','b redondo','data-d="1" aria-label="Un jugador más"')}</div>${btn('devini','Simular la partida','b go')}</div>
  ${madera('Todas las ilustraciones','Toca una carta para verla entera')}<div class="album">${Object.keys(R).map(r=>btn('vercarta',`${ill(r)}<span>${R[r].n}</span>`,'',`data-r="${r}"`)).join('')}<div class="carta" style="padding:6px;border-radius:18px"><div>${ill('alcalde')}</div><b style="display:block;text-align:center;padding:6px">El Alcalde</b></div></div>
  ${btn('sol',S.sol?'Ver el cielo de noche':'Ver el cielo de día')}<div class="hero esc">${PORTADA}</div><div class="hero esc">${AYTO}</div><div>${SOBRE('El sobre oficial')}</div>${corro(Array.from({length:18},(_,i)=>av(i)))}<h3>Los mismos, ya de fantasmas</h3>${corro(Array.from({length:18},(_,i)=>av(i,1)))}</main>`,
 game:()=>{const g=G();let t='',b='',cab='Noche '+g.noche;
  if(g.fase==='noche'){const x=T_[g.N.s[g.N.i]](g);t=x.t+amorNota();b=btn('paso',x.b,'b go',x.ok?'':'disabled')}
  else{cab='Día '+g.noche;const viv=vivos();
  if(g.fase==='news'){const am=g.luego==='dia'&&!g.desp;
   t=madera(g.news.length?(g.news.length>1?'Han caído':'Ha caído'):'Hoy no falta nadie')+caidos(g.news.map(x=>P(x.i)),corro(viv.slice(0,10).map(i=>av(P(i).av))))+lee((am?'Amanece. Todo el pueblo se despierta. ':'')+(g.news.length?g.news.map(x=>`${nom(x.i)} ha caído, ${POR[x.por]}. Era ${R[P(x.i).role].n}.`).join(' '):g.luego==='noche'?'Hoy no se va nadie del pueblo.':'Esta noche no ha caído nadie. Milagro.'))+(g.aviso?nota('Solo para ti: '+esc(g.aviso)):'')+(g.news.length?nota('Los que han caído ya no hablan ni votan.'):'');b=btn('sigue','Seguir','b go')}
  if(g.fase==='tiro'){const i=g.tiros[0];t=hero('escopetas',R.escopetas.n,'Es '+nom(i))+lee(`${nom(i)}, eras el Escopetas. Antes de irte, dispara. ¿A quién te llevas?`)+picks('tiro',viv);b=btn('tiro','¡Pum!','b go',g.sel==null&&viv.length?'disabled':'')}
  if(g.fase==='heredero'){t=hero('alcalde','El Alcalde ha caído','Era '+nom(g.alc))+lee(`${nom(g.alc)}, eras el Alcalde. ¿A quién le dejas la vara de mando?`)+picks('h',viv);b=btn('hereda','Nombrar heredero','b go',g.sel==null?'disabled':'')}
  if(g.fase==='alcalde'){t=hero('alcalde','Elegid Alcalde')+lee('El pueblo necesita Alcalde. ¿Quién se presenta? A la de tres, señalad a vuestro candidato.')+picks('a',viv)+nota('El voto del Alcalde vale doble todo el juego.');b=btn('alcalde','Nombrar Alcalde','b go',g.sel==null?'disabled':'')+btn('sinalc','Jugar sin Alcalde','plano')}
  if(g.fase==='debate'){t=madera('A debatir')+reloj(1)+corro(viv.slice(0,12).map(i=>av(P(i).av)))+lee('¿Quién tiene pinta de chucho? Acusad, defendeos y mentid lo justo.')+amorNota();b=btn('avotar','Pasar a la votación','b go')}
  if(g.fase==='voto'){const l=lider(g);t=madera('A votar')+lee('A la de tres, señalad a quién echáis. Una, dos y tres.')+reloj(1)+`<p style="font-weight:800">Toca un nombre por cada voto que reciba.${g.alc!=null?` El del Alcalde (${nom(g.alc)}) suma dos.`:''}</p><div class="voto">${viv.map(i=>`<div>${btn('voto',`${av(P(i).av)}<span>${nom(i)}</span><i>${g.votos[i]||0}</i>`,'b n'+(l.i===i||(l.empate||[]).includes(i)?' max':''),`data-i="${i}" data-d="1"`)}${btn('voto','−','b redondo',`data-i="${i}" data-d="-1" aria-label="Quitar un voto a ${nom(i)}"`)}</div>`).join('')}</div>`+(l.empate?nota('Hay empate. Votad otra vez entre los empatados o no echéis a nadie.'):'')+amorNota();b=(l.i!=null?btn('echar','Echar a '+nom(l.i),'b go'):'')+btn('nadie','Hoy no se echa a nadie',l.i!=null?'plano':'b')}
  if(g.fase==='fin'){const f=FIN[g.fin];cab='Fin';t=confeti+hero(f[2],f[0])+lee(f[1])+finLista(g.pl.map(p=>({...p,m:!p.alive})));b=btn('otra',g.net?'Otra: volver todos a la sala':'Otra con los mismos','b go')}
  }
  return`${top_(cab,g.net?'salirred':'home')}<main>${t}${g.fase==='fin'?'':chuleta()}</main><div class="bar">${b}${S.H.length&&g.fase!=='fin'?btn('undo','Deshacer el último paso','plano'):''}</div>`}
};

/* ---------- Acciones ---------- */
const ir=v=>{S.v=v;S.msg='';S.open=false;capa=null;pinta_(true)};
const editaCfg=fn=>{S.cfg=JSON.parse(JSON.stringify(cfg()));fn(S.cfg);pinta_()};
const cambiaN=()=>{S.cfg=null;S.msg=''};
const copia=(t,b)=>navigator.clipboard?.writeText(t).then(()=>b.textContent='Copiado',()=>b.textContent='No se ha podido: díctalo');
const Acc={
 home:()=>DEV.on?finDev():ir('home'),papeles:()=>ir('papeles'),album:()=>ir('album'),seguir:()=>ir('game'),sol:()=>{S.sol=!S.sol;pinta_()},
 crearred:()=>{S.quiero=null;ir('alta')},crear:()=>{S.mode='uno';ir('crear')},sinred:()=>{S.mode='multi';ir('crear')},atras:()=>{clearTimeout(tRep);ir('crear')},
 volver:()=>{S.v='cargando';S.msg='';pinta_(true);reconecta()},
 narro:()=>{if(!RED.g.narr)envia(docP(S.net.code).update({narr:S.net.pid}))},nonarro:()=>envia(docP(S.net.code).update({narr:null})),
 echafuera:d=>envia(docP(S.net.code+'/gente/'+d.i).delete()),repartired:repartirRed,copiared:(d,b)=>{if(window.claude?.use||DEV.on)return copia(S.net.code,b);const url=(location.protocol==='https:'?location.origin+location.pathname:WEB)+'#'+S.net.code;if(navigator.share)navigator.share({title:'El pueblo ronca',text:'Entra en el pueblo con el código '+S.net.code,url}).catch(()=>{});else copia(url,b)},
 visto:()=>{S.open=false;S.paso='mesa';const p=yo();envia(docP(S.net.code+'/gente/'+S.net.pid).update({visto:RED.g.ronda}));evalua()},
 micartared:()=>{capa={r:RED.g.cartas[S.net.pid],b:'Esconder mi carta'};pintaCapa()},
 jugarred:()=>{const g=RED.g;empezar(g.orden.map(id=>({id,name:nomId(id),av:g.avs[id],role:g.cartas[id],alive:true})),1)},
 salirred:()=>{if(DEV.on)return finDev();capa={t:'¿Te vas del pueblo?',p:soyNarr()?'Eres el narrador: sin ti la partida se queda parada.':'Puedes volver al inicio y entrar otra vez, o dejar la partida del todo.',x:btn('alinicio','Ir al inicio y volver luego','b')+btn('dejar','Dejar la partida','b go')};pintaCapa()},
 alinicio:()=>{suelta();RED.db?.cierra?.();ir('home')},
 dejar:async()=>{const n=S.net,s=soyNarr();if(n&&RED.db){try{if(s&&RED.g.estado==='sala')await docP(n.code).update({narr:null});await docP(n.code+'/gente/'+n.pid).delete()}catch{}}suelta();RED.db?.cierra?.();S.net=null;S.G=null;ir('home')},
 nocapa:()=>{capa=null;pintaCapa()},vercarta:d=>{capa={r:d.r,b:'Volver al álbum'};pintaCapa()},
 quita:d=>{S.names.splice(d.i,1);cambiaN();pinta_()},
 sorteo:()=>{S.narr=S.names.splice(azar(S.names.length),1)[0];cambiaN();pinta_()},
 devuelve:()=>{if(S.names.length>=MAX)S.msg='Ya sois 18, el máximo.';else{S.names.push(S.narr);S.narr='';cambiaN()}pinta_()},
 lob:d=>editaCfg(c=>c.lobos=Math.max(1,Math.min(6,c.lobos+ +d.d))),esp:d=>editaCfg(c=>c.esp=c.esp.includes(d.r)?c.esp.filter(x=>x!==d.r):[...c.esp,d.r]),reco:()=>{S.cfg=null;pinta_()},
 repartir:()=>{S.join=leerCodigo(hacerCodigo(S.names.length,cfg(),azar(4096)));S.pass=0;S.net=null;if(S.mode!=='uno')return ir('codigo');ir('reparto');trasReparto(()=>S.v==='reparto'&&ir('pasar'))},
 num:d=>{S.seat=+d.i;pinta_()},
 coger:()=>{const k='silla-'+S.join.code;if(LS.get(k)==null)LS.set(k,S.seat);ir('micarta')},
 abrir:(d,b)=>{if(b.classList.contains('abre'))return;b.classList.add('abre');setTimeout(()=>{if(['sobre','pasar','micarta'].includes(S.v)){S.open=true;pinta_(true)}},calma?50:1050/(DEV.on?DEV.vel:1))},cerrar:()=>{S.open=false;pinta_(true)},
 siguiente:()=>{S.pass++;ir(S.pass<S.names.length?'pasar':'alnarrador')},
 jugar:()=>empezar(S.names.map((name,i)=>({name,av:i,role:S.join.cartas[i],alive:true}))),
 show:d=>{capa={r:P(+d.i).role,b:'Tapar'};pintaCapa()},
 undo:()=>{S.G=JSON.parse(S.H.pop());pinta_(true)},
 pick:d=>{const g=G(),i=+d.i,k=d.k;if(g.fase!=='noche')g.sel=g.sel===i?null:i;
  else if(k==='celestino'){const a=g.N.sel[k]||[];g.N.sel[k]=a.includes(i)?a.filter(x=>x!==i):[...a,i].slice(-2)}
  else{g.N.sel[k]=g.N.sel[k]===i?null:i;if(k==='lobos')g.N.cura=false}pinta_()},
 cura:()=>{G().N.cura=!G().N.cura;pinta_()},
 paso:()=>muta(g=>{if(g.N.s[g.N.i]==='celestino')g.love=g.N.sel.celestino;if(++g.N.i>=g.N.s.length){g.desp=false;amanece(g)}}),
 sigue:()=>muta(g=>{g.desp=true;sigue(g)}),
 tiro:()=>muta(g=>{g.tiros.shift();g.news=[];g.aviso='';if(g.sel!=null){mata(g,g.sel,'tiro');g.fase='news'}else sigue(g)}),
 hereda:()=>muta(g=>{g.alc=g.sel;sigue(g)}),alcalde:()=>muta(g=>{g.alc=g.sel;g.alcHecho=true;debate(g)}),sinalc:()=>muta(g=>{g.alcHecho=true;debate(g)}),
 avotar:()=>muta(votar),
 voto:d=>{const v=G().votos;v[d.i]=Math.max(0,(v[d.i]||0)+ +d.d);pinta_()},
 echar:()=>muta(g=>{g.news=[];g.aviso='';mata(g,lider(g).i,'voto');g.luego='noche';g.fase='news'}),
 nadie:()=>muta(g=>{g.news=[];g.luego='noche';sigue(g)}),
 otra:()=>{const n=S.G.net;S.G=null;S.H=[];if(!n)return ir('crear');envia(docP(S.net.code).set({...RED.g,estado:'sala',narr:null,cartas:{},t:Date.now(),pub:{fase:''}}))},
 play:()=>{const t=G().t;if(t.end){t.left=Math.max(0,(t.end-Date.now())/1000);t.end=0}else{if(t.left<=0)t.left=30;t.end=Date.now()+t.left*1000;sonido()}t.k=(t.k||0)+1;pinta_()},
 menos:()=>tiempo(-30),mas:()=>tiempo(30),
 devn:d=>{DEV.n=Math.max(MIN,Math.min(MAX,DEV.n+ +d.d));pinta_()},devini:()=>iniciaDev(),devpausa:()=>{DEV.pausa=!DEV.pausa;pintaDev()},devpaso:()=>{DEV.pausa=true;pasoDev();pintaDev()},devvel:()=>{DEV.vel=DEV.vel===1?2:DEV.vel===2?5:1;pintaDev()},
 devver:()=>{capa=null;S.net.pid=S.net.pid==='b0'?'b1':'b0';S.net.name=nomId(S.net.pid);S.paso='mesa';S.v=S.net.pid==='b0'?(S.G?'game':'espera'):'mesa';evalua();pinta_(true)},devfin:()=>finDev()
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
function pintaDev(){$('dev').innerHTML=!DEV.on?'':`${btn('devpausa',DEV.pausa?'Seguir':'Pausa','go')}${btn('devpaso','Un paso','')}${btn('devvel',`Velocidad ×${DEV.vel}`,'')}${RED.g?.estado==='juego'&&!['reparto','sobre'].includes(S.v)?btn('devver',S.net.pid==='b0'?'Ver como jugador':'Ver como narrador',''):''}${btn('devfin','Cerrar','')}`}
async function iniciaDev(){
 suelta();clearTimeout(tRep);_ult='';_pend=null;DEV.antes=DEV.antes||{S,db:RED.db};DEV.on=true;DEV.pausa=false;DEV.w=0;RED.modo='falsa';RED.db=redFalsa();
 S={...NUEVO,ab:{},net:{code:'DEMO',pid:'b1',name:BOTS[1]},v:'sala'};
 await docP('DEMO').set({estado:'sala',narr:null,ronda:0,t:0,cartas:{},pub:{fase:''}});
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
 if(S.v==='sobre'){if(!S.open)return app.querySelector('.sobre')?.click();if(DEV.w++<1)return;DEV.w=0;return Acc.visto()}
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
 if(g.fase==='news')guion.push(Acc.sigue);
 if(['tiro','heredero','alcalde'].includes(g.fase)){if(v.length)pon(()=>g.sel=uno_(v));guion.push(Acc[{tiro:'tiro',heredero:'hereda',alcalde:'alcalde'}[g.fase]])}
 if(g.fase==='debate')guion.push(Acc.play,()=>{},Acc.avotar);
 if(g.fase==='voto'){const m=v.filter(esMalo),x=g._x??=azar(3)&&m.length?uno_(m):uno_(v);guion.push(Acc.play);for(let i=0;i<3;i++)pon(()=>{g.votos[x]=(g.votos[x]||0)+Math.ceil(v.length/5);const o=uno_(v.filter(j=>j!==x));if(o!=null&&!i)g.votos[o]=1});guion.push(Acc.echar)}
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
