# Diseño del proyecto: anomalías arbitrales en las grandes ligas europeas

Fecha: 7 de diciembre de 2026 · Versión 2 · Estado: **aprobado por Luis el 7 de diciembre de 2026**

Este documento describe qué se va a construir y por qué. No es el protocolo prerregistrado: el protocolo es el primer entregable y se sella antes de calcular ningún resultado.

Las decisiones marcadas **(Luis)** las tomó él en la conversación. Las marcadas **(propuesta)** son mías y están abiertas a corrección.

**Cambios de la versión 2:** entran los árbitros como objeto de análisis, se añaden las hipótesis de persistencia tras 2018 y el nombre del repositorio es `datos-arbitraje`.

## 1. Intención

Investigar con datos públicos si el arbitraje en España durante el siglo XXI muestra anomalías estadísticas, con el caso Negreira como motivo, y situarlas en el contexto de las cinco grandes ligas europeas. Lo que no se explique por azar se publica en X, junto con lo que sí se explique. **(Luis)**

## 2. Hipótesis y postura del autor

Tres hipótesis nulas, las tres prerregistradas:

| | Hipótesis nula | Periodo |
|---|---|---|
| **A. Época** | El FC Barcelona no recibió en Liga un trato arbitral distinto del esperable para un equipo de su nivel y estilo | 2001/02–2017/18 |
| **B. Persistencia** | Lo mismo, después de los pagos | 2018/19–2025/26 |
| **C. Mecanismo** | Tras 2018, el trato al Barcelona no difiere entre los partidos con árbitros en activo antes de 2018 (campo o VAR) y los partidos con árbitros llegados después | 2018/19–2025/26 |

- **Expectativa declarada de Luis:** anomalías favorables al Barcelona en A; en B, un sesgo muy reducido pero todavía medible; en C, que ese resto se concentre en los árbitros de la época anterior. Se publica en el protocolo junto con su declaración de simpatías futbolísticas, que redacta él. **(Luis, la expectativa; propuesta, publicarla)**
- **Qué contradiría esa expectativa.** "Reducido pero presente" encaja con casi cualquier resultado, así que el protocolo fija de antemano qué la desmiente: un efecto en B compatible con cero y ninguna diferencia en C. **(propuesta)**
- **Contraste bilateral.** Se mide trato distinto en cualquier dirección. **(propuesta, a confirmar)**
- **Lo que un resultado significa.** Rechazar una hipótesis nula indica un trato distinto del esperable, no que los pagos lo causaran. No rechazarla no demuestra que no hubiera trato de favor: por eso se calcula antes qué tamaño de efecto es detectable.

## 3. Objetivos

1. Contraste confirmatorio prerregistrado de A, B y C.
2. Barrido ciego de todos los equipos de las cinco ligas, como contexto y como fuente de hallazgos exploratorios.
3. Análisis de árbitros: si alguno tiene un sesgo medible, que se conozca. **(Luis)**
4. Publicación en X de cada resultado con su código y sus datos a un clic.
5. Proyecto de Claude configurado para trabajar por sesiones cortas sin perder el hilo ni saltarse el método.

## 4. Fuera de alcance

- Juzgar jugadas concretas o revisar vídeo.
- Probar causalidad, intención o delito.
- Copas, competiciones europeas y la temporada en curso.

## 5. Lo que haría fracasar el proyecto aunque "funcione"

- Elegir ventanas, métricas o comparables después de ver los datos.
- Publicar un dato sin denominador, sin comparables o sin su probabilidad corregida.
- Callar un contraste prerregistrado porque sale nulo o en contra de lo esperado.
- Presentar una anomalía como prueba de corrupción.
- Atribuir intención a un árbitro a partir de una desviación estadística.

## 6. Condicionantes

| Dato | Fuente | Disponible desde |
|---|---|---|
| Faltas, tarjetas, rojas, tiros, córners por partido | football-data.co.uk | Premier 2000/01; Bundesliga 2000/01 (falta 2002/03); La Liga y Serie A 2005/06; Ligue 1 posterior a 2006/07, por precisar |
| Penaltis uno a uno | Transfermarkt | Selector hasta 1928; completitud antigua por verificar |
| Tiros con xG | Understat | 2014/15 |
| Árbitro del partido | football-data.co.uk (solo Premier); Transfermarkt para el resto | Transfermarkt lista los árbitros de La Liga al menos desde 2001/02 |
| Árbitro de VAR del partido | Sin fuente localizada | Por resolver |

