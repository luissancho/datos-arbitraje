# 006 · Contrastes A, B y C

Plan 4 (`docs/planes/plan-04.md`). Es el análisis de la fase 4, el primero que mira resultados con nombre. Todo lo que hay por encima de «Resultado» se escribe antes del desvelado y es lo que lleva la etiqueta `metodo-v1.0`. Después solo se rellenan «Resultado», «Auditoría» y «Veredicto».

## Pregunta

Las tres hipótesis nulas de la sección 3 del protocolo, sobre partidos de La Liga:

- **A. Época.** El FC Barcelona no recibió un trato arbitral distinto del esperable para un equipo de su nivel. Saldo de expulsiones, de 2005/06 a 2017/18; saldo de penaltis, de 2006/07 a 2017/18.
- **B. Persistencia.** Lo mismo, después de los pagos: de 2018/19 a 2025/26.
- **C. Mecanismo.** Desde 2018/19, el trato al FC Barcelona no difiere entre los partidos dirigidos por árbitros que ya estaban en Primera antes del 1 de julio de 2018 y los dirigidos por árbitros llegados después.

Y, como secundario, el control europeo de la sección 14: si el trato que recibe el club en su liga difiere del que recibe en las competiciones europeas.

## Clasificación

Confirmatoria. Los contrastes figuran en el protocolo v1.6 tal cual, y nada de este análisis cambia `PROTOCOLO.md`. Lo que el protocolo deja a quien construye está en las dieciocho precisiones del plan 4 y en las decisiones menores de más abajo, que Luis aprobó el 10 de diciembre de 2026.

`RESULTADOS.md` lleva tres bloques que no se mezclan:

- **Confirmatorio.** Los seis contrastes primarios: saldo de penaltis y saldo de expulsiones en A, B y C.
- **Secundario.** Las secundarias de liga (amarillas por falta, faltas y penaltis por tiro, en A, B y C) y el control europeo (penaltis, expulsiones y amarillas por falta, en A y B).
- **Robustez.** Las repeticiones de cada contraste. Nunca sustituyen a su principal.

## Datos

Todas las entradas son anteriores al desvelado:

| Entrada | Qué es |
|---|---|
| `datos/ciego/` | La capa ciega: partidos y recuentos de las cinco ligas y de las competiciones europeas, con códigos (`arbitraje.ciego`) |
| `datos/modelo/` | El Elo, el dominio y, por medida y repetición, la anomalía del saldo de cada partido y su varianza esperada (`analisis/004-elo-y-modelo/ajuste.py`) |
| `analisis/003-tasas-base/tasas.csv` y `tasas_misma_fuente.csv` | Qué ligas, competiciones y temporadas entran en cada medida |
| `analisis/004-elo-y-modelo/modelo.csv` | Qué repeticiones existen para cada medida |
| `analisis/005-potencia-real/potencia.csv`, `falsos_positivos.csv`, `causa.csv` y `por_club.csv` | El efecto detectable y las tasas de rechazo sin efecto, en media y club a club, con que se lee cada resultado |
| `analisis/002-cotejo-fuentes/discrepancias_cegadas.csv` | Las discrepancias entre fuentes, para el cotejo en los partidos del club |
| `datos/equivalencias/equipos.csv` | El nombre de cada club, para las tablas que lo llevan |

El periodo de cada contraste son las temporadas de su ventana que entran en su medida según `tasas.csv`; la columna `periodo` de cada fila dice cuáles fueron.

`datos/ciego/` y `datos/modelo/` no se suben. Sus ficheros quedan fijados por su huella en `entradas.csv`, que se anota antes de la etiqueta y va en ella. La ejecución empieza por `congelado.exigir`: se detiene si el código o las tablas versionadas difieren de la etiqueta, o si alguna entrada tiene otra huella.

## Método

El del protocolo, secciones 5 a 7 y 14. Lo calculan `placebos`, `mecanismo`, `europa`, `correccion` y `contrastes`; el texto lo escribe `lectura`.

- **Hipótesis A y B.** El estadístico es la anomalía tipificada del saldo del club en el periodo: la suma de las anomalías entre la raíz de la suma de sus varianzas esperadas. Se compara con 10.000 conjuntos de club-temporadas comparables, del tamaño de las temporadas que el club tiene en el periodo, con la semilla 2026. Son comparables las club-temporadas de otros clubes de las cinco ligas cuyo dominio está a menos de 0,5 desviaciones típicas del dominio medio del club; si no llegan a 100, la banda se ensancha de 0,1 en 0,1. El valor p es bilateral.
- **Salvaguarda de dependencia.** Se publican siempre el puesto del club entre los clubes comparables y el valor p por clubes: uno más los clubes comparables con un estadístico tan extremo o más, entre los clubes comparables más uno. La correlación intraclase es la de las club-temporadas comparables del contraste, sin las del club. Si supera 0,2, o si no está definida, el valor p de los conjuntos se marca como optimista y decide el de clubes, que es también el que entra en la corrección.
- **Hipótesis C.** Con los partidos del club en La Liga desde 2018/19, cada partido se clasifica por su árbitro de campo: veterano, si su primer partido de La Liga en los datos es anterior al 1 de julio de 2018, o nuevo. Los partidos sin árbitro quedan fuera y se cuentan. El estadístico es la anomalía media con veteranos menos la anomalía media con nuevos, y el valor p sale de 10.000 permutaciones de las etiquetas dentro de cada temporada.
- **Control europeo.** El estadístico es la diferencia tipificada: la anomalía media por partido en la liga menos la de Europa, entre su desviación típica esperada. Los comparables son los demás clubes de las cinco ligas con 30 partidos europeos o más en el periodo. Con menos de 20 comparables, o si el club no llega a 30 partidos, la fila queda como dato descriptivo, sin valor p. No entran las expulsiones europeas de 2017/18 ni los penaltis europeos de 2024/25. Se dan además el valor p sin tipificar y la dispersión de los comparables.
- **Efecto.** El de cada fila es por partido: en A y B, la anomalía media del saldo; en C, la diferencia entre los dos grupos; en el control europeo, la diferencia entre liga y Europa. Lleva su intervalo de confianza del 95 %, por remuestreo de las temporadas del club, 10.000 veces. El signo positivo es el favorable al club.
- **Sin contraste.** Un contraste que no puede calcularse por un motivo previsto (menos comparables que temporadas, falta uno de los dos grupos de C, el club no tiene partidos europeos) deja su fila con el veredicto «sin contraste» y su motivo. Cualquier otro error detiene la ejecución sin escribir nada.
- **Una sola ejecución.** `contrastes.py` deriva de la sal el código del club, calcula todo en memoria y escribe al final, todo o nada. Por el terminal solo sale el avance, sin cifras.

