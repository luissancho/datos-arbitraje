# Protocolo prerregistrado

Versión 1.7 · Autor: Luis Sancho · Repositorio: `github.com/luissancho/datos-arbitraje`

Este documento fija qué se va a contrastar, con qué datos, con qué método y cómo se publicará, antes de calcular ningún resultado. La versión 1.0 se selló el 8 de diciembre de 2026 con la etiqueta de git `protocolo-v1.0`. La versión 1.1, del 9 de diciembre de 2026, lleva la etiqueta `protocolo-v1.1`. La versión 1.2, del mismo día, lleva la etiqueta `protocolo-v1.2`. La versión 1.3, también del 9 de diciembre de 2026, lleva la etiqueta `protocolo-v1.3`. La versión 1.4, del 10 de diciembre de 2026, lleva la etiqueta `protocolo-v1.4`. La versión 1.5, del mismo día, lleva la etiqueta `protocolo-v1.5`. La versión 1.6, del mismo día, se selló con la etiqueta `protocolo-v1.6` antes de calcular ningún resultado por equipo ni por árbitro y antes de anunciar el trabajo; con ella se ejecutaron los contrastes A, B y C. Esta es la versión 1.7, del 13 de diciembre de 2026, sellada con la etiqueta `protocolo-v1.7` después de esos contrastes y antes de calcular ningún resultado por árbitro o por pareja de árbitro y equipo. Solo cambia el análisis individual de la sección 9. La huella de cada versión está en `PROTOCOLO.sha256` y lo que cambió de una a otra, en `DESVIACIONES.md`. Todo lo que cambie después se anota ahí también.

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
| **A. Época** | El FC Barcelona no recibió un trato arbitral distinto del esperable para un equipo de su nivel | Saldo de expulsiones: 2005/06–2017/18. Saldo de penaltis: 2006/07–2017/18 |
| **B. Persistencia** | Lo mismo, después de los pagos | 2018/19–2025/26 |
| **C. Mecanismo** | Desde 2018/19, el trato al FC Barcelona no difiere entre los partidos dirigidos por árbitros que ya estaban en Primera antes del 1 de julio de 2018 y los dirigidos por árbitros llegados después | 2018/19–2025/26 |

**Periodo A.** Los pagos empezaron en 2001, pero la fase 2 mostró que ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07. Cada medida empieza donde hay dato. Quedan sin analizar los primeros años de los pagos, y así se dirá en cada publicación.

**Contrastes primarios.** Seis: cada hipótesis con las dos medidas principales de la sección 5. Todos bilaterales, con α = 0,05 y corrección de Holm sobre los seis.

**Qué indicaría que no hay persistencia.** Un efecto en B compatible con cero junto con ninguna diferencia en C, dentro de lo que los datos permiten detectar.

**Qué puede detectarse.** Según `analisis/000-potencia-simulada/`, que es una cota optimista:

- En A, aumentos de entre +27 % y +57 % sobre lo esperado en expulsiones, con 13 temporadas, y de entre +30 % y +43 % en penaltis, con 12.
- En B, de entre +36 % y +75 %.
- En C, efectos mayores aún, porque reparte los partidos de B en dos grupos.
- En el control europeo de la sección 14, con 100 a 150 partidos, solo aumentos de entre +52 % y +145 %.
- En las amarillas por falta del control europeo no se da cifra previa: se calcula con las tasas reales antes del desvelado.

Un resultado nulo por debajo de esos tamaños no demuestra ausencia de efecto. La tabla se recalcula con las tasas reales antes del desvelado.

**Cómo se leerá cada resultado.**

| Resultado | Lectura |
|---|---|
| Se rechaza la hipótesis nula con efecto favorable | Trato más favorable que el esperable. No indica causa ni intención |
| Se rechaza con efecto desfavorable | Trato menos favorable que el esperable |
| No se rechaza | Los datos son compatibles con un trato normal y también con un efecto menor que el detectable |

## 4. Datos y fuentes

**Ámbito.** Liga de las cinco grandes competiciones europeas: La Liga, Premier League, Bundesliga, Serie A y Ligue 1, de 2000/01 a 2025/26. Quedan fuera las copas y la temporada en curso. Las competiciones europeas entran solo en el control de la sección 14.

