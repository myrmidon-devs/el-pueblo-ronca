# El pueblo ronca

Juego de fiesta de roles ocultos para el móvil, de 6 a 18 jugadores y un narrador. De noche los chuchos se zampan a alguien; de día el pueblo debate y vota. Es una web estática, sin compilación, sin backend y sin cuentas.

- Web: https://myrmidongames.es/el-pueblo-ronca/
- **Crear partida:** cada uno entra con su móvil y un código de 5 letras. Cualquiera se ofrece como narrador, el ayuntamiento reparte los sobres y cada carta sigue siempre en su móvil.
- **Un solo teléfono:** se pasa de mano en mano para ver las cartas.
- **Modo desarrollador** (en Ajustes, la tuerca de la portada): simula una partida entera y enseña todas las ilustraciones.

## Probarlo

```bash
python3 -m http.server 5173    # y abre http://localhost:5173
```

## Archivos

| Archivo | Contenido |
| --- | --- |
| `motor.js` | Papeles, repartos recomendados y reglas |
| `dibujos.js` | Coloca las ilustraciones |
| `img` | Pixel art del juego |
| `arte` | Programas que dibujan ese pixel art (Python, numpy, scipy y Pillow) |
| `bromas.js` | Banco de bromas, también por fechas |
| `juego.js` | Pantallas, acciones y modo desarrollador |
| `red.js` | Sala en directo |
| `mqtt.js` | Conexión entre móviles y cifrado |
| `letras` | Young Serif y Figtree, con su licencia OFL |
| `android` | Generador y comprobador de la APK |

## Elegir personaje

Al entrar en la plaza (o al apuntar un nombre, con un solo teléfono) cada persona elige entre 24 vecinos (`img/vecinos.png`, dibujados por `arte/vecinos.py`). Es solo el aspecto: el papel sale siempre al azar. No se repiten; si dos piden el mismo a la vez, uno recibe otro libre.

## Partida en directo

Los mensajes pasan por un servidor MQTT público y gratuito, cifrados con una clave que sale del código. Cada móvil guarda una copia de la partida y se pone al día si pierde mensajes. No hay garantía de servicio: para depender menos de terceros, cambia `SERVIDORES` en `mqtt.js` por uno propio.

El reparto llega cifrado a todos los móviles de la partida, así que alguien con conocimientos técnicos podría mirar las cartas ajenas desde el suyo. Es un juego para jugar entre amigos.

## APK de Android

```bash
pip install cryptography
python3 android/build_apk.py /ruta/privada/clave.pem
python3 android/verifica_apk.py dist/ElPuebloRonca.apk
```

La clave se crea la primera vez. Guárdala fuera del repositorio: las actualizaciones tienen que firmarse con la misma. En cada versión nueva, sube `VERSION_CODE` y `VERSION_NAME`.

## Publicar

`main` lleva el código. La rama `gh-pages` lleva solo el juego terminado y un archivo `.nojekyll`.

## Votación desde el móvil

Cada jugador elige a alguien y pulsa «Enviar mi voto». El voto es definitivo. El móvil del narrador publica la lista de votos recibidos (`pub.voto.ya`) y así cada jugador ve el acuse de recibo.