## Repeticiones

Cada contraste se repite con las variantes de los datos de la sección 4 del protocolo y las especificaciones de las secciones 6 y 14 que existen para su medida, según `modelo.csv`:

| Repetición | Qué cambia | Dónde |
|---|---|---|
| `sin_recambio` | Sin las ligas y temporadas cuyo dato sale de una fuente de recambio | Liga y lado de liga del control europeo |
| `sin_publico` | Sin 2019/20 ni 2020/21 | Liga y los dos lados del control europeo |
| `sin_completadas` | Sin la liga y temporada completada a mano con un documento primario | Liga y lado de liga del control europeo |
| `con_estadisticas` | Con los penaltis de La Liga 2023/24 de las estadísticas en lugar de los eventos | Liga y lado de liga del control europeo |
| `con_tiros` | El modelo lleva además los tiros de ambos equipos | Las dos medidas principales, en liga |
| `sin_club` | El modelo se ajusta sin los partidos del club contrastado | Las dos medidas principales, en liga |
| `sin_elo` | El modelo europeo, sin el Elo europeo | Control europeo |
| `solo_grupos` | Solo los partidos de la fase de grupos o de liga; los comparables son los clubes del contraste principal | Control europeo |
| `misma_fuente` | En la liga, las amarillas y las faltas de la fuente europea | Amarillas por falta del control europeo |

Una repetición lleva en `periodo` el del contraste principal y, en `temporadas`, las que le quedan al club. Su veredicto de robustez es «se mantiene» si coinciden la decisión y el signo del efecto con los de su principal, y «cambia» si no.

## Familias de corrección

| Bloque | Familia | Método |
|---|---|---|
| Confirmatorio | Los seis contrastes primarios | Holm |
| Secundarias de liga | Nueve contrastes: tres medidas por A, B y C | Benjamini-Hochberg, q = 0,05 |
| Control europeo | Hasta seis contrastes: tres medidas por A y B | Benjamini-Hochberg, q = 0,05 |

- Se rechaza si el valor p corregido es menor que 0,05, estricto. El sentido del rechazo es el signo del efecto.
- Un dato descriptivo o un «sin contraste» no tienen valor p y no entran en su familia.
- El valor p corregido de una repetición sale de rehacer su familia con esa repetición donde existe y con el principal en el resto.

## Qué se desvela

El código del club se deriva dentro de la ejecución. Con nombre salen solo:

- `RESULTADOS.md` y `resultados.csv`: las filas del club contrastado, una por contraste y repetición.
- `descriptivo_c.csv`: la diferencia de C de cada club de La Liga con 30 partidos o más en cada grupo, en las cinco medidas.
- `descriptivo_europa.csv`: la diferencia entre liga y Europa de cada club con 30 partidos europeos o más.
- `cotejo_del_club.csv`: las discrepancias entre fuentes en los partidos del club.

No sale el estadístico de ningún comparable de A y B, ni nada por árbitro o por partido, ni con código.

## Lectura fijada

Lo que `RESULTADOS.md` dice de cada contraste está escrito en `src/arbitraje/lectura.py` antes del desvelado. Al ejecutar solo se rellenan los huecos, que aquí van entre llaves, con las filas de los contrastes y con las tablas del análisis 005. No se calcula ninguna potencia propia del club.

**Orden.** Las filas van en el orden del protocolo, nunca por resultado. El resumen tiene tres listas, siempre en este orden, y después las repeticiones de robustez cuya conclusión cambia:

1. Contrastes que no rechazan o que rechazan con efecto desfavorable.
2. Contrastes que rechazan con efecto favorable.
3. Lo que no se puede concluir.

En la tercera van los datos descriptivos, lo que no pudo calcularse y los resultados nulos de la hipótesis C y del control europeo, que figuran también en la primera.

Cada elemento del resumen dice entre paréntesis de qué bloque es: «confirmatorio», «secundario» o «secundario, control europeo». La tabla de robustez lo lleva en su columna `bloque`. Así las listas, que reúnen los tres bloques, no los mezclan sin decirlo (protocolo, secciones 5, 11 y 14).

Bajo la línea del signo del efecto va la del puesto: «El puesto se cuenta desde el más favorable: el puesto 1 es el del estadístico más alto entre el club y sus comparables.»

**Frase de cada veredicto.**