**Fuentes.** Las que la fase 2 dio por aptas, según `analisis/001-viabilidad-fuentes/` y `docs/fuentes.md`: football-data.co.uk para resultados, expulsiones, amarillas, faltas y tiros; Sportmonks para los penaltis; y para el árbitro de campo, football-data.co.uk en la Premier League, Sportmonks en la Bundesliga, la Serie A y la Ligue 1, y el volcado abierto de Transfermarkt en La Liga, completado con Sportmonks. No hay fuente autorizada de xG ni del árbitro de VAR. Desde la versión 1.4, en las ligas y temporadas en que la fuente principal de una medida falla el cotejo, el dato sale de la fuente de recambio que fija el párrafo "Cotejo y fuente de recambio".

**Reglas.**

- Cada descarga se anota en `datos/manifest.csv` con fecha y huella.
- No se sortean barreras contra robots ni condiciones de uso.
- Cada recuento se coteja con una segunda fuente donde exista. Las discrepancias se publican.
- Se excluyen los partidos suspendidos o resueltos en los despachos, y los que carezcan del dato de la medida. Se informa de cuántos son.
- Las temporadas 2019/20 y 2020/21, con partidos sin público, se incluyen. Todo contraste se repite sin ellas como análisis de sensibilidad.
- Las temporadas anteriores al inicio de cada medida quedan fuera por falta de datos. El análisis de sensibilidad con la temporada 2000/01, previsto en la versión 1.0, no puede hacerse.
- Un partido jugado que falte en la fuente principal puede completarse con un documento primario, como el acta o la ficha oficial. Cada dato se anota en `datos/correcciones.csv` con la dirección del documento y la fecha de consulta. Todo contraste que use una liga y temporada completada así se repite sin ella, y se publican los dos resultados.

**Cotejo y fuente de recambio.** Añadido en la versión 1.4, antes de ver ningún resultado. En los penaltis y las expulsiones, los recuentos de cada fuente se cotejan con los de las demás por liga y temporada (`analisis/002-cotejo-fuentes/`). En los penaltis se comparan los señalados si la otra fuente anota los fallados, y los goles de penalti si no. Una fuente falla en una liga y temporada si cuenta al menos un 10 % menos que otra de un proveedor distinto. Si falla la fuente principal, el dato de esa liga y temporada se toma de una fuente de recambio que no falle frente a ninguna de otro proveedor; si no la hay, esa liga y temporada sale de la medida. Según la fase 2, los cambios son estos, y la lista es cerrada:

- Penaltis de 2024/25, en las cinco ligas: de las estadísticas por equipo y partido de Sportmonks, en lugar de sus eventos.
- Penaltis de la Premier League 2008/09 y de la Bundesliga 2014/15: del European Soccer Database.
- Expulsiones de la Premier League 2025/26: del volcado abierto de Transfermarkt.

Todo contraste que use una liga y temporada con fuente de recambio se repite sin ella, y se publican los dos resultados. Los penaltis de La Liga 2023/24 siguen saliendo de los eventos, porque solo los contradicen las estadísticas del mismo proveedor; todo contraste que los use se repite con las estadísticas en su lugar. Cualquier otro cambio de fuente exige una desviación nueva.

**Enmienda de datos.** Si la fase 2 muestra que una medida no puede obtenerse para parte del periodo o de las ligas, el alcance se recorta a lo disponible. La enmienda se anota en `DESVIACIONES.md` antes del desvelado y solo puede recortar el alcance: no puede cambiar medidas, modelo ni contrastes.

## 5. Medidas

Todas por equipo y partido.

**Principales.**

- **Saldo de penaltis:** penaltis señalados a favor menos penaltis señalados en contra. Cuenta el penalti señalado, se convierta o no.
- **Saldo de expulsiones:** expulsiones del rival menos expulsiones propias. Cuenta la roja directa y la doble amarilla a un jugador sobre el campo.

**Secundarias,** donde existan los datos:

- Amarillas por falta cometida, propias frente a las del rival. El recuento es el de amarillas del equipo en el partido, y su modelo lleva como exposición las faltas que cometió ese equipo. El saldo es la anomalía de las amarillas del rival menos la de las propias: es positivo si al rival le muestran más amarillas por falta de lo esperable que al club. Un equipo sin faltas anotadas en un partido no entra en esta medida.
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
- Añadir el xG de ambos equipos, desde 2014/15, solo si se localiza una fuente autorizada. Hoy no la hay.
- Ajustar el modelo sin los partidos del club contrastado.

