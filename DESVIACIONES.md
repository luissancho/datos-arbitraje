# Registro de desviaciones

Todo cambio en `PROTOCOLO.md` posterior al sellado se anota aquí antes de aplicarse, con este formato:

```
## Desviación N — AAAA-MM-DD

- **Qué cambia:**
- **Por qué:**
- **Se decidió antes o después de ver resultados:**
- **Huella nueva del protocolo:**
```

Cada desviación añade una línea a `PROTOCOLO.sha256`. Una prueba automática comprueba que ambos ficheros cuadran.

## Correcciones posteriores al desvelado

Reglas fijadas el 10 de diciembre de 2026, antes del desvelado, con el plan 4 (`docs/planes/plan-04.md`, precisión 17). Dicen qué se hace si aparece un fallo después de publicar la sal.

Se para. No se mira ni se ejecuta nada más. Antes de tocar el código se escribe en `DESVIACIONES.md` una entrada «Corrección N» con lo que falló y lo que ya se había visto. Después se clasifica:

1. **Fallo de ejecución.** La ejecución se detuvo antes de escribir y no se vio ningún resultado. Se arregla con su prueba, se pone la etiqueta `metodo-v1.0.1`, con el visto bueno de Luis, y se repite la ejecución entera. Los contrastes siguen siendo confirmatorios y la corrección queda anotada.
2. **Error de código.** Hay una frase del protocolo, de las precisiones o de las decisiones menores que el código contradice, y la prueba que lo muestra puede escribirse solo con esa frase y datos sintéticos. La clasificación la aprueba Luis y la confirma un revisor que recibe la frase y el código, no los resultados. Se arregla con esa prueba, se pone etiqueta nueva y se repite la ejecución entera. `RESULTADOS.md` conserva las dos filas: la original, marcada como sustituida por la corrección N, no se borra. Si las dos difieren en la decisión, el resumen lo dice lo primero.
3. **Cambio de método.** Todo lo demás: el protocolo y las precisiones callan o admiten dos lecturas, o el arreglo pide una decisión. Es una desviación decidida después de ver resultados: se anota como tal, el contraste al que afecta pasa a exploratorio (sección 13 del protocolo) y se publican los dos resultados.
4. **Mantenimiento.** El fallo no está en ningún cálculo: una prueba que deja de pasar por una versión nueva de una librería o de una herramienta, o por lo que el propio desvelado escribe en el repositorio. La clasificación la aprueba Luis. Se arregla, con su prueba si toca código, y ningún resultado puede cambiar. Si la ejecución ya se hizo, se repite entera con el código arreglado y con `--fecha` en la fecha de la original: las tres tablas con nombre tienen que salir idénticas byte a byte, y en `resultados.csv` y en `RESULTADOS.md` solo puede cambiar el commit de la etiqueta. Si cambia algo más, no era mantenimiento: se deshace el arreglo y el fallo se clasifica de nuevo como caso 2 o 3. Si la ejecución aún no se había hecho y no se había visto ningún resultado, se sigue como en el caso 1. Un cambio en la lectura fijada (`arbitraje.lectura`) o en cualquier cifra no es mantenimiento. Los contrastes siguen siendo confirmatorios y la corrección queda anotada.

El caso 4 se añadió el 11 de diciembre de 2026, también antes del desvelado, por decisión de Luis en la puerta 2 del plan 4. Sin él, una prueba rota por una librería nueva caía por la letra en el caso 3.

En los casos 1 y 2, y en el 4 si el arreglo toca algo de lo congelado, la corrección cambia `congelado.ETIQUETA` a la etiqueta nueva, que se pone con el visto bueno de Luis. En el caso 2, antes de repetir, el `resultados.csv` original se guarda con el nombre de su etiqueta, y `RESULTADOS.md` lleva sus filas en un bloque aparte, «Sustituidos por la corrección N».

Un dato de las fuentes que resulte estar mal no se corrige en esta ejecución. Se anota, y repetir el contraste con el dato corregido es un cambio decidido después de ver resultados: caso 3.

Cada corrección se anota al final de este registro, con este formato:

```
## Corrección N — AAAA-MM-DD

- **Qué falló:**
- **Qué se había visto cuando se decidió:**
- **Clase:** fallo de ejecución, error de código, cambio de método o mantenimiento
- **Frase del protocolo o de las precisiones que el código contradecía:**
- **Prueba:**
- **Etiqueta nueva:**
- **Filas de `RESULTADOS.md` afectadas:**
```

Una corrección no añade línea a `PROTOCOLO.sha256`: la prueba automática solo cuenta las entradas «Desviación N». Si además cambia `PROTOCOLO.md`, lleva también su desviación, como cualquier otro cambio del protocolo.

Una petición fuera de protocolo que no cambia `PROTOCOLO.md` se anota al final de este registro como «Fuera de protocolo N», antes de ejecutarse. No añade línea a `PROTOCOLO.sha256` y no es una desviación ni una corrección.

Las mismas reglas valen para el análisis de árbitros (`exploratorio/008-arbitros/`, plan 5, precisión 23). Se fijaron el 12 de diciembre de 2026, antes de la etiqueta `metodo-arbitros-v1.0` y antes de ver ningún resultado por árbitro o por pareja. Cambian tres cosas:

- la etiqueta nueva es `metodo-arbitros-v1.0.N`, y la que cambia es `congelado_arbitros.ETIQUETA`, no `congelado.ETIQUETA`;
- las filas sustituidas se conservan en `RESULTADOS-ARBITROS.md`, y `colectivo.csv` y `parejas.csv` originales se guardan con el nombre de su etiqueta;
- la entrada se titula «Corrección N (árbitros)», con el mismo formato y numerada aparte.

El análisis ya es exploratorio, así que en el caso 3 no hay contraste que pase a exploratorio: se dice que el cambio se decidió después de ver resultados y se publican los dos. Un fallo en lo congelado con `metodo-v1.0` sigue las reglas de arriba, no estas.

Valen también, con los mismos tres cambios, para el barrido (`barrido/009-barrido/`, plan 6b, precisión 23). Se fijaron el 17 de diciembre de 2026, antes de la etiqueta `metodo-barrido-v1.0` y antes de ver ninguna celda: la etiqueta nueva es `metodo-barrido-v1.0.N`, y la que cambia es `congelado_barrido.ETIQUETA`; las filas sustituidas se conservan en `RESULTADOS-BARRIDO.md`, y `celdas.csv` y `robustez.csv` originales se guardan con el nombre de su etiqueta; y la entrada se titula «Corrección N (barrido)», con el mismo formato y numerada aparte. El barrido también es exploratorio: en el caso 3 se dice que el cambio se decidió después de ver resultados y se publican los dos. Un fallo en lo congelado con `metodo-v1.0` o con `metodo-arbitros-v1.0.1` sigue sus propias reglas, no estas.

Protocolo v1.0 sellado el 8 de diciembre de 2026.

## Desviación 1 — 2026-12-09

- **Qué cambia:** el protocolo pasa a la versión 1.1. El periodo A empieza en 2005/06 para el saldo de expulsiones y en 2006/07 para el de penaltis, en vez de en 2001/02. Se añade la sección 14, un control con las competiciones europeas, como contraste secundario. La sección 4 nombra las fuentes que la fase 2 dio por aptas y admite completar con un documento primario un partido que falte en la fuente principal, repitiendo sin él todo contraste que lo use. Caen el análisis de sensibilidad con 2000/01 y, mientras no haya fuente autorizada, la especificación con xG. Se actualizan las cifras de lo que puede detectarse.
- **Por qué:** la fase 2 mostró que ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis fallados antes de 2006/07, y que a una temporada de la Premier League le faltaban ocho partidos en la fuente principal. El control europeo se añade porque compara a cada club consigo mismo en una competición cuyos árbitros no dependen del comité de su país.
- **Se decidió antes o después de ver resultados:** antes. No se ha calculado ni mirado ningún resultado por equipo ni por árbitro: solo coberturas y recuentos por liga y temporada. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `0618d783a6e5f6fe54d0fb94c50abab4f671f6d20509e9dc6be8356e328518b0`

## Desviación 2 — 2026-12-09