| Ámbito | Veredicto | Frase |
|---|---|---|
| A y B | se rechaza, favorable | Se rechaza la hipótesis nula con efecto favorable: trato más favorable que el esperable. No indica causa ni intención. |
| A y B | se rechaza, desfavorable | Se rechaza la hipótesis nula con efecto desfavorable: trato menos favorable que el esperable. No indica causa ni intención. |
| A y B | no se rechaza | No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. |
| C | se rechaza, favorable | Se rechaza: el trato es más favorable con árbitros veteranos que con árbitros nuevos. No indica causa ni intención. |
| C | se rechaza, desfavorable | Se rechaza: el trato es menos favorable con árbitros veteranos que con árbitros nuevos. No indica causa ni intención. |
| C | no se rechaza | No se rechaza: los datos son compatibles con que no haya diferencia y también con una menor que la detectable. Un resultado nulo en C dice muy poco. |
| Control europeo | se rechaza, favorable | Se rechaza: el trato es más favorable en la liga que en Europa. Una diferencia entre liga y Europa no indica causa ni intención: puede deberse a criterios arbitrales distintos, al tipo de rival o a la forma de competir en las eliminatorias. |
| Control europeo | se rechaza, desfavorable | Se rechaza: el trato es menos favorable en la liga que en Europa. Una diferencia entre liga y Europa no indica causa ni intención: puede deberse a criterios arbitrales distintos, al tipo de rival o a la forma de competir en las eliminatorias. |
| Control europeo | no se rechaza | No se rechaza. Un resultado nulo no indica que no haya diferencia. |
| Cualquiera | descriptivo | Dato descriptivo, sin valor p: no hay comparables suficientes o el club no tiene partidos europeos suficientes. |
| Cualquiera | sin contraste | Sin contraste: no pudo calcularse, por el motivo que se indica. |

**Un resultado nulo** lleva además el efecto detectable del análisis 005, leído por su extremo alto, el del club al que más le cuesta:

- «Efecto detectable 8 de cada 10 veces: que {recuento} se multipliquen por {maximo} o más.»
- Si algún club no llegó ni con el mayor efecto simulado: «Efecto detectable 8 de cada 10 veces: que {recuento} se multipliquen por {minimo} o más, y en algún club ni multiplicándose por 3.»
- Si el análisis 005 no da cifra: «Sin cifra de efecto detectable.»
- En las faltas de A y de B se añade: «Esa cifra es optimista: véase la nota de faltas.»

El hueco `{recuento}` es el recuento que favorece al club en cada medida: `penaltis`, «los penaltis a favor»; `expulsiones`, «las expulsiones del rival»; `amarillas_por_falta`, «las amarillas por falta del rival»; `faltas`, «las faltas del rival»; `penaltis_por_tiro`, «los penaltis a favor por tiro».

**Notas,** antes de las cifras de cada bloque.

En el confirmatorio, siempre:

- «Quedan sin analizar los primeros años de los pagos: ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07.»
- «El efecto detectable se simuló solo a favor del club y en un solo recuento; en C, solo en los partidos con árbitro veterano, y en el control europeo, solo en los de liga.»
- «Los partidos del club entran en sus comparables por la fila del rival: el protocolo solo excluye sus club-temporadas.»
- «Nivel. Sin ningún efecto, los contrastes de penaltis y expulsiones de A y B rechazaron entre {tasa_min} y {tasa_max} de las veces en la simulación, según el club: el nivel del contraste de un club concreto puede no ser 0,05, y un valor p cercano a 0,05 se lee con ese margen.» Las dos tasas son el mínimo y el máximo entre clubes de `analisis/005-potencia-real/por_club.csv` en los cuatro contrastes de penaltis y expulsiones de A y de B.
- «Hipótesis C. Solo detectaría que los penaltis a favor se multiplican por {penaltis} o más y las expulsiones del rival por {expulsiones} o más. Un resultado nulo dice muy poco.» Las dos cifras son el extremo alto del efecto detectable de cada contraste primario de C.

Y solo si los cuatro contrastes primarios de B y de C se calculan y ninguno rechaza:

- «Ni B ni C rechazan. Es lo que el protocolo fijó como indicio de que no hay persistencia, dentro de lo que los datos permiten detectar: en B pasaría inadvertido un efecto menor que el detectable, y C solo vería efectos mucho mayores.»

En las secundarias de liga:

- «Faltas. Sin ningún efecto, su contraste rechazó {tasa_a} de las veces en A y {tasa_b} en B en la simulación, muy por debajo de 0,05: la varianza de sus anomalías de temporada es {dispersion} veces la que espera el modelo. El valor p sale de los comparables reales y no depende de esa varianza; lo que queda sin valor es la cifra de efecto detectable, que es optimista. Un resultado nulo en faltas no se lee con ella.»

En el control europeo, con las cifras de sus contrastes principales con valor p:

- «Control europeo. Con entre {comparables_min} y {comparables_max} clubes comparables, el valor p no baja de {nivel}; con la corrección entre los {contrastes} contrastes que tienen valor p, solo se rechaza alguno si el club es el más extremo de todos en {extremos} o más. La tasa de rechazos simulada sin efecto, de {tasa_min} a {tasa_max}, no mide el nivel del contraste, porque el umbral sale de esos pocos clubes. Se lee por el puesto y por el efecto. Van además el valor p sin tipificar y la dispersión de los comparables.»
- Si con esos comparables no puede rechazarse ninguno, lo dice en lugar de la condición.
- Si ninguno tiene valor p: «Control europeo. Ningún contraste tiene valor p: todos quedan como dato descriptivo, por falta de comparables o de partidos europeos.»

## Decisiones menores

Las del plan 4, tal como están en él. Las tareas que citan son las de ese plan.

