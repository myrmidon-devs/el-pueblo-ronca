/* Papeles, códigos sin conexión y reglas de la partida */
/* ---------- Papeles ---------- */
const R={
 lobo:{n:'El Chucho Hambriento',c:'el lobo',malo:1,que:'Cada noche te despiertas con los demás chuchos y elegís en silencio a quién os zampáis.',cuando:'Todas las noches.',tip:'De día pon cara de no haber roto un plato y acusa a otro.',gana:'Ganáis cuando no queda pueblo que os plante cara.'},
 albino:{n:'El Chucho Rubio de Bote',c:'el lobo albino',malo:1,que:'Cazas con los chuchos, pero vas a tu bola. Una noche sí y otra no te despiertas a solas y puedes zamparte a otro chucho.',cuando:'Todas las noches con los chuchos, y tú solo en las noches 2, 4, 6…',tip:'Que los chuchos no sospechen de ti. Ni el pueblo. Ni nadie.',gana:'Ganas solo si eres el único que queda en pie.'},
 cazurro:{n:'El Cazurro',c:'el aldeano',que:'No tienes poderes. Tienes boina, voto y una opinión sobre todo.',cuando:'Nunca. Duermes como un tronco.',tip:'Observa quién calla demasiado y quién habla demasiado.',gana:'Ganas con el pueblo, cuando no quede ningún chucho.'},
 cotilla:{n:'La Cotilla de la Mirilla',c:'la vidente',que:'Cada noche señalas a una persona y el narrador te enseña su carta.',cuando:'Todas las noches.',tip:'Ayuda al pueblo sin cantar mucho: si los chuchos te pillan, eres la cena.',gana:'Ganas con el pueblo, cuando no quede ningún chucho.'},
 mistica:{n:'La Mística',c:'la bruja',que:'Tienes un caldito que salva a la víctima de esa noche y un chupito chungo que se carga a quien quieras. Cada uno sirve una sola vez.',cuando:'Todas las noches, después de los chuchos.',tip:'Puedes salvarte a ti y puedes usar los dos la misma noche.',gana:'Ganas con el pueblo, cuando no quede ningún chucho.'},
 escopetas:{n:'El Escopetas',c:'el cazador',que:'Cuando te eliminan, sea como sea, disparas y te llevas a alguien contigo.',cuando:'No te despiertas. Actúas al caer.',tip:'Ve pensando a quién apuntas, por si acaso.',gana:'Ganas con el pueblo, cuando no quede ningún chucho.'},
 celestino:{n:'El Celestino',c:'Cupido',que:'La primera noche eliges a dos tortolitos. Puedes ser uno de ellos. Si uno cae, el otro se muere de pena.',cuando:'Solo la primera noche.',tip:'Después juegas como un cazurro más.',gana:'Ganas con el pueblo, cuando no quede ningún chucho.'},
 segurata:{n:'El Segurata',c:'el protector',que:'Cada noche proteges a alguien de los chuchos. Puedes protegerte a ti, pero no repetir persona dos noches seguidas.',cuando:'Todas las noches, antes que los chuchos.',tip:'Piensa a quién querrían zamparse esta noche.',gana:'Ganas con el pueblo, cuando no quede ningún chucho.'},
 yayo:{n:'El Yayo Correoso',c:'el anciano',que:'Eres tan duro de roer que aguantas el primer ataque de los chuchos. Al segundo, caes.',cuando:'Nunca. Ni con un tractor te despiertan.',tip:'La votación, el chupito y la escopeta sí te tumban a la primera.',gana:'Ganas con el pueblo, cuando no quede ningún chucho.'},
 insomne:{n:'La Insomne',c:'la niña',que:'Mientras los chuchos están despiertos, puedes entreabrir los ojos y espiar.',cuando:'Nadie te llama. Espías en el turno de los chuchos.',tip:'Con disimulo: si te pillan mirando, seguramente seas la siguiente.',gana:'Ganas con el pueblo, cuando no quede ningún chucho.'}
};
const ESP=['albino','cotilla','mistica','escopetas','celestino','segurata','yayo','insomne'],MIN=6,MAX=18;
function recom(n){
 const e=['cotilla','mistica','escopetas'];
 if(n>=8)e.push('celestino'); if(n>=10)e.push('segurata'); if(n>=11)e.push('albino'); if(n>=13)e.push('yayo'); if(n>=14)e.push('insomne');
 return{lobos:n<7?1:n<16?2:3,esp:e};
}
const baraja=(n,c)=>{const d=[...Array(c.lobos).fill('lobo'),...ESP.filter(x=>c.esp.includes(x))];while(d.length<n)d.push('cazurro');return d};
const malos=c=>c.lobos+(c.esp.includes('albino')?1:0);
const cfgOk=(n,c)=>c.lobos>=1&&c.lobos+c.esp.length<=n&&malos(c)*2<n;