- **Qué cambia:** el protocolo pasa a la versión 1.2. El control europeo de la sección 14 añade una tercera medida, las amarillas por falta cometida, con su periodo A recortado a 2013/14–2017/18 porque antes no hay faltas en las competiciones europeas. Sus contrastes pasan de cuatro a seis, corregidos entre sí. La sección 5 precisa cómo se modela esa medida, en la liga y en Europa. Se añade un criterio de verosimilitud para las faltas de una temporada y un análisis de robustez con la misma fuente en los dos lados.
- **Por qué:** al comprobar que la fuente europea trae las faltas por equipo y partido, el autor pidió usar en el control europeo la medida secundaria de tarjetas por falta que el protocolo ya tenía para la liga. La definición se precisa porque el estadístico resta dos anomalías y tienen que ser la misma cosa.
- **Se decidió antes o después de ver resultados:** antes. De las faltas y las tarjetas europeas solo se han mirado coberturas y totales por competición y temporada. No se ha calculado ni mirado ningún resultado por equipo ni por árbitro. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `5033e1be73a3b63a7ab2f2fa74186826f9f551ec6fee91b872205caedf920c6c`

## Desviación 3 — 2026-12-09

- **Qué cambia:** el protocolo pasa a la versión 1.3. En la Premier League, el análisis de árbitros de la sección 9 empieza en 2009/10 en lugar de en 2000/01.
- **Por qué:** antes de 2009/10 solo una fuente da el árbitro de la Premier League, y escribe a un mismo árbitro de varias formas. Los nombres de dos fuentes se casan por los partidos que dirigieron, nunca por su parecido, y para esos años no hay una segunda fuente con la que hacerlo. Sin eso, los partidos de un mismo árbitro quedarían repartidos entre varios.
- **Se decidió antes o después de ver resultados:** antes. Solo se ha contado cuántos nombres de árbitro casan entre fuentes, por liga. No se ha calculado ni mirado ninguna medida por árbitro ni por equipo. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `ecae48aa696f04825f4137110e3e9893ee57dd3e3c9a203312bd4126f564cdfd`

## Desviación 4 — 2026-12-10

- **Qué cambia:** el protocolo pasa a la versión 1.4. La sección 4 escribe la regla de cotejo entre fuentes de la fase 2: en penaltis y expulsiones, una fuente falla en una liga y temporada si cuenta al menos un 10 % menos que otra de un proveedor distinto. Donde falla la fuente principal, el dato se toma de una fuente de recambio: los penaltis de 2024/25 de las cinco ligas, de las estadísticas por equipo de Sportmonks; los de la Premier League 2008/09 y la Bundesliga 2014/15, del European Soccer Database; las expulsiones de la Premier League 2025/26, del volcado de Transfermarkt. Todo contraste que use una de esas ligas y temporadas se repite sin ella. Los penaltis de La Liga 2023/24 siguen saliendo de los eventos y su contraste se repite con las estadísticas. En el control europeo de la sección 14 salen de su medida las expulsiones de 2017/18 y los penaltis de 2024/25.
- **Por qué:** el cotejo de la fase 2 mostró que a los eventos de Sportmonks les faltan penaltis en 2024/25 en las cinco ligas, en la Premier League 2008/09 y en la Bundesliga 2014/15, y expulsiones en 2017/18 en las cinco ligas, y que football-data.co.uk cuenta menos expulsiones que otras dos fuentes en la Premier League 2025/26. Otras fuentes ya descargadas dan esos recuentos y pasan el cotejo. En Europa no hay una segunda fuente de otro proveedor, y por eso allí se recorta en vez de cambiar de fuente.
- **Se decidió antes o después de ver resultados:** antes. Se han mirado coberturas, totales por liga o competición y temporada, y cuántos recuentos por partido coinciden entre fuentes, con los equipos en código y sin agregarlos por equipo. No se ha calculado ni mirado ningún resultado por equipo ni por árbitro. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `1c7cd42adc7a9b04c9994274f749bad10aa4cce8683b306e600b9566498a1e5c`

## Desviación 5 — 2026-12-10