- **a.** Las especificaciones de la sección 6, con tiros y sin los partidos del club, se aplican a las dos medidas principales, como fijó el plan 3 para la primera. El control europeo no las lleva: sus repeticiones son las variantes de la sección 4 y las tres de la sección 14.
- **b.** En «solo fase de grupos» los comparables son los clubes del contraste principal, con sus partidos de esa fase.
- **c.** Se rechaza si la p corregida es menor que 0,05, estricto, como en la potencia (`potencia_real._umbral`).
- **d.** El descriptivo de C se da para las cinco medidas, variante principal.
- **e.** La columna `commit` de `RESULTADOS.md` es el commit de la etiqueta del método: el código que respalda la cifra. La fecha es la de la ejecución; para repetirla otro día, el script admite `--fecha`.
- **f.** En la tarea 20 se para si la tasa sin efecto de algún club queda fuera de 0,02 a 0,10 en penaltis o expulsiones de A o de B. Es el margen del plan 3.
- **g.** Un árbitro «escaso» es uno nuevo, con debut desde el 1 de julio de 2018, que tiene menos de 5 partidos de La Liga en los datos.
- **h.** La comprobación «segunda fuente» de la auditoría se congela también: una tabla de las discrepancias entre fuentes en los partidos del club, que sale de `discrepancias_cegadas.csv`.
- **i.** `matriz.csv` se regenera al ingerir las faltas de las estadísticas; solo debe ganar filas.
- **j.** `ciego.cargar_sal` acepta también `datos/sal.txt`, para que cualquiera pueda repetir el análisis tras el desvelado.
- **k.** El ensayo mudo usa los clubes de La Liga presentes en todo el periodo A o en todo el periodo B, por sus expulsiones. Un club que falta en parte de un periodo lo ensaya con las temporadas que tiene. Si son menos de tres, se detiene.
- **l.** Un contraste que no puede calcularse por un motivo previsto (sin comparables suficientes, sin uno de los dos grupos, sin partidos europeos) deja su fila con el veredicto «sin contraste» y su motivo. Cualquier otro error detiene la ejecución sin escribir nada.
- **m.** En «misma fuente», el periodo son las temporadas de La Liga que entran con esa fuente, dentro de la ventana de las amarillas por falta.
- **n.** La frase de un rechazo con efecto desfavorable lleva también «No indica causa ni intención», que el protocolo solo pone en el favorable.
- **o.** Una repetición lleva en `periodo` el del contraste principal y, en `temporadas`, las que le quedan al club.

## Ensayos

- **De punta a punta con datos sintéticos.** `tests/test_contrastes_script.py` ejecuta el cálculo entero y el script sobre una capa ciega inventada (`tests/sintetico.py`), con una sal de prueba. Ningún número de ese ensayo significa nada.
- **Mudo, sobre los datos reales.** `ensayo.py` hace el cálculo entero con cada club de La Liga que está en todo el periodo A o en todo el B como contrastado ficticio, sin comprobar la etiqueta ni leer la sal. Solo escribe recuentos en `ensayo.csv`: cuántos cálculos terminan, cuántos contrastes principales quedarían sin contraste o como optimistas, cuántas filas incoherentes hay y cuánto tarda el más lento. Por el terminal dice además cuántas filas de `discrepancias_cegadas.csv` son de un partido que no está en la capa ciega.

  Ejecutado el 10 de diciembre de 2026 sobre la capa ciega, con 12 clubes (`ensayo.csv`). Los 12 cálculos terminan, sin ningún error y sin ninguna fila incoherente. Sumados entre los 12 clubes: ningún contraste confirmatorio queda sin contraste ni como optimista; 17 secundarios quedan como optimistas, y en ellos decidiría el valor p por clubes; y 7 del control europeo quedan sin contraste. El cálculo del club más lento tarda 6,7 segundos y el ensayo entero, unos 80. Las 1.862 filas de `discrepancias_cegadas.csv` son de partidos que están en la capa ciega. El ensayo dice que el cálculo termina con clubes parecidos al contrastado; con él los recuentos pueden ser otros, y no dice nada de lo que saldrá.

## Revisión independiente

Tarea 22 del plan 4, el 10 de diciembre de 2026. Un revisor aparte, que no escribió el código, repasó todo lo cambiado desde el commit `72efac5` contra el protocolo v1.6, las precisiones y las decisiones menores, sin ejecutar nada sobre los datos. Veredicto: **con arreglos, ningún hallazgo crítico.** El cálculo hace lo que dice el protocolo.

Arreglado con su prueba, antes de la etiqueta:

1. Dos pruebas que quedan congeladas habrían fallado después del desvelado: una al publicarse `datos/sal.txt` y otra al escribirse las tablas con el nombre de los clubes. Se reprodujo en un clon del repositorio con una sal inventada y resultados sintéticos, y allí pasa ya toda la batería.
2. El resumen de `RESULTADOS.md` reunía confirmatorios, secundarios y control europeo sin decir cuál era cuál. Ahora cada elemento lleva su bloque, y la tabla de robustez también.
3. La nota de la hipótesis C daba el extremo bajo del efecto detectable. Ahora da el alto de cada contraste primario, como la frase de cada fila.
4. La frase del dato descriptivo no cubría al club sin partidos europeos suficientes.
5. `RESULTADOS.md` no decía hacia dónde cuenta el puesto, ni dónde se simuló el efecto detectable en C y en el control europeo, ni en cuántas temporadas de liga se apoya cada fila europea.
6. La tasa sin efecto club a club no llegaba a `RESULTADOS.md`: va en la nota «Nivel».
7. La cuenta de la nota europea solo vale con 39 comparables o menos; con más, se detiene en lugar de escribir una frase falsa. Con las entradas congeladas son 35 como mucho.
8. Añadir el ajuste de la misma fuente había cambiado una fila ya publicada de `analisis/004-elo-y-modelo/resumen_modelo.csv`. Ese ajuste se resume ahora en su propia fila y la otra vuelve a ser la que era.

