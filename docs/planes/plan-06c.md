# Plan 6c: de la cifra al contraste (análisis 011, fuera de protocolo y exploratorio)

> **Para quien lo ejecute:** en la propia sesión, tarea a tarea, con la skill superpowers:executing-plans. Los pasos llevan casilla (`- [ ]`). Lee antes las decisiones de Luis y las precisiones: ninguna tarea las repite.

**Estado:** escrito el 30 de diciembre de 2026, después de las tres ejecuciones únicas (contrastes, árbitros y barrido) y de los dos cotejos de cifras de terceros (007 y 010). Antes de escribirlo, Luis decidió con la opción recomendada tres cosas que el plan ya no pregunta (D1 a D3) y, con el plan escrito, otras dos que se le preguntaron aparte (D4 y D6). Un revisor aparte lo repasó ese día contra el protocolo y el código, sin datos: «listo con arreglos», y los arreglos están dentro (última sección). **Luis pasó la puerta 1 ese mismo día** («Aprobado, empieza.»). **La parte I está hecha** (30 de diciembre de 2026), sin leer ningún dato real: lo que Claude decidió al ejecutarla, y lo que cambió con la revisión aparte del código, está en la adenda, al final.

**Objetivo:** describir, peldaño a peldaño, qué le pasa a cada una de siete cifras en bruto del FC Barcelona que publican terceros cuando pasa por el método del protocolo: cuánto del saldo es lo esperable para un equipo de su fuerza, dónde queda entre sus comparables, qué dice el contraste de su periodo y cuánto depende la corrección por comparaciones múltiples de entre cuántas celdas se elija. No contrasta nada y no puede confirmar nada.

**Arquitectura:** una carpeta nueva fuera de lo congelado, `fuera-de-protocolo/011-de-la-cifra-al-contraste/`, con los siete hechos en un CSV versionado, tres módulos de funciones puras (`escalera.py`, `familias.py` y `relato.py`), un script de ejecución única (`de_la_cifra.py`) y sus pruebas. El valor p de cada celda y de cada contraste no se calcula: se copia de tablas ya publicadas (`analisis/006-contrastes/resultados.csv` y `barrido/009-barrido/celdas.csv`). Lo nuevo son sumas sobre los partidos de cada cifra (lo que hubo, la media de la liga y lo que espera el modelo congelado, que está en `datos/modelo`) y la corrección de esos valores p ya publicados dentro de familias que se fijan aquí. No se ajusta ningún modelo ni se saca ningún conjunto de comparables.

**Herramientas:** Python ≥ 3.11, pandas, pytest y ruff. Ninguna dependencia nueva.

**Especificación:** `CLAUDE.md` (reglas 2, 4, 5, 6, 7 y 10), `PROTOCOLO.md` v1.7 (secciones 5 a 8 y 12), `DESVIACIONES.md`, la skill `analisis-arbitral`, los planes 4b y 6b con sus adendas, y los README de `analisis/004-elo-y-modelo/`, `analisis/006-contrastes/`, `fuera-de-protocolo/007-cotejo-de-terceros/`, `barrido/009-barrido/` y `fuera-de-protocolo/010-cotejo-real-madrid-tv/`.

**Clasificación:** fuera de protocolo, y exploratorio en el sentido de que no puede confirmar nada. Usa las medidas y el modelo del protocolo, pero las ventanas las fijan terceros, la media de la liga no es un paso del método y las familias de corrección se escriben después de ver los resultados. Se anota en `DESVIACIONES.md` como «Fuera de protocolo 3» antes de ejecutar (tarea 1). No es una desviación ni una corrección: no cambia `PROTOCOLO.md`, ningún contraste ni ninguna tabla publicada.

**Alcance:**

| Parte | Tareas | Qué toca | Puerta de Luis antes |
|---|---|---|---|
| I | 1 a 8 | Registro, hechos, código y pruebas con tablas hechas a mano | Puerta 1: este plan |
| II | 9 a 11 | Ensayo mudo, ejecución única, lectura y auditoría | Puerta 2: antes de leer ningún dato real |
| III | 12 | Subida y cierre | Puerta 3: antes de subir nada con resultados |

**Fuera:**

- El Real Madrid y cualquier otro club (D2). Sus celdas del barrido ya son públicas en `barrido/009-barrido/celdas.csv`.
- El valor p de cualquier contraste nuevo. Las únicas probabilidades que se calculan aquí son las p corregidas de la tabla de familias, sobre valores p ya publicados. Las ventanas que no son una celda del barrido ni la de un contraste se quedan sin probabilidad (precisión 8).
- La racha sin penalti en contra, los minutos en superioridad, los goles anulados y los penaltis proyectados por toques en el área: no hay dato, o no hay un «esperable» sin un método nuevo.
- Las cifras que los cotejos dejaron sin cotejar: las copas, lo anterior a 2005/06 y el hilo de 2003 a 2021.
- Ajustar ningún modelo, sacar conjuntos de comparables o simular.
- Las ideas de método que salgan de aquí (presencia en el área como exposición, recuentos por separado con su contraste, rachas con su distribución). Cada una pide su plan y, en lo ya jugado, solo puede ser exploratoria.
- Un hilo. Si de aquí sale uno, es otra petición: skill `hilo-arbitraje`, y lo publica Luis.
- Cualquier cambio en `src/`, `tests/`, `analisis/`, `exploratorio/`, `barrido/`, `PROTOCOLO.md`, `RESULTADOS.md`, `RESULTADOS-ARBITROS.md` o `RESULTADOS-BARRIDO.md`.

## Lo que se sabe antes de escribir

Este análisis no es ciego a nada. Lo dice así el README del 011, antes del método.

1. **Todo lo publicado.** Los contrastes A, B y C (11 de diciembre de 2026), los árbitros (15 de diciembre), el barrido (18 de diciembre) y los dos cotejos (11 y 30 de diciembre).
2. **Las celdas del FC Barcelona en el barrido.** El 30 de diciembre de 2026, para contestar a Luis por qué las cifras de terceros no llegan a rechazo, Claude leyó en `barrido/009-barrido/celdas.csv` las 70 celdas del FC Barcelona de penaltis y de expulsiones en ventanas de tres y de cinco temporadas, y le dio las cifras de dos. Quien diseña el análisis sabe, por tanto, el puesto y el valor p de las dos celdas que entran aquí (hechos 1 y 2) y que varias ventanas vecinas tienen un valor p sin corregir bajo.
3. **El sentido de la tabla de familias se conoce de antemano.** Sola, la celda del hecho 1 queda por debajo de 0,05 (su valor p sin corregir es 0,0032); en la rejilla entera, no (su p corregida es 0,3476). Las dos cifras están publicadas. Con familias intermedias la p corregida queda entre una y otra. Al diseñar, Claude estimó de cabeza por dónde caerían algunas; esas cuentas no son cifras del proyecto y no están escritas en ningún sitio. Por eso la tabla no da un veredicto (D3).
4. **Lo que no se ha visto.** Ningún valor de `datos/modelo` (solo los nombres de sus columnas): ni lo esperado por cada lado, ni la anomalía de ningún partido. Ninguna media de liga. Ninguna celda de otro club, más allá de lo que resume el README del 009. Ninguna familia calculada con código.
5. **Lo que se ha encontrado leyendo el código y los README, sin datos:**
   - `datos/modelo/saldos_liga_<medida>_principal.parquet` lleva, por partido y equipo, `anomalia`, `esperado_propio`, `esperado_rival` y `varianza`: lo esperado por cada lado ya está calculado por el código congelado. Para penaltis y expulsiones existe además la variante `_principal_con_tiros`.
   - **El modelo no acierta por lado en dos de las tres medidas.** En los partidos muy desiguales hay menos expulsiones de las que espera, para los dos equipos, y lo mismo, con desvíos menores, en las amarillas por falta; solo se compensa en el saldo. En penaltis está calibrado en el recuento y en el saldo (README del 004). De ahí la precisión 4.
   - `celdas.csv` lleva, de cada celda, `p_decide`, `efecto`, `puesto`, `comparables`, `clubes`, `minimo`, `podia_destacar`, `m` y `p_corregida`: las familias se pueden corregir con `arbitraje.correccion`, sin tocar el barrido. La longitud de la ventana es su columna `ventana`.
   - **En el barrido ninguna celda podía destacarse sola** (README del 009): con 10.000 conjuntos el valor p no baja de 1/10.001, y eso solo supera la corrección en una familia que no pase de 500 celdas. El «no» de las familias anchas es de estructura, no de los datos. De ahí la columna `podia_sola` de la precisión 10.
   - `publicaciones/marcar.py --aplicar` cambia la columna `publicado` de `analisis/006-contrastes/resultados.csv` cuando sale un hilo. `celdas.csv` del barrido lleva la misma columna, aunque hoy `marcar.py` no la toca. Si `entradas.csv` guardara la huella de esos ficheros tal cual, marcar un hilo rompería la reproducción. De ahí la precisión 13.
   - `rmtv.cuadra_con_resultados` solo comprueba los dos contrastes del 010. Aquí se citan cinco: hace falta una función propia (tarea 6).
   - El 010 se niega a ejecutarse con cambios sin commit en `fuera-de-protocolo/`: mientras la carpeta del 011 tenga ficheros sin commit, el 010 no se reproduce. No hay que arreglar nada; se reproduce con todo guardado.
   - `pytest` no puede recoger en una sola orden `fuera-de-protocolo`, `exploratorio`, `publicaciones` y `barrido`: chocan nombres de módulos entre carpetas. Se lanzan una a una, como en GitHub.

## Decisiones que son de Luis

| | Decisión | Opciones | Estado |
|---|---|---|---|
| D1 | Qué cifras entran | **(a)** las siete del FC Barcelona en Liga ya cotejadas en el 007 y el 010 (anexo A). (b) solo los penaltis de 2015/16 a 2017/18 | **Decidida el 30 de diciembre de 2026: (a).** Lista cerrada: no se añade ninguna después, salga lo que salga |
| D2 | Si la misma escalera se aplica al Real Madrid, con el que comparan los tres terceros | **(a)** solo el FC Barcelona: las hipótesis son suyas y la referencia son sus comparables. (b) también el Real Madrid, del que no hay contraste | **Decidida ese día: (a)** |
| D3 | Cómo se trata el peldaño de elegir la ventana después de mirar | **(a)** tabla con una lista cerrada de familias, de la más estrecha a la más ancha, sin veredicto, y recuento de clubes con alguna ventana igual de extrema. (b) solo lo ya publicado. (c) una sola familia, fijada hoy | **Decidida ese día: (a)** |
| D4 | Tres cosas que añade Claude y Luis puede quitar | **(a) recomendada:** se dan la media de la liga, lo que espera el modelo por cada lado (solo en penaltis, precisión 4) y el efecto con los tiros en el modelo. (b) solo el saldo en bruto y lo que espera el modelo | **Decidida el 30 de diciembre de 2026, con el plan escrito: (a)** |
| D5 | Fecha pública de lo que se fija antes de ejecutar | **(a) recomendada:** subir `dev` con lo fijado (hechos, familias, texto y código) antes de leer ningún dato, para que conste en GitHub antes que el resultado. (b) solo commits locales | Puerta 2, preguntada aparte |
| D6 | Excepción a la regla 5. Las sumas (en bruto, media de la liga y lo que espera el modelo) no llevan comparables ni probabilidad, como en los cotejos. En los tres hechos sin referencia, tampoco la lleva la diferencia con el modelo | **(a) recomendada:** se dan, y el texto dice en cada uno que esa diferencia sola no dice si es mucha o poca y que eso lo miden los contrastes de sus periodos. (b) en esos tres hechos no se da nada del modelo: solo en bruto y la media de la liga | **Decidida ese día, con el plan escrito: (a)** |

