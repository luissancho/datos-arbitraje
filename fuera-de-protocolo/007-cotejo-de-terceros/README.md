# 007. Cotejo de cifras de terceros

## Pregunta

¿Coinciden con nuestros recuentos las cifras en bruto de penaltis y expulsiones que publican un hilo de Maketo Lari y dos vídeos de Mister Chip? Y, de lo que publican, ¿qué no podemos cotejar?

No pregunta si esas cifras son anómalas. Eso lo miden, para el Barcelona y en Liga, los contrastes prerregistrados, y ninguno rechaza (`RESULTADOS.md`). De los demás clubes que salen aquí no hay contraste.

## Clasificación

Fuera de protocolo: `DESVIACIONES.md`, «Fuera de protocolo 1», 11 de diciembre de 2026. Las ventanas, los clubes y las medidas los fijan terceros. Son recuentos en bruto, sin modelo, sin comparables y sin valor p. No es un contraste y no puede dar un hallazgo: es la comprobación de datos ya publicados (protocolo, sección 12).

Se decidió después de la ejecución única de los contrastes y antes de calcular ninguna cifra de este cotejo. El plan es `docs/planes/plan-04b.md`.

## Datos

Las cifras de terceros están en `objetivos.csv`, una fila por cifra, con la dirección de su fuente.

| Fuente | Dirección | Qué se coteja |
|---|---|---|
| Hilo de Maketo Lari, 3 de febrero de 2020 | https://x.com/MaketoLari/status/1224428140518395904 | Expulsiones propias y del rival y penaltis a favor y en contra de diez clubes: «Liga 2013-20, 250 Jornadas» |
| Vídeo de Mister Chip sobre penaltis | https://youtu.be/bl1nI7rVODw | Penaltis a favor y en contra de 28 clubes de cinco ligas (2015/16–2017/18) y de 15 clubes de La Liga (2018/19–2020/21), los penaltis totales por liga y las «78 jornadas» del Barcelona sin penalti en contra |
| Vídeo de Mister Chip sobre expulsiones, octubre de 2026 | https://youtu.be/7yMFnfltZqM | Expulsiones propias y de rivales de Barcelona, Real Madrid y Atlético en «la última década» |

Lo que queda fuera:

- El hilo de Maketo Lari del 25 de febrero de 2023 (https://x.com/MaketoLari/status/1629425898012176384), con Barcelona y Real Madrid de 2003 a 2021. Cuenta copas y competiciones europeas enteras y empieza antes de que tengamos dato: no hay universo común.
- Los minutos en superioridad del vídeo de expulsiones. Nuestras tablas no llevan el minuto de cada expulsión.
- Los penaltis proyectados por toques en el área del vídeo de penaltis. No hay fuente autorizada de ese dato.

El autor conocía las cuatro fuentes antes de empezar el trabajo, el 8 de diciembre de 2026, y no estaban en «Lo ya visto». Las trajo el 11 de diciembre, después de la ejecución única de los contrastes. Lo dice la sección 8 de `docs/hechos-verificados.md`.

Los hilos y los vídeos no están en el repositorio. `objetivos.csv` es su transcripción: las cifras se leyeron dos veces al copiarlas y, antes de ejecutar, las leyó una tercera vez un revisor que no había visto el fichero ni el plan. Sus 139 cifras son las de `objetivos.csv`.

Nuestros recuentos salen de las tablas de los contrastes, las de `datos/ciego/`, con la fuente principal de cada medida (expulsiones de football-data.co.uk y penaltis de Sportmonks) y los recambios de la versión 1.4 del protocolo. La ejecución exige antes que el código y esas tablas sean los de la etiqueta `metodo-v1.0`. Al lado va el mismo recuento con cada fuente del esquema común, de `datos/intermedio/`. Ninguna de esas tablas está en git: las huellas de las que lee la ejecución quedan en `entradas.csv`.

## Método

Todo lo que sigue se fijó antes de leer ningún dato.

**Ventanas.** La temporada se nombra por su año de inicio.

| Ventana | Temporadas | Corte | De quién |
|---|---|---|---|
| `2013_2019_hasta_2020_02_03` | 2013/14 a 2019/20 | De 2019/20, solo los partidos con fecha hasta el 3 de febrero de 2020, incluido: el día del hilo | Hilo de Maketo Lari |
| `2015_2017` | 2015/16 a 2017/18 | Ninguno | Vídeo de penaltis, hoja «2016-2018» |
| `2018_2020` | 2018/19 a 2020/21 | Ninguno | Vídeo de penaltis, hoja «2019-2021» |
| `2016_2025` | 2016/17 a 2025/26 | Ninguno | Vídeo de expulsiones, «la última década»; aproximada |

No se prueba ninguna otra ventana, salga lo que salga.

**Magnitudes.** Las expulsiones propias y las del rival salen de la medida `expulsiones` del protocolo: la roja directa y la doble amarilla a un jugador sobre el campo. Los penaltis a favor y en contra, de `penaltis_favor`: el penalti señalado, se convierta o no. «En contra» y «del rival» son los del otro equipo en ese mismo partido. Los penaltis de una liga son la suma de los dos equipos en todos sus partidos.

**Nuestra cifra** es la de las tablas de los contrastes. El club se busca por su código, que sale de su clave y de la sal publicada.

**Por fuente.** El mismo recuento se repite con cada fuente del esquema común que traiga la medida: `football_data`, `sportmonks`, `sportmonks_estadisticas`, `transfermarkt_datasets` y `kaggle_esd`. Sirve para leer una discrepancia. No cambia el veredicto de ninguna cifra, que es siempre contra la de las tablas de los contrastes. La racha se calcula solo con estas. Una fuente da su cifra solo si trae los mismos partidos que la celda: si su columna `partidos` no es la de `celdas.csv`, la cifra queda vacía, porque no sería el mismo recuento. La cifra de una fuente va tal cual, también en las ligas y temporadas en que esa fuente no pasa el cotejo del protocolo (`analisis/002-cotejo-fuentes/no_aptas.csv`).

**Partidos.** Cuentan los jugados. Un partido sin el dato de alguno de los dos equipos, o con el dato vacío, no cuenta como cero: deja la cifra sin calcular. Una fila repetida, del mismo partido, equipo y medida, en los partidos de alguna cifra detiene la ejecución. También la detienen un partido repetido en la tabla de partidos y una columna de valores que no sea numérica.

**Regla de coincidencia.** Es la del cotejo entre fuentes del protocolo (sección 4), aplicada a cada cifra: `igual` si las dos son la misma; `distinta` si la menor es al menos un 10 % menor que la mayor; `cercana` en otro caso. Con cifras pequeñas cualquier diferencia es `distinta`: 3 frente a 4 lo es.

**Sin veredicto.** Una cifra no se compara, y se dice por qué, en este orden:

1. `fuera_de_medida`: alguna liga y temporada de la ventana no entra en la medida, según `analisis/003-tasas-base/tasas.csv`.
2. `incompleta`: falta el dato de algún partido.
3. `ventana_distinta`: el club no jugó en la ventana los partidos que cuenta el tercero. Son 250 en el hilo; 114 en las hojas del vídeo de penaltis, y 102 en la Bundesliga; 380 en el vídeo de expulsiones.
4. `ventana_aproximada`: todo el vídeo de expulsiones.

En los cuatro casos se publican igualmente nuestra cifra, si la hay, y los partidos.

**Vídeo de expulsiones.** Su ventana llega a octubre de 2026 y no dice dónde empieza. Nuestros datos acaban en 2025/26. Se dan nuestros recuentos de las diez temporadas completas de 2016/17 a 2025/26 junto a los suyos, sin veredicto.

**Racha.** Partidos de Liga seguidos, por fecha, sin penalti en contra. Se recorre todo el historial del club en las temporadas de La Liga que entran en la medida. La cifra es la longitud de la racha más larga que tenga algún partido dentro de 2015/16–2017/18. Puede empezar antes y acabar después, así que puede ser mayor que los partidos de la ventana, que son los que se dan a su lado. Un partido sin dato en el historial la deja sin calcular.

**Totales de liga.** No llevan partidos esperados: se comparan tal cual, con los partidos jugados al lado.

**Lo ya visto.** Los 33 penaltis a favor y los 3 en contra del Barcelona de 2015/16 a 2017/18 son el n.º 1 de «Lo ya visto» (`docs/hechos-verificados.md`). El texto lo dice: comprobación de un dato ya publicado, no hallazgo.

**Ni modelo ni probabilidad.** Ninguna cifra del cotejo lleva valor p ni entra en ninguna familia de corrección. El denominador de cada cifra son sus partidos. El texto del resultado empieza por los cuatro contrastes confirmatorios de las hipótesis A y B, que son del Barcelona y de Liga, y por la frase que dice que ninguno rechaza. El código los toma de `analisis/006-contrastes/resultados.csv`, les da el formato de `RESULTADOS.md` y comprueba cada fila contra la de esa tabla. Comprueba también que ningún contraste de esa tabla rechaza y que los cuatro cubren los años de las cifras.

**El texto lo escribe el código,** con frases fijadas antes de ejecutar (`docs/planes/plan-04b.md`, anexo B). Lo que hay entre las dos marcas de «Resultado» no se escribe a mano.

**Una sola ejecución,** precedida de un ensayo mudo. El ensayo hace el mismo cálculo en memoria, texto incluido, no escribe nada y solo dice cuántas cifras hay, cuántas tienen la nuestra, cuántas quedan sin veredicto por cada motivo y cuántas de las cinco fuentes ha leído. Si el ensayo da alguna `fuera_de_medida`, `incompleta` o `ventana_distinta`, se para y decide Luis, que ve esos recuentos y nada más. Lo que salga se publica entero.

**Guardias.** El script se niega a ejecutar si el código o las entradas de los contrastes no son los de la etiqueta `metodo-v1.0`, o si en `fuera-de-protocolo/` hay cambios sin commit que no sean sus propias salidas. Escribe todo o nada, y nada si las cuatro filas de contrastes del texto no coinciden, columna a columna, con las de `RESULTADOS.md`, si alguna salida lleva un código de la capa cifrada o si el texto lleva vocabulario vetado.

```bash
python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py --ensayo   # el ensayo mudo
python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py            # la ejecución única
python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py --fecha AAAA-MM-DD --commit XXXXXXX   # la reproduce: no debe cambiar ningún fichero
```

Escribe `celdas.csv` (una fila por cifra), `por_fuente.csv` (el mismo recuento con cada fuente), `resumen.csv` (el reparto por objetivo), `entradas.csv` (la huella de cada tabla leída) y lo que hay entre las dos marcas de «Resultado».

**Fallos posteriores.** Si después de ejecutar aparece un fallo del código, se arregla con su prueba, la salida anterior queda en el historial de git y este README lleva su fe de erratas. Una discrepancia con un tercero no corrige nuestros datos ni repite ningún contraste.

## Límites

- No sabemos cómo cuenta cada tercero las dobles amarillas ni los penaltis que se repiten. Del vídeo de expulsiones sabemos que solo cuenta las rojas a jugadores que estaban sobre el terreno de juego, como el protocolo; del hilo no lo sabemos.
- La racha sale de una frase del vídeo: «ni un penalti durante dos años, durante 78 jornadas». No dice qué jornadas son. La leemos como partidos de Liga seguidos.
- Los penaltis totales por liga se pueden sumar ya con `analisis/003-tasas-base/tasas.csv`, que es público: esas seis cifras nuestras no eran desconocidas antes de ejecutar.
- El hilo y el vídeo de penaltis cuentan por jornadas. Nuestras tablas no llevan la jornada, solo la fecha: el corte del hilo es el día en que se publicó y la racha se ordena por fecha.
- De la hoja «2016-2018» del vídeo de penaltis no se capturaron las filas que hay entre el Valencia y el Málaga. No se cotejan.
- El material original no está en el repositorio. Quien quiera comprobar la transcripción tiene que ir a las direcciones de arriba.
- La ventana del vídeo de expulsiones no se puede reproducir. Sus cifras y las nuestras no cubren los mismos partidos.
- Que una cifra coincida no dice si es mucho o poco para un equipo de ese nivel. Que no coincida no dice cuál de las dos está mal.

## Resultado

<!-- cotejo:inicio -->
Esto no es un contraste. Un recuento en bruto no dice si es mucho o poco para un equipo de ese nivel: eso lo miden, para el Barcelona y en Liga, los contrastes prerregistrados, y ninguno rechaza (`RESULTADOS.md`). Los que cubren estos años:

| Contraste | Periodo | Efecto en el saldo, por partido | Partidos | Comparables | p corregida | Veredicto |
|---|---|---|---|---|---|---|
| A-penaltis-principal | 2006/07–2017/18 | +0,0201 | 456 | 109 club-temporadas de 17 clubes | 1,0000 | no se rechaza |
| A-expulsiones-principal | 2005/06–2017/18 | +0,0427 | 494 | 110 club-temporadas de 18 clubes | 0,3492 | no se rechaza |
| B-penaltis-principal | 2018/19–2025/26 | -0,0219 | 304 | 104 club-temporadas de 18 clubes | 1,0000 | no se rechaza |
| B-expulsiones-principal | 2018/19–2025/26 | +0,0239 | 304 | 112 club-temporadas de 18 clubes | 1,0000 | no se rechaza |

Lo que sigue solo dice si las cifras que circulan coinciden con nuestros recuentos. Que coincidan no las convierte en hallazgo y que no coincidan no corrige nuestros datos. Ninguna lleva probabilidad: su denominador son los partidos.

**Maketo Lari, La Liga de 2013/14 al 3 de febrero de 2020: expulsiones y penaltis de diez clubes.** Cifras: 40. Iguales a nuestros recuentos: 32. Con menos de un 10 % de diferencia: 4. Con un 10 % o más: 4. Detalle de las de un 10 % o más: ESP, penaltis a favor: 38 según Maketo Lari y 27 en nuestros datos (250 partidos); ESP, penaltis en contra: 37 según Maketo Lari y 30 en nuestros datos (250 partidos); VILL, penaltis a favor: 27 según Maketo Lari y 38 en nuestros datos (250 partidos); VILL, penaltis en contra: 30 según Maketo Lari y 36 en nuestros datos (250 partidos).

**Mister Chip, penaltis a favor y en contra de 2015/16 a 2017/18: 28 clubes de cinco ligas.** Cifras: 56. Iguales a nuestros recuentos: 56. Con menos de un 10 % de diferencia: 0. Con un 10 % o más: 0. Las cifras de Mister Chip para Barcelona son las del n.º 1 de «Lo ya visto»: cotejarlas es comprobar un dato ya publicado, no un hallazgo.

**Mister Chip, penaltis a favor y en contra de 2018/19 a 2020/21: 15 clubes de La Liga.** Cifras: 30. Iguales a nuestros recuentos: 29. Con menos de un 10 % de diferencia: 1. Con un 10 % o más: 0.

**Mister Chip, penaltis totales por liga.** Cifras: 6. Iguales a nuestros recuentos: 4. Con menos de un 10 % de diferencia: 2. Con un 10 % o más: 0.

**Mister Chip, partidos de Liga seguidos del Barcelona sin penalti en contra.** Cifras: 1. Iguales a nuestros recuentos: 1. Con menos de un 10 % de diferencia: 0. Con un 10 % o más: 0.

**Mister Chip, expulsiones propias y de rivales en «la última década»: Barcelona, Real Madrid y Atlético.** La ventana no es la misma: el vídeo cuenta hasta octubre de 2026 y nuestros datos acaban en 2025/26. En las diez temporadas de 2016/17 a 2025/26: Barcelona, expulsiones propias: 31 en 380 partidos, frente a 30 del vídeo; Barcelona, expulsiones del rival: 59 en 380 partidos, frente a 55 del vídeo; Real Madrid, expulsiones propias: 36 en 380 partidos, frente a 35 del vídeo; Real Madrid, expulsiones del rival: 40 en 380 partidos, frente a 38 del vídeo; Atlético de Madrid, expulsiones propias: 44 en 380 partidos, frente a 45 del vídeo; Atlético de Madrid, expulsiones del rival: 30 en 380 partidos, frente a 29 del vídeo.

Lo que no se ha cotejado: el hilo de 2003 a 2021, que cuenta copas y años sin dato; los minutos en superioridad; y los penaltis proyectados por toques en el área. No tenemos esos datos.
<!-- cotejo:fin -->

## Auditoría

Skill `auditoria-anomalia`, 11 de diciembre de 2026, sobre la ejecución única: código del commit `ca6763e`, salidas en el `d0f5c71`. Está escrita a mano. Todas sus cifras están en `celdas.csv` o en `por_fuente.csv`.

**Lo primero.** El cotejo no respalda la sospecha que motiva el trabajo y tampoco la contradice: no la mide. Que casi todas las cifras en bruto coincidan dice que contamos los mismos hechos que quienes las publican. Si son muchas o pocas para un equipo de ese nivel lo miden los contrastes, y ninguno rechaza.

**1. Reproducción.** Repetida con `--fecha 2026-12-11 --commit ca6763e`: las cuatro tablas y este README salen con la misma huella. `python -m arbitraje.congelado comprobar` dice que el código y las entradas de los contrastes son los de `metodo-v1.0`. Límite: quien lea el repositorio no puede repetirla, porque las tablas no están en git. Están sus huellas, en `entradas.csv`.

**2. Segunda fuente** (`por_fuente.csv`).

- En expulsiones hay tres proveedores. Las del Barcelona en la ventana del hilo son 14 propias y 40 del rival con football-data.co.uk y con el volcado de Transfermarkt, y 14 y 39 con los eventos de Sportmonks (250 partidos).
- En penaltis, de 2015/16 a 2017/18 solo los eventos de Sportmonks cubren todos los partidos: sus estadísticas traen el dato de 76 de los 114 del Barcelona, y el European Soccer Database, 38 partidos. Los 33 a favor y los 3 en contra del Barcelona (114 partidos) no tienen segunda fuente dentro de nuestras tablas. La segunda fuente es aquí el propio tercero: las 56 cifras de esa hoja son las nuestras. No sabemos de dónde saca él sus datos. Si su proveedor fuera el nuestro, coincidir diría menos.
- De 2018/19 a 2020/21, los penaltis del Barcelona son 23 a favor y 14 en contra con los eventos, y 22 y 13 con las estadísticas (114 partidos). Los de toda La Liga, 419 con los eventos y 422 con las estadísticas (1.140 partidos); el vídeo dice 420.
- Las cifras `cercana` de `celdas.csv` se quedan a una unidad, menos los penaltis de la Bundesliga de 2015/16 a 2017/18: 270 nuestros frente a 277 del vídeo (918 partidos).

**3. Comparaciones múltiples.** No hay probabilidad que corregir: ninguna cifra del cotejo lleva valor p. Tampoco se eligió ningún caso. Las 139 cifras, las cuatro ventanas y la regla se fijaron antes de leer los datos, y se publican todas. Los cuatro contrastes de la entrada llevan la probabilidad corregida de `RESULTADOS.md`. El riesgo que queda está fuera del código: quien cite solo que «33 y 3 coinciden» elige el caso más llamativo de 139. Por eso el texto lo marca como dato ya visto.

**4. Especificaciones alternativas.** No hay modelo que variar. La variante que cabe es la fuente, y con otra fuente algunas cifras cambian en pocas unidades. Las expulsiones del rival del Barcelona en las diez temporadas del vídeo de expulsiones son 59 con football-data.co.uk, 58 con el volcado de Transfermarkt, 56 con las estadísticas de Sportmonks y 53 con sus eventos (380 partidos); a Sportmonks le faltan expulsiones en 2017/18 (`analisis/002-cotejo-fuentes/`). No se ha probado ninguna ventana distinta de las fijadas.

**5. La explicación inocente más fuerte.**

- De que las cifras coincidan: son hechos públicos, y quien cuente con datos de partido llega a lo mismo. No dice nada del trato arbitral.
- De las cifras en sí, como los 33 penaltis a favor y los 3 en contra (114 partidos): un equipo que domina pasa más tiempo en el área rival y menos en la suya. Es lo que los contrastes descuentan con el modelo y los comparables, y no rechazan. El cotejo no añade nada a eso.
- De las cuatro cifras `distinta`, todas del hilo y en 250 partidos: nuestros penaltis del Espanyol, 27 a favor y 30 en contra, son los que el hilo da al Villarreal, y los nuestros del Villarreal, 38 y 36, están a una unidad de los que da al Espanyol, 38 y 37. Cabe que el hilo cruzara dos líneas y cabe que el error sea nuestro. Dos cosas apuntan a lo primero, sin zanjarlo. Las expulsiones de esos dos clubes, que en Sportmonks salen de los mismos eventos que los penaltis, no están cruzadas: las del Espanyol son 26 propias y 34 del rival con Sportmonks y con football-data.co.uk (250 partidos). Y la hoja de Mister Chip da las mismas cifras que tenemos para el Espanyol de 2015/16 a 2017/18, 10 y 14, y para el Villarreal de 2018/19 a 2020/21, 30 y 23 (114 partidos). No se corrige nada.
- Del vídeo de expulsiones: sus cifras y las nuestras se separan entre una y cuatro unidades en 380 partidos, con una ventana que no es la misma.

**6. Vocabulario.** Las pruebas del README pasan con el resultado y con esta sección, y ninguna frase atribuye intención. El texto dice que coincidir no convierte una cifra en hallazgo y que no coincidir no corrige nuestros datos. Cada cifra que cita lleva sus partidos. Las del Barcelona de 2015/16 a 2017/18 se presentan como comprobación del n.º 1 de «Lo ya visto».

**Veredicto: publicable con salvedades.** Las cifras se sostienen como recuentos y el texto no les hace decir más. Las salvedades tienen que ir en lo que se publique:

- Coincidir en el recuento no es respaldar la sospecha. Ningún contraste rechaza, y eso va lo primero.
- No es un contraste: no hay modelo, ni comparables, ni probabilidad.
- El autor conocía las cuatro fuentes antes de empezar y no estaban en «Lo ya visto». Todo el cotejo es comprobación de datos ya publicados.
- No sabemos de dónde sacan sus datos los terceros.
- Las cuatro cifras distintas no corrigen nada ni dicen quién se equivoca.
- El vídeo de expulsiones queda sin veredicto: su ventana no es la nuestra.
- El cotejo no dice por qué una cifra en bruto así no se convierte en rechazo. Eso pediría otro plan, exploratorio.

## Cómo se reproduce

Una vez publicado algún hilo, el 006, el 007 y el 008 se reproducen en este orden y la marca de lo publicado va al final:

```bash
git checkout metodo-v1.0 -- PROTOCOLO.md PROTOCOLO.sha256          # el protocolo v1.6, con el que se hicieron el 006 y el 007
python analisis/006-contrastes/contrastes.py --fecha 2026-12-11
python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py --fecha 2026-12-11 --commit ca6763e
git checkout HEAD -- PROTOCOLO.md PROTOCOLO.sha256                 # el protocolo vigente
python exploratorio/008-arbitros/ejecucion.py --fecha 2026-12-15   # si toca; tarda hora y cuarto
python publicaciones/marcar.py --aplicar                           # la columna publicado, desde publicaciones/publicados.csv
```

La ejecución escribe siempre «no» en la columna `publicado`. Lo publicado se anota en `publicaciones/publicados.csv`, y `marcar.py --aplicar` lo lleva otra vez a las tablas (plan 6, decisión D1). El orden importa: el 007 guarda entre sus entradas la huella de `analisis/006-contrastes/resultados.csv` tal como la escribió la ejecución, así que se reproduce antes de aplicar la marca; reproducirlo sobre la tabla ya marcada cambia su `entradas.csv`. Hecho todo, `git status` queda limpio. Se comprobó así, con un hilo de prueba, el 16 de diciembre de 2026.