- **Riesgo principal de datos.** Transfermarkt mostró una verificación humana a la tercera petición de prueba. Las barreras contra robots no se sortean. Árbitros y penaltis por partido dependen de encontrar una vía legítima: un volcado abierto, una API de pago modesto o recogida manual a ritmo lento. Es la primera tarea de la fase de ingesta y puede recortar el alcance.
- **Toques en área:** sin fuente abierta desde que FBref perdió los datos de Opta en enero de 2026. Se sustituyen por tiros y xG.
- **La Liga 2001–2005:** solo penaltis, expulsiones y resultados.
- **El "antes" no es neutro:** Negreira fue vicepresidente del CTA desde 1994.
- **El VAR llegó a La Liga en 2018/19,** justo al acabar los pagos. Antes y después de 2018 difieren en dos cosas a la vez; la hipótesis C esquiva el problema porque compara dentro de la era VAR.
- **Muestras por árbitro muy pequeñas.** Un árbitro pita a un mismo equipo unas dos veces por temporada. En una década son unos veinte partidos y un puñado de penaltis.
- **Situación judicial:** la causa sigue en instrucción. Toda publicación respeta la presunción de inocencia.
- **Fechas exactas de pagos y cargos:** se citan con fuente en el protocolo.

## 7. Enfoques considerados

**Diseño analítico**

| Enfoque | Ventaja | Coste | |
|---|---|---|---|
| Barrido ciego de todos los equipos | Sin sospechoso de partida | Muchos falsos positivos | |
| Contraste dirigido sobre el Barcelona | Más potencia | Parte de un sospechoso | |
| Ambos, con el contraste escrito primero | Potencia y contexto | Más trabajo | **Elegido (Luis)** |

**Dónde vive**

| Enfoque | Ventaja | Coste | |
|---|---|---|---|
| Repositorio público en GitHub como casa única | Todo verificable y fechado | Errores a la vista | **Elegido (Luis)** |
| Carpeta local y protocolo publicado aparte | Comodidad | Código y datos cerrados | |
| GitHub para código y Hugging Face para datos | Orden si crece | Dos sitios para pocos datos | |

**Publicación del protocolo:** público desde el primer día, antes de mirar los datos. **(Luis)**

**Árbitros**

| Enfoque | Ventaja | Coste | |
|---|---|---|---|
| Solo como variable de control, sin individuos | Sin riesgo para terceros | No responde a la pregunta de Luis | |
| Individuos con seudónimo primero y nombre después, con listón alto | Responde a la pregunta | El seudónimo no protege en un repositorio abierto | **Elegido (Luis), con las reglas de la sección 9** |
| Individuos con nombre desde el principio | Transparencia total | Señala a personas con muestras pequeñas | |

## 8. Diseño analítico (propuesta, se concreta en el protocolo)

**Medidas principales** (existen para todo el periodo):
- Saldo de penaltis por partido: a favor menos en contra.
- Saldo de expulsiones por partido: rojas del rival menos rojas propias.

**Medidas secundarias** (desde 2005/06):
- Tarjetas amarillas por falta cometida, propias frente a las del rival.
- Faltas señaladas a favor y en contra.
- Penaltis por volumen de ataque, con xG desde 2014/15.

**Modelo de lo esperable.** Un modelo de conteo por partido, ajustado con todos los equipos de las cinco ligas, estima cuántos penaltis y expulsiones corresponden a cada equipo según:
- liga y temporada,
- local o visitante,
- fuerza de ambos equipos,
- volumen de ataque, cuando existe el dato.

La anomalía es lo observado menos lo esperado.

**Fuerza del equipo.** Elo propio calculado con los resultados, reproducible y sin depender de terceros. Entre ligas no se compara fuerza absoluta sino dominio: la ventaja de Elo de un club sobre la media de su liga.

**Hipótesis A y B: contraste por placebos.** El exceso acumulado del Barcelona en cada periodo se compara con el mismo cálculo para todos los clubes de dominio parecido en ventanas de igual duración. El resultado se lee como una posición: "de N casos comparables, ocupa el puesto X". La comparación entre A y B mide cuánto cambia el efecto, con la salvedad del VAR.

**Hipótesis C: veteranos frente a nuevos.**
- Cada partido desde 2018/19 se clasifica según si su árbitro de campo, y su árbitro de VAR si hay dato, estaba ya en Primera antes de 2018.
- Se compara la anomalía del Barcelona entre ambos grupos de partidos.
- Esa diferencia se contrasta con la misma diferencia para el resto de clubes, porque los veteranos pitan partidos distintos de los nuevos.
- Limitación conocida: en los primeros años casi todos los árbitros eran veteranos, así que el contraste gana fuerza con las temporadas recientes.

**Árbitros, en dos pasos.**
1. **Colectivo:** ¿la variación entre árbitros en el trato a un mismo equipo supera la que produce el azar? No identifica a nadie y tiene mucha más potencia.
2. **Individual:** un modelo jerárquico estima el efecto de cada árbitro con cada equipo y encoge hacia cero los de muestra pequeña. Se aplica a todos los árbitros y todos los equipos, no solo al Barcelona.

**Barrido ciego.** Mismo modelo para todo equipo, medida y ventana de 1, 3 y 5 temporadas, fijadas de antemano. Se controla la tasa de falsos descubrimientos sobre la rejilla completa y se simula cuántas rachas extremas produce el azar solo.