## Precisiones

Lo que este plan fija y Luis aprueba con él. Todo queda escrito en el README del 011 antes de ejecutar.

1. **Club y liga.** El FC Barcelona (`desvelado.CLUB_CONTRASTADO`) en La Liga (`ES1`). Su código sale de su clave y de la sal publicada, como en el 007.

2. **Los hechos** son los siete del anexo A, cada uno con su medida, su ventana y su referencia. No se prueba ninguna otra ventana.

3. **Partidos de un hecho.** `partidos_de_la_ventana` son los partidos jugados del club en la ventana, con las reglas del 007 (`terceros.del_club`: el corte de fecha es inclusivo y solo toca a la última temporada). Tienen que ser los que contó el cotejo (`partidos_del_cotejo`): si no, la ejecución se detiene, porque la ventana no sería la suya. `partidos` son los de esos que además tienen fila en la tabla del modelo de su medida, y sobre ellos se hacen todas las sumas. Si son menos, los dos números se publican y el texto lo dice.

4. **Los dos lados.** `favor` es el recuento que favorece al club y `contra` el que lo perjudica, según el sentido del saldo de la medida (`tabla.MEDIDAS`): en penaltis, a favor y en contra; en expulsiones y en amarillas, las del rival y las propias. `saldo = favor − contra`. Cada lado se da en bruto y como media de la liga. Lo que espera el modelo se da por lado solo en penaltis (`POR_LADO`); en expulsiones y en amarillas por falta se da solo el saldo esperado, porque en esas dos el modelo falla por lado en los partidos muy desiguales y solo se compensa en el saldo, y el texto lo dice. Ningún lado lleva probabilidad: el saldo es la medida del protocolo.

5. **En bruto (peldaño 0).** La suma, en los partidos del hecho, de lo observado en `datos/ciego/recuentos.parquet`. Si `partidos` es igual a `partidos_del_cotejo`, las dos cifras tienen que ser las del cotejo (`cifra_nuestra` en el 007; `del_rival` y `propias` en el 010): si no, la ejecución se detiene.

6. **La media de la liga (peldaño 1).** Lo que habría tenido un equipo medio en esos mismos partidos. Para cada liga, temporada y campo (local o visitante, que sale de `partidos.parquet`), la media del recuento entre todas las filas de la tabla del modelo de esa medida, las del club incluidas. Al club se le asigna la media de su campo y a su rival la del campo contrario; se suman en los partidos del hecho. En amarillas es la media de amarillas por equipo y partido, sin contar las faltas. No es un paso del protocolo: se da para separar lo que explica la fuerza del equipo de lo que es de cualquier equipo.

7. **Lo que espera el modelo (peldaño 2).** La suma de `esperado_propio` y `esperado_rival` de `datos/modelo/saldos_liga_<medida>_principal.parquet`, llevadas a `favor_esperado` y `contra_esperado` por el sentido del saldo; fuera de `POR_LADO` esas dos columnas quedan vacías. `saldo_esperado` es su diferencia; `anomalia`, la suma de la columna `anomalia`; `efecto`, la anomalía entre los partidos. Tiene que cumplirse `saldo − saldo_esperado = anomalia`, con una tolerancia de 1e-6: si no, la ejecución se detiene. En penaltis y expulsiones se da además `efecto_con_tiros`, lo mismo con la tabla `_principal_con_tiros` y los partidos que esa tabla tenga (`partidos_con_tiros`).

8. **Entre sus comparables y con su corrección (peldaño 3).** Se copia, no se calcula. Según la `referencia` del hecho:
   - `celda`: la fila de `barrido/009-barrido/celdas.csv` del club, la liga, la medida, la longitud (columna `ventana`) y las temporadas del hecho. Se copian `comparables`, `clubes`, `banda`, `puesto`, `estadistico`, `p_decide`, `por_clubes`, `minimo`, `podia_destacar`, `m`, `p_corregida`, `veredicto` y `ya_visto`.
   - `contraste`: la fila de `analisis/006-contrastes/resultados.csv` con el `id` del hecho. Se copian las mismas columnas, menos `minimo`, `podia_destacar`, `m` y `ya_visto`, que no tiene; `por_clubes` sale de su columna `optimista`.
   - `ninguna`: nada. Su ventana no es una celda del barrido ni la de un contraste, así que no hay familia fijada sobre la que corregir un valor p, y la regla 5 no deja dar uno sin corregir (D6).

   En los dos primeros casos, `partidos` y `efecto` de la fila copiada tienen que ser los del peldaño 2 (tolerancia 1e-6 en el efecto): si no, la ejecución se detiene.

9. **El periodo prerregistrado (peldaño 4).** El texto empieza por la tabla de los cinco contrastes del FC Barcelona que cubren estos años y estas medidas, copiados de `resultados.csv`: `A-penaltis-principal`, `A-expulsiones-principal`, `B-penaltis-principal`, `B-expulsiones-principal` y `A-amarillas_por_falta-principal`, en ese orden. Si alguna fila de `resultados.csv`, citada o no, tiene un veredicto que no es no rechazar, la ejecución se detiene, como en el 007 y el 010: la frase que dice que ninguno rechaza sería falsa. Cada una de las cinco filas del texto se comprueba contra `RESULTADOS.md` con una función propia (`relato.cuadra_con_resultados`).

10. **Según entre cuántas se elija (peldaño 5).** Solo para los hechos con `referencia` `celda`. Las nueve familias del anexo B, cada una con sus celdas, la p corregida de la celda del hecho con Benjamini-Hochberg y con Holm (`arbitraje.correccion`, sobre `p_decide`), si cada una queda por debajo de 0,05 y `podia_sola`: si la celda, ella sola, podía quedar por debajo en esa familia (`minimo < 0,05 / celdas`, con el `minimo` copiado de la celda: la misma cuenta que hace el barrido con `m`). La familia `rejilla` tiene que dar la `p_corregida` publicada (tolerancia 1e-9) y su `podia_sola` tiene que ser el `podia_destacar` publicado: si no, la ejecución se detiene. Solo esa familia se fijó antes de ver ninguna celda; las otras ocho se fijan aquí, con las cifras a la vista, y ninguna da un veredicto.

11. **Clubes con alguna ventana igual de extrema.** Para la celda de cada hecho con `referencia` `celda`, entre las celdas de su misma medida y longitud: cuántos clubes tienen al menos una celda con `p_decide` igual o menor, y de ellos cuántos la tienen con el efecto a favor y cuántos en contra (un club puede estar en los dos). Un club es una pareja de liga y club. El FC Barcelona no cuenta en ningún recuento ni en ningún denominador. Cuatro filas: en La Liga y en las cinco ligas, y entre todos los clubes y entre los «completos», que son los que tienen tantas celdas de esas como el club que más tiene en su liga, contando al FC Barcelona para ese máximo. Son recuentos con su denominador, sin nombres. No son una probabilidad, y el texto lo dice.

12. **El texto lo escribe el código,** con las frases del anexo C, fijadas antes de ver nada, entre las marcas `<!-- escalera:inicio -->` y `<!-- escalera:fin -->` del README del 011. Ninguna cifra ni ninguna afirmación sobre las tablas se escribe a mano. Formato: recuentos sin decimales; medias, esperados y anomalía con un decimal; efectos con cuatro decimales y signo; probabilidades con cuatro decimales; coma decimal.

13. **Entradas.** `entradas.csv` lleva la huella y las filas de cada uno de los doce ficheros leídos: `partidos.parquet` y `recuentos.parquet` de `datos/ciego`; de `datos/modelo`, las tres tablas `saldos_liga_<medida>_principal.parquet` y las dos `_principal_con_tiros`; `celdas.csv` del barrido; `resultados.csv` del 006; los `celdas.csv` del 007 y del 010; y `hechos.csv`. De `resultados.csv` y de `celdas.csv` del barrido, la huella es la del contenido sin la columna `publicado`, y así se dice en la columna `fichero` (`… (sin publicado)`): marcar un hilo no cambia la reproducción.

14. **Guardias.** Antes de leer nada, la misma comprobación que hace `cotejo_rmtv.main`, copiada: el código y las entradas de la fase 4 son los de `metodo-v1.0`, salvo `PROTOCOLO.md` y `PROTOCOLO.sha256`; y no hay cambios sin commit en `fuera-de-protocolo`, `DESVIACIONES.md` ni `docs/hechos-verificados.md`, salvo las cuatro tablas de salida. Las dos tablas publicadas que se copian no se vigilan así, porque reproducir el 006 con hilos ya marcados deja `resultados.csv` cambiado hasta `marcar.py --aplicar`: de ellas responde su huella en `entradas.csv` (precisión 13). Antes de escribir: ningún código de la capa ciega en ninguna salida (`terceros.sin_codigos`) y ninguna palabra vetada en el texto (`arbitraje.contiene_vetado`). Todo o nada.

15. **Una sola ejecución,** precedida de un ensayo mudo que solo dice recuentos (tarea 9). Lo que salga se publica entero, también si el peldaño 2 deja el saldo casi en lo esperado o casi en bruto.

16. **Fallos posteriores.** Si después de ejecutar aparece un fallo del código, se arregla con su prueba, la salida anterior queda en el historial de git y el README lleva su fe de erratas. Las reglas de corrección de `DESVIACIONES.md` son de los contrastes y aquí no hay ninguno.

17. **Pruebas.** Viven en la carpeta del 011, con nombres que no chocan con los de ninguna otra carpeta de pruebas, y se ejecutan con `pytest fuera-de-protocolo`, que ya corre en GitHub. Ninguna lee `datos/`.

## Restricciones globales