- **Qué cambia:** el protocolo pasa a la versión 1.5. En la sección 7, el estadístico de los contrastes de las hipótesis A y B deja de ser la anomalía media por partido del saldo y pasa a ser la anomalía tipificada: la suma de las anomalías del saldo en los partidos del club y el periodo, dividida por la raíz cuadrada de la suma de sus varianzas esperadas. La varianza esperada de la anomalía de un saldo en un partido es la suma de las varianzas de sus dos recuentos según el modelo de la sección 6, tomados como independientes: lo esperado, con Poisson; lo esperado más la sobredispersión por su cuadrado, con la binomial negativa. Con el estadístico tipificado se calculan el de cada conjunto de club-temporadas comparables, el valor p, el puesto del club entre los clubes comparables y la correlación intraclase. El tamaño del efecto se sigue publicando como anomalía media por partido, con su intervalo. El barrido de la sección 8 usa el método de la sección 7 y cambia con él. No cambian los comparables, el tamaño ni el número de los conjuntos, la semilla, la hipótesis C ni el control europeo de la sección 14.
- **Por qué:** antes del desvelado se comprobó cuántas veces rechazaría cada contraste sin ningún efecto (`analisis/005-potencia-real/`). El de expulsiones de la hipótesis A rechazaría el 10,07 % de las veces y el de penaltis de la hipótesis B el 7,03 %, en lugar del 5 %. La causa es la escala. Los comparables salen de las cinco ligas y de todas las temporadas, y el ruido de una anomalía media por partido crece con los sucesos que el modelo espera: en expulsiones de A, la varianza esperada del estadístico de un club de La Liga es entre 1,42 y 1,60 veces la de un conjunto típico de sus comparables. Igualando la escala, esas dos tasas quedan en el 4,71 % y el 5,15 %. Dividir por la desviación esperada pone al club y a sus comparables en la misma escala.
- **Se decidió antes o después de ver resultados:** antes. La comprobación usa, de cada club, solo lo que el modelo espera en sus partidos y recuentos simulados sin efecto. Lo ocurrido en los partidos entra solo por las club-temporadas comparables, reunidas en un umbral. Se hizo con todos los clubes de La Liga presentes en todo el periodo, sin saber cuál es el contrastado, y solo se miraron rangos y medias entre siete clubes o más. No se ha calculado ni mirado el estadístico de ningún club, ni ningún resultado por equipo ni por árbitro. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `a52a0d98358ea2e4383f2d79c802b9671769341eb5cad5e00752809000fc82f7`

## Desviación 6 — 2026-12-10

- **Qué cambia:** el protocolo pasa a la versión 1.6. En la sección 14, el estadístico del control europeo deja de ser la diferencia entre la anomalía media por partido del saldo en la liga y en Europa, y pasa a ser esa diferencia tipificada: dividida por su desviación típica esperada. La varianza esperada de la diferencia es la suma de las de sus dos medias; la de cada media es la suma de las varianzas esperadas de las anomalías del saldo en sus partidos, con la definición de la sección 7 y el modelo de su lado, dividida por el cuadrado del número de partidos. Con la diferencia tipificada se calculan el valor p y el puesto del club entre los comparables. El tamaño del efecto se sigue publicando como diferencia por partido, con su intervalo. Como robustez, y nunca como sustituto, se publican el valor p con la diferencia sin tipificar y la dispersión de las diferencias tipificadas de los comparables, que es la media de sus cuadrados. No cambian los comparables, el mínimo de 30 partidos europeos, el de 20 comparables, la corrección entre los seis contrastes, la semilla ni las secciones 7 y 8.
- **Por qué:** antes del desvelado se comprobó la escala del control europeo (`analisis/005-potencia-real/causa_europa.py`). Los clubes comparables tienen entre 30 y 138 partidos europeos en el periodo, y la varianza esperada de la diferencia de un club va de 0,491 a 2,419 veces la media de las de sus comparables. Con la diferencia sin tipificar los clubes no son intercambiables: uno con pocos partidos europeos es el más extremo más veces de las que le tocan, y uno con muchos, menos. Dividir por la desviación esperada los pone en la misma escala, como hace la versión 1.5 en la sección 7. Las diferencias tipificadas observadas no se dispersan más de lo que espera el modelo: la media de sus cuadrados va de 0,575 a 1,068, y uno es lo esperado. Lo que no cuadra: sin ningún efecto, las expulsiones del periodo A pasan de rechazar el 5,8 % de las veces al 2,89 %, con un nivel del 2,78 %, pero los penaltis quedan en el 6,00 % y el 7,21 %, porque sus diferencias reales se dispersan menos de lo que espera el modelo y el umbral sale de solo 33 o 35 clubes. En las amarillas por falta del periodo B, la mitad de clubes con más partidos europeos tiene una dispersión de 1,665 y la otra de 0,471: si los clubes difieren de verdad entre sí, la diferencia tipificada favorece a los que juegan más. Por eso se publican los dos valores p y la dispersión.
- **Se decidió antes o después de ver resultados:** antes. La comprobación usa, de cada club, lo que el modelo espera en sus partidos y recuentos simulados sin efecto. Lo ocurrido entra solo en el umbral, que sale de los demás clubes, y en medias entre tres clubes o más. Se hizo con todos los clubes con 30 partidos europeos o más, sin saber cuál es el contrastado. No se ha mirado ni guardado la diferencia de ningún club, ni ningún resultado por equipo ni por árbitro. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `517cd32f940a42801fde9f4768f5a69b1251eb41535f4f75c04d7c4514379dad`

