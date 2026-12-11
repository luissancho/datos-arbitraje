# Plan 4b: cotejo de cifras de terceros (análisis 007, fuera de protocolo)

> **Para quien lo ejecute:** se ejecuta en la propia sesión, tarea a tarea, con la skill superpowers:executing-plans. Los pasos llevan casilla (`- [ ]`). Lee antes las decisiones de Luis y las precisiones: ninguna tarea las repite.

**Estado:** escrito el 11 de diciembre de 2026, después de la ejecución única de los contrastes, y aprobado por Luis ese mismo día con la opción recomendada en las cinco decisiones (puerta 1). **Completo el 11 de diciembre de 2026:** Luis pasó ese día las tres puertas; la ejecución única corrió de 16:35:27 a 16:35:38 con el código del commit `ca6763e`; el resultado y su auditoría están en el README del 007 y se subieron y fusionaron en `master` (fusión #12, commit `2e4dad2`). Lo que se decidió al ejecutar está en la adenda.

**Objetivo:** decir, celda a celda, si las cifras en bruto de penaltis y expulsiones que publican Maketo Lari (un hilo) y Mister Chip (dos vídeos) coinciden con nuestros recuentos, y dejar dicho qué no se puede cotejar y por qué.

**Arquitectura:** una carpeta nueva fuera de lo congelado, `fuera-de-protocolo/007-cotejo-de-terceros/`, con las cifras de terceros en un CSV versionado, un módulo de funciones puras (`terceros.py`), un script de ejecución única (`cotejo_de_terceros.py`) y sus pruebas. Lee las tablas de los contrastes (`datos/ciego`, con la sal publicada) y, para comparar, cada fuente del esquema común (`datos/intermedio`). No toca `src/`, `tests/`, `analisis/` ni `RESULTADOS.md`.

**Herramientas:** Python 3.11, pandas, pytest, ruff. Sin dependencias nuevas.

**Especificación:** `CLAUDE.md` (reglas 2, 4, 5, 6, 7 y 10), `PROTOCOLO.md` v1.6 (sección 5, las definiciones; sección 12, lo ya visto), `DESVIACIONES.md`, la skill `analisis-arbitral` y el material de `files/` (no se sube).

**Clasificación:** fuera de protocolo. Las ventanas, los clubes y las medidas los fijan terceros; son recuentos en bruto, sin modelo, sin comparables y sin valor p. No es un contraste y no puede dar un hallazgo: es la comprobación de datos ya publicados. Se anota en `DESVIACIONES.md` antes de ejecutar (tarea 1).

**Alcance:**

| Parte | Tareas | Qué toca | Puerta de Luis antes |
|---|---|---|---|
| I | 1 a 8 | Registro, cifras de terceros, código y pruebas con tablas hechas a mano | Puerta 1: este plan, con sus decisiones |
| II | 9 a 11 | Ensayo mudo, ejecución única, lectura y auditoría | Puerta 2: antes de leer ningún dato real |
| III | 12 | Subida y cierre | Puerta 3: antes de subir nada con resultados |

**Fuera:**

- El hilo de 2003 a 2021 (`https://x.com/MaketoLari/status/1629425898012176384`): cuenta copas y competiciones europeas enteras y empieza antes de que tengamos dato. No hay universo común. Lo único que tenemos sobre liga frente a Europa es el control europeo, que ya está en `RESULTADOS.md`.
- Los minutos en superioridad del vídeo 2: el esquema común no lleva el minuto de los eventos.
- Los penaltis proyectados por toques en el área del vídeo 1: no hay fuente autorizada de toques en el área, y Luis decidió el 11 de diciembre no pedirle el dato al autor.
- Las otras filas de «Lo ya visto» (n.º 2 a 15).
- Las ideas de método que salen de este material (toques en el área como exposición, recuentos por separado, minutos en superioridad, rachas con su distribución esperada, cambio entre A y B con control). Cada una pide su plan y, en lo ya jugado, solo puede ser exploratoria.
- Repetir cualquier contraste del 006. Una discrepancia con un tercero no corrige nuestros datos (`DESVIACIONES.md`: sería el caso 3).

## Decisiones que son de Luis

Cada una con sus opciones. El plan está escrito con la recomendada; si Luis elige otra, se cambia lo que dice la última columna antes de empezar.

| | Decisión | Opciones | Si no es la recomendada |
|---|---|---|---|
| D1 | Dónde vive el código nuevo. `congelado comprobar` se rompe con cualquier fichero nuevo en `src`, `tests` o `analisis` | **(a) recomendada:** `fuera-de-protocolo/007-cotejo-de-terceros/`, fuera de lo congelado; lo que decida el plan de la fase 5 podrá moverlo. (b) `analisis/007-…` y `src/arbitraje/`, cambiando `congelado` y poniendo etiqueta nueva | (b) adelanta una decisión de la fase 5 y pide otro plan antes que este |
| D2 | Dónde viven los resultados. `RESULTADOS.md` lo escribe el código congelado y se reproduce byte a byte | **(a) recomendada:** `RESULTADOS.md` no se toca; los resultados están en el README y los CSV del 007, y el `README.md` de la raíz lo enlaza. (b) además, un `COTEJOS.md` en la raíz | (b) añade un paso a la tarea 10 |
| D3 | Qué cifras se cotejan | **(a) recomendada:** las 139 celdas del anexo A. (b) solo La Liga: sin los 15 clubes ni los 4 totales de otras ligas (105 celdas). (c) solo lo que se puede reproducir con exactitud: sin el vídeo 2 ni la racha (132 celdas) | Se quitan filas de `objetivos.csv` y cambia la cuenta de la tarea 2 |
| D4 | «Lo ya visto». La sección 7 de `docs/hechos-verificados.md` no admite más de 15 filas (prueba congelada) y ya tiene 15 | **(a) recomendada:** sección 8 nueva, «Visto después del desvelado», con las cuatro fuentes y la fecha del 11 de diciembre de 2026. (b) no anotarlas. **Y un dato que solo sabe Luis:** si conocía alguna de las cuatro antes del 8 de diciembre | (b) quita un paso de la tarea 1 |
| D5 | Fecha pública de lo que se fija antes de ejecutar | **(a) recomendada:** subir a `dev` el commit previo a la ejecución (cifras de terceros, reglas y código), para que conste en GitHub antes que los resultados. (b) solo commit local | (b) quita el push de la tarea 8 |

**Lo que Luis decidió el 11 de diciembre de 2026:** la recomendada en las cinco. En D4 dijo además que conocía las cuatro fuentes antes del 8 de diciembre y que no las anotó en «Lo ya visto» para no condicionar el análisis; las trajo después de la ejecución única para ver si el método está dejando de ver algo que otros ven. Por eso la sección 8 no se titula «Visto después del desvelado», sino «Conocido antes de empezar y anotado después del desvelado», y dice que la lista de la sección 7 estaba incompleta. Lo mismo se anota en `DESVIACIONES.md` y en el README del 007. Ese texto es público en cuanto se suba: Luis lo lee en la puerta 2.

## Precisiones

Lo que este plan fija y Luis aprueba con él. Todo queda escrito en el README del 007 antes de ejecutar.

1. **Ventanas.** `temporada` es el año de inicio, como en los datos.

   | Ventana | Temporadas | Corte | De quién |
   |---|---|---|---|
   | `2013_2019_hasta_2020_02_03` | 2013/14 a 2019/20 | de 2019/20 solo los partidos con fecha hasta el 3 de febrero de 2020, incluido: el día del hilo | Hilo de Maketo Lari, «Liga 2013-20, 250 Jornadas» |
   | `2015_2017` | 2015/16 a 2017/18 | ninguno | Vídeo 1, hoja «2016-2018» |
   | `2018_2020` | 2018/19 a 2020/21 | ninguno | Vídeo 1, hoja «2019-2021» |
   | `2016_2025` | 2016/17 a 2025/26 | ninguno | Vídeo 2, «la última década», aproximada |

   No se prueba ninguna otra ventana, salga lo que salga.

2. **Magnitudes.** `expulsiones_propias` y `expulsiones_rival` salen de la medida `expulsiones` (roja directa y doble amarilla a un jugador sobre el campo); `penaltis_favor` y `penaltis_contra`, de `penaltis_favor` (penalti señalado, se convierta o no). «En contra» y «del rival» son los del otro equipo en ese mismo partido. `penaltis_liga` es la suma de los dos equipos en todos los partidos de la liga. No sabemos cómo cuenta cada tercero las dobles amarillas, las rojas a quien no está sobre el campo o los penaltis repetidos: el README lo dice como límite.

3. **Nuestra cifra** es la de las tablas de los contrastes: `datos/ciego/partidos.parquet` y `recuentos.parquet`, con la fuente principal de cada medida y los recambios de la versión 1.4. El script exige antes `congelado.exigir()`: código y entradas idénticos a la etiqueta `metodo-v1.0`. El club se busca por su código, que sale de su clave y de la sal publicada.

4. **Por fuente.** El mismo recuento se repite con cada fuente del esquema común que traiga la medida (`football_data`, `sportmonks`, `sportmonks_estadisticas`, `transfermarkt_datasets` y `kaggle_esd`, en `datos/intermedio/<fuente>/`). Sirve para leer una discrepancia; no cambia el veredicto de la celda, que es siempre contra la cifra de la precisión 3. La racha se calcula solo con la principal.

5. **Partidos.** Cuentan los de estado `jugado`. Un partido sin fila del dato para alguno de los dos equipos no cuenta como cero: deja la celda sin cifra (`incompleta`). Una fila repetida (mismo partido, equipo y medida) detiene la ejecución.

6. **Regla de coincidencia,** la del cotejo del protocolo (sección 4) aplicada a cada celda: `igual` si las dos cifras son la misma; `distinta` si la menor es al menos un 10 % menor que la mayor (`10 × menor ≤ 9 × mayor`); `cercana` en otro caso. Con cifras pequeñas cualquier diferencia es `distinta`: 3 frente a 4 lo es.

7. **Sin veredicto.** Una celda no se compara, y dice por qué, en este orden: `fuera_de_medida` si alguna liga y temporada de la ventana no entra en la medida según `analisis/003-tasas-base/tasas.csv`; `incompleta` (precisión 5); `ventana_distinta` si el club no jugó en la ventana los partidos que cuenta el tercero (250 en el hilo; 114 en las hojas del vídeo 1, 102 en la Bundesliga; 380 en el vídeo 2); `ventana_aproximada` en todo el vídeo 2. En los cuatro casos se publican igualmente nuestra cifra, si la hay, y los partidos.

8. **Vídeo 2.** Su ventana llega a octubre de 2026 y no dice dónde empieza; nuestros datos acaban en 2025/26. Se dan nuestros recuentos de las diez temporadas completas de 2016/17 a 2025/26 junto a los suyos, sin veredicto.

9. **Racha.** Partidos de Liga seguidos, por fecha, sin penalti en contra. Se recorre todo el historial del club en las temporadas de La Liga que entran en la medida; la cifra es la longitud de la racha más larga que tenga algún partido dentro de `2015_2017`. Un partido sin dato en el historial la deja sin cifra. El tercero dice «78 jornadas»; no tenemos la jornada, solo la fecha, y se dice como límite.

10. **Totales de liga.** Sin partidos esperados: se comparan tal cual, con los partidos jugados al lado.

11. **Lo ya visto.** Las dos celdas del Barcelona en `2015_2017` (33 a favor y 3 en contra) reproducen el n.º 1 de «Lo ya visto». El texto lo dice: comprobación de un dato ya publicado, no hallazgo (protocolo, sección 12).

12. **Ni modelo ni probabilidad.** Ninguna cifra del cotejo lleva valor p ni entra en ninguna familia de corrección. El denominador de cada cifra son sus partidos. El texto del resultado empieza por los cuatro contrastes confirmatorios de A y B, copiados por el código de `analisis/006-contrastes/resultados.csv`, y por la frase que dice que ninguno rechaza.

13. **El texto lo escribe el código,** con las frases del anexo B, fijadas antes de ver nada. Ninguna cifra ni ninguna afirmación sobre las tablas se escribe a mano.

14. **Una sola ejecución,** precedida de un ensayo mudo que solo dice cuántas celdas hay y cuántas quedan sin veredicto por cada motivo. Si el ensayo da algún `ventana_distinta`, `incompleta` o `fuera_de_medida`, se para y decide Luis, que ve esos recuentos y nada más. Lo que salga se publica entero.

15. **Fallos posteriores.** Si después de ejecutar aparece un fallo del código, se arregla con su prueba, la salida anterior queda en el historial de git y el README lleva su fe de erratas. Las reglas de corrección de `DESVIACIONES.md` son de los contrastes y aquí no hay ninguno.

16. **Transcripción.** Las cifras del anexo A se leyeron dos veces en el material de `files/` (los hilos, en texto; las hojas del vídeo 1 y el tuit del vídeo 2, en imagen; la racha, en la transcripción). `objetivos.csv` es su copia versionada, con la dirección de cada fuente. Antes de la puerta 2 las lee una tercera vez un revisor que no ha visto el CSV (tarea 8). Las filas de la hoja «2016-2018» entre el Valencia y el Málaga no se capturaron y no son objetivo.

17. **Pruebas.** Viven en la carpeta del 007 y se ejecutan con `pytest fuera-de-protocolo`; el flujo de GitHub gana ese paso. `pytest` sin argumentos sigue ejecutando solo `tests/`.

## Restricciones globales

- No se toca nada de `congelado.CONGELADO` (`src`, `tests`, `analisis`, `pyproject.toml`, `PROTOCOLO.md`, las equivalencias, las huellas, las correcciones) ni `RESULTADOS.md`. Al acabar cada tarea, `.venv/bin/python -m arbitraje.congelado comprobar` dice que todo es idéntico a la etiqueta.
- Hasta la puerta 2, ningún paso lee `datos/ciego`, `datos/intermedio` ni `datos/modelo`. Las pruebas usan tablas hechas a mano.
- Vocabulario: `arbitraje.contiene_vetado` no encuentra nada en el README del 007 ni en el texto generado. No se atribuye intención a nadie, tampoco a los terceros.
- Lo que no respalda la sospecha que motiva el trabajo se dice lo primero: el texto empieza por los contrastes que no rechazan.
- Commits por ruta, nunca `git add -A`. Sin push ni etiquetas sin el visto bueno expreso de Luis.
- Nada de `files/` entra en git. Las direcciones de las fuentes, sí.
- Identificadores en español sin tildes; líneas de 100 como mucho; `ruff check .` limpio.
- Órdenes siempre con `.venv/bin/python` y `.venv/bin/pytest`.

## Qué mirar en la revisión

- Un partido del club sin fila del dato: la celda queda `incompleta`, no suma cero.
- «En contra» sale del rival de ese partido, no de un total del rival; una fila repetida detiene.
- El corte de fecha es inclusivo, solo toca a la última temporada de la ventana y funciona igual si `fecha` llega como fecha o como fecha y hora.
- La regla en sus bordes: 9 frente a 10 es `distinta`, 19 frente a 20 es `cercana`, 0 y 0 es `igual`, 0 frente a 1 es `distinta`.
- Todo o nada: un fallo a mitad no deja ningún fichero escrito, y un código de la capa ciega en una salida detiene la escritura.

## Anexo A: las cifras de terceros

**A.1. Hilo de Maketo Lari,** `https://x.com/MaketoLari/status/1224428140518395904`, del 3 de febrero de 2020. «Liga 2013-20, 250 Jornadas», diez clubes que «han disputado todas las jornadas». Objetivo `hilo1`, ventana `2013_2019_hasta_2020_02_03`, 250 partidos esperados. Los saldos son los que publica el hilo y solo sirven para comprobar la transcripción.

| Etiqueta | Clave | Expulsiones propias | Del rival | Saldo | Penaltis a favor | En contra | Saldo | Saldo arbitral |
|---|---|---|---|---|---|---|---|---|
| FCB | `ES-barcelona` | 14 | 40 | +26 | 64 | 17 | +47 | +73 |
| ATH | `ES-ath-bilbao` | 21 | 38 | +17 | 47 | 30 | +17 | +34 |
| SEV | `ES-sevilla` | 32 | 41 | +9 | 46 | 41 | +5 | +14 |
| ESP | `ES-espanol` | 26 | 34 | +8 | 38 | 37 | +1 | +9 |
| RSO | `ES-sociedad` | 23 | 28 | +5 | 33 | 40 | −7 | −2 |
| ATM | `ES-ath-madrid` | 26 | 28 | +2 | 38 | 21 | +17 | +19 |
| VILL | `ES-villarreal` | 23 | 22 | −1 | 27 | 30 | −3 | −4 |
| RM | `ES-real-madrid` | 27 | 21 | −6 | 59 | 33 | +26 | +20 |
| CEL | `ES-celta` | 35 | 23 | −12 | 35 | 39 | −4 | −16 |
| VLC | `ES-valencia` | 38 | 23 | −15 | 43 | 52 | −9 | −24 |

**A.2. Vídeo 1 de Mister Chip,** `https://youtu.be/bl1nI7rVODw`, hoja «2016-2018». Objetivo `video1_2016_2018`, ventana `2015_2017`. Partidos esperados: 114, y 102 en la Bundesliga.

| Etiqueta | Clave | Liga | A favor | En contra | Saldo |
|---|---|---|---|---|---|
| Manchester City | `EN-man-city` | EN1 | 25 | 8 | 17 |
| Liverpool | `EN-liverpool` | EN1 | 13 | 14 | −1 |
| Manchester United | `EN-man-united` | EN1 | 10 | 8 | 2 |
| Chelsea | `EN-chelsea` | EN1 | 12 | 8 | 4 |
| Arsenal | `EN-arsenal` | EN1 | 13 | 17 | −4 |
| Tottenham | `EN-tottenham` | EN1 | 17 | 7 | 10 |
| Bayern | `DE-bayern-munich` | DE1 | 22 | 9 | 13 |
| Borussia Dortmund | `DE-dortmund` | DE1 | 19 | 9 | 10 |
| Paris Saint-Germain | `FR-paris-sg` | FR1 | 27 | 11 | 16 |
| Juventus | `IT-juventus` | IT1 | 20 | 9 | 11 |
| Milan | `IT-milan` | IT1 | 25 | 17 | 8 |
| Inter | `IT-inter` | IT1 | 15 | 14 | 1 |
| Roma | `IT-roma` | IT1 | 24 | 17 | 7 |
| Lazio | `IT-lazio` | IT1 | 36 | 27 | 9 |
| Napoli | `IT-napoli` | IT1 | 22 | 11 | 11 |
| Barcelona | `ES-barcelona` | ES1 | 33 | 3 | 30 |
| Real Madrid | `ES-real-madrid` | ES1 | 27 | 12 | 15 |
| Sevilla | `ES-sevilla` | ES1 | 17 | 16 | 1 |
| Atlético de Madrid | `ES-ath-madrid` | ES1 | 15 | 9 | 6 |
| Real Sociedad | `ES-sociedad` | ES1 | 14 | 22 | −8 |
| Athletic Club | `ES-ath-bilbao` | ES1 | 21 | 16 | 5 |
| Celta | `ES-celta` | ES1 | 15 | 20 | −5 |
| Valencia | `ES-valencia` | ES1 | 19 | 22 | −3 |
| Málaga | `ES-malaga` | ES1 | 15 | 16 | −1 |
| Las Palmas | `ES-las-palmas` | ES1 | 19 | 20 | −1 |
| Deportivo | `ES-la-coruna` | ES1 | 13 | 12 | 1 |
| Betis | `ES-betis` | ES1 | 9 | 10 | −1 |
| Espanyol | `ES-espanol` | ES1 | 10 | 14 | −4 |

Las dos celdas del Barcelona llevan `ya_visto` 1.

**A.3. Vídeo 1, hoja «2019-2021».** Objetivo `video1_2019_2021`, ventana `2018_2020`, todos de ES1, 114 partidos esperados.

| Etiqueta | Clave | A favor | En contra | Saldo |
|---|---|---|---|---|
| Levante | `ES-levante` | 18 | 20 | −2 |
| Valencia | `ES-valencia` | 25 | 25 | 0 |
| Valladolid | `ES-valladolid` | 21 | 24 | −3 |
| Villarreal | `ES-villarreal` | 30 | 23 | 7 |
| Alavés | `ES-alaves` | 17 | 24 | −7 |
| Celta | `ES-celta` | 23 | 20 | 3 |
| Betis | `ES-betis` | 26 | 26 | 0 |
| Real Sociedad | `ES-sociedad` | 27 | 17 | 10 |
| Athletic Club | `ES-ath-bilbao` | 22 | 18 | 4 |
| Barcelona | `ES-barcelona` | 23 | 14 | 9 |
| Eibar | `ES-eibar` | 27 | 15 | 12 |
| Sevilla | `ES-sevilla` | 20 | 17 | 3 |
| Atlético de Madrid | `ES-ath-madrid` | 19 | 13 | 6 |
| Real Madrid | `ES-real-madrid` | 23 | 18 | 5 |
| Getafe | `ES-getafe` | 18 | 21 | −3 |

**A.4. Vídeo 1, penaltis totales por liga.** Objetivo `video1_totales`, magnitud `penaltis_liga`, sin clave ni partidos esperados.

| Etiqueta | Liga | Ventana | Penaltis |
|---|---|---|---|
| La Liga | ES1 | `2015_2017` | 331 |
| Bundesliga | DE1 | `2015_2017` | 277 |
| Serie A | IT1 | `2015_2017` | 384 |
| Ligue 1 | FR1 | `2015_2017` | 346 |
| Premier League | EN1 | `2015_2017` | 277 |
| La Liga | ES1 | `2018_2020` | 420 |

**A.5. Vídeo 1, racha.** Objetivo `video1_racha`, magnitud `racha_sin_penalti_en_contra`, Barcelona (`ES-barcelona`), ventana `2015_2017`, sin partidos esperados: 78.

**A.6. Vídeo 2 de Mister Chip,** `https://youtu.be/7yMFnfltZqM`, de octubre de 2026. Objetivo `video2`, ventana `2016_2025`, 380 partidos esperados.

| Etiqueta | Clave | Expulsiones propias | Del rival | Saldo |
|---|---|---|---|---|
| Barcelona | `ES-barcelona` | 30 | 55 | +25 |
| Real Madrid | `ES-real-madrid` | 35 | 38 | +3 |
| Atlético de Madrid | `ES-ath-madrid` | 45 | 29 | −16 |

Total: 40 + 56 + 30 + 6 + 1 + 6 = 139 celdas.

## Anexo B: el texto fijado

`terceros.texto` devuelve esto, y nada más, entre las marcas `<!-- cotejo:inicio -->` y `<!-- cotejo:fin -->` del README. El efecto y la probabilidad corregida de la tabla de contrastes van con cuatro decimales y coma, como en `RESULTADOS.md`, y el script comprueba cada fila contra la de esa tabla. Este anexo se cambió el 11 de diciembre de 2026, tras la revisión aparte y antes de leer ningún dato: lo que cambió está en la adenda, puntos 2 y 9 a 11.

```
Esto no es un contraste. Un recuento en bruto no dice si es mucho o poco para un equipo de ese nivel: eso lo miden, para el Barcelona y en Liga, los contrastes prerregistrados, y ninguno rechaza (`RESULTADOS.md`). Los que cubren estos años:

| Contraste | Periodo | Efecto en el saldo, por partido | Partidos | Comparables | p corregida | Veredicto |
|---|---|---|---|---|---|---|
| {id} | {periodo} | {efecto} | {partidos} | {comparables} club-temporadas de {clubes} clubes | {p_corregida} | {veredicto} |

Lo que sigue solo dice si las cifras que circulan coinciden con nuestros recuentos. Que coincidan no las convierte en hallazgo y que no coincidan no corrige nuestros datos. Ninguna lleva probabilidad: su denominador son los partidos.

**{descripcion}.** {frases}

Lo que no se ha cotejado: el hilo de 2003 a 2021, que cuenta copas y años sin dato; los minutos en superioridad; y los penaltis proyectados por toques en el área. No tenemos esos datos.
```

Las cuatro filas son `A-penaltis-principal`, `A-expulsiones-principal`, `B-penaltis-principal` y `B-expulsiones-principal`, en ese orden. Hay un párrafo por objetivo, en el orden del anexo A, con estas descripciones:

| Objetivo | Descripción |
|---|---|
| `hilo1` | Maketo Lari, La Liga de 2013/14 al 3 de febrero de 2020: expulsiones y penaltis de diez clubes |
| `video1_2016_2018` | Mister Chip, penaltis a favor y en contra de 2015/16 a 2017/18: 28 clubes de cinco ligas |
| `video1_2019_2021` | Mister Chip, penaltis a favor y en contra de 2018/19 a 2020/21: 15 clubes de La Liga |
| `video1_totales` | Mister Chip, penaltis totales por liga |
| `video1_racha` | Mister Chip, partidos de Liga seguidos del Barcelona sin penalti en contra |
| `video2` | Mister Chip, expulsiones propias y de rivales en «la última década»: Barcelona, Real Madrid y Atlético |

Y estas frases, que se encadenan en este orden cuando toca cada una:

| Cuándo | Frase |
|---|---|
| El objetivo no es `video2` | `Cifras: {n}. Iguales a nuestros recuentos: {i}. Con menos de un 10 % de diferencia: {c}. Con un 10 % o más: {d}.` |
| Hay alguna `distinta` | ` Detalle de las de un 10 % o más: {lista}.` Cada elemento: `{etiqueta}, {magnitud}: {cifra_tercero} según {tercero} y {cifra_nuestra} en nuestros datos ({partidos} partidos)`, separados por `; `. En la racha el paréntesis es `(la racha más larga que toca alguno de los {partidos} partidos de la ventana; puede empezar antes y acabar después)` |
| Hay alguna sin veredicto y el objetivo no es `video2` | ` Sin veredicto: {s} ({motivos}).` Cada motivo: `{k} por {motivo}`, separados por `, ` |
| El objetivo es `video2` | `La ventana no es la misma: el vídeo cuenta hasta octubre de 2026 y nuestros datos acaban en 2025/26. En las diez temporadas de 2016/17 a 2025/26: {lista}.` Cada elemento: `{etiqueta}, {magnitud}: {cifra_nuestra} en {partidos} partidos, frente a {cifra_tercero} del vídeo`. Una celda sin cifra dice `sin dato` en su lugar |
| Alguna celda lleva `ya_visto` | ` Las cifras de {tercero} para {etiqueta} son las del n.º {k} de «Lo ya visto»: cotejarlas es comprobar un dato ya publicado, no un hallazgo.` |

Las frases no cambian con el número: «Iguales a nuestros recuentos: 1» vale igual que «: 28». `{n}` cuenta todas las celdas del objetivo. El texto no lista las celdas iguales ni las cercanas: están todas, con sus partidos, en `celdas.csv`. Magnitudes en el texto: «expulsiones propias», «expulsiones del rival», «penaltis a favor», «penaltis en contra», «penaltis de la liga» y «partidos seguidos sin penalti en contra». Motivos en el texto: «una temporada que no entra en la medida», «partidos sin dato», «no jugar el club los partidos que cuenta el tercero» y «una ventana que no podemos reproducir».

---

## Parte I: registro, cifras de terceros y código, sin datos reales

### Tarea 1: registro y andamiaje

**Ficheros:**
- Modificar: `DESVIACIONES.md`, `docs/hechos-verificados.md`, `.github/workflows/pruebas.yml`, `README.md`, `CLAUDE.md`
- Crear: `fuera-de-protocolo/README.md`, `fuera-de-protocolo/007-cotejo-de-terceros/README.md`
- Pruebas: `fuera-de-protocolo/007-cotejo-de-terceros/test_objetivos.py`

- [ ] **Paso 1: la prueba que falla.** En `test_objetivos.py`:

```python
from pathlib import Path

from arbitraje import contiene_vetado

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
MARCAS = ("<!-- cotejo:inicio -->", "<!-- cotejo:fin -->")
SECCIONES = ("## Pregunta", "## Clasificación", "## Datos", "## Método", "## Límites", "## Resultado")


def test_el_readme_fija_el_metodo_antes_del_resultado():
    texto = (CARPETA / "README.md").read_text(encoding="utf-8")
    posiciones = [texto.index(seccion) for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)
    assert all(texto.count(marca) == 1 for marca in MARCAS)
    assert not contiene_vetado(texto)


def test_la_peticion_esta_anotada():
    registro = (RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8")
    assert "## Fuera de protocolo 1 — 2026-12-11" in registro
```

  Que la entrada no cuente como desviación ya lo vigila `tests/test_sellado.py`, que solo cuenta las «Desviación N».

- [ ] **Paso 2:** `.venv/bin/pytest fuera-de-protocolo -v` falla porque no existe el README.

- [ ] **Paso 3: `DESVIACIONES.md`.** Antes de «Protocolo v1.0 sellado…», un párrafo: «Una petición fuera de protocolo que no cambia `PROTOCOLO.md` se anota al final de este registro como «Fuera de protocolo N», antes de ejecutarse. No añade línea a `PROTOCOLO.sha256` y no es una desviación ni una corrección.» Y al final del fichero:

```
## Fuera de protocolo 1 — 2026-12-11

- **Qué se pide:** cotejar con nuestros recuentos las cifras en bruto de penaltis y expulsiones de un hilo de Maketo Lari y de dos vídeos de Mister Chip.
- **Por qué queda fuera:** las ventanas, los clubes y las medidas los fijan terceros; son recuentos sin modelo, sin comparables y sin valor p.
- **Se decidió antes o después de ver resultados:** después de la ejecución única de los contrastes y antes de calcular ninguna cifra del cotejo.
- **Qué no cambia:** `PROTOCOLO.md`, `RESULTADOS.md` y el método congelado con la etiqueta `metodo-v1.0`.
- **Lo que el autor ya conocía:** las cuatro fuentes, antes del 8 de diciembre de 2026. No estaban en la sección 7 de `docs/hechos-verificados.md`; desde hoy lo dice su sección 8.
- **Dónde está:** `docs/planes/plan-04b.md` y `fuera-de-protocolo/007-cotejo-de-terceros/`.
```

- [ ] **Paso 4: `fuera-de-protocolo/README.md`.** Tres frases: qué entra en la carpeta (lo que Luis pide fuera del protocolo, cada cosa anotada antes en `DESVIACIONES.md`), por qué está fuera de `analisis/` (el método está congelado con la etiqueta `metodo-v1.0` y esa carpeta no admite ficheros nuevos) y que nada de aquí es un contraste ni cambia `RESULTADOS.md`.

- [ ] **Paso 5: README del 007,** con las seis secciones de la prueba. «Pregunta», «Clasificación», «Datos» (las cuatro fuentes con su dirección; cuál queda fuera y por qué; y que el autor las conocía antes de empezar y no estaban en «Lo ya visto»), «Método» (las precisiones 1 a 14, sin cambiar ninguna regla) y «Límites» (lo que la precisión 2 dice que no sabemos de cada tercero; la jornada frente a la fecha; las filas no capturadas; que el material original no está en el repositorio). «Resultado» lleva solo las dos marcas y, entre ellas, «Sin ejecutar.»

- [ ] **Paso 6: sección 8 de `docs/hechos-verificados.md`** (decisión D4), entre la 7 y «Pendiente antes de sellar el protocolo»:

```
## 8. Conocido antes de empezar y anotado después del desvelado

Cifras de terceros que el autor conocía antes del 8 de diciembre de 2026 y que no puso en la sección 7 para no condicionar el análisis. Las trajo al proyecto el 11 de diciembre de 2026, después de la ejecución única de los contrastes, para ver si el método está dejando de ver algo que otros ven. La lista de la sección 7 estaba, por tanto, incompleta, y así se dice en lo que se publique. No cambian ningún contraste: ninguno rechaza, así que ninguno había que presentarlo como comprobación de un dato ya visto. Se cotejan en `fuera-de-protocolo/007-cotejo-de-terceros/`.

| N.º | Cifra o afirmación | Ámbito | Fuente |
|---|---|---|---|
| 16 | Diez clubes: el Barcelona, 14 expulsiones propias y 40 de sus rivales, y 64 penaltis a favor y 17 en contra | La Liga, 250 jornadas de 2013 a febrero de 2020 | [Maketo Lari](https://x.com/MaketoLari/status/1224428140518395904) |
| 17 | Barcelona y Real Madrid: en competiciones nacionales, 82 y 121 expulsiones propias, 155 y 103 de sus rivales, 175 y 165 penaltis a favor y 89 y 98 en contra | Competiciones oficiales, 2003–2021, con las internacionales aparte | [Maketo Lari](https://x.com/MaketoLari/status/1629425898012176384) |
| 18 | Penaltis reales frente a los proyectados por toques en el área: el Barcelona, 33 a favor y 3 en contra y, en las tres temporadas siguientes, 23 y 14; 78 jornadas sin penalti en contra | Cinco ligas, 2015/16–2017/18, y La Liga, 2018/19–2020/21 | [Mister Chip](https://youtu.be/bl1nI7rVODw) |
| 19 | Expulsiones propias y de rivales: Barcelona 30 y 55, Real Madrid 35 y 38, Atlético 45 y 29; minutos en superioridad e inferioridad | La Liga, «la última década», hasta octubre de 2026 | [Mister Chip](https://youtu.be/7yMFnfltZqM) |
```


- [ ] **Paso 7:** en `.github/workflows/pruebas.yml`, un paso más al final: `- run: pytest -v fuera-de-protocolo`. En la «Estructura» de `README.md` y de `CLAUDE.md`, la línea `fuera-de-protocolo/   lo que se pide fuera del protocolo; no son contrastes`.

- [ ] **Paso 8:** `.venv/bin/pytest fuera-de-protocolo -v` pasa; `.venv/bin/pytest -q` pasa (693); `ruff check .` limpio; `congelado comprobar` en verde.

- [ ] **Paso 9: commit,** por ruta: «Fuera de protocolo 1: registro y andamiaje del cotejo de terceros».

### Tarea 2: las cifras de terceros

**Ficheros:**
- Crear: `fuera-de-protocolo/007-cotejo-de-terceros/objetivos.csv`, `fuera-de-protocolo/007-cotejo-de-terceros/terceros.py`
- Pruebas: `test_objetivos.py`

**Produce:**
- `objetivos.csv`, una fila por celda del anexo A, con columnas `objetivo, tercero, url, ventana, liga, clave, etiqueta, magnitud, cifra, partidos_esperados, ya_visto`. `clave`, `partidos_esperados` y `ya_visto` van vacíos donde el anexo no los da.
- `terceros.Ventana(desde: int, hasta: int, corte: date | None = None)`, congelada, y `terceros.VENTANAS: dict[str, Ventana]` con las cuatro de la precisión 1.
- `terceros.MAGNITUDES: dict[str, tuple[str, str]]`: `expulsiones_propias → ("expulsiones", "equipo")`, `expulsiones_rival → ("expulsiones", "rival")`, `penaltis_favor → ("penaltis_favor", "equipo")`, `penaltis_contra → ("penaltis_favor", "rival")`. `terceros.DE_LIGA = "penaltis_liga"`, `terceros.RACHA = "racha_sin_penalti_en_contra"`, `terceros.APROXIMADOS = frozenset({"video2"})`.
- `terceros.cargar_objetivos(ruta: Path, claves: set[str]) -> pd.DataFrame`: `cifra`, `partidos_esperados` y `ya_visto` como enteros que admiten vacío (`Int64`); las columnas de texto, con `""` donde no hay nada. Lanza `terceros.ObjetivoInvalido` si una celda se repite (`objetivo, liga, clave, magnitud, ventana`), si la ventana o la magnitud no existen, si una clave no está en `claves`, si `penaltis_liga` lleva clave o cualquier otra magnitud no la lleva, o si una cifra falta o es negativa.

- [ ] **Paso 1: las pruebas que fallan.**

```python
import pandas as pd
import pytest

import terceros

OBJETIVOS = CARPETA / "objetivos.csv"
CLAVES = set(pd.read_csv(RAIZ / "datos" / "equivalencias" / "equipos.csv")["clave"])
CABECERA = "objetivo,tercero,url,ventana,liga,clave,etiqueta,magnitud,cifra,partidos_esperados,ya_visto\n"
FILA = "hilo1,Maketo Lari,https://x.com/a,2015_2017,ES1,ES-barcelona,FCB,penaltis_favor,64,114,\n"


def test_las_celdas_son_las_del_anexo():
    objetivos = terceros.cargar_objetivos(OBJETIVOS, CLAVES)
    assert objetivos.groupby("objetivo").size().to_dict() == {
        "hilo1": 40, "video1_2016_2018": 56, "video1_2019_2021": 30,
        "video1_totales": 6, "video1_racha": 1, "video2": 6,
    }
    assert objetivos["url"].str.startswith("https://").all()
    assert objetivos.loc[objetivos["ya_visto"].notna(), ["clave", "cifra"]].values.tolist() == [
        ["ES-barcelona", 33], ["ES-barcelona", 3],
    ]


def test_los_saldos_que_publica_cada_tercero_cuadran():
    objetivos = terceros.cargar_objetivos(OBJETIVOS, CLAVES)
    for (objetivo, etiqueta, mas, menos), saldo in SALDOS.items():
        suyas = objetivos[(objetivo == objetivos["objetivo"]) & (etiqueta == objetivos["etiqueta"])]
        cifra = suyas.set_index("magnitud")["cifra"]
        assert cifra[mas] - cifra[menos] == saldo, (objetivo, etiqueta)


@pytest.mark.parametrize("fila", [
    FILA + FILA,                                              # celda repetida
    FILA.replace("2015_2017", "2014_2016"),                   # ventana que no existe
    FILA.replace("penaltis_favor", "corners"),                # magnitud que no existe
    FILA.replace("ES-barcelona", "ES-nadie"),                 # clave sin equivalencia
    FILA.replace("penaltis_favor", "penaltis_liga"),          # total de liga con clave
    FILA.replace(",64,", ",,"),                               # sin cifra
    FILA.replace(",64,", ",-1,"),                             # cifra negativa
])
def test_un_objetivo_mal_escrito_detiene(tmp_path, fila):
    ruta = tmp_path / "objetivos.csv"
    ruta.write_text(CABECERA + fila, encoding="utf-8")
    with pytest.raises(terceros.ObjetivoInvalido):
        terceros.cargar_objetivos(ruta, CLAVES)
```

  `SALDOS` es un diccionario escrito en la prueba con los 66 saldos del anexo A: `(objetivo, etiqueta, magnitud que suma, magnitud que resta) → saldo`. En expulsiones suma `expulsiones_rival` y resta `expulsiones_propias`; en penaltis suma `penaltis_favor` y resta `penaltis_contra`. Son 20 del hilo, 28 y 15 de las hojas y 3 del vídeo 2.

- [ ] **Paso 2:** fallan porque no existen `terceros` ni `objetivos.csv`.
- [ ] **Paso 3:** escribir `objetivos.csv` desde el anexo A y, en `terceros.py`, `Ventana`, las constantes y `cargar_objetivos`.
- [ ] **Paso 4:** `.venv/bin/pytest fuera-de-protocolo -v` pasa; `ruff check .` limpio.
- [ ] **Paso 5: commit:** «Cotejo de terceros: las cifras objetivo, celda a celda».

### Tarea 3: el recuento de un club y el total de una liga

**Ficheros:**
- Modificar: `terceros.py`
- Pruebas: `fuera-de-protocolo/007-cotejo-de-terceros/test_terceros.py`

**Produce:**
- `terceros.Recuento(cifra: int | None, partidos: int, partidos_con_dato: int)`, congelada. En `recuento` y en `total_de_liga`, `cifra` es `None` si y solo si `partidos_con_dato < partidos`.
- `terceros.del_club(partidos: pd.DataFrame, liga: str, ventana: Ventana, equipo: str) -> pd.DataFrame`: los partidos jugados del equipo en la ventana, por fecha, con columnas `id_partido, temporada, fecha, equipo, rival`.
- `terceros.recuento(partidos, recuentos, liga: str, ventana: Ventana, equipo: str, magnitud: str) -> Recuento`. Un partido tiene dato si hay fila de la medida para los dos equipos.
- `terceros.total_de_liga(partidos, recuentos, liga: str, ventana: Ventana) -> Recuento`, de `penaltis_favor`.
- `terceros.DatoRepetido`: dos filas del mismo partido, equipo y medida.

`partidos` trae `id_partido, liga, temporada, fecha, local, visitante, estado`; `recuentos`, `id_partido, equipo, medida, valor, fuente`. `equipo` es un código en la capa ciega y una clave en las fuentes: las funciones no lo distinguen.

- [ ] **Paso 1: las pruebas que fallan.**

```python
from datetime import date, timedelta

import pandas as pd
import pytest

import terceros
from terceros import Recuento, Ventana


def partidos(*filas):
    columnas = ["id_partido", "liga", "temporada", "fecha", "local", "visitante", "estado"]
    return pd.DataFrame(filas, columns=columnas)


def recuentos(*filas):
    return pd.DataFrame(filas, columns=["id_partido", "equipo", "medida", "valor", "fuente"])


P = partidos(
    ("p1", "ES1", 2015, date(2015, 8, 22), "A", "B", "jugado"),
    ("p2", "ES1", 2015, date(2015, 8, 29), "C", "A", "jugado"),
    ("p3", "ES1", 2016, date(2016, 8, 20), "A", "C", "jugado"),
    ("p4", "ES1", 2016, date(2016, 8, 27), "B", "A", "despachos"),
    ("p5", "EN1", 2015, date(2015, 8, 22), "A", "B", "jugado"),
)
R = recuentos(
    ("p1", "A", "penaltis_favor", 2, "f"), ("p1", "B", "penaltis_favor", 0, "f"),
    ("p2", "C", "penaltis_favor", 1, "f"), ("p2", "A", "penaltis_favor", 0, "f"),
    ("p3", "A", "penaltis_favor", 1, "f"), ("p3", "C", "penaltis_favor", 3, "f"),
    ("p5", "A", "penaltis_favor", 9, "f"), ("p5", "B", "penaltis_favor", 9, "f"),
    ("p1", "A", "expulsiones", 0, "g"), ("p1", "B", "expulsiones", 1, "g"),
)
V = Ventana(2015, 2016)


def test_a_favor_y_en_contra_salen_de_cada_partido():
    assert terceros.recuento(P, R, "ES1", V, "A", "penaltis_favor") == Recuento(3, 3, 3)
    assert terceros.recuento(P, R, "ES1", V, "A", "penaltis_contra") == Recuento(4, 3, 3)


def test_un_partido_sin_dato_deja_la_celda_sin_cifra():
    assert terceros.recuento(P, R, "ES1", V, "A", "expulsiones_rival") == Recuento(None, 3, 1)


def test_el_corte_es_inclusivo_y_solo_toca_a_la_ultima_temporada():
    hasta_el_dia = Ventana(2015, 2016, date(2016, 8, 20))
    assert terceros.recuento(P, R, "ES1", hasta_el_dia, "A", "penaltis_favor") == Recuento(3, 3, 3)
    la_vispera = Ventana(2015, 2016, date(2016, 8, 19))
    assert terceros.recuento(P, R, "ES1", la_vispera, "A", "penaltis_favor") == Recuento(2, 2, 2)
    con_hora = P.assign(fecha=pd.to_datetime(P["fecha"]))
    assert terceros.recuento(con_hora, R, "ES1", hasta_el_dia, "A", "penaltis_favor").partidos == 3


def test_una_fila_repetida_detiene():
    doble = pd.concat([R, recuentos(("p1", "A", "penaltis_favor", 2, "otra"))])
    with pytest.raises(terceros.DatoRepetido):
        terceros.recuento(P, doble, "ES1", V, "A", "penaltis_favor")


def test_un_club_que_no_jugo_en_la_ventana_no_tiene_partidos():
    assert terceros.recuento(P, R, "ES1", Ventana(2019, 2020), "A", "penaltis_favor") == Recuento(0, 0, 0)


def test_total_de_liga():
    assert terceros.total_de_liga(P, R, "ES1", V) == Recuento(7, 3, 3)
```

- [ ] **Paso 2:** fallan porque `terceros.recuento` no existe.
- [ ] **Paso 3:** implementar `Recuento`, `DatoRepetido`, `del_club`, `recuento` y `total_de_liga`.
- [ ] **Paso 4:** pasan; `ruff check .` limpio.
- [ ] **Paso 5: commit:** «Cotejo de terceros: recuento por club y ventana».

### Tarea 4: la racha

**Ficheros:**
- Modificar: `terceros.py`
- Pruebas: `test_terceros.py`

**Produce:** `terceros.racha(partidos, recuentos, liga: str, ventana: Ventana, equipo: str) -> Recuento`. Recorre todos los partidos jugados del equipo en la liga que traiga `partidos`, por fecha. `cifra` es la longitud de la racha más larga sin penalti en contra que tenga algún partido en la ventana, y `None` si a algún partido del historial le falta el dato. `partidos` y `partidos_con_dato` son los de la ventana.

- [ ] **Paso 1: las pruebas que fallan.**

```python
def historial(en_contra):
    """Un partido de A por semana, cuatro por temporada desde 2014; `None` es un partido sin dato."""
    filas, datos = [], []
    for i, valor in enumerate(en_contra):
        dia = date(2014, 1, 1) + timedelta(days=7 * i)
        filas.append((f"p{i}", "ES1", 2014 + i // 4, dia, "A", "B", "jugado"))
        if valor is not None:
            datos += [(f"p{i}", "A", "penaltis_favor", 0, "f"), (f"p{i}", "B", "penaltis_favor", valor, "f")]
    return partidos(*filas), recuentos(*datos)


def test_la_racha_mas_larga_que_toca_la_ventana():
    p, r = historial([1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0])
    assert terceros.racha(p, r, "ES1", Ventana(2014, 2014), "A") == Recuento(5, 4, 4)
    assert terceros.racha(p, r, "ES1", Ventana(2015, 2015), "A") == Recuento(6, 4, 4)
    assert terceros.racha(p, r, "ES1", Ventana(2017, 2017), "A") == Recuento(6, 4, 4)


def test_la_racha_sin_un_dato_del_historial_no_tiene_cifra():
    p, r = historial([1, 0, None, 0, 0, 1, 0, 0])
    assert terceros.racha(p, r, "ES1", Ventana(2015, 2015), "A") == Recuento(None, 4, 4)


def test_sin_ninguna_racha_en_la_ventana_la_cifra_es_cero():
    p, r = historial([0, 0, 0, 0, 1, 1, 1, 1])
    assert terceros.racha(p, r, "ES1", Ventana(2015, 2015), "A") == Recuento(0, 4, 4)
```

- [ ] **Paso 2:** fallan porque `terceros.racha` no existe.
- [ ] **Paso 3:** implementarla sobre `del_club` con una ventana que abarque todo `partidos`.
- [ ] **Paso 4:** pasan; `ruff check .` limpio.
- [ ] **Paso 5: commit:** «Cotejo de terceros: racha sin penalti en contra».

### Tarea 5: la regla de coincidencia y el cálculo entero

**Ficheros:**
- Modificar: `terceros.py`
- Pruebas: `test_terceros.py`

**Produce:**
- `terceros.categoria(cifra_tercero: int, nuestra: Recuento, partidos_esperados: int | None = None, *, aproximado: bool = False, entra: bool = True) -> tuple[str, str]`: categoría y motivo, con el orden de la precisión 7. Una celda es `incompleta` si `nuestra.cifra` es `None`.
- `terceros.Tablas(partidos: pd.DataFrame, recuentos: pd.DataFrame)`, congelada.
- `terceros.calcular(objetivos, principal: Tablas, equipo_de: Callable[[str], str], fuentes: Mapping[str, Tablas], entran: Mapping[str, set[tuple[str, int]]]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]`: `celdas`, `por_fuente` y `resumen`. `equipo_de` da el identificador del club en `principal` a partir de su clave; en `fuentes` se busca por la clave. `entran` dice, por medida, qué ligas y temporadas entran. Para la racha, `principal` se recorta antes a las temporadas de la liga que entran en `penaltis_favor`.
- Columnas. `terceros.CELDAS = ["objetivo", "tercero", "ventana", "liga", "clave", "etiqueta", "magnitud", "cifra_tercero", "cifra_nuestra", "diferencia", "partidos", "partidos_con_dato", "partidos_esperados", "fuente_nuestra", "categoria", "motivo", "ya_visto"]`; `diferencia` es la nuestra menos la del tercero y `fuente_nuestra`, las fuentes de las filas sumadas, unidas con `+`. `terceros.POR_FUENTE = ["objetivo", "ventana", "liga", "clave", "magnitud", "fuente", "cifra", "partidos", "partidos_con_dato"]`, una fila por celda y fuente que traiga la medida en algún partido de la ventana; sin la racha. `terceros.RESUMEN = ["objetivo", "tercero", "celdas", "iguales", "cercanas", "distintas", "sin_veredicto", "mayor_diferencia"]`; `mayor_diferencia` es el mayor valor absoluto entre las celdas con veredicto.

- [ ] **Paso 1: las pruebas que fallan.**

```python
@pytest.mark.parametrize(("tercero", "nuestra", "esperada"), [
    (33, 33, "igual"), (0, 0, "igual"), (20, 19, "cercana"), (62, 64, "cercana"),
    (10, 9, "distinta"), (9, 10, "distinta"), (3, 4, "distinta"), (0, 1, "distinta"),
])
def test_la_regla_del_diez_por_ciento(tercero, nuestra, esperada):
    assert terceros.categoria(tercero, Recuento(nuestra, 114, 114), 114) == (esperada, "")


def test_sin_veredicto_por_su_orden():
    sin_dato = Recuento(None, 113, 112)
    assert terceros.categoria(5, sin_dato, 114, entra=False) == ("sin_veredicto", "fuera_de_medida")
    assert terceros.categoria(5, sin_dato, 114) == ("sin_veredicto", "incompleta")
    assert terceros.categoria(5, Recuento(5, 113, 113), 114, aproximado=True) == ("sin_veredicto", "ventana_distinta")
    assert terceros.categoria(5, Recuento(5, 380, 380), 380, aproximado=True) == ("sin_veredicto", "ventana_aproximada")
    assert terceros.categoria(5, Recuento(5, 1139, 1139)) == ("igual", "")


def test_el_calculo_entero_con_dos_fuentes():
    objetivos = pd.DataFrame(
        [
            ("o1", "Tercero", "https://x", "2015_2017", "ES1", "A", "AAA", "penaltis_favor", 3, 3, pd.NA),
            ("o1", "Tercero", "https://x", "2015_2017", "ES1", "A", "AAA", "penaltis_contra", 5, 3, 1),
            ("o1", "Tercero", "https://x", "2015_2017", "ES1", "", "Liga", "penaltis_liga", 7, pd.NA, pd.NA),
        ],
        columns=["objetivo", "tercero", "url", "ventana", "liga", "clave", "etiqueta", "magnitud",
                 "cifra", "partidos_esperados", "ya_visto"],
    ).astype({"cifra": "Int64", "partidos_esperados": "Int64", "ya_visto": "Int64"})
    cifrado = terceros.Tablas(P.replace({"A": "E-a", "B": "E-b", "C": "E-c"}), R.replace({"A": "E-a", "B": "E-b", "C": "E-c"}))
    otra = terceros.Tablas(P, R.assign(valor=R["valor"] + 1, fuente="otra"))
    entran = {"penaltis_favor": {("ES1", 2015), ("ES1", 2016), ("ES1", 2017)}}
    celdas, por_fuente, resumen = terceros.calcular(objetivos, cifrado, lambda clave: f"E-{clave.lower()}", {"otra": otra}, entran)
    assert list(celdas.columns) == terceros.CELDAS
    assert celdas["cifra_nuestra"].tolist() == [3, 4, 7]
    assert celdas["categoria"].tolist() == ["igual", "distinta", "igual"]
    assert celdas["fuente_nuestra"].tolist() == ["f", "f", "f"]
    assert por_fuente.loc[por_fuente["fuente"] == "otra", "cifra"].tolist() == [6, 7, 13]
    assert resumen.iloc[0].tolist() == ["o1", "Tercero", 3, 2, 0, 1, 0, 1]
```

- [ ] **Paso 2:** fallan porque `terceros.categoria` no existe.
- [ ] **Paso 3:** implementar `categoria`, `Tablas` y `calcular`.
- [ ] **Paso 4:** pasan; `ruff check .` limpio.
- [ ] **Paso 5: commit:** «Cotejo de terceros: regla de coincidencia y cálculo de las celdas».

### Tarea 6: el texto fijado y la guardia de salida

**Ficheros:**
- Modificar: `terceros.py`
- Pruebas: `test_terceros.py`

**Produce:**
- `terceros.CONTRASTES = ("A-penaltis-principal", "A-expulsiones-principal", "B-penaltis-principal", "B-expulsiones-principal")`.
- `terceros.texto(celdas: pd.DataFrame, contrastes: pd.DataFrame) -> str`: el texto del anexo B. `contrastes` es `resultados.csv` leído como texto (`dtype=str`). Lanza `terceros.FaltaContraste` si falta alguna de las cuatro filas.
- `terceros.sin_codigos(texto_o_tabla: str | pd.DataFrame) -> None`: lanza `terceros.LlevaCodigos` si aparece algo con forma de código de la capa ciega, con el patrón de `arbitraje.agregados` construido desde `ciego.PREFIJOS` y `ciego.LONGITUD`.

- [ ] **Paso 1: las pruebas que fallan.** Con una tabla de celdas hecha a mano (un objetivo con las tres categorías y una celda `ya_visto`, y un `video2`) y cuatro filas de contrastes inventadas:
  - el texto empieza por «Esto no es un contraste.» y acaba por «No tenemos esos datos.»;
  - lleva las cuatro filas de contrastes en el orden de `CONTRASTES`, con el `efecto` y la `p_corregida` tal como están escritos en la tabla;
  - el párrafo del objetivo dice `Cifras: 4. Iguales a nuestros recuentos: 1. Con menos de un 10 % de diferencia: 1. Con un 10 % o más: 1.`, nombra la celda distinta con sus dos cifras y sus partidos, dice ` Sin veredicto: 1 (1 por partidos sin dato).` y lleva la frase de «Lo ya visto» con su número;
  - el párrafo de `video2` lleva la frase de la ventana, con los partidos de cada cifra, y ninguna de las de reparto;
  - con dos celdas y las dos `igual`, el párrafo es solo `Cifras: 2. Iguales a nuestros recuentos: 2. Con menos de un 10 % de diferencia: 0. Con un 10 % o más: 0.`;
  - `contiene_vetado(texto)` devuelve una lista vacía;
  - sin la fila `B-expulsiones-principal`, `FaltaContraste`;
  - `sin_codigos("club E-0123456789")` y `sin_codigos` de una tabla con ese valor en una celda lanzan `LlevaCodigos`; `sin_codigos("ES-barcelona")` no.
- [ ] **Paso 2:** fallan porque `terceros.texto` no existe.
- [ ] **Paso 3:** implementar `texto`, con las frases del anexo B como constantes del módulo, y `sin_codigos`.
- [ ] **Paso 4:** pasan; `ruff check .` limpio.
- [ ] **Paso 5: commit:** «Cotejo de terceros: texto fijado y guardia de salida».

### Tarea 7: el script de la ejecución única

**Ficheros:**
- Crear: `fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py`
- Modificar: `CLAUDE.md` (las tres órdenes nuevas en «Comandos»)
- Pruebas: `fuera-de-protocolo/007-cotejo-de-terceros/test_cotejo_de_terceros.py`

**Produce:**
- `cotejo_de_terceros.FUENTES = ("football_data", "sportmonks", "sportmonks_estadisticas", "transfermarkt_datasets", "kaggle_esd")` y `SALIDAS = ("celdas.csv", "por_fuente.csv", "resumen.csv", "entradas.csv")`.
- `cotejo_de_terceros.ejecutar(raiz: Path, carpeta: Path, *, sal: str, fecha: date, commit: str, ensayo: bool = False) -> int`. Lee de `raiz` las tablas de la precisión 3, las de la 4 que existan, `analisis/003-tasas-base/tasas.csv` (de ahí `entran`: `{"penaltis_favor": tabla.que_entran(tasas, tabla.MEDIDAS["penaltis"]), "expulsiones": tabla.que_entran(tasas, tabla.MEDIDAS["expulsiones"])}`), `analisis/006-contrastes/resultados.csv` y `datos/equivalencias/equipos.csv`; de `carpeta`, `objetivos.csv` y `README.md`. Calcula todo en memoria; pasa `sin_codigos` por las tres tablas y por el texto; escribe en una carpeta temporal y solo al final mueve las cuatro salidas y cambia en el README lo que hay entre las marcas. `celdas.csv` gana las columnas `fecha` y `commit`; `entradas.csv` lleva `fichero, sha256, filas` de cada tabla leída.
- Con `ensayo=True` no escribe nada y dice solo, con `agregados.decir`: cuántas celdas hay, cuántas tienen cifra y cuántas quedan sin veredicto por cada motivo. Ninguna cifra, ningún club y ninguna de las categorías `igual`, `cercana` y `distinta`.
- `main(argv)`: `--ensayo`, `--fecha AAAA-MM-DD` (por defecto, hoy) y `--commit` (por defecto, `git rev-parse --short HEAD`). Antes de nada exige `congelado.exigir()` y que `git status --porcelain -- fuera-de-protocolo` no dé más cambios que los de las propias salidas y el README del 007; carga la sal con `ciego.cargar_sal()`.

- [ ] **Paso 1: las pruebas que fallan.** Una raíz mínima en `tmp_path`, escrita por la propia prueba: tres clubes con clave en una liga y dos temporadas, cifrados con `ciego.codigo(clave, "equipo", "sal-de-prueba")` en `datos/ciego/`; una fuente en `datos/intermedio/football_data/` con las claves; `tasas.csv`, `resultados.csv` con las cuatro filas y `equipos.csv`; y en la carpeta, un `objetivos.csv` de cuatro celdas y un README con las dos marcas.
  - `ejecutar(...)` devuelve 0, deja las cuatro salidas, `celdas.csv` lleva las columnas de `terceros.CELDAS` más `fecha` y `commit`, y sus cifras son las que la prueba calcula a mano;
  - el README conserva lo de fuera de las marcas y, dentro, lleva `terceros.texto` de esas celdas;
  - ejecutar dos veces con la misma `fecha` y el mismo `commit` deja los cinco ficheros idénticos byte a byte;
  - si `resultados.csv` no trae `B-expulsiones-principal`, lanza `FaltaContraste` y en la carpeta no hay ninguna salida ni cambia el README;
  - con `ensayo=True` no hay salidas, el README no cambia y la salida del terminal no lleva ninguna clave, ninguna etiqueta ni las palabras `igual`, `cercana` o `distinta`.
- [ ] **Paso 2:** fallan porque no existe `cotejo_de_terceros`.
- [ ] **Paso 3:** implementar `ejecutar` y `main`.
- [ ] **Paso 4:** `.venv/bin/pytest fuera-de-protocolo -v` pasa; `.venv/bin/pytest -q` pasa (693); `ruff check .` limpio; `congelado comprobar` en verde.
- [ ] **Paso 5: commit:** «Cotejo de terceros: ejecución única, ensayo mudo y reproducción».

### Tarea 8: revisión aparte y commit previo a la ejecución

- [ ] **Paso 1: tercera lectura de las cifras.** Un revisor aparte, que no ve `objetivos.csv` ni el anexo A, lee los dos hilos y las cinco imágenes de `files/` y la frase de la racha en la transcripción, y escribe sus cifras en el directorio temporal de la sesión. Un guion de usar y tirar las compara con `objetivos.csv`. Toda diferencia se resuelve mirando el original, y se corrigen a la vez el CSV y el anexo.
- [ ] **Paso 2: revisión del código.** Otro revisor recibe este plan y la carpeta del 007, no los datos. Mira la lista «Qué mirar en la revisión» y que el código haga lo que dicen las precisiones. Lo que encuentre se arregla con su prueba.
- [ ] **Paso 3:** las cuatro comprobaciones de la tarea 7, paso 4.
- [ ] **Paso 4: commit** de lo que cambie y **estado** en `CLAUDE.md`: parte I hecha, nada ejecutado.
- [ ] **Paso 5: puerta 2.** Claude enseña a Luis el README del 007 y le pide, por separado y nombrando cada cosa: el visto bueno para subir `dev` con lo fijado (decisión D5) y el visto bueno para leer los datos reales con el ensayo mudo y, si sale limpio, con la ejecución única. Sin el segundo no se sigue.

## Parte II: sobre los datos reales

### Tarea 9: ensayo mudo

- [ ] **Paso 1:** `.venv/bin/python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py --ensayo`.
- [ ] **Paso 2:** si dice 139 celdas y ninguna sin veredicto fuera de las 6 `ventana_aproximada`, se sigue. Si no, se para: Claude da a Luis esos recuentos, y nada más, y Luis decide si se ejecuta así o si cambia una regla, que se anotaría en el README como decidida después del ensayo.

### Tarea 10: la ejecución única

- [ ] **Paso 1:** `.venv/bin/python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py`, una vez.
- [ ] **Paso 2:** repetirla con `--fecha` y `--commit` iguales a los que quedaron en `celdas.csv`: `git status --short` no enseña ningún cambio nuevo.
- [ ] **Paso 3:** `.venv/bin/pytest fuera-de-protocolo -v`, `.venv/bin/pytest -q`, `ruff check .` y `congelado comprobar`, los cuatro en verde.
- [ ] **Paso 4: commit** local de las cuatro salidas y del README: «Cotejo de terceros: resultado de la ejecución única». Sin push.

### Tarea 11: lectura y auditoría

- [ ] **Paso 1: lectura.** Claude lee a Luis el resultado en el orden del texto fijado: primero los cuatro contrastes que no rechazan, después cada objetivo, después lo que no se ha cotejado. Sin ningún cálculo nuevo. Lo que Luis pida a partir de ahí se clasifica aparte.
- [ ] **Paso 2: auditoría,** con la skill `auditoria-anomalia`, anotada en el README del 007 en una sección «Auditoría» escrita a mano y sin cifras que no estén en las tablas. Tiene que mirar al menos: que la ejecución se reproduce; que ninguna frase presenta una coincidencia como respaldo de la sospecha ni una discrepancia como corrección de nuestros datos; que cada cifra citada lleva sus partidos; que las celdas `ya_visto` se presentan como comprobación; y que el vocabulario pasa.
- [ ] **Paso 3: estado** en `CLAUDE.md` y commit local.
- [ ] **Paso 4: puerta 3.** Con el README y su auditoría delante, Luis decide si se sube.

## Parte III: subida y cierre

### Tarea 12: subir y cerrar

- [ ] **Paso 1:** con el visto bueno expreso de Luis, push de `dev` y fusión en `master`; las pruebas de GitHub pasan en los dos sitios, con el paso nuevo.
- [ ] **Paso 2:** comprobar contra GitHub que `master` lleva el commit del resultado, que las cuatro salidas y el README son los locales y que la etiqueta `metodo-v1.0` sigue en `afd7120`.
- [ ] **Paso 3:** línea en el `README.md` de la raíz que enlaza el 007 (decisión D2) y estado final en `CLAUDE.md`: plan 4b completo. Si de aquí sale un hilo, es otra petición: skill `hilo-arbitraje`, y lo publica Luis.

---

## Adenda: lo que Claude decidió al ejecutar la parte I (11 de diciembre de 2026)

Ninguna cambia lo que Luis aprobó. Cada una dice qué cuesta si está mal.

1. **Sin copia de trabajo aparte.** `CLAUDE.md` manda trabajar en `dev` y los datos, que no están en git, viven en esta carpeta. Si es un error, un fallo a medias queda en `dev` local, sin push.
2. **El efecto y la probabilidad corregida de los cuatro contrastes van con cuatro decimales y coma,** como en `RESULTADOS.md`, y no «como texto del CSV, sin redondear» (anexo B): el CSV trae dieciocho decimales y quien lea tiene que poder casar la cifra con la tabla publicada. A cambio, el script comprueba cada una de las cuatro filas, columna a columna, contra la fila de `RESULTADOS.md` (`terceros.cuadra_con_resultados`) y no escribe nada si alguna no coincide. Si es un error, es de presentación.
3. **La frase «ninguno rechaza» se comprueba.** `terceros.texto` se detiene si alguna fila de `resultados.csv` tiene un veredicto que no sea «no se rechaza» o «descriptivo». Es la regla de la fe de erratas del 006: la prosa que afirma algo de una tabla lleva su comprobación.
4. **El ensayo mudo hace el cálculo entero en memoria,** texto y guardias incluidos, y solo se salta la escritura. Así se detiene donde se detendría la ejecución única. Sigue diciendo solo recuentos de celdas.
5. **Guardia de vocabulario sobre el texto** (`cotejo_de_terceros.TextoVetado`), que el plan no pedía: las etiquetas de `objetivos.csv` entran en las frases.
6. **«Líneas de 100 como mucho» se cumple como lo cumple el repositorio:** `ruff check .` limpio, que no mira la longitud. Algunas líneas del código nuevo y los literales de las pruebas pasan de 100.
7. **`objetivos.csv` se generó del anexo A** con un guion de usar y tirar, y los 66 saldos que comprueba su prueba se teclearon aparte.
8. **Pruebas añadidas sobre las del plan:** magnitud de club sin clave, cifra no entera, fila bien escrita, orden y rival de `del_club`, temporada que no entra en la medida, racha recortada a las temporadas que entran, veredicto que no es «no se rechaza», README sin marcas, cambios sin commit ajenos a las salidas, y la orden principal con git, la sal y el cálculo sustituidos.

**Tras la revisión aparte** (tarea 8), antes de leer ningún dato. Los puntos 9 a 11 cambian el texto fijado del anexo B, que Luis había aprobado: los ve en la puerta 2 y puede pedir que vuelvan a como estaban.

9. **La entrada dice de quién son los contrastes.** «…eso lo miden, para el Barcelona y en Liga, los contrastes prerregistrados…», y la tabla gana la columna `Periodo` y dice que el efecto es en el saldo. De las 139 cifras solo 11 son del Barcelona, y la frase aprobada podía leerse como si hubiera contraste de los demás clubes. El código comprueba además que los cuatro contrastes citados cubren, medida a medida, los años de las cifras («Los que cubren estos años»), y el periodo entra en la comprobación contra `RESULTADOS.md`.
10. **La frase de «Lo ya visto» vale salga lo que salga.** Antes: «Las cifras de {etiqueta} reproducen el n.º {k}…: son la comprobación de un dato ya publicado». Si nuestra cifra no coincidía, se leía como que la habíamos comprobado. Ahora: «Las cifras de {tercero} para {etiqueta} son las del n.º {k} de «Lo ya visto»: cotejarlas es comprobar un dato ya publicado, no un hallazgo».
11. **La racha no lleva los partidos de la ventana como si fueran su denominador.** La racha puede empezar antes y acabar después, y «120 en nuestros datos (114 partidos)» no se entendería. El paréntesis de la racha dice ahora qué son esos partidos.
12. **`por_fuente.csv` deja vacía la cifra de una fuente que no trae los mismos partidos que la celda.** Una fuente que solo cubre parte de la ventana daba una cifra de menos partidos como si fuera el mismo recuento. Siguen sus partidos, para que se vea por qué.
13. **Pruebas que faltaban.** El revisor cambió el código a propósito de 33 maneras y las pruebas solo veían 17. Ahora ven las 33: dato vacío, dato de un solo lado, corte con hora, ventanas fijadas, vídeo de expulsiones sin veredicto, cada columna de la comprobación contra `RESULTADOS.md`, código en el texto, fuente sin la medida y fuente de la celda. Las cifras que el texto da por escrito (diez clubes, 28 clubes de cinco ligas, 15 clubes, diez temporadas) quedan atadas a `objetivos.csv`.
14. **Corregida una frase de la sección 8 de `docs/hechos-verificados.md`,** que decía que, como ningún contraste rechaza, ninguno había que presentarlo como comprobación. El criterio de la sección 12 del protocolo es reproducir una cifra ya vista, no rechazar.

**Lo que Luis decidió en la puerta 2** (11 de diciembre de 2026), antes de leer ningún dato: dar por buenos los puntos 9 a 11; añadir dos guardias y una línea al ensayo, que la revisión había señalado como menores; subir `dev` con lo fijado, sin fusionar en `master`; y el ensayo mudo y, si sale limpio, la ejecución única.

15. **Dos guardias más.** Una columna de valores que no sea numérica y un partido repetido en la tabla de partidos detienen la ejecución (`terceros.DatoNoNumerico`, `terceros.PartidoRepetido`): antes habrían dado una cifra mal sin error. Las tablas las escribe nuestro propio esquema, que lo impide; es cinturón y tirantes.
16. **El ensayo dice cuántas de las cinco fuentes ha leído** y cuáles faltan. Una fuente cuya carpeta no exista se sigue saltando, pero ya no en silencio.

**Lo que la revisión señaló y se queda como está:**

- Si una temporada intermedia no entrara en la medida, la racha haría de puente sobre ella. Con el `tasas.csv` de hoy no pasa: La Liga entra en penaltis de 2006 a 2025 sin huecos.
- «La Liga» sale dos veces en los totales por liga y el detalle no dice la ventana; se distinguen por la cifra del tercero.
- El último paso de la escritura mueve cinco ficheros uno a uno: un fallo del disco a mitad dejaría parte. Se arregla repitiendo.
- `RESULTADOS.md` no está en `entradas.csv`. Se deja fuera a propósito: su columna `publicado` cambiará cuando salgan los hilos, y con ella dejaría de reproducirse la ejecución byte a byte.

**Lo que no salió bien.** El commit de la racha (`e4dc13a`) entró con tres pruebas en rojo: una limpieza automática de estilo había quitado una importación y la orden de pruebas ocultó el fallo. Se arregló en el commit siguiente (`6e263ba`), con la prueba vista fallar contra el módulo anterior y pasar con el nuevo. Y una prueba de humo del script contra la carpeta real, que solo debía llegar a la guardia de cambios sin commit, la bloqueó el clasificador de permisos antes de ejecutarse: leer los datos reales está detrás de la puerta 2. La orden principal quedó cubierta con pruebas que no tocan ningún dato.