- **Hasta la puerta 2, ningún paso lee `datos/ciego`, `datos/modelo` ni `datos/intermedio`,** ni calcula ninguna suma ni ninguna familia con `celdas.csv` o `resultados.csv` reales. Las pruebas usan tablas hechas a mano, y ningún guion de usar y tirar hace esas cuentas.
- **Ningún valor p de un contraste nuevo.** Las únicas probabilidades son las copiadas de las dos tablas publicadas y las p corregidas de la tabla de familias, que se calculan aquí sobre valores p ya publicados.
- **Lo congelado no se toca.** Al acabar cada tarea, `.venv/bin/python -m arbitraje.congelado comprobar` señala `PROTOCOLO.md` y `PROTOCOLO.sha256`, y solo esos; `exploratorio/008-arbitros/congelado_arbitros.py comprobar` y `barrido/009-barrido/congelado_barrido.py comprobar` siguen en verde.
- Lo que no respalda la sospecha que motiva el trabajo se dice lo primero: el texto empieza por los contrastes que no rechazan. Lo que alguien podría leer a su favor (un puesto extremo, una familia estrecha por debajo de 0,05) se dice igual de claro, con la razón por la que no es un hallazgo. Y un «no» que no podía ser otra cosa se dice como tal, no como prueba de trato normal.
- Vocabulario: `arbitraje.contiene_vetado` no encuentra nada en el README del 011 ni en el texto generado. No se atribuye intención a nadie, tampoco a los terceros.
- Toda cifra sale de código versionado. La prosa que afirma algo de una tabla lleva su comprobación.
- Commits locales en `dev`, por ruta, nunca `git add -A`; antes de cada uno, `git status` y `git log`. Sin push ni etiquetas sin el visto bueno expreso de Luis.
- Nada de `files/` entra en git.
- Identificadores en español sin tildes; primero la prueba que falla; líneas de 100 como mucho; `ruff check .` limpio.
- Órdenes siempre con `.venv/bin/python` y `.venv/bin/pytest`. Las cinco tandas de pruebas se lanzan una a una: `.venv/bin/pytest -q`, y después `fuera-de-protocolo`, `exploratorio`, `publicaciones` y `barrido`, cada una en su orden.

## Focos de revisión

Lo que más fácil puede salir mal sin que ninguna prueba obvia lo vea. Cada uno tiene su prueba en la tarea que se indica.

1. **El lado cambiado.** En expulsiones y amarillas, `favor` es lo del rival. Con el sentido al revés la escalera sale con el signo contrario y nada se detiene, salvo en los hechos que tienen fila copiada. Tarea 3.
2. **El campo del rival.** La media del rival es la del campo contrario al del club. Con el mismo campo, el saldo medio saldría siempre cero, también cuando el club juega más partidos en un campo que en el otro. Tarea 3.
3. **El corte de fecha.** Inclusivo, solo en la última temporada, igual con fecha que con fecha y hora. Tarea 3.
4. **Una familia mal contada.** Celdas sin valor p dentro de la cuenta, la celda del hecho fuera de su propia familia, o la familia del periodo que deja pasar una ventana a caballo de 2017/18 y 2018/19. Tarea 5.
5. **Una frase que la tabla no respalda.** «Ninguno rechaza», el veredicto de la celda o los recuentos de familias por debajo de 0,05 con una tabla que dice otra cosa; o un código de la capa ciega en una salida o en un mensaje de error. Tarea 6.
6. **Escribir a medias o sobre un árbol sucio.** Un fallo a mitad no deja ningún fichero escrito, y con cambios sin commit en lo vigilado no se ejecuta. Tarea 7.

## Mapa de ficheros

Todo en `fuera-de-protocolo/011-de-la-cifra-al-contraste/`, salvo lo que se indica.

| Fichero | Responsabilidad |
|---|---|
| `README.md` | Pregunta, clasificación, lo que se sabía, datos, método (las precisiones), familias y límites; después, el resultado entre marcas, la ejecución y la auditoría |
| `hechos.csv` | Los siete hechos del anexo A |
| `escalera.py` | Hechos, partidos de un hecho, lados, medias, peldaños 0 a 4 y sus comprobaciones |
| `familias.py` | Las nueve familias, su corrección y los clubes con alguna ventana igual de extrema |
| `relato.py` | Las frases fijadas, el texto y su comprobación contra `RESULTADOS.md` |
| `de_la_cifra.py` | Guardias, ensayo mudo, ejecución única todo o nada y reproducción |
| `datos_de_prueba_escalera.py` | Las tablas hechas a mano de las pruebas y la raíz de mentira de la tarea 7 |
| `test_registro_escalera.py`, `test_hechos_escalera.py`, `test_escalera.py`, `test_familias.py`, `test_relato.py`, `test_de_la_cifra.py` | Pruebas |
| `escalera.csv`, `familias.csv`, `clubes.csv`, `entradas.csv` | Lo que escribe la ejecución única |
| `DESVIACIONES.md` (raíz) | «Fuera de protocolo 3» |
| `fuera-de-protocolo/README.md` | La fila del 011 |
| `CLAUDE.md` (raíz) | Estado y comandos |

Columnas de `escalera.csv`, en este orden: `hecho`, `tercero`, `medida`, `desde`, `hasta`, `corte`, `partidos_de_la_ventana`, `partidos_del_cotejo`, `partidos`, `favor`, `contra`, `saldo`, `favor_media`, `contra_media`, `saldo_media`, `favor_esperado`, `contra_esperado`, `saldo_esperado`, `anomalia`, `efecto`, `partidos_con_tiros`, `efecto_con_tiros`, `referencia`, `contraste`, `comparables`, `clubes`, `banda`, `puesto`, `estadistico`, `p_decide`, `por_clubes`, `minimo`, `podia_destacar`, `m`, `p_corregida`, `veredicto`, `ya_visto`, `fecha` y `commit`.

## Anexo A: los siete hechos

`hechos.csv`, con las columnas `hecho`, `tercero`, `descripcion`, `medida`, `desde`, `hasta`, `corte`, `referencia`, `contraste`, `cotejo` y `clave_del_cotejo`. `desde` y `hasta` son años de inicio de temporada.

| `hecho` | `tercero` | `medida` | Ventana | `referencia` | `cotejo` y clave |
|---|---|---|---|---|---|
| `mc_penaltis_2015_2017` | Mister Chip | `penaltis` | 2015/16 a 2017/18 | `celda` | 007, `video1_2016_2018` |
| `mc_penaltis_2018_2020` | Mister Chip | `penaltis` | 2018/19 a 2020/21 | `celda` | 007, `video1_2019_2021` |
| `ml_penaltis_2013_2020` | Maketo Lari | `penaltis` | 2013/14 a 2019/20, hasta el 3 de febrero de 2020 | `ninguna` | 007, `hilo1` |
| `ml_expulsiones_2013_2020` | Maketo Lari | `expulsiones` | la misma | `ninguna` | 007, `hilo1` |
| `mc_expulsiones_2016_2025` | Mister Chip | `expulsiones` | 2016/17 a 2025/26, aproximada | `ninguna` | 007, `video2` |
| `rmtv_expulsiones_2005_2017` | Real Madrid TV | `expulsiones` | 2005/06 a 2017/18 | `contraste`, `A-expulsiones-principal` | 010, `saldo_expulsiones` |
| `rmtv_amarillas_2005_2017` | Real Madrid TV | `amarillas_por_falta` | 2005/06 a 2017/18 | `contraste`, `A-amarillas_por_falta-principal` | 010, `saldo_amarillas` |

Descripciones, que son las que salen en el texto:

| `hecho` | `descripcion` |
|---|---|
| `mc_penaltis_2015_2017` | Mister Chip, penaltis de 2015/16 a 2017/18 |
| `mc_penaltis_2018_2020` | Mister Chip, penaltis de 2018/19 a 2020/21 |
| `ml_penaltis_2013_2020` | Maketo Lari, penaltis de 2013/14 al 3 de febrero de 2020 |
| `ml_expulsiones_2013_2020` | Maketo Lari, expulsiones de 2013/14 al 3 de febrero de 2020 |
| `mc_expulsiones_2016_2025` | Mister Chip, expulsiones de 2016/17 a 2025/26 (su «última década», que no podemos reproducir con exactitud) |
| `rmtv_expulsiones_2005_2017` | Real Madrid TV, expulsiones en Liga de 2005/06 a 2017/18 (su gráfico cuenta desde 2001/02 y más competiciones) |
| `rmtv_amarillas_2005_2017` | Real Madrid TV, amarillas en Liga de 2005/06 a 2017/18 (su gráfico cuenta desde 2001/02) |

Los dos de Real Madrid TV no son la cifra del vídeo, que no se puede reproducir, sino nuestro recuento de las trece temporadas que tenemos, tal como lo fijó el 010.

## Anexo B: las familias

Se definen sobre las celdas de `barrido/009-barrido/celdas.csv` que tienen `p_decide`. Para la celda de un hecho, de club C, liga L, medida M, longitud k (su columna `ventana`) y ventana de `desde` a `hasta`:

| `familia` | Nombre en el texto | Celdas |
|---|---|---|
| `sola` | Sola, como si fuera la única prevista | La celda |
| `club_medida_ventana_periodo` | Las ventanas del club de esa medida y longitud dentro del periodo de su hipótesis | Las de C, M y k cuya ventana cae entera en el periodo que contiene la del hecho: A si `hasta` ≤ 2017, B si `desde` ≥ 2018 (`tabla.VENTANAS`). Si la del hecho va a caballo, la familia no existe |
| `club_medida_ventana` | Las ventanas del club de esa medida y longitud | Las de C, M y k |
| `club_medida` | Las ventanas del club de esa medida | Las de C y M, de 1, 3 y 5 temporadas |
| `club_principales` | Las ventanas del club de penaltis y de expulsiones | Las de C con M en `penaltis` o `expulsiones` |
| `club` | Todas las celdas del club | Las de C |
| `liga_medida_ventana` | Las ventanas de esa medida y longitud de todos los clubes de su liga | Las de L, M y k |
| `liga` | Todas las celdas de su liga | Las de L |
| `rejilla` | Toda la rejilla del barrido | Todas |

Columnas de `familias.csv`: `hecho`, `familia`, `celdas`, `p`, `p_bh`, `p_holm`, `debajo_bh`, `debajo_holm`, `podia_sola` y `fijada_antes`, que solo es cierta en `rejilla`. «Por debajo» es estrictamente menor que 0,05, como en el barrido.

Columnas de `clubes.csv`: `hecho`, `ambito` (`liga` o `cinco_ligas`), `quienes` (`todos` o `completos`), `clubes`, `con_alguna`, `a_favor` y `en_contra`.

## Anexo C: el texto fijado

`relato.texto` devuelve esto, y nada más.