/* ---------- Código: lleva dentro el reparto entero, así no hace falta conexión entre móviles ---------- */
const AB='23456789ABCDEFGHJKLMNPQRSTUVWXYZ',M=(1n<<35n)-1n,A=0x2545F491Dn|1n;
let INV=1n;for(let i=0;i<7;i++)INV=INV*(2n-A*INV)&M;
const suma=x=>{let h=7;for(let i=0;i<27;i++)h=(h*33+Number(x>>BigInt(i)&1n)*(i+3))%251;return BigInt(h)};
function hacerCodigo(n,c,seed){
 let x=BigInt(seed)<<15n|BigInt(n-MIN)<<11n|BigInt(c.lobos)<<8n;ESP.forEach((e,i)=>{if(c.esp.includes(e))x|=1n<<BigInt(i)});
 let y=x<<8n|suma(x);y^=y>>18n;y=y*A&M;y^=y>>18n;
 let s='';for(let i=0;i<7;i++){s=AB[Number(y&31n)]+s;y>>=5n}return s;
}
function leerCodigo(s){
 s=s.toUpperCase().replace(/[^0-9A-Z]/g,'');if(s.length!==7)return null;
 let y=0n;for(const ch of s){const k=AB.indexOf(ch);if(k<0)return null;y=y<<5n|BigInt(k)}
 y^=y>>18n;y=y*INV&M;y^=y>>18n;const x=y>>8n;if(suma(x)!==(y&255n))return null;
 const n=Number(x>>11n&15n)+MIN,c={lobos:Number(x>>8n&7n),esp:ESP.filter((e,i)=>x>>BigInt(i)&1n)};
 if(n>MAX||!cfgOk(n,c))return null;
 return{code:s,n,cfg:c,cartas:mezclar(baraja(n,c),Number(x>>15n))};
}
function mezclar(d,seed){
 let a=(seed+1)*2654435761>>>0;const r=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 for(let i=d.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[d[i],d[j]]=[d[j],d[i]]}return d;
}
const azar=n=>crypto.getRandomValues(new Uint32Array(1))[0]%n;
const pinta=c=>c.slice(0,3)+'-'+c.slice(3);

