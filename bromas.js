/* Banco de bromas. {N} es quien cae, {O} su tortolito y {P} el pueblo. Escribe siempre frases que valgan para cualquiera. */
const BROMAS={
/* --- Lo que lee el narrador de noche --- */
dormir1:['Se hace de noche en {P}. Todo el mundo cierra los ojos y a roncar. No vale mirar.','Última ronda, que el bar cierra. Ojos cerrados y a roncar todo el pueblo.','Cae la noche en {P}. Puertas cerradas, ojos cerrados y bocas abiertas, como en la siesta.','El sereno da las doce. Todos a la cama y ojos cerrados. El que mire, friega.'],
dormir:['Vuelve la noche. Los que seguís en pie, ojos cerrados y a roncar.','Otra noche en {P}. Contaos los dedos, cerrad los ojos y suerte.','Se apagan las luces. Dormid tranquilos… o como podáis. Ojos cerrados.','Noche cerrada. Echad la llave, el pestillo y la silla en la puerta. Ojos cerrados.','A la cama otra vez. Quedáis menos, así que hay más manta. Ojos cerrados.','El pueblo vuelve a roncar. Ojos cerrados, y el que se ría por la nariz es sospechoso.'],
celestino:['Se despierta el Celestino. Señala a las dos personas que van a ser tortolitos.','Celestino, abre los ojos y afina la puntería. Señala a los dos que se van a enamorar, quieran o no.','Se despierta el Celestino, con más flechas que vergüenza. Señala a dos tortolitos.'],
tortolitos:['El Celestino se duerme. Voy a tocar la cabeza a los dos tortolitos. Abrid los ojos, miraos y volved a dormir.','Celestino, a dormir. Ahora toco la cabeza a dos personas: abrid los ojos, enamoraos en tres segundos y volved a dormir.','El Celestino ronca. A quien le toque la cabeza, que abra los ojos y mire a su media naranja. Sin besos, que hay gente. Y a dormir.'],
cotilla:['Se despierta la Cotilla y pega el ojo a la mirilla. Señala a quién quieres espiar.','Cotilla, arriba. No es cotillear, es informarse. Señala de quién quieres saberlo todo.','Se despierta la Cotilla, que casualmente estaba regando a las tres de la mañana. Señala a quién espías.','Cotilla, abre los ojos y baja el volumen de la tele. ¿A quién le miramos la carta?','Se despierta la Cotilla, con la bata y la lupa. Señala a tu próximo expediente.'],
segurata:['Se despierta el Segurata. Señala a quién proteges esta noche.','Segurata, abre los ojos y mete barriga. ¿En qué puerta te plantas hoy?','Se despierta el Segurata. Con esas zapatillas no pasa nadie. Señala a quién proteges.','Segurata, arriba. ¿Quién está en la lista esta noche? Señala a quién proteges.'],
lobos:['Se despiertan los chuchos. En silencio, poneos de acuerdo y señalad a quién os zampáis.','Chuchos, abrid los ojos. La cocina está abierta. Señalad el plato del día, sin ladrar.','Se despiertan los chuchos, con la servilleta puesta. ¿A quién cenáis? Señalad en silencio.','Chuchos, arriba. Hoy hay menú de vecino, bebida y pan incluidos. Señalad a quién.','Se despiertan los chuchos y les suenan las tripas. Señalad la cena, sin babear al de al lado.','Chuchos, abrid los ojos. Dieta, mañana. ¿A quién os zampáis hoy?'],
albino:['Se despierta solo el Chucho Rubio de Bote. Señala a otro chucho si te lo quieres zampar.','Rubio de Bote, abre los ojos y atúsate el tupé. ¿Te sobra algún chucho? Señálalo.','Se despierta el Rubio, que la amistad la lleva regular. ¿Te zampas a otro chucho? Señálalo.'],
mistica:['Se despierta la Mística. Esta es la víctima de esta noche. ¿Usas el caldito? ¿Usas el chupito chungo?','Mística, abre los ojos y remueve la olla. Mira a quién se han zampado. ¿Caldito? ¿Chupito chungo?','Se despierta la Mística, con un tarro en cada mano y las etiquetas borradas. Esta es la víctima. ¿Caldito para salvar? ¿Chupito para otro?','Mística, arriba, que hay faena. Esta es la víctima. ¿Sacas el caldito, el chupito chungo o te haces la dormida?'],
/* --- Amanece --- */
amanece:['Amanece en {P}. Todo el mundo abre los ojos.','Canta el gallo, afónico, pero canta. Abrid los ojos.','Sale el sol y huele a tostadas. Y a algo más. Abrid los ojos.','Buenos días, {P}. Buenos para casi todos. Abrid los ojos.','Suena la campana de la iglesia. Alguien no se levanta. Abrid los ojos.','Ya es de día. Pasad lista antes del café. Abrid los ojos.'],
amanecebien:['Amanece en {P}. Abrid los ojos y contaos.','Canta el gallo. Abrid los ojos, y sin miedo.','Buenos días, {P}. Podéis abrir los ojos.','Sale el sol y el pan está caliente. Abrid los ojos.'],
nadie:['Esta noche no ha caído nadie. Milagro. El cura quiere apuntárselo.','Estáis todos. El de la funeraria ha pedido el día libre.','No falta nadie. Los chuchos han cenado pienso y están de un humor…','Ni un rasguño. El panadero ha vendido todas las barras por primera vez en semanas.','Todos vivos. Hay quien ya ha pedido que se celebre con dos días de fiesta.','Nadie ha caído. Alguien ha dormido con un ojo abierto, y no ha sido el tuerto.'],
/* --- Cómo ha caído cada uno --- */
chuchos:['A {N} se lo han llevado los chuchos. Solo han dejado una zapatilla y el mando de la tele.','Los chuchos han cenado {N} con guarnición. Dicen que un poco de sal no le habría ido mal.','En casa de {N} hay pelos hasta en el gotelé. Los chuchos no han dejado ni las migas.','{N} oyó un ruido y bajó a mirar. Como en las películas. Y acabó como en las películas.','Los chuchos llamaron a la puerta de {N} y dijeron que era el del gas. Y abrió.','{N} dejó la ventana abierta por el calor. A los chuchos les pareció una invitación.','De {N} queda un calcetín y una deuda en el bar. Los chuchos no se hacen cargo de la deuda.','{N} salió a tirar la basura en pijama. Los chuchos dicen que el pijama también estaba rico.'],
chupito:['A {N} le han dado un chupito chungo. Dijo «está fuertecito» y ya no dijo nada más.','{N} probó el licor casero de la Mística. Casero era. Licor, no se sabe.','La Mística invitó a {N} a una copita «para la digestión». Digestión no va a hacer falta.','{N} se bebió de un trago lo que ponía «no beber». Letra pequeña, mala combinación.','La Mística brindó con {N}. Solo bebió {N}. Qué detalle más feo.','A {N} le dieron un chupito de hierbas. Nadie preguntó de qué hierbas.'],
pena:['A {N} se le ha partido el corazón: {O} era su tortolito. Fueron felices y comieron poco.','{N} no puede vivir sin {O}. Literalmente. Eran tortolitos.','{N} cae de pena por {O}. Eran tortolitos y no se lo habían dicho ni a sus madres.','{O} era el tortolito de {N}, que ha puesto una canción triste y hasta ahí ha llegado.','{N} se va detrás de {O}. Ya compartían hasta la contraseña de las series.'],
tiro:['¡Pum! El Escopetas se lleva por delante a {N}. Apuntaba a una perdiz.','El Escopetas ha disparado a {N}. Dice que se le fue el dedo. Y el codo. Y el hombro.','¡Pum! {N} pasaba por allí. Mal día para pasear.','El Escopetas no se va solo: se lleva a {N} para tener conversación.','¡Pum! {N} se agachó tarde. El Escopetas lleva sin gafas desde el verano.'],
voto:['El pueblo ha votado y se va {N}. La democracia es muy bonita hasta que te toca.','{N}, recoge tus cosas. Lo ha decidido el pueblo a mano alzada, y alguno con las dos.','Se va {N}. El recuento ha sido limpio. La intención, ya no tanto.','El pueblo echa a {N}. Hay quien ha votado por justicia y quien lo ha hecho por aquella barbacoa.','{N} se despide del pueblo. Las llaves, en el buzón, y el táper, que lo devuelva.','{P} ha hablado: fuera {N}. Los de la última fila votaron sin saber qué se votaba.','Adiós, {N}. Tu defensa ha sido emocionante. No ha servido de nada, pero ha sido emocionante.','{N} a la calle. La próxima vez, trae croquetas a la votación.'],
noecha:['Hoy no se va nadie. El pueblo se ha hecho un lío y lo deja para mañana.','No hay acuerdo. Como en las reuniones de vecinos, se levanta la sesión.','Nadie se marcha. Los chuchos aplauden por lo bajini.','Hoy no se echa a nadie. Mucho ruido, mucho dedo y pocas nueces.'],
/* --- Pedir que enseñe la carta --- */
pide:['{N}, confiesa: ¿qué eras? Enséñanos tu carta.','Silencio en la plaza. {N}, ¿quién eras de verdad? Enseña tu carta.','Todos mirando a {N}. ¿Inocente o con pulgas? Saca esa carta.','{N}, últimas palabras no, que nos liamos. Enseña quién eras.','Redoble de tambor, que no tenemos tambor. {N}, enseña tu carta.','{N}, el pueblo exige pruebas. ¿Qué ponía en tu sobre?'],
pidenvarios:['Confesad: ¿qué erais? Enseñad vuestras cartas, de uno en uno.','Todos mirándolos. Enseñad las cartas, que el pueblo quiere cotillear.','Los que habéis caído, sacad las cartas. Con orden, que esto es un pueblo serio.'],
/* --- Cuando ya se ha visto quién era --- */
era_bien:['¡Era un chucho! Esta noche hay un plato menos que fregar.','¡Pleno! Ya decía yo que olía a perro mojado.','¡Toma ya! El pueblo ha acertado. Que alguien lo apunte, que no pasa nunca.','¡Un chucho! Eso explica lo de enterrar el jamón en el jardín.'],
era_mal:['Enhorabuena, habéis echado a alguien inocente. Los chuchos os mandan una cesta.','Inocente. Otra vez. A este paso el pueblo se vacía solo.','No era un chucho. Los que votaron, que lleven flores.','Ups. Era de los buenos. A ver quién se lo dice ahora a su madre.','Inocente. Los chuchos no han tenido ni que levantarse.'],
era_lobo:['Mira tú, un chucho menos. Y eso que decía ser alérgico.','Un chucho. Ahora se entiende lo de dar tres vueltas antes de sentarse.','¡Era un chucho! Y el veterinario, sin avisar a nadie.'],
era_albino:['¡El Rubio de Bote! Se va con el tupé intacto, que es lo que importa.','Era el Rubio. Engañaba al pueblo, a los chuchos y al peluquero.','¡El Rubio de Bote! Deja un vacío enorme y medio litro de laca.'],
era_cazurro:['Un cazurro de los de toda la vida. No sabía nada y no se callaba nada.','Dormía, opinaba y votaba. Era feliz y no lo sabía.','Era un cazurro. El pueblo pierde un voto y gana un aparcamiento.','No tenía poderes. Tenía boina, que abriga más.'],
era_cotilla:['¡La Cotilla! Se va con todos los secretos del pueblo y sin apagar la tele.','Era la Cotilla. A partir de hoy nadie sabrá quién aparca en doble fila.','¡La Cotilla! La mirilla se queda de guardia, en su honor.'],
era_mistica:['¡La Mística! Que nadie toque los botes de su nevera. Ninguno.','Era la Mística. No lo vio venir, y eso que tenía bola de cristal.','¡La Mística! El caldito se enfría y el pueblo se resfría.'],
era_escopetas:['¡El Escopetas! Y se va mirando mal a todo el mundo. Cuidado con ese dedo.','Era el Escopetas. Que nadie haga movimientos bruscos.'],
era_celestino:['¡El Celestino! Ya no habrá más bodas. El del salón de banquetes llora.','Era el Celestino. Juntó a medio pueblo y al otro medio lo separó.'],
era_segurata:['¡El Segurata! Protegía a todo el mundo y nadie le guardaba la espalda.','Era el Segurata. Ahora en {P} entra cualquiera. Hasta con chanclas.'],
era_yayo:['¡El Yayo! Aguantó una guerra, dos crisis y tres suegras.','Era el Yayo. Deja una mecedora moviéndose sola y mil batallitas a medias.'],
era_insomne:['¡La Insomne! Por fin va a dormir ocho horas seguidas.','Era la Insomne. Lo vio todo y no pudo contar nada. Qué faena.'],
adormir:['Ahora, atentos al narrador, y a dormir.','Se acabó el espectáculo. Escuchad al narrador y cada uno a su cama.','Venga, a casa, que mañana hay que madrugar. Escuchad al narrador.','Recoged las sillas. Escuchad al narrador, que se hace de noche.'],
aldia:['Lavaos la cara, que hay mucho que hablar.','Un café rápido y a la plaza, que hay tomate.','El día sigue. Alguien aquí ha desayunado demasiado bien.','Mirad al de al lado. ¿Tiene ojeras o tiene pulgas?'],
quedatiro:['Pero quietos todos: al Escopetas le queda un cartucho.','Que no se mueva nadie, que el Escopetas todavía puede disparar.'],
/* --- En el móvil de quien cae: primero cómo, luego quién era --- */
tu_chuchos:['Los chuchos te han dejado en los huesos.','Has sido la cena. Y sin postre.','Te han zampado mientras soñabas con croquetas.','Los chuchos te han puesto cinco estrellas en internet.'],
tu_chupito:['La Mística te ha dado un chupito y no era de los buenos.','Te bebiste el chupito chungo. Y encima dijiste «ponme otro».','Eso no era manzanilla.'],
tu_pena:['Se te ha partido el corazón. Por lo menos fue bonito.','Tu tortolito te esperaba arriba con dos hamacas.'],
tu_tiro:['El Escopetas te ha metido en su lista de la compra.','Perdigonazo. Y venías a por el pan.'],
tu_voto:['El pueblo te ha echado. Quédate con las caras.','Te han votado hasta los que te debían dinero.','Fuera del pueblo. Tu discurso ha hecho llorar, pero de risa.','Han señalado con el dedo. Y con muy mala educación.'],
tu1:['¡En la primera ronda! No te ha dado tiempo ni a calentar la silla.','Primera ronda y a la calle. El sobre aún estaba caliente.','Récord del pueblo: has durado menos que un pincho gratis.'],
tu_cazurro:['Eras un cazurro. Has dormido, has opinado y te vas. Una vida plena.','Con lo bien que dormías. Tu único poder era la almohada.','Ni lupa, ni pócimas, ni escopeta. Solo boina. Y ni con esas.'],
tu_cazurro1:['Lo único que has hecho es dormir. Y encima te eliminan en la primera ronda.','Una siesta y a la calle. Eso no es una partida, es un trámite.'],
tu_lobo:['Se te ha visto la cola. Te dijimos que disimularas.','Se acabó la barra libre. Entrega el babero y el tenedor.','Chucho al descubierto. Ha sido por el aliento, seguro.'],
tu_albino:['Tanto tupé para esto. El Rubio se retira con la laca puesta.','Ibas por libre y por libre te vas.'],
tu_cotilla:['Con todo lo que sabías… Llévate la lupa, que arriba también hay vecinos.','Tanto mirar por la mirilla y no viste venir esto.'],
tu_mistica:['Tenías bola de cristal y no lo viste venir. Pide que te devuelvan el dinero.','Las pócimas, al fregadero. Con guantes.'],
tu_escopetas:['Eras el Escopetas: que tiemblen. Antes de irte te llevas a alguien.','Tranquilidad, que te queda un cartucho. Ve eligiendo.'],
tu_celestino:['Tantas flechas y ninguna para defenderte.','Repartiste amor y te devolvieron esto.'],
tu_segurata:['Protegiendo a todo el mundo menos a ti. Muy de Segurata.','Te vas del garito sin pasar por el guardarropa.'],
tu_yayo:['Has aguantado más que la lavadora de tu madre. Descansa, campeón.','Correoso, pero no eterno. Las batallitas, desde arriba.'],
tu_insomne:['Por fin vas a dormir. No hay mal que por bien no venga.','Espiar cansa mucho. Buenas noches, de una vez.'],
/* --- En los móviles del pueblo --- */
ronca:['A roncar. Cierra los ojos y ábrelos solo si te llama el narrador.','Ojos cerrados. Si oyes masticar, tú ni caso.','Duerme. Lo que se mueve en el pasillo seguro que es el gato.','A la cama y sin mirar el móvil. Bueno, después de leer esto.','Ojos cerrados. Ronca un poco, que así disimulas.','Cierra los ojos. El que abre uno, abre los dos, y luego vienen los disgustos.','A dormir. Cuenta ovejas. Si falta alguna, avisa por la mañana.'],
fantasma:['Los fantasmas no duermen. Puedes mirar, pero ni mu.','Eres un fantasma: verlo todo y no poder contarlo. Como tu abuela en las bodas.','Arrastra cadenas si quieres, pero bajito.','Ya no hay que madrugar. Mira, calla y disfruta.'],
debate:['Acusa, defiéndete y miente lo justo.','Si alguien habla mucho, sospecha. Si calla, sospecha más.','Pregunta al de al lado dónde estuvo anoche. Y con quién.','«Yo no he sido» no es un argumento, pero se usa mucho.','Pon cara de inocente. No, esa no. Otra.'],
debaten:['¿Quién tiene pinta de chucho? Acusad, defendeos y mentid lo justo.','Se abre el debate. Por favor, los gritos de uno en uno.','¿Quién ha dormido mal? ¿Quién ha cenado demasiado bien? Hablad.','Turno de acusaciones. Vale todo menos sacar lo de las herencias.','A ver, ¿quién tiene pelos en el jersey? Discutid.'],
senala:['A la de tres, señala a quien quieres echar.','Prepara el dedo. A la de tres, señala sin temblar.','A la de tres, señala. Si dudas, a tu cuñado.','Dedo listo. A la de tres, a por quien sea.'],
votad:['A la de tres, señalad a quién echáis. Una, dos y tres.','Dedos preparados. No vale señalar al techo. Una, dos y tres.','Votación popular, sin urnas y sin vergüenza. A la de tres, señalad. Una, dos y tres.','Señalad a la vez, que luego hay quien cambia. Una, dos y tres.'],
votadmovil:['Sacad los móviles y votad a quién echáis. Sin mirar el del vecino.','Se abre la urna. Cada uno, en su móvil, que vote a quién echa del pueblo.','Votación por móvil, que somos un pueblo moderno. Elegid a quién echáis.','Dedos a la pantalla: votad a quién echáis. No vale votar por correo.','Hora de votar en el móvil. Lo que pase en la urna, se sabrá luego.'],
votamovil:['Toca a quien quieras echar del pueblo.','Vota. Tranquilidad, que hasta el final no se sabe a quién has votado.','Toca a quien huela más a perro mojado.','Elige a quién echas. «A mi cuñado» no aparece, lo hemos comprobado.','Un toque y fuera del pueblo. Qué fácil es hacer enemigos.'],
alcalde:['El pueblo necesita Alcalde. ¿Quién se presenta? A la de tres, señalad a vuestro candidato.','Hay que elegir Alcalde. El sueldo es malo, pero hay bastón. ¿Quién se presenta? A la de tres, señalad.','Elecciones en {P}. Prometed fuentes, rotondas y croquetas. A la de tres, señalad a vuestro candidato.'],
heredero:['Era quien mandaba aquí. Antes de irse, que diga a quién le deja la vara de mando.','La vara de mando no se puede llevar al más allá, pesa. ¿A quién se la dejas?','El sillón queda libre y todavía caliente. ¿Quién lo hereda?'],
sobre:['Aquí descubrirás tu función en el pueblo. No se admiten reclamaciones, cambios ni sobornos de menos de 50 euros.','El ayuntamiento te ha buscado ocupación. Ya era hora.','Sobre oficial, con sello y todo. Si sale chucho, disimula.','Tu destino, por duplicado. La otra copia la hemos perdido.','Ha costado tres ventanillas y dos cafés, pero aquí está tu papel.','Ábrelo con cariño, que el lacre era caro.'],
fin_pueblo:['No queda ni un chucho. Verbena esta noche en la plaza.','Pueblo salvado. El ayuntamiento invita a una ronda. De agua.','Se acabaron los chuchos. Ya se puede volver a discutir por el aparcamiento.'],
fin_chuchos:['El pueblo ya no puede con ellos. Barriga llena y siesta.','Los chuchos se quedan el pueblo, el bar y el mando de la tele.','Ganan los chuchos. Se alquilan casas, muy céntricas y poco usadas.'],
fin_albino:['Se los ha merendado a todos, amigos incluidos.','Gana el Rubio, sin compañía y sin despeinarse.'],
fin_amor:['Se quedan el pueblo entero para ellos dos.','El amor todo lo puede. Y lo que no puede, lo elimina.'],
fin_nadie:['El pueblo queda vacío. Se alquila.','No queda nadie ni para apagar la luz.']
};
/* Según la fecha, la mitad de las bromas salen de aquí */
const FIESTAS={
navidad:{
 dormir1:['Noche de paz, noche de chuchos. Ojos cerrados y a roncar todo {P}.','Recoged la mesa, guardad el turrón y a dormir. Ojos cerrados, que esta noche viene alguien. Y no son los Reyes.'],
 dormir:['Otra noche de diciembre en {P}, o casi. Dejad las zapatillas junto a la puerta y cerrad los ojos.','A dormir la comilona. Ojos cerrados y botón del pantalón desabrochado.','Se apagan las lucecitas del árbol. Ojos cerrados y a roncar.'],
 lobos:['Se despiertan los chuchos, y ya no queda pavo. ¿A quién os zampáis? Señalad en silencio.','Chuchos, abrid los ojos. Es Navidad: se cena mucho y se repite. Señalad a quién.'],
 mistica:['Se despierta la Mística, con el caldito del puchero y el anís. Esta es la víctima. ¿Caldito? ¿Chupito chungo?'],
 cotilla:['Se despierta la Cotilla, que quiere saber quién regaló qué. Señala a quién espías.'],
 chuchos:['Los chuchos se han comido a {N} entre el segundo plato y el turrón. Y han repetido.','{N} oyó campanitas en el tejado y salió a mirar. No eran renos.','A {N} se lo han zampado con salsa de almendras, como el pavo. Han dejado los langostinos.','{N} dejó leche y galletas junto a la ventana. Los chuchos han dejado las galletas.'],
 chupito:['A {N} le dieron un chupito de anís del mono. La Mística decidió que era mejor así, para que no le quitara los polvorones.','{N} brindó con lo que quedaba en la botella de Nochebuena. No era sidra.','A {N} se le atragantó un polvorón y la Mística, muy amable, le acercó un chupito. Del chungo.'],
 pena:['{N} no quiere abrir los regalos sin {O}. Eran tortolitos.'],
 tiro:['¡Pum! {N} pensó que era un petardo de Nochevieja.'],
 voto:['{N} se queda sin aguinaldo y sin pueblo. Ha sido por votación.','El pueblo echa a {N}. Se rumorea que cantaba villancicos a las siete de la mañana.','Fuera {N}. Se lo ha buscado: metió la mano en la caja de los bombones buenos.'],
 nadie:['No falta nadie. Los chuchos se han llenado de turrón del duro.','Estáis todos. Milagro de Navidad, y sin angelito.'],
 pide:['{N}, desenvuelve el regalo: ¿qué eras? Enseña tu carta.'],
 era_mal:['Inocente, como el 28 de diciembre. Pero esta vez no era broma.'],
 era_bien:['¡Era un chucho! Los Reyes este año le traen carbón y un hueso.'],
 adormir:['Escuchad al narrador y a la cama, que los Reyes están mirando.'],
 tu_chuchos:['Has sido el plato principal de la cena. Con lo bien que estaba el cordero.'],
 tu_chupito:['Ese anís llevaba en el mueble bar desde 1987. Y algo más.'],
 tu_voto:['Te han echado del pueblo y te has quedado sin roscón. No se sabe qué duele más.'],
 tu_cazurro:['Eras un cazurro. Tu única misión era dormir la comilona.'],
 debate:['Como en la cena de Navidad: habla, acusa y no saques la política.'],
 debaten:['Discutid como en una cena de Navidad, pero sin tirar gambas. ¿Quién es el chucho?'],
 ronca:['A dormir. Si oyes algo en la chimenea, no preguntes.','Ojos cerrados. Los polvorones están contados.'],
 fin_pueblo:['Ni un chucho. Roscón para todos, y al que le toque el haba, paga.'],fin_chuchos:['Ganan los chuchos. Este año la cesta de Navidad son los vecinos.']},
verano:{
 dormir1:['Noche de verano en {P}. Ventilador puesto, ojos cerrados y a roncar.'],dormir:['Se acaba la verbena. A dormir con la ventana abierta, bajo vuestra responsabilidad. Ojos cerrados.'],
 lobos:['Chuchos, abrid los ojos. Hoy se cena fresquito y en la terraza. Señalad a quién.'],
 chuchos:['{N} se quedó durmiendo la siesta en la hamaca. Los chuchos lo tomaron por una barbacoa.','A {N} se lo han llevado en bañador y con el flotador puesto.'],
 chupito:['A {N} le pusieron un granizado con sorpresa. La sorpresa era chunga.'],
 voto:['Fuera {N}. Dejaba la toalla a las seis de la mañana para coger sitio en la piscina.'],
 nadie:['Estáis todos. A los chuchos les ha dado un corte de digestión.'],
 tu_voto:['Te echan del pueblo en plenas fiestas. Y habías pagado la peña.'],ronca:['A dormir encima de la sábana. Los mosquitos también juegan.']},
miedo:{
 dormir1:['Noche de difuntos en {P}. Ojos cerrados, y si alguien os tira de los pies, no miréis.'],
 lobos:['Chuchos, abrid los ojos. ¿Truco o trato? Vosotros, plato. Señalad a quién.'],
 chuchos:['{N} abrió la puerta y dijo «qué disfraz de lobo tan logrado». No era un disfraz.'],
 chupito:['A {N} le dieron un caramelo líquido. Era un chupito chungo.'],
 voto:['El pueblo echa a {N}. Iba de fantasma, así que ya tiene medio camino hecho.'],
 nadie:['No falta nadie. Los chuchos se han puesto malos de tanta chuche.'],ronca:['A dormir. Eso que cruje es la madera. Seguramente.']}};
const fiesta=(d=new Date)=>{const x=(d.getMonth()+1)*100+d.getDate();return x>=1212||x<=107?'navidad':x>=701&&x<=831?'verano':x>=1025&&x<=1102?'miedo':''};
const revuelve=t=>{let h=2166136261;for(const c of String(t))h=Math.imul(h^c.charCodeAt(0),16777619);h^=h>>>15;return h>>>0};
/* La broma número n de un tema: no se repite hasta gastarlas todas y todos los móviles ven la misma */
function broma(tema,n,semilla,v={}){
 const f=FIESTAS[fiesta()]?.[tema],a=BROMAS[tema],h=revuelve(semilla+tema);let l=a;
 if(f&&f.length){l=[];for(let i=0;i<Math.max(a.length,f.length);i++){if(f[i])l.push(f[i]);if(a[(i+h)%a.length]&&i<a.length)l.push(a[(i+h)%a.length])}n=n+(h>>8)%2}else n=n+h%a.length;
 return l[((n%l.length)+l.length)%l.length].replace(/\{(\w)\}/g,(_,k)=>v[k]??'');
}