Se queda como límite conocido:

- `ensayo.csv` va en la etiqueta y lleva `segundos_max`, que cambia de una vez a otra: el ensayo mudo no se repite después de la etiqueta.
- Los intervalos de la hipótesis C y del control europeo descartan sin avisar los remuestreos que se quedan sin uno de los dos grupos.
- `pyproject.toml` solo fija versiones mínimas y las pruebas de GitHub instalan las últimas; las del entorno de trabajo están en `entorno.txt`.

Lo que decidió Luis en la puerta 2, el 11 de diciembre de 2026, antes de la etiqueta:

- **Los nombres, comprobados con la sal.** El ensayo mudo usa nombres de mentira, así que la ejecución sería la primera vez que se ponen los de verdad. `python -m arbitraje.desvelado nombres` lee la sal del `.env` sin mostrarla y solo dice recuentos: los 242 equipos de la capa ciega de liga tienen nombre en `datos/equivalencias/equipos.csv`, y las 242 claves de las equivalencias dan un código que está en la capa ciega.
- **Una clase más en las reglas de corrección.** `DESVIACIONES.md` no tenía clase para un fallo que no toca ningún cálculo, como una prueba que deja de pasar por una versión nueva de una librería. Ahora tiene el caso 4, mantenimiento: se arregla solo si ningún resultado cambia.
- **Las discrepancias entre fuentes.** `analisis/002-cotejo-fuentes/discrepancias_cegadas.csv` ya es público y lleva recuentos de Sportmonks por partido, con códigos. Luis acepta que, al publicarse la sal, cualquiera pueda ponerles nombre.

## Cómo se ejecuta

```bash
python analisis/006-contrastes/ensayo.py       # ensayo mudo, antes de la etiqueta
python -m arbitraje.congelado anotar           # antes de la etiqueta: huellas de las entradas
python -m arbitraje.desvelado nombres          # antes de la etiqueta: todo equipo de la capa ciega tiene nombre; solo recuentos
python -m arbitraje.congelado comprobar        # lo que comprueba la ejecución antes de empezar
python -m arbitraje.desvelado sal              # el desvelado: escribe datos/sal.txt
python analisis/006-contrastes/contrastes.py   # la ejecución única; admite --fecha AAAA-MM-DD
```

Si aparece un fallo después del desvelado, se aplican las reglas de «Correcciones posteriores al desvelado» de `DESVIACIONES.md`.

Para reproducirla una vez publicado algún hilo, el 006, el 007 y el 008 van en este orden y la marca de lo publicado al final:

```bash
git checkout metodo-v1.0 -- PROTOCOLO.md PROTOCOLO.sha256          # el protocolo v1.6, con el que se hicieron el 006 y el 007
python analisis/006-contrastes/contrastes.py --fecha 2026-12-11
python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py --fecha 2026-12-11 --commit ca6763e
git checkout HEAD -- PROTOCOLO.md PROTOCOLO.sha256                 # el protocolo vigente
python exploratorio/008-arbitros/ejecucion.py --fecha 2026-12-15   # si toca; tarda hora y cuarto
python publicaciones/marcar.py --aplicar                           # la columna publicado, desde publicaciones/publicados.csv
```

La ejecución escribe siempre «no» en la columna `publicado`. Lo publicado se anota en `publicaciones/publicados.csv`, y `marcar.py --aplicar` lo lleva otra vez a las tablas (plan 6, decisión D1). El orden importa: el 007 guarda entre sus entradas la huella de `analisis/006-contrastes/resultados.csv` tal como la escribió la ejecución, así que se reproduce antes de aplicar la marca; reproducirlo sobre la tabla ya marcada cambia su `entradas.csv`. Hecho todo, `git status` queda limpio. Se comprobó así, con un hilo de prueba, el 16 de diciembre de 2026.

## Resultado

Ejecución única del 2026-12-11, con el código de la etiqueta `metodo-v1.0` (commit `afd7120`) y la sal ya publicada. `RESULTADOS.md` lleva la tabla entera y `resultados.csv`, todo lo que hay detrás de cada cifra: 97 filas, 21 contrastes y 76 repeticiones de robustez.

**Lo primero: ningún contraste rechaza.** Ninguno de los 6 confirmatorios rechaza su hipótesis nula, ni antes ni después de corregir. Tampoco rechaza, una vez corregido, ninguno de los 9 secundarios de liga ni de los 5 del control europeo que tienen valor p; sin corregir, dos de ellos tienen el valor p que decide por debajo de 0,05, uno en cada sentido: `europa-B-expulsiones` (0,0278, favorable) y `B-penaltis_por_tiro` (0,0455, desfavorable). No hay ningún contraste que rechace con efecto favorable al club. Con estos datos y este método, la sospecha que motiva el trabajo no queda respaldada.

Lo que ese nulo no dice, que es la lectura fijada antes de mirar:

- Los datos son compatibles con un trato normal y también con un efecto menor que el detectable 8 de cada 10 veces: en A, de 1,40 a 1,55 en penaltis y de 1,40 a 1,50 en expulsiones; en B, de 1,45 a 1,65 y de 1,65 a 1,75.
- Quedan sin analizar los primeros años de los pagos: ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07.
- Un resultado nulo en C dice muy poco (de 2,05 a 2,50 en penaltis y de 2,60 a 2,80 en expulsiones), y en el control europeo, también.

