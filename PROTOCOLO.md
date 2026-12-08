# Protocolo prerregistrado

Versión 1.0 · Autor: Luis Sancho · Repositorio: `github.com/luissancho/datos-arbitraje`

Este documento fija qué se va a contrastar, con qué datos, con qué método y cómo se publicará, antes de calcular ningún resultado. Queda sellado con la etiqueta de git `protocolo-v1.0` y con su huella en `PROTOCOLO.sha256`. Todo lo que cambie después se anota en `DESVIACIONES.md`.

## 1. Declaración del autor

Este es un trabajo científico y se somete al método científico. La hipótesis se fija antes de mirar los datos, el contraste está diseñado para poder desmentirla y el resultado se publica salga como salga.

Todo está a la vista. El código, los cálculos y las tablas de resultados están en este repositorio, y cada publicación enlaza la versión exacta que la respalda. Los datos de terceros que no pueden redistribuirse se identifican por su origen y su huella, de modo que cualquiera puede descargarlos y repetir el análisis. Sin trampa ni cartón.

Este trabajo pretende comprobar si hubo anomalías favorables al FC Barcelona entre 2001 y 2018, y si desde 2018 queda algún sesgo medible, concentrado o no en los árbitros que ya estaban en Primera entonces. Los contrastes miden desviaciones en cualquier sentido.

Quien encuentre un error en el método o en los datos puede señalarlo en el propio repositorio. Si lo es, se corrige y se anota.

## 2. Hechos de partida

Los hechos que siguen, con sus fuentes, están en `docs/hechos-verificados.md`.

- El FC Barcelona pagó a sociedades vinculadas a José María Enríquez Negreira entre 2001 y 2018. El importe total varía según la fuente y no interviene en el análisis.
- Enríquez Negreira fue vicepresidente del Comité Técnico de Árbitros de 1994 a 2018.
- El VAR llegó a La Liga en la temporada 2018/19, la primera sin pagos.
- La causa judicial sigue en instrucción. No hay juicio señalado ni sentencia.

Dos consecuencias para el diseño:

- Los años anteriores a 2001 no son un periodo de control neutro, porque el cargo es anterior a los pagos.
- La comparación entre antes y después de 2018 mezcla dos cambios: el fin de los pagos y la llegada del VAR.

## 3. Hipótesis

Tres hipótesis nulas. Todas se refieren a partidos de Liga.

| | Hipótesis nula | Periodo |
|---|---|---|
| **A. Época** | El FC Barcelona no recibió un trato arbitral distinto del esperable para un equipo de su nivel | 2001/02–2017/18 |
| **B. Persistencia** | Lo mismo, después de los pagos | 2018/19–2025/26 |
| **C. Mecanismo** | Desde 2018/19, el trato al FC Barcelona no difiere entre los partidos dirigidos por árbitros que ya estaban en Primera antes del 1 de julio de 2018 y los dirigidos por árbitros llegados después | 2018/19–2025/26 |

**Contrastes primarios.** Seis: cada hipótesis con las dos medidas principales de la sección 5. Todos bilaterales, con α = 0,05 y corrección de Holm sobre los seis.

**Qué indicaría que no hay persistencia.** Un efecto en B compatible con cero junto con ninguna diferencia en C, dentro de lo que los datos permiten detectar.

**Qué puede detectarse.** Según `analisis/000-potencia-simulada/`, que es una cota optimista:

- En A, aumentos de entre +23 % y +48 % sobre lo esperado, según la medida.
- En B, de entre +36 % y +75 %.
- En C, efectos mayores aún, porque reparte los partidos de B en dos grupos.

Un resultado nulo por debajo de esos tamaños no demuestra ausencia de efecto. La tabla se recalcula con las tasas reales antes del desvelado.

**Cómo se leerá cada resultado.**

| Resultado | Lectura |
|---|---|
| Se rechaza la hipótesis nula con efecto favorable | Trato más favorable que el esperable. No indica causa ni intención |
| Se rechaza con efecto desfavorable | Trato menos favorable que el esperable |
| No se rechaza | Los datos son compatibles con un trato normal y también con un efecto menor que el detectable |

## 4. Datos y fuentes

**Ámbito.** Liga de las cinco grandes competiciones europeas: La Liga, Premier League, Bundesliga, Serie A y Ligue 1, de 2000/01 a 2025/26. Quedan fuera copas, competiciones europeas y la temporada en curso.

**Fuentes previstas.** Las del catálogo `fuentes.md`: football-data.co.uk para resultados, faltas, tarjetas y tiros; una fuente de penaltis y de árbitro por partido que se validará en la fase 2; Understat para xG desde 2014/15.

**Reglas.**

