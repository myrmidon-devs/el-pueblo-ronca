/* Pixel art del juego. Las imágenes de img/ se generan con los programas de arte/ */
const K='#1b2036',ROPA=['#ff5d47','#2f8f94','#f6b92b','#3a5a94','#8c2d5a','#5e8a3a','#e5782c','#6fe0e0','#a8501d'];
const im=(f,w,h,x=0,y=0)=>`<image href="img/${f}.png" x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="none"/>`;
const lam=(vb,x,t='',ar='xMidYMid meet')=>`<svg viewBox="${vb}" preserveAspectRatio="${ar}" ${t?`role="img" aria-label="${t}"`:'aria-hidden="true"'}>${x}</svg>`;
const ill=(f,m='slice')=>lam('0 0 413 504',im(f,413,504),'','xMidYMin '+m);
const busto=r=>lam('0 0 791 504',im(r+'-ancha',791,504));
/* Naipe completo: dibujo, marco del equipo y nombre en la placa */
const EQ=f=>f.startsWith('lobo')?['chuchos','Equipo chuchos','#b02c3c']:f==='albino'?['libre','Va por libre','#7a4a9a']:['pueblo',f==='alcalde'?'Lo elige el pueblo':'Equipo pueblo','#2f7f6c'];
function naipe(f,nombre){
 const p=nombre.split(' ');let l=[nombre],mejor=99;
 if(nombre.length>13)for(let i=1;i<p.length;i++){const a=p.slice(0,i).join(' '),b=p.slice(i).join(' '),m=Math.max(a.length,b.length);if(m<mejor){mejor=m;l=[a,b]}}
 const t=Math.min(l.length>1?44:54,700/Math.max(...l.map(x=>x.length))),e=EQ(f);
 return`<svg viewBox="0 0 474 714" class="naipe" role="img" aria-label="${nombre}. ${e[1]}">${im(f,413,504,30,46)}${im('marco-'+e[0],474,714)}<g text-anchor="middle" fill="#3a1c1a" font-family="Young Serif,serif" font-size="${t}">${l.map((x,i)=>`<text x="237" y="${l.length>1?612+i*45:638}">${x}</text>`).join('')}</g></svg>`;
}
const mini=r=>lam('65 85 270 270',im(r,413,504),'','xMidYMid slice');
/* Vecinos: una hoja con 24 personajes y, debajo, sus fantasmas */
const VECINOS=['Labriego','Hortelana','Farolera','Panadero','La yaya','El maletas','Gallinero','Pescador','Florista','Mochilero','Barrendera','El abuelo','Jardinero','Aviadora','La del gato','El galán','Caperuza','El del pan','La frutera','Pastelero','Pastora','Punki','Cartera','Músico'];
const NV=VECINOS.length,hoja=im('vecinos',56*NV,136);
const av=(i,m)=>lam(`${i%NV*56} ${m?68:0} 56 68`,hoja);
const vecino=(i,m)=>lam(`${i%NV*56} ${m?68:0} 56 68`,`<ellipse cx="${i%NV*56+28}" cy="${(m?68:0)+63.5}" rx="14" ry="3.500" fill="#0a0d20" opacity=".45"/>`+hoja);
/* Tres vecinos, cada uno con su móvil encendido en la mano */
const MOVIL=(x,y,c)=>`<g transform="translate(${x} ${y})" shape-rendering="crispEdges"><path fill="#14111c" d="M1 0h9v1h1v15h-1v1H1v-1H0V1h1z"/><path fill="${c}" d="M2 2h7v11H2z"/><path fill="#fff" d="M3 3h2v4H3z"/><path fill="#8b93b5" d="M4 14h3v1H4z"/></g>`;
const CUADRILLA=lam('0 0 132 74',[[21,3,3,'#ffd34c'],[4,77,3,'#7ce08a'],[16,38,6,'#6fd6ef']].map(([v,x,y,c])=>`<svg x="${x}" y="${y}" width="56" height="68" viewBox="${v*56} 0 56 68">${hoja}</svg>${MOVIL(x+36.5,y+41,c)}`).join('')).replace('<svg','<svg class="trio"');
const CORAZON=lam('0 0 32 30',im('corazon',32,30)).replace('<svg','<svg class="cor"');
/* El pueblo dormido, en capas: fondo, lobo que respira y parpadea, luna con su halo, zetas y farolas que titilan */
const VILLA=im('pueblo',1024,1024)+[[326,790],[706,790],[504,966]].map(([x,y],i)=>`<circle class="luz" style="animation-delay:-${i*1.3}s" cx="${x}" cy="${y}" r="${i<2?74:44}" fill="url(#luzF)"/>`).join('')
 +`<g class="asoma">${im('pueblo-lobo',354,280,30,226)}<g class="pesta" shape-rendering="crispEdges"><path fill="#827ca4" d="M218 340h36v28h-36zM280 338h28v28h-28z"/><path fill="#1b1528" d="M220 356h32v5h-32zM282 354h24v5h-24z"/></g></g>`;