Los seis confirmatorios, con el signo positivo como el favorable al club, el efecto por partido y el valor p corregido con Holm entre los seis:

- **A, penaltis (2006/07–2017/18).** 456 partidos en 12 temporadas; 109 club-temporadas de 17 clubes; banda 0,7. Efecto +0,0201 (de -0,0490 a +0,1021). p 0,4440; corregida 1,0000. Puesto: 6 de 18; p por clubes 0,4444.
- **A, expulsiones (2005/06–2017/18).** 494 partidos en 13 temporadas; 110 club-temporadas de 18 clubes; banda 0,6. Efecto +0,0427 (de +0,0010 a +0,0867). p 0,0698; corregida 0,3492. Puesto: 2 de 19; p por clubes 0,1053. De los cuatro contrastes de A y de B es el de valor p más bajo, y no cruza el umbral ni antes de corregir.
- **B, penaltis (2018/19–2025/26).** 304 partidos en 8 temporadas; 104 club-temporadas de 18 clubes; banda 0,5. Efecto -0,0219 (de -0,0784 a +0,0261). p 0,5324; corregida 1,0000. Puesto: 15 de 19; p por clubes 0,5263. El signo es el desfavorable.
- **B, expulsiones.** 304 partidos en 8 temporadas; 112 club-temporadas de 18 clubes; banda 0,5. Efecto +0,0239 (de -0,0295 a +0,0781). p 0,3940; corregida 1,0000. Puesto: 3 de 19; p por clubes 0,3158.
- **C, penaltis.** 205 con veteranos, 99 con nuevos, 0 sin árbitro; permutaciones dentro de cada temporada. Efecto +0,0519 (de -0,0572 a +0,1485). p 0,4094; corregida 1,0000. Puesto: —.
- **C, expulsiones.** 205 con veteranos, 99 con nuevos, 0 sin árbitro; permutaciones dentro de cada temporada. Efecto -0,1083 (de -0,2362 a -0,0003). p 0,0582; corregida 0,3492. Puesto: —. El signo es el contrario al del mecanismo que se contrastaba: el saldo de expulsiones es menos favorable al club con árbitros veteranos que con nuevos. Es el valor p más bajo de los seis y tampoco cruza el umbral.

Ni B ni C rechazan: es lo que el protocolo fijó como indicio de que no hay persistencia, dentro de lo que los datos permiten detectar.

Secundarios de liga. Ninguno rechaza y los más extremos van en los dos sentidos:

- `A-faltas-principal`: efecto +2,6885, p 0,0001 (optimista; decide el de clubes), corregida 0,1667, puesto 1 de 18; p por clubes 0,0556. El club es el más extremo de sus 18 en el sentido favorable.
- `B-amarillas_por_falta-principal`: efecto -0,4599, p 0,0015 (optimista; decide el de clubes), corregida 0,1667, puesto 18 de 18; p por clubes 0,0556. El más extremo en el sentido desfavorable.
- `B-penaltis_por_tiro-principal`: efecto -0,0491, p 0,0455, corregida 0,1667, puesto 19 de 19; p por clubes 0,0526. El más extremo en el sentido desfavorable.
- Los otros seis: `A-amarillas_por_falta` (efecto -0,0899, p 0,4240 (optimista; decide el de clubes), corregida 0,7500, puesto 13 de 18; p por clubes 0,6667); `A-penaltis_por_tiro` (efecto +0,0272, p 0,1223, corregida 0,2751, puesto 2 de 18; p por clubes 0,1667); `B-faltas` (efecto +1,4180, p 0,0162 (optimista; decide el de clubes), corregida 0,3333, puesto 2 de 18; p por clubes 0,2222); `C-amarillas_por_falta` (efecto -0,3624, p 0,1535, corregida 0,2763, puesto —); `C-faltas` (efecto -0,3172, p 0,5895, corregida 0,7500, puesto —); `C-penaltis_por_tiro` (efecto -0,0005, p 0,9911, corregida 0,9911, puesto —).

Control europeo, liga frente a Europa. Ninguno rechaza; se lee por el puesto y por el efecto:

- `europa-B-expulsiones-principal`: 304 de liga en 8 temporadas y 85 europeos; 35 clubes comparables; efecto +0,1264, p 0,0278, corregida 0,1389, puesto 1 de 36. El club es el más extremo de todos en el sentido favorable, también en sus 4 repeticiones, y su valor p es el mínimo que admite el contraste. No rechaza: con la corrección tendría que ser el más extremo en 3 o más de los 5.
- `europa-A-expulsiones-principal`: 494 de liga en 13 temporadas y 138 europeos; efecto -0,0431, p 0,2500, corregida 0,4167, puesto 32 de 36. En el periodo de los pagos el signo es el contrario.
- `europa-A-penaltis-principal`: efecto -0,0115, p 0,7222, corregida 0,7647, puesto 24 de 36. `europa-B-penaltis-principal`: efecto +0,0161, p 0,7647, corregida 0,7647, puesto 11 de 34. `europa-B-amarillas_por_falta-principal`: efecto -0,3865, p 0,1667, corregida 0,4167, puesto 32 de 36.
- `europa-A-amarillas_por_falta-principal`: descriptivo, con 8 clubes; efecto -0,0830, puesto 4 de 9.