**Potencia.** Antes de desvelar nombres se calcula qué sesgo mínimo sería detectable, por hipótesis y por árbitro.

**Regla de publicación de una anomalía exploratoria.** Debe superar, en este orden:
1. la corrección por comparaciones múltiples,
2. especificaciones alternativas del modelo,
3. la comprobación del dato contra una segunda fuente,
4. una revisión adversarial que intente tumbarla.

## 9. Salvaguardas

- **Análisis a ciegas:** equipos y árbitros con códigos anónimos hasta congelar método y umbrales. El desvelado queda registrado en un commit.
- **Tabla única de resultados:** todos los contrastes prerregistrados, salgan como salgan.
- **Registro de desviaciones:** cualquier cambio tras el sellado se anota con fecha y motivo.
- **Lista de lo ya visto:** las cifras que circulan en prensa se enumeran en el protocolo y no cuentan como hallazgo.
- **Confirmatorio y exploratorio nunca se mezclan** ni en la tabla ni en un hilo.

**Reglas para árbitros individuales (propuesta)**

- **El seudónimo no es anonimato.** Con el repositorio abierto, cualquiera identifica a un árbitro cruzando sus partidos. Todo texto sobre un árbitro con seudónimo se redacta como si llevara su nombre.
- **Listón para destacar a un árbitro:** mínimo de partidos fijado en el protocolo, corrección sobre todos los pares árbitro-equipo de las cinco ligas, y que el efecto se repita en las dos mitades de su carrera.
- **Vocabulario:** "desviación estadística en los partidos que dirigió", nunca "favoreció", "perjudicó" ni nada que atribuya intención.
- **Paso a nombre real:** solo si supera el listón, y tras ofrecerle réplica o, si no es localizable, a su comité.
- **Simetría:** se publican igual los árbitros cuya desviación va en contra del Barcelona o afecta a otros clubes.

## 10. Qué se construye

**Repositorio público `datos-arbitraje`, en la cuenta de GitHub de Luis.** Nombre elegido por Luis el 8 de diciembre de 2026.

```
PROTOCOLO.md      prerregistro, sellado con etiqueta git y tuit
DESVIACIONES.md   cambios posteriores al sellado
RESULTADOS.md     tabla única
datos/            manifiesto con fecha y huella de cada descarga; tablas agregadas
src/              ingesta, modelo, barrido, árbitros, gráficos
analisis/NNN-…/   una carpeta por análisis: pregunta, código, resultado, veredicto
publicaciones/    cada hilo con el commit que lo respalda
tests/
```

- Python con DuckDB y Parquet.
- Textos en español.
- Código bajo MIT y textos bajo CC BY 4.0.
- De las fuentes con condiciones restrictivas se publican scripts y agregados, no el volcado en bruto.

**Proyecto de Claude "Fútbol Datos"**

- **Instrucciones del proyecto:** reglas de neutralidad y de método que se aplican en cada conversación. Las redacto yo; las pega Luis en la configuración, porque no puedo escribirlas desde aquí.
- **Documentos:** este diseño, un `estado.md` con la fase actual y lo pendiente, y un catálogo de fuentes.
- **Tres skills:**
  - `analisis-arbitral`: ejecuta un análisis siguiendo el protocolo y lo anota en la tabla.
  - `auditoria-anomalia`: revisión adversarial obligatoria antes de publicar, con un apartado propio para árbitros.
  - `hilo-arbitraje`: convierte un resultado auditado en hilo, con lo que cada tuit debe llevar y las palabras que no puede usar; el tono lo pone la skill de estilo de Luis.

## 11. Fases

| Fase | Entregable | Se mira algún resultado del Barcelona o de un árbitro |
|---|---|---|
| 0 | Configuración del proyecto, repositorio vacío, este diseño | No |
| 1 | Protocolo v1.0 sellado e hilo de "las reglas" | No |
| 2 | Prueba de viabilidad de fuentes; ingesta y validación cruzada, a ciegas | No |
| 3 | Modelo, placebos y cálculo de potencia, a ciegas | No |
| 4 | Desvelado y contrastes A, B y C, publicados salga lo que salga | Sí |
| 5 | Árbitros: test colectivo y, después, individuos con seudónimo | Sí |
| 6 | Barrido europeo y publicaciones sucesivas | Sí |

Si la prueba de viabilidad de la fase 2 deja sin fuente a árbitros o penaltis en algún periodo, el protocolo se enmienda antes del desvelado y la enmienda se anota en el registro de desviaciones.

## 12. Queda a criterio de quien construya

- Especificación exacta del modelo de conteo y parámetros del Elo.
- Umbral numérico de "dominio parecido" y número de placebos.
- Mínimo de partidos por árbitro y forma del modelo jerárquico.
- Detalle de los scripts de descarga y ritmo de peticiones.
- Tabla de equivalencias de nombres de equipos y árbitros entre fuentes.

Todo ello se fija en el protocolo antes del sellado.