const LUCES=`<defs><radialGradient id="luzF"><stop offset="0" stop-color="#ffd976" stop-opacity=".55"/><stop offset="1" stop-color="#ffc04a" stop-opacity="0"/></radialGradient><radialGradient id="luzL"><stop offset=".5" stop-color="#a9c4e8" stop-opacity=".42"/><stop offset="1" stop-color="#7ea2d8" stop-opacity="0"/></radialGradient></defs>`;
const PORTADA=`<svg viewBox="0 0 1024 1024" class="villa" role="img" aria-label="Un pueblo dormido bajo la luna, con un chucho enorme asomado detrás de las montañas">${LUCES}${VILLA}<g class="lunaza"><circle cx="796" cy="194" r="212" fill="url(#luzL)"/>${im('luna',284,284,654,52)}</g><g class="zz">${im('pueblo-z',128,196,528,70)}</g></svg>`;
const PUEBLO=lam('0 218 1024 662',LUCES+VILLA,'Un pueblo dormido, con un chucho enorme asomado a las montañas').replace('<svg','<svg class="villa"');
/* La plaza; si el pueblo tiene nombre, cuelga de la fachada en un letrero de madera */
const lapiz=document.createElement('canvas').getContext('2d');
const rotulo=n=>{lapiz.font='400 100px "Young Serif",Georgia,serif';const t=Math.min(14,11600/Math.max(1,lapiz.measureText(n).width)),y=180+t*.34;return im('letrero',136,34,92,158)+[['#2c1409',.9],['#fff0cc',0]].map(([c,d])=>`<text x="160" y="${y+d}" text-anchor="middle" font-family="Young Serif,Georgia,serif" font-size="${t}" fill="${c}">${esc(n)}</text>`).join('')};
const PLAZA=n=>lam('0 0 320 355',im('plaza',320,355)+(n?rotulo(n):''),'La plaza de noche, con el ayuntamiento'+(n?' de '+esc(n):'')+', puestos con farolillos y una fuente');
const AYTO=lam('76 12 168 196',im('plaza',320,355));
const OFICINA=lam('0 0 300 215',im('oficina',300,215),'El alcalde atiende en la ventanilla de empadronamiento','xMidYMin slice');
const LUNA=im('luna',148,148,-74,-74),SOL=im('sol',166,166,-83,-83);
const CIELO=lam('0 0 135 270',im('noche',135,270),'','xMidYMin slice').replace('<svg','<svg class="noc"')+lam('0 0 135 270',im('dia',135,270),'','xMidYMin slice').replace('<svg','<svg class="dia_"');
const SELLO=(e=1)=>im('lacre',80*e,80*e,-40*e,-40*e),SOLAPA=im('solapa',320,156);
/* Sobre sin cerrar (la solapa y el lacre van aparte para poder abrirlos) y sobre ya cerrado */
const CUERPO=t=>lam('0 0 320 236',im('sobre',320,220)+(t?im('cinta',272,52,24,176)+`<text x="160" y="204" text-anchor="middle" font-family="Young Serif,serif" font-size="19" fill="#fff3d6">${t}</text>`:''));
const SOBRE=t=>CUERPO(t).replace('</svg>',SOLAPA+`<g transform="translate(160 118) scale(.9)">${SELLO()}</g></svg>`);