## Fuera de protocolo 1 — 2026-12-11

- **Qué se pide:** cotejar con nuestros recuentos las cifras en bruto de penaltis y expulsiones de un hilo de Maketo Lari y de dos vídeos de Mister Chip.
- **Por qué queda fuera:** las ventanas, los clubes y las medidas los fijan terceros; son recuentos sin modelo, sin comparables y sin valor p.
- **Se decidió antes o después de ver resultados:** después de la ejecución única de los contrastes y antes de calcular ninguna cifra del cotejo.
- **Qué no cambia:** `PROTOCOLO.md`, `RESULTADOS.md` y el método congelado con la etiqueta `metodo-v1.0`.
- **Lo que el autor ya conocía:** las cuatro fuentes, antes del 8 de diciembre de 2026. No estaban en la sección 7 de `docs/hechos-verificados.md`; desde hoy lo dice su sección 8.
- **Dónde está:** `docs/planes/plan-04b.md` y `fuera-de-protocolo/007-cotejo-de-terceros/`.

## Desviación 7 — 2026-12-13

- **Qué cambia:** el protocolo pasa a la versión 1.7. En la sección 9, el valor p del análisis individual sale de permutar 1.000.000 de veces los árbitros entre los partidos de un mismo equipo y temporada, en lugar de 10.000, con la misma semilla. El test colectivo sigue con 10.000. No cambian el estadístico, el mínimo de 10 partidos por pareja, la réplica por mitades, la contracción ni la corrección de Benjamini-Hochberg sobre todas las parejas y medidas.
- **Por qué:** con N permutaciones, el valor p de una pareja no baja de 1/(N + 1), y con Benjamini-Hochberg una pareja sola solo se destaca si ese valor no pasa de 0,05/m, con m las pruebas de la familia. La familia individual tiene m = 7.607 pruebas (`exploratorio/008-arbitros/suelo.csv`): con 10.000 permutaciones ninguna pareja podía destacarse sola, y harían falta 16 en el valor p mínimo a la vez. Con 1.000.000 alcanza mientras m no pase de 50.000. Cuesta tiempo de cálculo, que mide el ensayo mudo, y no memoria, porque las permutaciones se hacen por bloques.
- **Se decidió antes o después de ver resultados:** después de los contrastes A, B y C de la fase 4 y antes de ver ningún resultado por árbitro o por pareja. El plan 5, aprobado el 12 de diciembre de 2026, ya proponía esta desviación si m pasaba de 500, y Luis la aprobó en su puerta 2. m sale de cuántas parejas tienen 10 partidos o más, no de su estadístico. No se ha calculado ni mirado el estadístico de ninguna pareja ni el colectivo observado de ninguna liga: las comprobaciones de nivel y potencia usan recuentos simulados, con la anomalía puesta a cero, y el ensayo mudo baraja los árbitros.
- **Qué no se toca:** nada de lo congelado con la etiqueta `metodo-v1.0`. Los contrastes A, B y C se ejecutaron con la versión 1.6 y no les afecta. Desde esta versión, `python -m arbitraje.congelado comprobar` señala `PROTOCOLO.md` y `PROTOCOLO.sha256` como distintos de esa etiqueta, y solo esos dos, porque es verdad que han cambiado. La ejecución de árbitros exige el resto de la fase 4 idéntico a `metodo-v1.0` y el protocolo idéntico a `metodo-arbitros-v1.0` (`exploratorio/008-arbitros/congelado_arbitros.py`). Las ejecuciones del 006 y del 007 se reproducen con el protocolo de la versión 1.6, que es con el que se hicieron.
- **Huella nueva del protocolo:** `0970ec5f049d624928827b60a382b587f8e5b3ebb5d35ce101c397687c7c4f27`