Robustez: de las 76 repeticiones, ninguna cambia el veredicto de su contraste y 4 cambian el signo del efecto: `B-penaltis-sin_publico` (+0,0014), `C-penaltis_por_tiro-sin_publico` (+0,0484), `C-penaltis_por_tiro-con_estadisticas` (+0,0082), `europa-B-penaltis-sin_elo` (-0,0783).

## Auditoría

Skill `auditoria-anomalia`, el 2026-12-11, sobre el resultado tal como salió. El resultado que se audita es un nulo, así que el crítico más duro puede venir de los dos lados: el que cree que el nulo esconde un efecto y el que querría leer como hallazgo los puestos extremos.

1. **Reproducción.** `python analisis/006-contrastes/contrastes.py --fecha 2026-12-11`, repetido después del commit de los resultados, deja `git status` sin cambios: `RESULTADOS.md` y los cuatro CSV salen idénticos. Las entradas son las anotadas en `entradas.csv` y `python -m arbitraje.congelado comprobar` dice que el código es el de la etiqueta.
2. **Segunda fuente.** `cotejo_del_club.csv` lleva las discrepancias entre fuentes en los partidos del club, por medida, periodo y lado (`suma_a` y `suma_b` son lo que cuenta cada fuente en las filas que discrepan):

| medida | fuente_a | fuente_b | periodo | lado | filas | suma_a | suma_b |
|---|---|---|---|---|---|---|---|
| expulsiones | football_data | sportmonks | A | rival | 1 | 1 | 0 |
| expulsiones | football_data | sportmonks | B | club | 2 | 2 | 2 |
| expulsiones | football_data | sportmonks | B | rival | 5 | 5 | 0 |
| expulsiones | football_data | sportmonks_estadisticas | A | club | 2 | 2 | 0 |
| expulsiones | football_data | sportmonks_estadisticas | A | rival | 5 | 5 | 0 |
| expulsiones | football_data | sportmonks_estadisticas | B | club | 2 | 2 | 2 |
| expulsiones | football_data | sportmonks_estadisticas | B | rival | 3 | 3 | 0 |
| expulsiones | football_data | transfermarkt_datasets | B | rival | 1 | 1 | 0 |
| goles_penalti | sportmonks | kaggle_esd | A | club | 1 | 0 | 1 |
| goles_penalti | sportmonks | transfermarkt_datasets | B | club | 2 | 0 | 2 |
| goles_penalti | sportmonks | transfermarkt_datasets | B | rival | 2 | 0 | 2 |
| penaltis_favor | sportmonks | kaggle_esd | A | club | 2 | 1 | 1 |
| penaltis_favor | sportmonks | kaggle_esd | A | rival | 2 | 2 | 0 |
| penaltis_favor | sportmonks | sportmonks_estadisticas | A | club | 4 | 4 | 0 |
| penaltis_favor | sportmonks | sportmonks_estadisticas | B | club | 4 | 1 | 3 |
| penaltis_favor | sportmonks | sportmonks_estadisticas | B | rival | 5 | 3 | 4 |

   En expulsiones la fuente principal es football-data.co.uk. En todas las filas del lado del rival cuenta más expulsiones que la segunda fuente, y en el lado del club lo que cuenta de más es menos o nada. Si la segunda fuente tuviera razón en todas, el saldo del club en expulsiones sería menor, no mayor: las discrepancias no esconden un efecto favorable. En penaltis la principal son los eventos de Sportmonks y las discrepancias van en los dos sentidos; las repeticiones `sin_recambio` y `con_estadisticas` no cambian ningún veredicto.
3. **Comparaciones múltiples.** El club, las medidas y los periodos estaban fijados en el protocolo: no se eligió ningún caso de una rejilla. Las tres familias son las fijadas antes de la etiqueta: Holm entre los 6 confirmatorios, Benjamini-Hochberg entre los 9 secundarios de liga y Benjamini-Hochberg entre los 5 del control europeo con valor p. Los valores p más bajos de cada familia quedan lejos del umbral una vez corregidos. Entre los confirmatorios, `C-expulsiones` (0,0582 y 0,3492) y `A-expulsiones` (0,0698 y 0,3492). Entre los secundarios de liga, `B-penaltis_por_tiro` (0,0455 y 0,1667) y los tres marcados como optimistas cuyo valor p sin corregir baja de 0,05, en los que decide el de clubes: `A-faltas` (0,0001; por clubes 0,0556; corregida 0,1667), `B-amarillas_por_falta` (0,0015; por clubes 0,0556; corregida 0,1667) y `B-faltas` (0,0162; por clubes 0,2222; corregida 0,3333). En el control europeo, `europa-B-expulsiones` (0,0278 y 0,1389). Ninguno se destaca como hallazgo.
4. **Especificaciones alternativas.** Las 76 repeticiones del bloque de robustez: sin las ligas y temporadas con fuente de recambio, sin 2019/20 ni 2020/21, sin la liga y temporada completada a mano, con los penaltis de La Liga 2023/24 de las estadísticas, con los tiros en el modelo, con el modelo ajustado sin los partidos del club, sin el Elo europeo, solo con la fase de grupos y, en las amarillas por falta del control europeo, con la misma fuente en los dos lados. Ninguna cambia un veredicto. Con los tiros en el modelo, el efecto de `A-expulsiones` pasa de +0,0427 a +0,0196 (p 0,4395) y el de `C-expulsiones`, de -0,1083 a -0,0740 (p 0,1391).
5. **La explicación inocente más fuerte.** Como nada rechaza, se escribe para los tres puestos más extremos, que son los que alguien podría querer leer como señal:
   - *Expulsiones y faltas del periodo A.* Un equipo que tiene el balón casi todo el partido y juega en campo contrario recibe más faltas y provoca más segundas amarillas y más faltas de último hombre. El modelo ajusta por la fuerza del equipo con el Elo, no por la posesión ni por el estilo. Los tiros son una medida pobre del dominio y, aun así, al meterlos en el modelo el efecto de `A-expulsiones` baja lo que dice el punto 4. En faltas, además, el contraste está mal calibrado: la nota de faltas de `RESULTADOS.md`.
   - *Expulsiones del control europeo en B.* La diferencia es liga menos Europa y puede venir de cualquiera de los dos lados. En Europa son pocos partidos (304 de liga en 8 temporadas y 85 europeos) y las expulsiones son sucesos raros: unas pocas tarjetas mueven la tasa, y el intervalo lo dice (de +0,0261 a +0,2224). El estado del marcador no está en el modelo, y a un rival que va por delante se le expulsa menos. Los dos lados salen de fuentes distintas, y la repetición con la misma fuente solo existe para las amarillas por falta. En el periodo A el mismo control tiene el signo contrario (-0,0431, puesto 32 de 36).
   - *Los dos puestos más desfavorables de B* (amarillas por falta y penaltis por tiro) admiten la misma clase de explicación en el otro sentido: un equipo que tira mucho desde lejos tiene menos penaltis por tiro. Se publican igual que los favorables.
   - Qué parte del efecto explican: solo puede decirse para los tiros, con las cifras del punto 4. Lo demás pediría cálculos nuevos, que serían exploratorios y esperan a su propio plan.