- Cada descarga se anota en `datos/manifest.csv` con fecha y huella.
- No se sortean barreras contra robots ni condiciones de uso.
- Cada recuento se coteja con una segunda fuente donde exista. Las discrepancias se publican.
- Se excluyen los partidos suspendidos o resueltos en los despachos, y los que carezcan del dato de la medida. Se informa de cuántos son.
- Las temporadas 2019/20 y 2020/21, con partidos sin público, se incluyen. Todo contraste se repite sin ellas como análisis de sensibilidad.
- La temporada 2000/01 queda fuera del periodo A y se incluye como análisis de sensibilidad.

**Enmienda de datos.** Si la fase 2 muestra que una medida no puede obtenerse para parte del periodo o de las ligas, el alcance se recorta a lo disponible. La enmienda se anota en `DESVIACIONES.md` antes del desvelado y solo puede recortar el alcance: no puede cambiar medidas, modelo ni contrastes.

## 5. Medidas

Todas por equipo y partido.

**Principales.**

- **Saldo de penaltis:** penaltis señalados a favor menos penaltis señalados en contra. Cuenta el penalti señalado, se convierta o no.
- **Saldo de expulsiones:** expulsiones del rival menos expulsiones propias. Cuenta la roja directa y la doble amarilla a un jugador sobre el campo.

**Secundarias,** donde existan los datos:

- Amarillas por falta cometida, propias frente a las del rival.
- Faltas señaladas a favor menos faltas señaladas en contra.
- Penaltis a favor por tiro propio.

Las secundarias se contrastan con el mismo método y se corrigen entre sí con Benjamini-Hochberg, q = 0,05. Se presentan siempre como secundarias.

## 6. Modelo de lo esperable

Para cada recuento (penaltis a favor de un equipo en un partido, expulsiones de un equipo en un partido, y así con el resto) se ajusta un modelo de conteo con todos los partidos de las cinco ligas.

- **Familia:** binomial negativa con enlace logarítmico. Si la sobredispersión estimada no difiere de cero, Poisson.
- **Variables:** liga y temporada como efecto fijo conjunto; local o visitante; Elo del equipo y Elo del rival antes del partido.
- **Anomalía de un partido:** lo observado menos lo esperado por el modelo.
- **Anomalía de un saldo:** la diferencia de las anomalías de sus dos recuentos.

**Elo.** Propio, calculado solo con resultados:

- Valor inicial 1500, K = 20, ventaja local de 60 puntos.
- Arranca en 1993/94 para que esté asentado en 2000/01.
- Un equipo recién ascendido entra con la media de los tres últimos clasificados de su liga la temporada anterior.

**Dominio.** Elo medio del club en la temporada menos Elo medio de su liga esa temporada. Mide cuánto destaca un club dentro de su competición y permite comparar entre ligas.

**Especificaciones alternativas,** como análisis de robustez y nunca como sustituto:

- Añadir los tiros de ambos equipos, donde existan.
- Añadir el xG de ambos equipos, desde 2014/15.
- Ajustar el modelo sin los partidos del club contrastado.

## 7. Comparables y placebos

**Estadístico.** La anomalía media por partido del saldo, para el club y el periodo contrastados.

**Club-temporadas comparables.** Las de cualquier club de las cinco ligas, salvo el contrastado, cuyo dominio esté a menos de 0,5 desviaciones típicas del dominio medio del club contrastado en su periodo. La desviación típica es la del dominio de todas las club-temporadas. Si hay menos de 100 comparables, la banda se ensancha en pasos de 0,1 hasta alcanzarlas.

**Hipótesis A y B.** Se extraen 10.000 conjuntos de club-temporadas comparables, sin reemplazo, del mismo tamaño que el periodo: 17 para A y 8 para B. La semilla es 2026. El valor p bilateral es la proporción de conjuntos con un estadístico tan extremo o más que el observado, en valor absoluto, sumando uno al numerador y al denominador.

**Salvaguarda de dependencia.** Las temporadas de un mismo club se parecen entre sí, y eso hace optimista el valor p anterior. Por eso:

- Se publica siempre el puesto del club contrastado entre los clubes comparables, tomando la media de cada club.
- Se calcula la correlación intraclase de las anomalías de temporada dentro de cada club. Si supera 0,2, la conclusión se toma del puesto entre clubes y el valor p por club-temporadas se presenta como optimista.

**Hipótesis C.** Con los partidos del FC Barcelona en La Liga desde 2018/19:

- Cada partido se clasifica por su árbitro de campo: veterano, si debutó en Primera antes del 1 de julio de 2018, o nuevo.
- El estadístico es la diferencia de la anomalía media entre los dos grupos.
- El valor p bilateral sale de permutar 10.000 veces las etiquetas de veterano y nuevo entre los partidos de una misma temporada, con semilla 2026.
- Se publica, como dato descriptivo, la misma diferencia para cada club de La Liga con al menos 30 partidos en cada grupo.
- Si se localiza una fuente completa del árbitro de VAR de cada partido, el contraste se repite con esa clasificación y se presenta como exploratorio.

**Tamaño del efecto.** Cada contraste se acompaña del efecto y de su intervalo de confianza del 95 %, por remuestreo de las temporadas del club, 10.000 veces.