## 7. Comparables y placebos

**Estadístico.** La anomalía tipificada del saldo, para el club y el periodo contrastados: la suma de las anomalías del saldo en sus partidos, dividida por la raíz cuadrada de la suma de sus varianzas esperadas. La varianza esperada de la anomalía de un saldo en un partido es la suma de las varianzas de sus dos recuentos según el modelo de la sección 6, tomados como independientes: lo esperado, con Poisson; lo esperado más la sobredispersión por su cuadrado, con la binomial negativa. En una medida sin saldo es la de su recuento. Desde la versión 1.5, antes de ver ningún resultado por equipo ni por árbitro: hasta la 1.4 el estadístico era la anomalía media por partido, y la comprobación de la fase 3 mostró que, con comparables de ligas y temporadas con más o menos sucesos que las del club, el contraste no rechazaba el 5 % de las veces sin ningún efecto (`analisis/005-potencia-real/`).

**Club-temporadas comparables.** Las de cualquier club de las cinco ligas, salvo el contrastado, cuyo dominio esté a menos de 0,5 desviaciones típicas del dominio medio del club contrastado en su periodo. La desviación típica es la del dominio de todas las club-temporadas. Si hay menos de 100 comparables, la banda se ensancha en pasos de 0,1 hasta alcanzarlas.

**Hipótesis A y B.** Se extraen 10.000 conjuntos de club-temporadas comparables, sin reemplazo, del mismo tamaño que el periodo: en A, 13 para el saldo de expulsiones y 12 para el de penaltis; en B, 8. La semilla es 2026. El valor p bilateral es la proporción de conjuntos con un estadístico tan extremo o más que el observado, en valor absoluto, sumando uno al numerador y al denominador. El estadístico de cada conjunto se calcula igual, con todos los partidos de sus club-temporadas.

**Salvaguarda de dependencia.** Las temporadas de un mismo club se parecen entre sí, y eso hace optimista el valor p anterior. Por eso:

- Se publica siempre el puesto del club contrastado entre los clubes comparables, tomando el estadístico de cada club con sus club-temporadas comparables.
- Se calcula la correlación intraclase de las anomalías tipificadas de temporada dentro de cada club. Si supera 0,2, la conclusión se toma del puesto entre clubes y el valor p por club-temporadas se presenta como optimista.

**Hipótesis C.** Con los partidos del FC Barcelona en La Liga desde 2018/19:

- Cada partido se clasifica por su árbitro de campo: veterano, si debutó en Primera antes del 1 de julio de 2018, o nuevo.
- El estadístico es la diferencia de la anomalía media entre los dos grupos.
- El valor p bilateral sale de permutar 10.000 veces las etiquetas de veterano y nuevo entre los partidos de una misma temporada, con semilla 2026.
- Se publica, como dato descriptivo, la misma diferencia para cada club de La Liga con al menos 30 partidos en cada grupo.
- Si se localiza una fuente completa del árbitro de VAR de cada partido, el contraste se repite con esa clasificación y se presenta como exploratorio.

**Tamaño del efecto.** Cada contraste se acompaña del efecto, que es la anomalía media por partido del saldo, y de su intervalo de confianza del 95 %, por remuestreo de las temporadas del club, 10.000 veces.

## 8. Barrido ciego

Exploratorio. Sirve de contexto y como fuente de hallazgos que habrá que confirmar.

- **Rejilla:** todo club de las cinco ligas, cada medida principal y secundaria, y toda ventana de 1, 3 y 5 temporadas consecutivas.
- **Método:** el de la sección 7 para cada celda, con sus propios comparables.
- **Corrección:** Benjamini-Hochberg con q = 0,05 sobre la rejilla completa.
- **Calibración:** se simulan 1.000 conjuntos de datos a partir del modelo, sin ningún efecto, y se cuenta cuántas celdas superarían el umbral por azar. Ese número se publica junto a los hallazgos.

Ningún hallazgo del barrido se presenta como confirmación.

## 9. Árbitros

Exploratorio, y condicionado a que la fase 2 encuentre una fuente del árbitro de cada partido.

