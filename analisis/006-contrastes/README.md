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

## Resultado

Sin ejecutar.

## Auditoría

Sin ejecutar.

## Veredicto

Sin ejecutar.