## 8. Barrido ciego

Exploratorio. Sirve de contexto y como fuente de hallazgos que habrá que confirmar.

- **Rejilla:** todo club de las cinco ligas, cada medida principal y secundaria, y toda ventana de 1, 3 y 5 temporadas consecutivas.
- **Método:** el de la sección 7 para cada celda, con sus propios comparables.
- **Corrección:** Benjamini-Hochberg con q = 0,05 sobre la rejilla completa.
- **Calibración:** se simulan 1.000 conjuntos de datos a partir del modelo, sin ningún efecto, y se cuenta cuántas celdas superarían el umbral por azar. Ese número se publica junto a los hallazgos.

Ningún hallazgo del barrido se presenta como confirmación.

## 9. Árbitros

Exploratorio, y condicionado a que la fase 2 encuentre una fuente del árbitro de cada partido.

**Test colectivo.** Para cada liga, con las dos medidas principales y, donde existan las faltas por partido, con las amarillas por falta: ¿varía el trato a un mismo equipo entre árbitros más de lo que produce el azar?

- Estadístico: la dispersión de la anomalía media de cada pareja de árbitro y equipo con al menos 5 partidos, respecto a la media del equipo.
- Valor p: permutando 10.000 veces los árbitros entre los partidos de un mismo equipo y temporada.
- Corrección de Benjamini-Hochberg entre ligas y medidas.

**Análisis individual.** Para cada pareja de árbitro y equipo con al menos 10 partidos, en las cinco ligas:

- Medidas: las dos principales y, donde existan las faltas por partido, las amarillas por falta.
- Efecto estimado con contracción hacia cero según el tamaño de la muestra.
- Valor p por la misma permutación.
- Corrección de Benjamini-Hochberg, q = 0,05, sobre todas las parejas y medidas.
- Réplica: el efecto debe tener el mismo signo en las dos mitades de los partidos de la pareja, ordenados por fecha.

Solo se destaca una pareja que supere la corrección y la réplica.

Con 10 partidos, en penaltis y expulsiones solo se detectaría un aumento de entre +270 % y +748 % sobre lo esperado, y nunca un defecto, según `analisis/000-potencia-simulada/`. En esas dos medidas el análisis señala casos extremos y no mide diferencias finas. Las amarillas por falta reúnen muchos más sucesos por partido y permiten detectar desviaciones menores.

**Reglas de publicación sobre árbitros.**

- Se publican con seudónimo. El seudónimo no impide identificarlos, así que todo texto se redacta como si llevara el nombre real.
- La fórmula es "desviación estadística en los partidos que dirigió". No se atribuye intención.
- El nombre real solo se usa si la pareja supera el listón y después de ofrecer réplica al árbitro o, si no es localizable, a su comité.
- Se publican igual las desviaciones en cualquier sentido y con cualquier club.

## 10. Análisis a ciegas

- En las fases 2 y 3, equipos y árbitros se tratan con códigos derivados de su nombre y de una sal secreta. La huella de la sal se publica al sellar este protocolo.
- Antes del desvelado se congela el código con la etiqueta `metodo-v1.0` y se recalcula la tabla de potencia.
- El desvelado consiste en publicar la sal en un commit. A partir de ahí cualquiera puede comprobar que los códigos no cambiaron.
- Hasta entonces no se calcula ni se muestra ningún resultado con nombre.

Limitación: un club muy dominante puede reconocerse por sus cifras aunque lleve código. El ciego evita retocar criterios mirando el nombre; no hace imposible adivinarlo.

## 11. Reglas de publicación

- Los seis contrastes primarios se publican en `RESULTADOS.md` y en X, salgan como salgan.
- Confirmatorio, secundario y exploratorio no se mezclan ni en la tabla ni en un hilo.
- Toda cifra lleva su denominador, sus comparables y su probabilidad corregida.
- Todo resultado pasa antes por la revisión adversarial de la skill `auditoria-anomalia`.
- Ningún texto usa las palabras de `arbitraje.VOCABULARIO_VETADO` ni da por probado un delito. Rige la presunción de inocencia.
- Cada publicación enlaza el commit que la respalda.

## 12. Lo ya visto

La sección 7 de `docs/hechos-verificados.md` lista las cifras sobre arbitraje que el autor conocía antes de empezar. Si el análisis reproduce alguna, se presenta como comprobación de un dato ya publicado y no como hallazgo.

## 13. Desviaciones y versiones

- Este protocolo se sella en la rama `master` con la etiqueta `protocolo-v1.0`.
- `PROTOCOLO.sha256` guarda la huella de cada versión vigente.
- Todo cambio posterior se anota antes en `DESVIACIONES.md`, con fecha, motivo y si se decidió antes o después de ver resultados.
- Una prueba automática comprueba que la huella del protocolo coincide con la última registrada y que cada cambio tiene su anotación.
- Un cambio decidido después de ver resultados convierte en exploratorio el contraste al que afecta.