```
Exploratorio y fuera de protocolo. No es un contraste y no cambia ninguno: ninguno rechaza (`RESULTADOS.md`). Este análisis se diseñó el 30 de diciembre de 2026, con todos los resultados publicados y las celdas del FC Barcelona en el barrido a la vista: no puede confirmar nada ni dar un hallazgo. Describe qué le pasa a una cifra en bruto cuando pasa por cada paso del método. Los contrastes prerregistrados que cubren estos años:

| Contraste | Tipo | Periodo | Efecto en el saldo, por partido | Partidos | Comparables | Puesto | p corregida | Veredicto |
|---|---|---|---|---|---|---|---|---|
| {id} | {tipo} | {periodo} | {efecto} | {partidos} | {comparables} club-temporadas de {clubes} clubes | {puesto} de {total} | {p_corregida} | {veredicto} |

El efecto es por partido y su signo positivo es el favorable al club; el puesto se cuenta desde el más favorable.{nota}

Lo que sigue son sumas sobre los partidos de cada cifra: lo que hubo, lo que habría tenido un equipo medio de su liga y lo que espera el modelo para un equipo de su fuerza. Las sumas no llevan probabilidad. Las probabilidades que aparecen están copiadas de `RESULTADOS.md` y de la tabla del barrido, salvo las p corregidas de las tablas de familias, que se calculan aquí sobre valores p ya publicados, en familias escritas después de verlos.

{un párrafo por hecho, en el orden del anexo A}

Lo que esta escalera no mide. El modelo saca la fuerza de cada equipo de sus resultados: si el arbitraje hubiera movido resultados, parte estaría ya dentro de lo que espera. No sabe cuánto pisa el área un equipo ni cuánto tiene el balón: de eso solo tiene los tiros, y en una variante. Un trato común a todos los clubes dominantes quedaría dentro de los comparables. No hay dato de expulsiones de antes de 2005/06 ni de penaltis de antes de 2006/07. Y un saldo cerca de lo esperado no indica que el trato sea normal: pasaría inadvertido un efecto menor que el detectable (`RESULTADOS.md`).
```

`{nota}` añade una frase por cada contraste citado con `optimista` cierto, como en el 010: `` `{id}` no podía rechazar en ningún sentido: decide el valor p por clubes, que con {clubes} comparables no baja de {suelo}.``, precedida de un espacio. Si `0,05 × (clubes + 1) ≥ 1` la frase sería falsa y la ejecución se detiene. `{total}` es `clubes + 1`.

Frases del párrafo de cada hecho, que se encadenan en este orden cuando toca cada una:

| Cuándo | Frase |
|---|---|
| Siempre | `**{descripcion}.** En {partidos} partidos: {favor} {nombre_favor} y {contra} {nombre_contra}; saldo, {saldo}. Un equipo medio de su liga y temporada, en esos mismos partidos y en el mismo campo, habría tenido {favor_media} y {contra_media}.` |
| La medida está en `POR_LADO` | ` El modelo, que cuenta además con la fuerza de los dos equipos, espera {favor_esperado} y {contra_esperado}; saldo, {saldo_esperado}.` |
| No lo está | ` El modelo, que cuenta además con la fuerza de los dos equipos{exposicion}, espera un saldo de {saldo_esperado}. De cada lado por separado no se da lo que espera: en esta medida falla por lado en los partidos muy desiguales y solo se compensa en el saldo (`analisis/004-elo-y-modelo/README.md`).` |
| Siempre | ` La diferencia entre el saldo y lo que espera el modelo es {anomalia}: {efecto} por partido.` |
| Hay `efecto_con_tiros` | ` Con los tiros de los dos equipos en el modelo, {efecto_con_tiros} por partido ({partidos_con_tiros} partidos).` |
| `partidos` es menor que `partidos_de_la_ventana` | ` En la ventana hay {partidos_de_la_ventana} partidos; el modelo solo tiene dato de {partidos}.` |
| `referencia` es `celda` | ` Es una celda del barrido: entre sus comparables ({comparables} club-temporadas de {clubes} clubes) es el {puesto} de {total}, con un valor p sin corregir de {p_decide} y una p corregida entre las {m} celdas de {p_corregida}: {veredicto}.` |
| La celda tiene `podia_destacar` falso | ` En el barrido esa celda no podía destacarse sola: su valor p no baja de {minimo}, y sola habría necesitado uno menor que 0,05 dividido entre {m}. Que no se destaque no dice que el trato sea normal.` |
| La celda lleva `ya_visto` | ` Su ventana estaba en «Lo ya visto» (n.º {ya_visto}): se conocía antes de calcular.` |
| `referencia` es `contraste` | `` Es la ventana del contraste `{contraste}`, que está en la tabla de arriba.`` |
| `referencia` es `ninguna` | ` Su ventana no es la de ningún contraste ni una celda del barrido: no hay ninguna familia fijada sobre la que corregir un valor p, y no se da ninguno. Sin comparables, esa diferencia no dice si es mucha o poca para un equipo de su nivel: eso lo miden los contrastes de sus periodos, en la tabla de arriba.` |

`{exposicion}` es ` y con las faltas que comete cada uno` en amarillas y vacío en expulsiones. Nombres de los lados: «penaltis a favor» y «penaltis en contra»; «expulsiones del rival» y «expulsiones propias»; «amarillas del rival» y «amarillas propias». La frase de la celda dice el veredicto que diga la tabla, sea cual sea.

Después del párrafo de un hecho con `referencia` `celda`:

```
Según entre cuántas celdas se elija, la p corregida de esa celda:

| Familia | Celdas | Benjamini-Hochberg | Holm | ¿Podía quedar por debajo de 0,05 ella sola? |
|---|---|---|---|---|
| {nombre} | {celdas} | {p_bh} | {p_holm} | {podia_sola} |

Con Benjamini-Hochberg queda por debajo de 0,05 en {n_bh} de las {total} familias; con Holm, en {n_holm}. Solo la última, la rejilla entera, se fijó antes de ver ninguna celda. Las demás se escriben aquí con las cifras ya a la vista: enseñan cuánto depende el resultado de la familia, y ninguna da un veredicto. Las celdas de una familia no son independientes: las ventanas de un club comparten temporadas y las de una temporada tienen un valor p optimista (`barrido/009-barrido/README.md`), y los penaltis por tiro usan el mismo recuento que los penaltis. Con Benjamini-Hochberg, varias celdas con valores p bajos se rebajan unas a otras la p corregida; con Holm también, pero menos. Por eso se dan las dos.

Clubes con alguna ventana de {k} temporadas de {medida} con un valor p igual o menor, sin contar al FC Barcelona: en La Liga, {con} de {clubes} ({a_favor} con el efecto a favor y {en_contra} en contra); en las cinco ligas, {con} de {clubes} ({a_favor} y {en_contra}). Entre los clubes que tienen tantas ventanas de esas como el que más de su liga: {con} de {clubes} en La Liga y {con} de {clubes} en las cinco. Es un recuento, no una probabilidad: la medida y la longitud vienen de la cifra del tercero, no de un criterio fijado antes, y las ventanas de un mismo club comparten temporadas.
```

`{podia_sola}` es `sí` o `no`. Si la familia `rejilla` queda por debajo de 0,05 con alguna de las dos correcciones, la ejecución se detiene: la tabla publicada dice que no se destaca.

---

## Parte I: registro, hechos y código, sin datos reales

### Tarea 1: registro y andamiaje

**Ficheros:** modifica `DESVIACIONES.md` y `fuera-de-protocolo/README.md`; crea `README.md` y `test_registro_escalera.py` en la carpeta del 011.

- [ ] **Paso 1: la prueba que falla.** `test_registro_escalera.py`:
  - `test_desviaciones_lleva_la_anotacion`: `DESVIACIONES.md` contiene la línea `## Fuera de protocolo 3 — ` con la fecha del día en que se anota y, después de ella, las siete viñetas de las otras dos («Qué se pide», «Por qué queda fuera», «Se decidió antes o después de ver resultados», «Qué no cambia», «Lo que el autor ya conocía», «Plan» y «Dónde está») y la frase «No es un contraste».
  - `test_el_indice_lleva_la_carpeta`: `fuera-de-protocolo/README.md` contiene `011-de-la-cifra-al-contraste/`.
  - `test_el_readme_dice_que_no_es_ciego`: el README del 011 tiene las secciones «Pregunta», «Clasificación», «Lo que se sabía antes de diseñarlo», «Datos», «Método», «Las familias», «Límites» y «Resultado», en ese orden, las dos marcas y ninguna palabra vetada.
- [ ] **Paso 2:** ejecutarla y verla fallar.
- [ ] **Paso 3:** añadir al final de `DESVIACIONES.md`, con la fecha del día:

```markdown
## Fuera de protocolo 3 — 2026-12-30

- **Qué se pide:** describir, paso a paso, por qué siete cifras en bruto del FC Barcelona en Liga que publican terceros, y que coinciden con nuestros recuentos, no se convierten en un rechazo: cuánto del saldo es lo que espera el modelo, dónde queda entre sus comparables, qué dice el contraste de su periodo y cuánto depende la corrección de entre cuántas celdas se elija.
- **Por qué queda fuera:** las ventanas las fijan terceros; la media de la liga no es un paso del método; y las familias de corrección que se comparan se escriben después de ver los resultados. No es un contraste y no calcula el valor p de ninguno nuevo: copia los publicados y, en una tabla de familias, los corrige de varias maneras sin elegir ninguna.
- **Se decidió antes o después de ver resultados:** después de todo. Los contrastes, los árbitros, el barrido y los dos cotejos estaban publicados, y quien lo diseña había leído ese mismo día, en la tabla pública del barrido, las celdas del FC Barcelona de penaltis y de expulsiones. No puede confirmar nada ni dar un hallazgo. Los hechos, las familias y el texto se fijan antes de leer ningún dato del modelo.
- **Qué no cambia:** `PROTOCOLO.md`, `RESULTADOS.md`, `RESULTADOS-ARBITROS.md`, `RESULTADOS-BARRIDO.md`, las tablas del 006, el 007, el 009 y el 010, y lo congelado con las etiquetas `metodo-v1.0`, `metodo-arbitros-v1.0.1` y `metodo-barrido-v1.0`.
- **Lo que el autor ya conocía:** todo lo publicado. Luis lo pidió el 30 de diciembre de 2026, después de preguntar por qué las cifras de terceros no llegan a rechazo y de leer la respuesta, que ya daba las cifras de dos celdas del barrido.
- **Plan:** `docs/planes/plan-06c.md`.
- **Dónde está:** `fuera-de-protocolo/011-de-la-cifra-al-contraste/`.
```

- [ ] **Paso 4:** fila del 011 en la tabla de `fuera-de-protocolo/README.md`, y README del 011 con sus secciones: la pregunta, la clasificación, «Lo que se sabía antes de diseñarlo» (los cinco puntos de este plan), los datos, el método (las precisiones 1 a 17), las familias (anexo B), los límites (el cierre del anexo C, más lo que queda fuera) y «Resultado» con las dos marcas vacías.
- [ ] **Paso 5:** `.venv/bin/pytest fuera-de-protocolo -q`, en verde; `congelado comprobar` señala solo el protocolo.
- [ ] **Paso 6: commit** por ruta: «Fuera de protocolo 3: registro y andamiaje del análisis 011».