6. **Vocabulario.** `pytest` pasa con `RESULTADOS.md` y este README escritos, incluidas las pruebas del vocabulario vetado. El texto no atribuye intención a nadie y un nulo no se presenta como prueba de nada: «no se rechaza» no es «no ocurrió».

**Lo ya visto** (`docs/hechos-verificados.md`, sección 7). Ninguna cifra de `RESULTADOS.md` reproduce un recuento de esa lista: aquí no hay saldos en bruto. El control europeo en expulsiones toca la afirmación 15, que ya contraponía las expulsiones del club en España y en la Champions; lo que salga de él se presenta como comprobación de algo que ya circulaba, no como hallazgo.

**Límites que se ven con el resultado delante,** y que no cambian nada del método:

- En las secundarias marcadas como optimistas (faltas y amarillas por falta de A y de B) decide el valor p por clubes, y con 17 clubes comparables el más extremo se queda en 0,0556: esos cuatro contrastes no podían rechazar en ningún sentido. Se leen por el puesto.
- El valor p de `A-expulsiones` (0,0698) está cerca de 0,05 y la nota «Nivel» dice con qué margen se lee. Su intervalo de remuestreo no contiene el cero; el intervalo y el valor p miden cosas distintas, y el que decide es el valor p frente a los comparables.
- El Elo sale de los resultados. Si el trato arbitral hubiera movido resultados, parte de ese efecto estaría ya dentro de lo que el modelo espera: el contraste mide lo que se aparta de lo esperable para un equipo de su nivel, que es lo que dice la hipótesis.

## Veredicto

**Publicable con salvedades.** El resultado es contrario a la sospecha que motiva el trabajo: ninguno de los contrastes prerregistrados rechaza, se reproduce byte a byte y ninguna de las 76 repeticiones cambia un veredicto.

Las salvedades tienen que ir en el propio hilo:

1. No rechazar no es descartar: pasaría inadvertido un efecto menor que el detectable, que en A y B va de multiplicar por 1,40 a multiplicar por 1,75.
2. Los primeros años de los pagos no se han podido analizar.
3. C y el control europeo dicen muy poco.
4. Los puestos extremos se cuentan en los dos sentidos y ninguno como hallazgo: el primero de 18 en faltas de A y el primero de 36 en expulsiones del control europeo de B, favorables; el último de 18 en amarillas por falta de B y el último de 19 en penaltis por tiro de B, desfavorables.
5. Los contrastes confirmatorios son solo de penaltis y de expulsiones, en liga: es una parte del arbitraje, no todo.

## Fe de erratas

Corregido el 11 de diciembre de 2026, con este README ya en GitHub (commit `f910f26`). Cuatro frases de la prosa de «Resultado» y de «Auditoría», que escribió Claude y no salen de la lectura fijada, decían de la tabla algo que la tabla no dice. No cambia ninguna cifra, ningún veredicto ni ninguna salvedad; `RESULTADOS.md` y las cuatro tablas no se tocan.

1. Decía que `A-expulsiones` era el contraste más cercano al umbral de los seis confirmatorios. El de valor p más bajo de los seis es `C-expulsiones` (0,0582); `A-expulsiones` (0,0698) lo es entre los cuatro de A y de B.
2. Leía el signo de `C-expulsiones` como «menos expulsiones del rival con árbitros veteranos que con nuevos». La medida es el saldo, expulsiones del rival menos expulsiones propias: el signo dice que ese saldo es menos favorable al club con veteranos, no de cuál de los dos recuentos viene.
3. El punto 3 de la auditoría daba `C-expulsiones`, `A-expulsiones` y `europa-B-expulsiones` como «los tres contrastes con el valor p sin corregir más bajo». No lo son: 4 secundarios de liga tienen un valor p sin corregir más bajo que los dos primeros. Ahora se dan los más bajos de cada familia, y el resumen dice que dos secundarios tienen sin corregir el valor p que decide por debajo de 0,05.
4. El punto 5 decía que en Europa hubo «muy pocas expulsiones» sin haberlas contado. Ahora dice que las expulsiones son sucesos raros.