## Corrección 1 (árbitros) — 2026-12-15

- **Qué falló:** en `RESULTADOS-ARBITROS.md`, la frase del nulo de parejas sale mal compuesta cuando la razón detectable cambia de una liga a otra. `lectura._rango` añade «, según la liga» y, si alguna liga no llega, «, y en alguna liga ni eso» a la cifra, y la plantilla pone después «o más» (u «o menos»). Salen así tres frases de la sección «Parejas»: «…solo se vería que los penaltis a favor se multiplican por 8,75 a 9,5, según la liga, y en alguna liga ni eso o más, y que bajen no se vería. En contra del equipo, solo se vería que los penaltis en contra se multiplican por 8,5 a 9,75, según la liga o más.»; la de expulsiones («…por 9,5 a 10, según la liga, y en alguna liga ni eso o más…» y «…por 9,25 a 10, según la liga, y en alguna liga ni eso o más.») y la de amarillas por falta («…por 2,75 a 3,5, según la liga o más…» y «…por 2,75 a 3,25, según la liga o más.»). No cambia ninguna cifra ni ningún veredicto: solo el orden de las palabras.
- **Qué se había visto cuando se decidió:** todo lo que escribió la ejecución única del 15 de diciembre de 2026 (commit `5f1aee0`, etiqueta `metodo-arbitros-v1.0`): `RESULTADOS-ARBITROS.md` entero, y de `parejas.csv` y `equilibrio.csv`, las parejas con el valor p más bajo, en total y del FC Barcelona. Ningún test colectivo de La Liga se rechaza; se rechaza el de amarillas por falta de la Bundesliga; ninguna pareja se destaca. La corrección no depende de nada de eso: la frase sale igual de mal con cualquier dato en el que la razón cambie entre ligas.
- **Clase:** error de código (caso 2). Aprobada por Luis el 15 de diciembre de 2026.
- **Frase del protocolo o de las precisiones que el código contradecía:** la lectura fijada del plan 5 (anexo, «ninguna destacada»): «con {tramo} partidos solo se vería que {recuento} se multiplican por {mas} o más, y un defecto solo si se multiplican por {menos} o menos», con la razón dada como rango entre ligas (primera adenda, punto 1). El «o más» va con la razón, y lo que dice de qué ligas se trata va detrás.
- **Prueba:** `exploratorio/008-arbitros/test_lectura.py`, con datos sintéticos: con la razón distinta entre ligas, «o más» y «o menos» siguen a la cifra y «según la liga» y «ni eso» van después.
- **Etiqueta nueva:** `metodo-arbitros-v1.0.1`. Antes de repetir, `colectivo.csv` y `parejas.csv` originales se guardan con el nombre de su etiqueta.
- **Filas de `RESULTADOS-ARBITROS.md` afectadas:** ninguna fila de tabla; las tres frases citadas de la sección «Parejas» y el commit de la cabecera. En las tablas solo puede cambiar la columna `commit`.

## Fuera de protocolo 2 — 2026-12-30

