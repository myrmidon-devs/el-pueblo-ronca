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
const mini=r=>lam('120 50 200 200',im(r,413,504),'','xMidYMid slice');
/* Vecinos: una hoja con 24 personajes y, debajo, sus fantasmas */
const VECINOS=['Labriego','Hortelana','Farolera','Panadero','La yaya','El maletas','Gallinero','Pescador','Florista','Mochilero','Barrendera','El abuelo','Jardinero','Aviadora','La del gato','El galán','Caperuza','El del pan','La frutera','Pastelero','Pastora','Punki','Cartera','Músico'];
const NV=VECINOS.length,hoja=im('vecinos',56*NV,136);
const av=(i,m)=>lam(`${i%NV*56} ${m?68:0} 56 68`,hoja);
const vecino=(i,m)=>lam(`${i%NV*56} ${m?68:0} 56 68`,`<ellipse cx="${i%NV*56+28}" cy="${(m?68:0)+63.5}" rx="14" ry="3.500" fill="#0a0d20" opacity=".45"/>`+hoja);
const CORAZON=lam('0 0 32 30',im('corazon',32,30)).replace('<svg','<svg class="cor"');
const zeta=(x,y,e)=>`<path transform="translate(${x} ${y}) scale(${e})" fill="#fff3d6" shape-rendering="crispEdges" d="M0 0h6v1H0zM4 1h1v1H4zM3 2h1v1H3zM2 3h1v1H2zM1 4h1v1H1zM0 5h6v1H0zM4.500 0H6v2H4.500zM0 4h1.500v2H0z"/>`;
const PORTADA=`<svg viewBox="0 0 400 390" role="img" aria-label="Un pueblo dormido bajo la luna, con un chucho enorme asomado detrás de las casas">${im('portada1',400,390)}<g class="zz">${zeta(230,66,3)}${zeta(204,38,5)}</g><g class="asoma">${im('portada2',187,176,0,112)}</g>${im('portada3',400,390)}</svg>`;
const PUEBLO=lam('0 104 400 276',im('portada1',400,390,0,84)+`<g class="asoma">${im('portada2',187,176,0,112)}</g>`+im('portada3',400,390),'Un pueblo dormido bajo la luna, con un chucho enorme asomado');
const PLAZA=lam('0 0 320 355',im('plaza',320,355),'La plaza del pueblo de noche, con el ayuntamiento, puestos con farolillos y una fuente');
const AYTO=lam('76 12 168 196',im('plaza',320,355));
const OFICINA=lam('0 0 300 215',im('oficina',300,215),'El alcalde atiende en la ventanilla de empadronamiento','xMidYMin slice');
const LUNA=im('luna',190,190,-95,-95),SOL=im('sol',166,166,-83,-83);
const CIELO=lam('0 0 135 270',im('noche',135,270),'','xMidYMin slice').replace('<svg','<svg class="noc"')+lam('0 0 135 270',im('dia',135,270),'','xMidYMin slice').replace('<svg','<svg class="dia_"');
const SELLO=(e=1)=>im('lacre',80*e,80*e,-40*e,-40*e),SOLAPA=im('solapa',320,156);
/* Sobre sin cerrar (la solapa y el lacre van aparte para poder abrirlos) y sobre ya cerrado */
const CUERPO=t=>lam('0 0 320 236',im('sobre',320,220)+(t?im('cinta',272,52,24,176)+`<text x="160" y="204" text-anchor="middle" font-family="Young Serif,serif" font-size="19" fill="#fff3d6">${t}</text>`:''));
const SOBRE=t=>CUERPO(t).replace('</svg>',SOLAPA+`<g transform="translate(160 118) scale(.9)">${SELLO()}</g></svg>`);