**Alcance.** En la Premier League el análisis de árbitros empieza en 2009/10. Antes solo da el árbitro una fuente, que escribe a un mismo árbitro de varias formas, y no hay una segunda con la que casar esos nombres por los partidos que dirigieron.

**Test colectivo.** Para cada liga, con las dos medidas principales y, donde existan las faltas por partido, con las amarillas por falta: ¿varía el trato a un mismo equipo entre árbitros más de lo que produce el azar?

- Estadístico: la dispersión de la anomalía media de cada pareja de árbitro y equipo con al menos 5 partidos, respecto a la media del equipo.
- Valor p: permutando 10.000 veces los árbitros entre los partidos de un mismo equipo y temporada.
- Corrección de Benjamini-Hochberg entre ligas y medidas.

**Análisis individual.** Para cada pareja de árbitro y equipo con al menos 10 partidos, en las cinco ligas:

- Medidas: las dos principales y, donde existan las faltas por partido, las amarillas por falta.
- Efecto estimado con contracción hacia cero según el tamaño de la muestra.
- Valor p por la misma permutación, repetida 1.000.000 de veces y con la misma semilla.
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

- La versión 1.0 se selló en la rama `master` con la etiqueta `protocolo-v1.0`. La versión 1.1 se sella con la etiqueta `protocolo-v1.1`. La versión 1.2 se sella con la etiqueta `protocolo-v1.2`. La versión 1.3 se sella con la etiqueta `protocolo-v1.3`. La versión 1.4 se sella con la etiqueta `protocolo-v1.4`. La versión 1.5 se sella con la etiqueta `protocolo-v1.5`. La versión 1.6 se sella con la etiqueta `protocolo-v1.6`. La versión 1.7 se sella con la etiqueta `protocolo-v1.7`. Las versiones anteriores siguen en el historial del repositorio.
- `PROTOCOLO.sha256` guarda la huella de cada versión vigente.
- Todo cambio posterior se anota antes en `DESVIACIONES.md`, con fecha, motivo y si se decidió antes o después de ver resultados.
- Una prueba automática comprueba que la huella del protocolo coincide con la última registrada y que cada cambio tiene su anotación.
- Un cambio decidido después de ver resultados convierte en exploratorio el contraste al que afecta.

## 14. Control europeo

Añadido en la versión 1.1, antes de ver ningún resultado. Es un contraste secundario: no forma parte de los seis primarios ni entra en su corrección, y nunca se presenta en su lugar.

**Pregunta.** ¿Difiere el trato arbitral que recibe un club en su liga del que recibe en las competiciones europeas, donde los árbitros no dependen del comité de su país? El club sirve de control de sí mismo: lo que se deba a su forma de jugar debería aparecer en las dos competiciones.

**Datos.** Partidos de la Liga de Campeones, la Liga Europa, antes Copa de la UEFA, y la Liga Conferencia, desde la fase de grupos o de liga hasta la final. Quedan fuera las rondas previas y la Supercopa de Europa. La fuente es la de los penaltis de liga, con los mismos criterios de la fase 2: una competición y temporada entra solo si el 98 % de sus partidos trae el dato y la fuente anota los penaltis fallados. En Europa las expulsiones salen de esa misma fuente, porque la de liga no cubre estas competiciones. Si no hay datos suficientes, el control no se hace y se dice. Desde la versión 1.4: en estas competiciones no hay una segunda fuente de otro proveedor, así que no se cambia de fuente. Una temporada en la que los eventos de la fuente fallan el cotejo de una medida en tres o más de las cinco ligas, según la sección 4, sale de esa medida en las tres competiciones: las expulsiones de 2017/18 y los penaltis de 2024/25.

**Datos de las amarillas por falta.** Añadido en la versión 1.2, antes de ver ningún resultado. Las amarillas salen de los eventos de la fuente; las faltas, de sus estadísticas de equipo por partido. Una competición y temporada entra en esta medida solo si el 98 % de sus partidos trae las faltas de los dos equipos y la media está entre 15 y 40 faltas por partido. Según la fase 2, eso deja la Liga de Campeones en 2013/14, 2014/15 y desde 2016/17, la Liga Europa desde 2017/18 y la Liga Conferencia desde 2021/22. Por eso el periodo A de esta medida va de 2013/14 a 2017/18, y la anomalía de liga se calcula con esas mismas temporadas. El periodo B es el de la sección 3.