### Tarea 2: los hechos

**Ficheros:** crea `hechos.csv`, `escalera.py` y `test_hechos_escalera.py`.

**Interfaces.** Produce:

```python
REFERENCIAS = ("celda", "contraste", "ninguna")
MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")
POR_LADO = ("penaltis",)          # donde el modelo está calibrado por lado (README del 004)
COTEJOS = ("007", "010")

class HechoInvalido(Exception): ...

@dataclass(frozen=True)
class Hecho:
    hecho: str
    tercero: str
    descripcion: str
    medida: str
    ventana: terceros.Ventana   # la del 007: desde, hasta y corte
    referencia: str
    contraste: str | None
    cotejo: str
    clave_del_cotejo: str

def cargar_hechos(ruta: Path) -> list[Hecho]
```

`escalera.py` importa `terceros` del 007 igual que `rmtv.py`.

- [ ] **Paso 1: las pruebas que fallan.** `test_hechos_escalera.py`:
  - `test_son_los_siete_del_plan`: `cargar_hechos` del fichero real devuelve siete, con los nombres del anexo A en su orden, y sus ventanas son `(2015, 2017)`, `(2018, 2020)`, `(2013, 2019, date(2020, 2, 3))` dos veces, `(2016, 2025)` y `(2005, 2017)` dos veces.
  - `test_referencias_del_plan`: dos `celda`, tres `ninguna` y dos `contraste`, estos con `A-expulsiones-principal` y `A-amarillas_por_falta-principal`.
  - `test_rechaza_lo_que_no_se_puede_calcular`: `HechoInvalido` con una medida fuera de `MEDIDAS`, una referencia fuera de `REFERENCIAS`, `contraste` vacío con referencia `contraste`, `contraste` relleno con otra referencia, `hasta` menor que `desde`, un `hecho` repetido, un corte cuyo año no es `hasta` ni `hasta + 1` y una columna de más o de menos.
  - `test_las_descripciones_no_llevan_palabras_vetadas`.
- [ ] **Paso 2:** verlas fallar. **Paso 3:** `hechos.csv` con las siete filas del anexo A y `cargar_hechos`. **Paso 4:** en verde.
- [ ] **Paso 5: commit:** «Análisis 011: los siete hechos».

### Tarea 3: peldaños 0 a 2

**Ficheros:** modifica `escalera.py`; crea `datos_de_prueba_escalera.py` y `test_escalera.py`.

**Interfaces.** Consume `Hecho` y `terceros.del_club`. Produce:

```python
class NoCuadra(Exception): ...

def lados(medida: str) -> tuple[str, str]
# ("propio", "rival") si el saldo es propio_menos_rival; ("rival", "propio") si es rival_menos_propio

def filas_del_hecho(hecho: Hecho, partidos: pd.DataFrame, saldos: pd.DataFrame, equipo: str) -> pd.DataFrame
# las filas del equipo en la tabla del modelo, en los partidos de la ventana, con `campo`,
# que sale de `partidos` (local o visitante); lleva en `attrs` los partidos de la ventana

def medias(partidos: pd.DataFrame, recuentos: pd.DataFrame, saldos: pd.DataFrame, medida: str) -> pd.Series
# media del recuento por (liga, temporada, campo), entre todas las filas de la tabla del modelo

def peldanos(hecho: Hecho, partidos: pd.DataFrame, recuentos: pd.DataFrame, saldos: pd.DataFrame, equipo: str) -> dict[str, object]
# partidos_de_la_ventana, partidos, favor, contra, saldo, favor_media, contra_media, saldo_media,
# favor_esperado, contra_esperado, saldo_esperado, anomalia, efecto
```

**Tablas de prueba** (`datos_de_prueba_escalera.py`), una liga `ES1` y la temporada 2015, todos jugados:

| Partido | Fecha | Local | Visitante | Recuento local | Recuento visitante | Esperado local | Esperado visitante |
|---|---|---|---|---|---|---|---|
| `p1` | 2015-09-01 | X | Y | 2 | 0 | 0,6 | 0,2 |
| `p2` | 2016-02-03 | Z | X | 1 | 1 | 0,3 | 0,4 |
| `p3` | 2016-02-04 | Y | Z | 1 | 0 | 0,5 | 0,5 |

Las mismas cifras sirven de `penaltis_favor` y de `expulsiones`. La tabla del modelo se construye con `modelo.saldos`, para que la anomalía sea la del código congelado.

- [ ] **Paso 1: las pruebas que fallan.** `test_escalera.py`, con el club X y la ventana `(2015, 2015)`:
  - `test_penaltis_de_x`: `partidos == 2`, `favor == 3`, `contra == 1`, `saldo == 2`, `favor_esperado ≈ 1,0`, `contra_esperado ≈ 0,5`, `saldo_esperado ≈ 0,5`, `anomalia ≈ 1,5`, `efecto ≈ 0,75`.
  - `test_expulsiones_cambian_de_lado` (foco 1): con la medida `expulsiones`, `favor == 1`, `contra == 3`, `saldo == -2`, `saldo_esperado ≈ -0,5`, `anomalia ≈ -1,5`.
  - `test_fuera_de_penaltis_no_se_da_lo_esperado_por_lado`: en esa misma fila, `favor_esperado` y `contra_esperado` van vacíos.
  - `test_la_media_del_rival_es_la_del_campo_contrario` (foco 2): las medias son 4/3 en casa y 1/3 fuera; para X, `favor_media ≈ 5/3`, `contra_media ≈ 5/3` y `saldo_media ≈ 0`.
  - `test_la_media_no_mezcla_ligas_ni_temporadas`: con una segunda liga de recuentos diez veces mayores, las medias de X no cambian.
  - `test_el_corte_es_inclusivo_y_solo_de_la_ultima_temporada` (foco 3): con corte el 3 de febrero de 2016, `partidos == 2`; con el 2 de febrero, `partidos == 1`; con `fecha` como fecha y hora, lo mismo.
  - `test_un_partido_sin_fila_del_modelo_no_cuenta`: quitando `p2` de la tabla del modelo, `partidos == 1` y `partidos_de_la_ventana == 2`.
  - `test_se_detiene_si_el_saldo_no_cuadra`: con una `anomalia` cambiada en 0,01, `NoCuadra`.
  - `test_se_detiene_sin_recuento_de_un_lado`: sin la fila de recuento del rival en un partido, `NoCuadra`.
- [ ] **Paso 2:** verlas fallar. **Paso 3:** implementar las cuatro funciones. **Paso 4:** en verde, con `ruff check .`.
- [ ] **Paso 5: commit:** «Análisis 011: en bruto, media de la liga y lo que espera el modelo».

### Tarea 4: los tiros, lo copiado y el cálculo entero

**Ficheros:** modifica `escalera.py`, `datos_de_prueba_escalera.py` y `test_escalera.py`.

**Interfaces.** Produce:

```python
@dataclass(frozen=True)
class Tablas:
    partidos: pd.DataFrame
    recuentos: pd.DataFrame
    saldos: Mapping[str, pd.DataFrame]              # por medida, la tabla principal del modelo
    con_tiros: Mapping[str, pd.DataFrame]           # por medida, la variante con tiros; puede faltar
    celdas: pd.DataFrame                            # barrido/009-barrido/celdas.csv
    resultados: pd.DataFrame                        # analisis/006-contrastes/resultados.csv
    del_007: pd.DataFrame                           # celdas.csv del 007
    del_010: pd.DataFrame                           # celdas.csv del 010

COPIADAS = ("comparables", "clubes", "banda", "puesto", "estadistico", "p_decide", "por_clubes",
            "minimo", "podia_destacar", "m", "p_corregida", "veredicto", "ya_visto")
ESCALERA = [...]   # las columnas de escalera.csv, en el orden del mapa de ficheros, sin fecha ni commit

def con_tiros(hecho, partidos, saldos_con_tiros, equipo) -> dict[str, object]     # partidos_con_tiros, efecto_con_tiros
def de_la_celda(hecho, celdas: pd.DataFrame, club: str, liga: str) -> pd.Series   # la fila, o NoCuadra si no hay exactamente una
def del_contraste(hecho, resultados: pd.DataFrame) -> pd.Series
def del_cotejo(hecho, tablas: Tablas, clave: str) -> dict[str, int]               # favor, contra y partidos del cotejo
def calcular(hechos: list[Hecho], tablas: Tablas, equipo: str, clave: str, club: str) -> pd.DataFrame
```

`equipo` es el código del club en la capa ciega; `clave`, su clave en las equivalencias (`ES-barcelona`), que es como lo llevan los cotejos; `club`, su nombre en `celdas.csv`.

- [ ] **Paso 1: las pruebas que fallan:**
  - `test_con_tiros_usa_su_tabla_y_sus_partidos`: con una variante que solo tiene `p1`, `partidos_con_tiros == 1` y el efecto es el de ese partido.
  - `test_copia_la_celda_del_barrido`: con una tabla de celdas hecha a mano, las trece columnas de `COPIADAS` son las de la fila del club, la liga, la medida, la longitud y las temporadas.
  - `test_se_detiene_si_la_celda_no_es_la_suya`: sin fila, con dos filas, con `partidos` distinto o con un `efecto` que difiere en 1e-4, `NoCuadra`.
  - `test_copia_el_contraste`: lo mismo con `resultados`, con `por_clubes` sacado de `optimista` y vacías `minimo`, `podia_destacar`, `m` y `ya_visto`.
  - `test_la_ventana_tiene_que_ser_la_del_cotejo`: con otro número de partidos de la ventana que el cotejo, `NoCuadra`.
  - `test_el_bruto_es_el_del_cotejo`: con los mismos partidos y una cifra distinta en el cotejo, `NoCuadra`; con menos partidos en el modelo que en la ventana, no se compara y la fila lleva los dos números.
  - `test_una_fila_por_hecho_en_su_orden`: `calcular` devuelve tantas filas como hechos, con las columnas de `ESCALERA`, y las columnas copiadas vacías en los de referencia `ninguna`.
- [ ] **Paso 2:** verlas fallar. **Paso 3:** implementar. **Paso 4:** en verde.
- [ ] **Paso 5: commit:** «Análisis 011: lo copiado de las tablas publicadas y el cálculo entero».

### Tarea 5: las familias y los clubes

**Ficheros:** crea `familias.py` y `test_familias.py`.

**Interfaces.** Consume una tabla con las columnas de `celdas.csv`. Produce:

```python
FAMILIAS = ("sola", "club_medida_ventana_periodo", "club_medida_ventana", "club_medida",
            "club_principales", "club", "liga_medida_ventana", "liga", "rejilla")
Q = 0.05
PRINCIPALES = ("penaltis", "expulsiones")

class RejillaNoCuadra(Exception): ...

def periodo_de(desde: int, hasta: int) -> str | None      # "A", "B" o None, con arbitraje.tabla.VENTANAS
def miembros(celdas: pd.DataFrame, celda: pd.Series, familia: str) -> pd.DataFrame | None
def corregidas(celdas: pd.DataFrame, celda: pd.Series) -> pd.DataFrame
# familia, celdas, p, p_bh, p_holm, debajo_bh, debajo_holm, podia_sola, fijada_antes
def clubes_iguales(celdas: pd.DataFrame, celda: pd.Series) -> pd.DataFrame
# ambito ("liga", "cinco_ligas"), quienes ("todos", "completos"), clubes, con_alguna, a_favor, en_contra
```

**Celdas de prueba,** todas con `m` 11, `minimo` 0,0001 y `podia_destacar` cierto, y con `p_corregida` sacada de `correccion.benjamini_hochberg` sobre las once que tienen valor p:

| Club | Liga | Medida | Longitud | Ventana | `p_decide` | Efecto |
|---|---|---|---|---|---|---|
| FC Barcelona | ES1 | penaltis | 3 | 2013–2015 | 0,20 | + |
| FC Barcelona | ES1 | penaltis | 3 | 2014–2016 | 0,01 | + |
| FC Barcelona | ES1 | penaltis | 3 | 2015–2017 | 0,004 | + |
| FC Barcelona | ES1 | penaltis | 3 | 2018–2020 | 0,50 | − |
| FC Barcelona | ES1 | penaltis | 3 | 2016–2018 | 0,30 | + |
| FC Barcelona | ES1 | penaltis | 1 | 2015 | 0,03 | + |
| FC Barcelona | ES1 | expulsiones | 3 | 2015–2017 | 0,30 | + |
| FC Barcelona | ES1 | faltas | 3 | 2015–2017 | sin valor | + |
| Otro | ES1 | penaltis | 3 | 2015–2017 | 0,002 | − |
| Otro | ES1 | penaltis | 3 | 2014–2016 | 0,60 | + |
| Tercero | EN1 | penaltis | 3 | 2015–2017 | 0,90 | + |
| Tercero | EN1 | faltas | 1 | 2015 | 0,40 | + |

- [ ] **Paso 1: las pruebas que fallan,** para la celda del FC Barcelona de penaltis, longitud 3, 2015–2017:
  - `test_las_nueve_familias_en_su_orden`: `corregidas` devuelve las nueve de `FAMILIAS`, y solo `rejilla` lleva `fijada_antes`.
  - `test_cuantas_celdas_tiene_cada_una` (foco 4): `celdas` vale 1, 3, 5, 6, 7, 7, 7, 9 y 11. La celda de faltas sin valor p no cuenta en ninguna.
  - `test_la_del_periodo_deja_fuera_la_ventana_a_caballo` (foco 4): los miembros de `club_medida_ventana_periodo` son 2013–2015, 2014–2016 y 2015–2017; no entran 2016–2018 ni 2018–2020. Para la celda 2016–2018, `miembros` devuelve `None` y `corregidas` trae ocho familias.
  - `test_la_correccion_es_la_del_paquete`: `p_bh` y `p_holm` de la celda en cada familia son los que dan `correccion.benjamini_hochberg` y `correccion.holm` sobre los `p_decide` de sus miembros; en `sola` las dos valen 0,004 y en `club_medida_ventana_periodo`, 0,012.
  - `test_por_debajo_es_estricto`: con una p corregida de exactamente 0,05, `debajo_bh` es falso.
  - `test_si_podia_quedar_por_debajo_sola`: con `minimo` 0,0001, `podia_sola` es cierto en las nueve; con `minimo` 0,01, solo en las dos primeras (1 y 3 celdas), y con 5 celdas ya no, porque 0,01 no es menor que 0,05 / 5.
  - `test_la_rejilla_tiene_que_dar_lo_publicado`: `RejillaNoCuadra` si la `p_corregida` de la celda no es la de la familia `rejilla`, o si su `podia_destacar` no es el `podia_sola` de esa familia.
  - `test_clubes_con_alguna_igual`: para esa celda, en La Liga y entre todos, `clubes == 1`, `con_alguna == 1`, `a_favor == 0` y `en_contra == 1`; en las cinco ligas, 1 de 2; entre los completos, 0 de 0 en La Liga y 0 de 1 en las cinco. El FC Barcelona no cuenta en ningún denominador, y sí para el máximo de su liga.
  - `test_un_club_es_liga_y_club`: dos clubes con el mismo nombre en dos ligas cuentan como dos.
  - `test_un_club_puede_estar_a_favor_y_en_contra`: con dos celdas de «Otro» por debajo, una de cada signo, cuenta una vez en `con_alguna` y una en cada sentido.
- [ ] **Paso 2:** verlas fallar. **Paso 3:** implementar. **Paso 4:** en verde.
- [ ] **Paso 5: commit:** «Análisis 011: familias de corrección y clubes con alguna ventana igual de extrema».

### Tarea 6: el relato y las guardias de las frases

**Ficheros:** crea `relato.py` y `test_relato.py`.

**Interfaces.** Consume `escalera.calcular`, `familias.corregidas` y `familias.clubes_iguales`. Produce:

```python
CONTRASTES = ("A-penaltis-principal", "A-expulsiones-principal", "B-penaltis-principal",
              "B-expulsiones-principal", "A-amarillas_por_falta-principal")
NO_RECHAZAN = terceros.NO_RECHAZAN
PUBLICADAS = ("tipo", "periodo", "n", "comparables", "efecto", "puesto entre placebos",
              "p corregida", "veredicto")

FraseFalsa = terceros.FraseFalsa

def texto(escalera: pd.DataFrame, familias: pd.DataFrame, clubes: pd.DataFrame,
          contrastes: pd.DataFrame) -> str
def cuadra_con_resultados(texto: str, resultados_md: str) -> None
```

Las constantes de las frases llevan los nombres `ENTRADA`, `CABECERA`, `NOTA`, `PUENTE`, `CIERRE` y `S_…`, y su texto es, letra a letra, el del anexo C. `cuadra_con_resultados` es como la del 010, con los cinco contrastes de aquí: cada uno tiene que tener una fila, y solo una, en el texto y en `RESULTADOS.md`, y coincidir en las columnas de `PUBLICADAS`, buscadas por su nombre en la cabecera.

- [ ] **Paso 1: las pruebas que fallan:**
  - `test_empieza_por_lo_que_no_respalda_la_sospecha`: el texto empieza por `ENTRADA` y la tabla de los cinco contrastes va antes que cualquier hecho.
  - `test_las_frases_son_las_del_plan`: cada constante aparece, letra a letra, en el anexo C de `docs/planes/plan-06c.md`, leído del propio plan.
  - `test_se_detiene_si_algun_contraste_rechaza` (foco 5): con un veredicto «se rechaza, favorable» en cualquier fila de la tabla de resultados, citada o no, `FraseFalsa`. Lo mismo si falta alguno de los cinco.
  - `test_cuadra_con_los_cinco`: con un `RESULTADOS.md` de prueba, pasa; cambiando el efecto, el puesto o el veredicto de cualquiera de los cinco, `FraseFalsa`.
  - `test_la_nota_solo_si_no_podia_rechazar`: la frase de la convención sale siempre; con `optimista` cierto y 17 clubes se añade la del contraste con `0,0556`; con 20 clubes, `FraseFalsa`.
  - `test_cada_hecho_dice_su_referencia`: los de `celda`, `contraste` y `ninguna` llevan cada uno su frase y no las otras dos.
  - `test_lo_esperado_por_lado_solo_en_penaltis`: el párrafo de un hecho de expulsiones lleva la frase del saldo y la del 004, y no da lo esperado por lado.
  - `test_la_frase_de_la_celda_dice_lo_que_dice_la_tabla` (foco 5): con `veredicto` «se destaca», la frase dice «se destaca»; con `podia_destacar` falso se añade la frase de que no podía destacarse sola, y con cierto, no.
  - `test_los_recuentos_de_las_familias` (foco 5): `{n_bh}` y `{n_holm}` son las familias con `debajo_bh` y con `debajo_holm`; con `rejilla` por debajo en cualquiera de las dos, `FraseFalsa`.
  - `test_los_numeros_van_con_coma_y_sus_decimales`: 24,3 para un esperado, +0,1433 para un efecto y 0,0032 para una probabilidad.
  - `test_sin_palabras_vetadas_ni_codigos`: `contiene_vetado` no encuentra nada en ninguna constante, y `terceros.sin_codigos` deja pasar el texto de prueba y se detiene si se le mete un código de la capa ciega.
- [ ] **Paso 2:** verlas fallar. **Paso 3:** implementar. **Paso 4:** en verde.
- [ ] **Paso 5: commit:** «Análisis 011: el texto fijado».

### Tarea 7: el script

**Ficheros:** crea `de_la_cifra.py` y `test_de_la_cifra.py`; modifica `datos_de_prueba_escalera.py`, el README del 011 («Cómo se reproduce») y `CLAUDE.md` («Comandos»).

**Interfaces.** Produce:

```python
SALIDAS = ("escalera.csv", "familias.csv", "clubes.csv", "entradas.csv")
MARCAS = ("<!-- escalera:inicio -->", "<!-- escalera:fin -->")
VIGILADO = ("fuera-de-protocolo", "DESVIACIONES.md", "docs/hechos-verificados.md")   # como el 010
RECUENTOS = ("hechos", "con_celda", "con_contraste", "sin_referencia",
             "con_menos_partidos_que_la_ventana", "con_tiros", "familias", "filas_de_clubes",
             "entradas")

def huella_sin_publicado(ruta: Path) -> str
def cambios_ajenos(estado: str) -> list[str]
def ensayo(raiz: Path, carpeta: Path, *, sal: str) -> dict[str, int]
def ejecutar(raiz: Path, carpeta: Path, *, sal: str, fecha: date, commit: str) -> int
def main(argv: list[str] | None = None) -> int      # --ensayo, --fecha, --commit
```

`ensayo` hace el cálculo entero en memoria y devuelve, y `main` imprime, solo los nueve recuentos de `RECUENTOS`. No escribe ningún fichero.

**La raíz de mentira,** `datos_de_prueba_escalera.raiz_de_prueba(carpeta, sal)`, para las pruebas de punta a punta con los siete hechos reales: los tres partidos de la tarea 3 repetidos en cada temporada de 2005 a 2025, con X como el código del club contrastado con la sal de prueba; las tres tablas del modelo y las dos con tiros, hechas con `modelo.saldos`; las dos celdas de los hechos y los dos contrastes, con `partidos` y `efecto` sacados de `escalera.peldanos`; las demás celdas de la tarea 5, más 40 de relleno de otra liga con valor p 0,9, para que la familia `rejilla` no quede por debajo de 0,05, con `m` y `p_corregida` recalculadas sobre las 51; los dos `celdas.csv` de los cotejos con las cifras en bruto que salen; un `RESULTADOS.md` con las cinco filas; y un README con las dos marcas.