- **Qué se pide:** poner nuestros recuentos al lado de las cifras en bruto de un vídeo de Real Madrid TV sobre el FC Barcelona y el Real Madrid: saldo de amarillas en Liga, saldo de expulsiones en competiciones nacionales y expulsiones en los Clásicos.
- **Por qué queda fuera:** las ventanas, los clubes y las medidas los fija un tercero; son recuentos sin modelo, sin comparables y sin valor p. Además, ninguna cifra del vídeo se puede reproducir tal cual: cuenta desde 2001/02 y nuestros datos de La Liga empiezan en 2005/06, y en dos de sus gráficos cuenta, o puede contar, copas que no tenemos.
- **Se decidió antes o después de ver resultados:** después de las tres ejecuciones únicas (contrastes, árbitros y barrido) y del cotejo de terceros, y antes de calcular ninguna cifra de este cotejo. La ventana, las medidas y la lectura están fijadas en el README de la carpeta, en un commit anterior a la ejecución.
- **Qué no cambia:** `PROTOCOLO.md`, `RESULTADOS.md`, `RESULTADOS-ARBITROS.md`, `RESULTADOS-BARRIDO.md` y lo congelado con las etiquetas `metodo-v1.0`, `metodo-arbitros-v1.0.1` y `metodo-barrido-v1.0`.
- **Lo que el autor ya conocía:** Luis dijo el 30 de diciembre de 2026 cuándo vio el vídeo: primero dijo que después del 8 de diciembre, con el trabajo ya empezado, y, preguntado aparte ese mismo día, ya con este cotejo ejecutado, precisó que fue después del 18 de diciembre de 2026, con las tres ejecuciones únicas (contrastes, árbitros y barrido) ya hechas. Lo que consta es su palabra. Lo dice la sección 11 de `docs/hechos-verificados.md`.
- **Plan:** no tiene plan aparte. Luis eligió ese día un cotejo corto, con una sola ejecución y sin subir nada; lo que un plan habría fijado está en el README de la carpeta. Con el resultado delante, pidió ese mismo día auditarlo y subirlo a `dev`: la auditoría (skill `auditoria-anomalia`) está en ese README y da «publicable con salvedades».
- **Dónde está:** `fuera-de-protocolo/010-cotejo-real-madrid-tv/`.

## Fuera de protocolo 3 — 2026-12-30

- **Qué se pide:** describir, paso a paso, por qué siete cifras en bruto del FC Barcelona en Liga que publican terceros, y que los cotejos pusieron al lado de nuestros recuentos, no se convierten en un rechazo: cuánto del saldo es lo que espera el modelo, dónde queda entre sus comparables, qué dice el contraste de su periodo y cuánto depende la corrección de entre cuántas celdas se elija.
- **Por qué queda fuera:** las ventanas las fijan terceros; la media de la liga no es un paso del método; y las familias de corrección que se comparan se escriben después de ver los resultados. No es un contraste y no calcula el valor p de ninguno nuevo: copia los publicados y, en una tabla de familias, los corrige de varias maneras sin elegir ninguna.
- **Se decidió antes o después de ver resultados:** después de todo. Los contrastes, los árbitros, el barrido y los dos cotejos estaban publicados, y quien lo diseña había leído ese mismo día, en la tabla pública del barrido, las celdas del FC Barcelona de penaltis y de expulsiones. No puede confirmar nada ni dar un hallazgo. Los hechos, las familias y el texto se fijan antes de leer ningún dato del modelo.
- **Qué no cambia:** `PROTOCOLO.md`, `RESULTADOS.md`, `RESULTADOS-ARBITROS.md`, `RESULTADOS-BARRIDO.md`, las tablas del 006, el 007, el 009 y el 010, y lo congelado con las etiquetas `metodo-v1.0`, `metodo-arbitros-v1.0.1` y `metodo-barrido-v1.0`.
- **Lo que el autor ya conocía:** todo lo publicado. Luis lo pidió el 30 de diciembre de 2026, después de preguntar por qué las cifras de terceros no llegan a rechazo y de leer la respuesta, que ya daba las cifras de dos celdas del barrido.
- **Plan:** `docs/planes/plan-06c.md`, que Luis aprobó ese día («Aprobado, empieza.»).
- **Dónde está:** `fuera-de-protocolo/011-de-la-cifra-al-contraste/`.