/* ---------- Motor de la partida ---------- */
function noche(g){
 g.noche++;g.fase='noche';const s=['dormir'],hay=r=>de(r).length;
 if(g.noche===1&&hay('celestino'))s.push('celestino','tortolitos');
 if(hay('cotilla'))s.push('cotilla'); if(hay('segurata'))s.push('segurata');
 s.push('lobos');
 if(hay('albino')&&g.noche%2===0)s.push('albino');
 if(hay('mistica')&&(g.caldo||g.chupito))s.push('mistica');
 g.N={s,i:0,sel:{},cura:false};
}
function mata(g,i,por){
 if(i==null||!g.pl[i].alive)return;g.pl[i].alive=false;g.news.push({i,por});
 if(g.pl[i].role==='escopetas')g.tiros.push(i);
 if(g.love&&g.love.includes(i))mata(g,g.love.find(x=>x!==i),'pena');
}
function amanece(g){
 const {sel,cura}=g.N,v=sel.lobos;g.news=[];g.aviso='';
 g.guard=sel.segurata??null;
 if(v!=null){
  if(v===sel.segurata)g.aviso=`Los chuchos fueron a por ${g.pl[v].name}, pero el Segurata estaba allí. No digas a quién atacaron.`;
  else if(cura)g.aviso=`La Mística ha salvado a ${g.pl[v].name}. No digas a quién atacaron.`;
  else if(g.pl[v].role==='yayo'&&!g.yayo){g.yayo=true;g.aviso=`${g.pl[v].name} es el Yayo y ha aguantado el primer mordisco. No lo digas en alto.`}
  else mata(g,v,'chuchos');
 }
 if(cura)g.caldo=false;
 mata(g,sel.albino,'chuchos');
 if(sel.chupito!=null){g.chupito=false;mata(g,sel.chupito,'chupito')}
 g.papeletas=null;g.fase='news';g.luego='dia';cuenta(g,true);
}
function gana(g){
 const a=vivos(),w=a.filter(esMalo),v=a.filter(i=>!esMalo(i)),alb=w.some(i=>g.pl[i].role==='albino'),nor=w.filter(i=>g.pl[i].role==='lobo');
 if(!a.length)return'nadie';
 const L=g.love&&g.pl[g.love[0]].alive&&g.love,mix=L&&esMalo(L[0])!==esMalo(L[1]);
 if(mix&&a.length===2)return'amor';
 if(!w.length)return'pueblo';
 if(!v.length)return nor.length?'chuchos':'albino';
 if(w.length>=v.length&&!mix&&!(alb&&nor.length)&&!de('escopetas').length&&!(de('mistica').length&&(g.chupito||g.caldo))&&!(g.alc!=null&&v.includes(g.alc)))return alb?'albino':'chuchos';
 return null;
}
function sigue(g){
 if(g.tiros.length){g.fase='tiro';g.sel=null;return}
 const f=gana(g);if(f){g.fase='fin';g.fin=f;return}
 if(g.alc!=null&&!g.pl[g.alc].alive){g.fase='heredero';g.sel=null;return}
 g.news=[];g.aviso='';
 if(g.luego==='noche')return noche(g);
 if(g.noche===1&&!g.alcHecho){g.fase='alcalde';g.sel=null;return}
 debate(g);
}
const debate=g=>{g.fase='debate';g.votos={};g.t={left:Math.min(300,Math.max(120,Math.round(vivos().length/3)*60)),end:0}};
const votar=(g,cand)=>{g.fase='voto';g.votos={};g.cand=Array.isArray(cand)?cand:null;g.vn=(g.vn||0)+1;g.papeletas=null;g.t={left:30,end:0}};
const claveVoto=g=>S.ronda+'-'+g.vn;
/* Quién ha votado a quién desde su móvil, ya con los números de cada uno */
function papeletas(g){
 if(!g.net)return[];const k=claveVoto(g),de=id=>g.pl.findIndex(p=>p.id===id);
 return RED.gente.filter(p=>p.vk===k&&p.voto).map(p=>({de:de(p.id),a:de(p.voto)})).filter(x=>x.de>=0&&x.a>=0&&x.de!==x.a&&g.pl[x.de].alive&&g.pl[x.a].alive&&(!g.cand||g.cand.includes(x.a)));
}
function recuento(g){const t={...g.votos};papeletas(g).forEach(x=>t[x.a]=(t[x.a]||0)+(g.alc===x.de?2:1));return t}
function lider(g){const e=Object.entries(recuento(g)).filter(x=>x[1]>0).sort((a,b)=>b[1]-a[1]);if(!e.length)return{};return e[1]&&e[1][1]===e[0][1]?{empate:e.filter(x=>x[1]===e[0][1]).map(x=>+x[0])}:{i:+e[0][0]}}