**Medidas.** Las dos principales de la sección 5 y, desde la versión 1.2, una secundaria: las amarillas por falta cometida, con la definición de esa sección.

**Modelo de lo esperable en Europa.** Para cada recuento, un modelo de conteo de la misma familia que el de la sección 6, ajustado con todos los partidos europeos del ámbito, de cualquier club.

- **Variables:** competición y temporada como efecto fijo conjunto; fase de grupos o de liga frente a eliminatorias; local, visitante o campo neutral; Elo europeo del equipo y del rival antes del partido.
- **Elo europeo:** calculado solo con los resultados de esos partidos, con los parámetros de la sección 6: valor inicial 1500, K = 20 y ventaja local de 60 puntos, que no se aplica en campo neutral. Arranca en la primera temporada que dé la fuente. Un club entra con 1500 en su primer partido.
- **Limitación:** un club juega en Europa pocos partidos por temporada, así que este Elo mide su nivel peor que el de liga.

**Estadístico.** La diferencia tipificada, para un club y un periodo: la anomalía media por partido del saldo en su liga, que es la del análisis principal, menos la anomalía media por partido del saldo en Europa, dividida por la desviación típica esperada de esa diferencia. La varianza esperada de la diferencia es la suma de las de sus dos medias; la de cada media es la suma de las varianzas esperadas de las anomalías del saldo en sus partidos, con la definición de la sección 7 y el modelo de su lado, dividida por el cuadrado del número de partidos. Desde la versión 1.6, antes de ver ningún resultado por equipo ni por árbitro: hasta la 1.5 el estadístico era la diferencia sin tipificar, y la comprobación de la fase 3 mostró que la varianza esperada de la diferencia de un club va de la mitad a más del doble de la de sus comparables, según cuántos partidos europeos tenga (`analisis/005-potencia-real/`).

**Contraste.**

- Club contrastado: FC Barcelona. Periodos: A y B, con el inicio que cada medida tiene en la sección 3.
- Comparables: los clubes de las cinco ligas, salvo el contrastado, con al menos 30 partidos europeos del ámbito en el periodo. En las amarillas por falta cuentan solo los partidos de las temporadas que entran en esa medida.
- El valor p bilateral es la proporción de comparables con una diferencia tipificada tan extrema o más que la observada, en valor absoluto, sumando uno al numerador y al denominador. Se publica el puesto del club entre los comparables, por su diferencia tipificada.
- Si hay menos de 20 comparables, la diferencia se publica como dato descriptivo, sin valor p.
- Cada contraste se acompaña del efecto, que es la diferencia por partido, sin tipificar, y de su intervalo de confianza del 95 %, por remuestreo de las temporadas del club, 10.000 veces, con semilla 2026.
- Como robustez, nunca como sustituto, se publican el valor p con la diferencia sin tipificar y la dispersión de las diferencias tipificadas de los comparables, que es la media de sus cuadrados.
- Son seis contrastes, tres medidas por dos periodos, corregidos entre sí con Benjamini-Hochberg, q = 0,05. Un contraste que quede como dato descriptivo, sin valor p, no entra en la corrección.
- Se publica, como dato descriptivo, la misma diferencia para cada club comparable.

**Robustez,** nunca como sustituto: sin el Elo europeo en el modelo; y solo con los partidos de la fase de grupos o de liga, donde el rival no depende de lo lejos que llegue el club. En las amarillas por falta, además, tomando también en la liga las amarillas y las faltas de la fuente europea, en las temporadas en que cumple los criterios, porque en la liga la fuente principal es otra.

**Qué puede detectarse.** Poco. Según `analisis/000-potencia-simulada/`, con 100 a 150 partidos solo se detectarían aumentos de entre +52 % y +145 % sobre lo esperado. La tabla se recalcula con los partidos y las tasas reales antes del desvelado. Para las amarillas por falta no se da cifra previa. En el periodo A es probable que no haya 20 comparables, y entonces queda como dato descriptivo. Un resultado nulo no indica que no haya diferencia.

**Cómo se leerá.** Una diferencia entre liga y Europa no indica causa ni intención. Puede deberse a criterios arbitrales distintos, al tipo de rival o a la forma de competir en las eliminatorias. Se publica salga como salga, junto a los contrastes primarios.