- [ ] **Paso 1: las pruebas que fallan,** sobre la raíz de mentira:
  - `test_todo_o_nada` (foco 6): si `relato.texto` falla, no hay ningún fichero nuevo ni cambia el README.
  - `test_no_se_ejecuta_con_cambios_ajenos` (foco 6): `cambios_ajenos` devuelve las rutas vigiladas que no son las cuatro salidas; el README del 011 es ajeno.
  - `test_la_huella_no_cambia_al_marcar_un_hilo`: `huella_sin_publicado` da lo mismo con la columna `publicado` en «no» que en «sí», y distinto si cambia otra celda.
  - `test_el_ensayo_solo_dice_recuentos`: lo que imprime `main(["--ensayo"])` son nueve líneas de `nombre: entero`, las de `RECUENTOS` en su orden, y no escribe nada.
  - `test_los_recuentos_del_ensayo`: con la raíz de mentira dice 7 hechos, 2 con celda, 2 con contraste, 3 sin referencia, 0 con menos partidos, 6 con tiros, 18 familias, 8 filas de clubes y 12 entradas.
  - `test_se_reproduce_byte_a_byte`: dos ejecuciones con la misma fecha y el mismo commit dejan los mismos ficheros.
  - `test_ninguna_salida_lleva_codigos`: con un código de la capa ciega en una tabla, se detiene sin escribir.
- [ ] **Paso 2:** verlas fallar. **Paso 3:** implementar, con la comprobación de lo congelado de `cotejo_rmtv.main`, copiada. **Paso 4:** en verde.
- [ ] **Paso 5:** «Cómo se reproduce» en el README, y en `CLAUDE.md` las tres órdenes (`--ensayo`, la ejecución y la reproducción) y el 011 en el orden de reproducción, después del 010.
- [ ] **Paso 6:** las cinco tandas de pruebas, una a una, `.venv/bin/ruff check .` y las tres comprobaciones de congelado.
- [ ] **Paso 7: commit:** «Análisis 011: ensayo mudo, ejecución única y reproducción».

### Tarea 8: revisión aparte, estado y puerta 2

- [ ] **Paso 1: revisión del código.** Un revisor aparte recibe este plan y la carpeta del 011, no los datos. Mira los focos de revisión, que el código haga lo que dicen las precisiones y que ninguna frase diga más que su tabla. Lo que encuentre se arregla con su prueba, antes de leer ningún dato.
- [ ] **Paso 2:** las comprobaciones de la tarea 7, paso 6.
- [ ] **Paso 3: commit** de lo que cambie, adenda de este plan con lo que Claude decidió al ejecutar, y **estado** en `CLAUDE.md`: parte I hecha, nada ejecutado.
- [ ] **Paso 4: puerta 2.** Claude enseña a Luis el README del 011 y le pregunta, por separado y con opciones cerradas: si da por buenos el texto fijado y las familias tal como quedaron; si se sube `dev` con lo fijado antes de ejecutar (D5); y si se leen los datos reales con el ensayo mudo y, solo si sale limpio, con la ejecución única. Sin el tercero no se sigue.

## Parte II: sobre los datos reales

### Tarea 9: ensayo mudo

- [ ] **Paso 1:** comprobar con los procesos que no hay otra sesión trabajando en la carpeta, y `git status` limpio.
- [ ] **Paso 2:** `.venv/bin/python fuera-de-protocolo/011-de-la-cifra-al-contraste/de_la_cifra.py --ensayo`.
- [ ] **Paso 3:** sale limpio si termina sin error y dice 7 hechos, 2 con celda, 2 con contraste, 3 sin referencia, 0 con menos partidos que la ventana, 6 con tiros, 18 familias, 8 filas de clubes y 12 entradas. Si no, se para: Claude da a Luis esos recuentos o el nombre del error, y nada más, y Luis decide. Lo que se cambie se anota en el README como decidido después del ensayo.

### Tarea 10: la ejecución única

- [ ] **Paso 1:** `.venv/bin/python fuera-de-protocolo/011-de-la-cifra-al-contraste/de_la_cifra.py`, una vez.
- [ ] **Paso 2: commit** local de las cuatro salidas y del README: «Análisis 011: resultado de la ejecución única». Sin push.
- [ ] **Paso 3:** repetirla con `--fecha` y `--commit` iguales a los de `escalera.csv`: `git status --short` no enseña ningún cambio.
- [ ] **Paso 4:** las comprobaciones de la tarea 7, paso 6.

### Tarea 11: lectura, auditoría y puerta 3

- [ ] **Paso 1: lectura.** Claude lee a Luis el resultado en el orden del texto fijado: primero los cinco contrastes que no rechazan, después cada hecho, después lo que no se mide. Sin ningún cálculo nuevo. Lo que Luis pida a partir de ahí se clasifica aparte.
- [ ] **Paso 2: auditoría,** con la skill `auditoria-anomalia`, anotada en el README del 011 y rellenada con un guion de usar y tirar que copia cada cifra de las tablas y se detiene si una comparación no es cierta. Tiene que mirar al menos: que la ejecución se reproduce; que cada cifra copiada es la de su tabla; que ninguna frase presenta una familia como veredicto ni un puesto extremo como hallazgo, ni un saldo cerca de lo esperado o un «no» de estructura como prueba de trato normal; que lo que alguien podría leer a favor de la sospecha está dicho igual de claro que lo que no; la explicación inocente más fuerte de la diferencia entre el saldo y lo que espera el modelo, en los dos sentidos; y el vocabulario.
- [ ] **Paso 3: estado** en `CLAUDE.md` y commit local.
- [ ] **Paso 4: puerta 3.** Con el README y su auditoría delante, Luis decide si se sube y si el `README.md` de la raíz lo enlaza. El texto de ese enlace lo lee antes.

## Parte III: subida y cierre

### Tarea 12: subir y cerrar

- [ ] **Paso 1:** con el visto bueno expreso de Luis, push de `dev` y petición de fusión en `master`; las pruebas de GitHub pasan en los dos sitios.
- [ ] **Paso 2:** comprobar contra GitHub que `master` lleva el commit del resultado, que las salidas y el README son los locales y que las seis etiquetas siguen en sus commits.
- [ ] **Paso 3:** estado final en `CLAUDE.md`: plan 6c completo.

---

## Después de este plan

Nada de lo que salga cambia un contraste. Si el peldaño 2 deja ver que el modelo explica poco o mucho del saldo en bruto, eso no es un hallazgo sobre el arbitraje, sino sobre el método, y lo que se quiera hacer con ello (otra exposición, otro modelo) pide una versión nueva del protocolo para datos que aún no se han jugado.

## Revisión aparte de este plan (30 de diciembre de 2026)

Un revisor que solo leyó ficheros versionados, sin abrir `datos/` ni calcular nada con las tablas reales, lo dio «listo con arreglos»: un hallazgo crítico, de texto, y ninguno de cálculo. Recalculó la aritmética de las tablas de prueba y comprobó que las columnas, las funciones y las claves que el plan nombra existen. Todo lo que encontró está dentro:

1. **Crítico.** El texto decía que ninguna probabilidad era nueva, y las p corregidas de la tabla de familias lo son. Ahora lo dicen el texto fijado, la anotación de `DESVIACIONES.md` y las restricciones.
2. Faltaba la salvedad del barrido: ninguna celda podía destacarse sola. Se copian `minimo` y `podia_destacar`, la tabla de familias lleva `podia_sola` y el texto lo dice.
3. Lo que espera el modelo por lado solo se da en penaltis: en expulsiones y amarillas por falta el modelo falla por lado en los partidos muy desiguales.
4. La tabla de familias ya no lleva una columna de sí o no ni la frase «se habría destacado»: da los recuentos de las dos correcciones y dice por qué las celdas de una familia no son independientes.
5. La excepción a la regla 5 en los tres hechos sin referencia se pregunta a Luis (D6), con su frase.
6. Los clubes con alguna ventana igual de extrema se cuentan por liga y club, y el texto dice que el recuento no es una probabilidad.
7. Los cinco contrastes citados se comprueban contra `RESULTADOS.md` con una función propia, y la frase de que ninguno rechaza mira toda la tabla.
8. Menores: las pruebas se lanzan carpeta a carpeta; `test_hechos_escalera.py`, para no chocar con `tests/test_hechos.py`; la convención del signo y del puesto; los años sin dato de cada medida; `familias.corregidas`, para no pisar `arbitraje.tabla`; las columnas de `escalera.csv`; los recuentos del ensayo; la raíz de mentira de la tarea 7; y el formato de la anotación de `DESVIACIONES.md`.

## Adenda de la parte I: lo que Claude decidió al ejecutar (30 de diciembre de 2026)

Las tareas 1 a 7 están hechas, sin leer ningún dato real, en siete commits locales de `dev` (de `71a01db` a `2c4ce1c`); la tarea 8, la revisión aparte y sus arreglos, va en el commit siguiente. Lo que el plan dejaba a quien ejecuta, o decía de otra manera, quedó así. Luis lo ve en la puerta 2.

**Lo que cambia algo que el plan decía**

1. **El valor p mínimo de una celda se escribe «1 entre N»,** no con cuatro decimales (precisión 12 y anexo C). Con cuatro decimales el mínimo de una celda que decide con 10.000 conjuntos se quedaría en «0,0001», redondeado, al lado de «0,05 dividido entre m». Si el mínimo de la tabla no es uno entre un entero, el texto se detiene.
2. **Los recuentos llevan punto en los millares,** como en `RESULTADOS-BARRIDO.md` y en el 007. El plan solo decía «sin decimales».
3. **`relato.texto(peldanos, corregidas, clubes, contrastes, descripciones)`.** El plan decía `texto(escalera, familias, clubes, contrastes)`: cambian dos nombres para no tapar los módulos `escalera` y `familias`, y se añade la descripción de cada hecho, que `escalera.csv` no lleva.
4. **`familias.de_las_celdas(celdas, suyas)`** reúne las familias y los clubes de cada hecho con su columna `hecho`. El plan no decía quién lo hacía.
5. **«Cómo se reproduce» va al final del README,** como en el 010.

**Guardias que el plan no nombraba**

6. Un hecho con corte de fecha y con referencia distinta de «ninguna» es inválido: una celda o un contraste no tienen corte.
7. Del 007 se leen las magnitudes `penaltis_favor` y `penaltis_contra`, o `expulsiones_rival` y `expulsiones_propias`, y se exige que los dos lados cuenten los mismos partidos; del 010, `del_rival` y `propias`. Un hecho de amarillas no puede salir del 007.
8. La familia `club_principales` no existe para una celda cuya medida no es penaltis ni expulsiones, igual que la del periodo no existe para una ventana a caballo. Los dos hechos con celda son de penaltis: no cambia nada.
9. `familias.corregidas` comprueba además que la rejilla tiene las `m` celdas que publicó el barrido.
10. El texto se detiene, además de en los casos del anexo C: si una celda que «no podía destacarse» trae otro veredicto que «no se destaca» o un mínimo por debajo de 0,05 entre `m`; si las familias de un hecho no están en su orden o no acaban en la rejilla, o si otra que la rejilla dice que se fijó antes; si la ventana de la frase de los clubes es de una temporada; si el contraste de un hecho no está en la tabla de arriba; y si los contrastes citados de una medida no cubren los años de un hecho de esa medida.
11. Qué contrastes cubren una medida sale del identificador del contraste (`A-penaltis-principal` es de penaltis), no de la columna `medida` de la tabla.
12. La huella «sin publicado» se calcula fila a fila sobre las celdas leídas, sin esa columna, y se detiene si la tabla no la tiene una vez y solo una.
13. El ensayo mudo pasa por las mismas guardias que la ejecución (lo congelado y los cambios sin commit) y hace todas las comprobaciones del texto (marcas, `RESULTADOS.md`, códigos y vocabulario): la ejecución única no puede detenerse por nada que el ensayo no haya visto.
14. Los mensajes de error del texto no llevan el valor que falla, para que un ensayo que se detenga no enseñe ninguna cifra.

**De cómo se ejecutó**

15. Se trabajó en `dev`, en la carpeta de siempre y sin worktree: `datos/` no está en git.
16. Las frases de `relato.py` no se copiaron a mano: un guion de usar y tirar, sin versionar, las sacó del anexo C y las partió en líneas. No calcula nada, y una prueba comprueba que cada constante está, letra a letra, en los anexos B y C.
17. En la raíz de mentira de las pruebas, la tabla con tiros se hace con los recuentos al doble, para que su efecto no sea el del modelo principal; la celda del primer hecho lleva «Lo ya visto» y la del segundo no podía destacarse, para que el texto de punta a punta diga sus avisos.

**La revisión aparte del código y lo que cambió con ella**

Un revisor aparte repasó el código de la parte I contra este plan, sin datos y sin tocar el repositorio: hizo unos 95 cambios a propósito en una copia para ver si las pruebas los veían. Veredicto: «listo con arreglos», ningún fallo de cálculo. Todo lo que señaló está arreglado, cada cosa con su prueba, antes de leer ningún dato.

18. **Pruebas que faltaban en la media de la liga.** El código estaba bien, pero ninguna prueba habría fallado si la media del rival se tomara del mismo campo que la del club, si se cruzaran los dos lados, si el saldo medio cambiara de signo o si se usara la media de otra temporada: en las tablas de prueba el club jugaba un partido en cada campo y todo se compensaba. Hay tres pruebas nuevas (un solo partido en casa, dos temporadas con medias distintas, y amarillas con las faltas a siete veces el recuento para que nadie las confunda) y otra del efecto cuando falta un partido en el modelo.
19. **La tabla del barrido se lee entera y con «Lo ya visto» como texto.** Leída por trozos, pandas podía tomar un «18» suelto por el número 18,0 y el texto habría dicho «(n.º 18.0)», con un aviso en la salida de errores también en el ensayo mudo. La raíz de mentira lleva ahora una celda con un solo número, y el ensayo de las pruebas falla con cualquier aviso.
20. **Un valor que no es un número detiene la ejecución.** Si en los partidos de un hecho la tabla del modelo trae un valor no finito, si lo publicado no trae un efecto que comparar, o si el texto tiene que escribir un número que falta o no es finito. Antes, un valor así habría pasado las comparaciones con tolerancia sin hacer saltar ninguna.
21. **Una probabilidad pegada a 0,05 ya no detiene el texto** (cambia el punto 10 de esta adenda tal como estaba y la precisión 12): se escribe con cuatro decimales y, si así escrita cambiaría de lado de 0,05, con los que hagan falta para que no cambie (0,04996 y no 0,0500). El revisor avisó de que es un estado legítimo de las p corregidas de las familias, que son nuevas, y de que una ejecución única no debe detenerse por él.
22. **La frase de Holm del anexo C cambió después de que Luis aprobara el texto,** antes de leer ningún dato. Decía «con Holm, no», y no es exacto: con Holm la p corregida de una celda también baja algo cuando otras de su familia tienen valores p menores. Ahora dice «con Holm también, pero menos», que es cierto siempre (el factor de Holm nunca es menor que el de Benjamini-Hochberg). Luis tiene que verla en la puerta 2.
23. **El README del 011 dice ahora lo que hace el código** en lo que el revisor encontró distinto: los formatos (puntos 1, 2 y 21), que el denominador de los clubes son los que tienen alguna celda con valor p de esa medida y longitud, que la rejilla entera tiene que reproducir las celdas, la p corregida y si podía destacarse, y que la huella sin la columna `publicado` no cambia con otro entrecomillado ni otro fin de línea.
24. **Otras pruebas que faltaban:** que un fallo al escribir no deja nada a medias; que el rival del modelo es el del partido; que del cotejo solo se leen las filas del club; que un club con el mismo nombre en otra liga no entra en las familias del club; que el contraste de un hecho está en la tabla de arriba, que las familias van en su orden y que «por debajo» dice lo que la p; que un contraste repetido detiene el texto; que la comprobación contra `RESULTADOS.md` mira también los comparables y el periodo; y que un código de la capa ciega detiene la ejecución esté solo en una tabla o solo en el texto.
25. **Corregida una frase de «Focos de revisión»** de este plan, la del foco 2, que estaba al revés: con el mismo campo el saldo medio saldría siempre cero; con el campo contrario no, cuando el club juega más partidos en un campo que en otro.
26. **Comprobado con cambios a propósito.** Después de los arreglos se hicieron 25 cambios a propósito en una copia temporal de la carpeta, uno cada vez, y las pruebas ven los 25. La copia y su guion están borrados; no leen ningún dato.

**Lo que la revisión no pudo comprobar sin datos reales.** Lo dirá el ensayo mudo, que se detiene sin enseñar ninguna cifra: que los partidos y el efecto de cada hecho son los de su celda o su contraste publicados, y lo que hubo, lo del cotejo; que cada fila del modelo tiene su recuento y ningún valor no finito; y el orden y los tipos de la tabla del barrido de verdad.

**Cómo queda.** 135 pruebas en la carpeta del 011 y 301 con `pytest fuera-de-protocolo`; las 693, 185, 88 y 198 de siempre pasan, `ruff` está limpio, `congelado comprobar` señala solo `PROTOCOLO.md` y `PROTOCOLO.sha256`, y `congelado_arbitros.py comprobar` y `congelado_barrido.py comprobar` siguen en verde. Nadie ha ejecutado `de_la_cifra.py`, ni en ensayo.

**Lo que Luis tiene que ver en la puerta 2.** Los cuatro cambios respecto al texto que aprobó (puntos 1, 2, 21 y 22), las familias tal como quedaron (punto 8) y las guardias añadidas (puntos 6 a 14 y 19 a 20); y después, aparte, si se sube `dev` con lo fijado y si se leen los datos reales.

## Adenda de la parte II: puerta 2, ejecución y auditoría (30 de diciembre de 2026)

**Puerta 2.** Claude preguntó tres cosas por separado, con opciones cerradas, y Luis contestó las tres con la recomendada: da por buenos el texto fijado y las familias tal como quedaron, con los cuatro cambios de la adenda de la parte I (puntos 1, 2, 21 y 22); se sube `dev` con lo fijado antes de ejecutar; y se leen los datos reales con el ensayo mudo y, solo si sale limpio, con la ejecución única.

**Lo que Claude decidió al ejecutar.**

1. Se subió exactamente lo que Luis tenía delante al aprobar (once commits, hasta `8337a72`), y la ejecución se hizo con ese mismo commit, ya público. La anotación de la puerta 2 en el estado va después, con el resultado, para no meter un commit sin subir entre lo fijado y lo ejecutado.
2. Que no había otra sesión en la carpeta se comprobó con los procesos: las otras dos sesiones abiertas trabajaban en otro repositorio.
3. Del ensayo y de la ejecución se enseñó solo la salida del script y, de haber fallado, el nombre de la clase del error.
4. Las secciones «Ejecución» y «Auditoría» del README las rellenó un guion de usar y tirar, sin versionar, que copia cada cifra de `escalera.csv`, `familias.csv`, `clubes.csv` y las tablas del 006, el 007 y el 010, escritas con las funciones de `relato.py`, y que se detiene si una comparación de las que la auditoría afirma no es cierta. No calcula ninguna cifra.
5. La auditoría añade un párrafo que el plan no pedía, «Lo que enseña la escalera», porque es la pregunta de Luis que dio origen al plan: se contesta solo con cifras ya escritas y con comparaciones comprobadas.

**Lo que se encontró después de ejecutar.** En una de las siete cifras el texto escribe «20,9 y 21,0» dos medias que son la misma (20,95): las dos sumas se hacen en coma flotante y, con un decimal, cada una cae a un lado. Es un fallo de redondeo de `relato._decimal`, que ni las pruebas ni la revisión aparte vieron. No cambia ninguna otra cifra ni ninguna tabla. Está anotado en la auditoría.

**Puerta 3, decisiones previas.** Con el resultado y la auditoría delante, Claude preguntó aparte dos cosas y Luis contestó las dos con la recomendada: corregir el redondeo como dice el punto 14 del método, y enlazar el 011 desde el `README.md` de la raíz con el párrafo que leyó antes. El arreglo lleva su prueba, que falla sin él (commit `88245f6`); la ejecución se repitió con la misma fecha (commit `7ece3e7`) y solo cambian una cifra de una frase y la columna del commit de `escalera.csv`; la fe de erratas está en el README del 011. Una prueba que ligaba las constantes de `relato.py` con el anexo C obligó a importar el módulo `decimal` entero, porque su constante `ROUND_HALF_UP` es un texto en mayúsculas. Quedaba la tarea 12.

**Tarea 12, hecha el 30 de diciembre de 2026.** Con el visto bueno expreso de Luis («Fusiona»), Claude subió `dev` (hasta `e6e6e5c`) y la fusionó en `master` (fusión #27, commit `80fbedc`), con las pruebas de GitHub en verde en `dev`, en la petición y en `master`. Comprobado contra GitHub: `master` lleva los commits del resultado y de su fe de erratas, su contenido es el de `dev`, lo publicado es lo local y las seis etiquetas siguen en sus commits. **El plan 6c está completo.**
