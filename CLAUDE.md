# CLAUDE.md

Investigación estadística sobre arbitraje en las cinco grandes ligas europeas, con el caso Negreira como motivo. Aquí el método vale más que cualquier resultado. Este fichero es la versión que manda: si las instrucciones de otra herramienta dicen otra cosa, vale lo que pone aquí.

## Estado

- **Fase actual:** 3 (modelo, placebos y potencia, a ciegas), cerrada el 10 de diciembre de 2026 con el plan 3; la fase 4 no ha empezado. Protocolo v1.5 sellado en local el 10 de diciembre de 2026 (Desviación 5, que Luis aprobó ese día: el estadístico de los contrastes A y B pasa a ser la anomalía tipificada, la suma de las anomalías entre la raíz de la suma de sus varianzas esperadas; el efecto se sigue dando por partido); falta que Luis lo publique y ponga la etiqueta `protocolo-v1.5`. El protocolo v1.4 se selló el 10 de diciembre de 2026 (Desviación 4: regla de cotejo entre fuentes y fuentes de recambio); Luis lo publicó ese día en `dev` y en `master` (commit `7312682`, fusión #4), con la etiqueta `protocolo-v1.4`, y se comprobó contra GitHub a las 12:38. La v1.3 es del 9 de diciembre (Desviación 3: el análisis de árbitros de la Premier empieza en 2009/10); Luis la publicó ese día en `dev` y `master` (commit `d2805d2`) y la etiqueta `protocolo-v1.3` se subió el 10 de diciembre a las 08:49, con su visto bueno. La v1.2, del mismo día, es la Desviación 2 (amarillas por falta en el control europeo). La versión 1.0, del día 8, lleva la etiqueta `protocolo-v1.0`; la 1.1, del día 9 (Desviación 1), la etiqueta `protocolo-v1.1`. Las cinco versiones están en GitHub con su etiqueta; la `protocolo-v1.2` se subió el 9 de diciembre a las 14:35.
- **Plan vigente:** ninguno en ejecución. Los planes 2, 2b y 3 están completos; el de la fase 4 está por escribir. El plan 1 está completo salvo el hilo de las reglas, que publica Luis.
- **Plan 2, a 9 de diciembre:** tareas 1 a 7 completas. Hay datos en bruto en el Mac de Luis (football-data.co.uk, Sportmonks, API-Football, el volcado de Transfermarkt y dos conjuntos de Kaggle), todos anotados en el manifiesto, y tablas cegadas solo de football-data.co.uk. El informe de viabilidad de la tarea 8 está en `analisis/001-viabilidad-fuentes/README.md`.
- **Decisiones de Luis ya tomadas:** lanzó él la descarga de football-data.co.uk; aceptó los volcados de terceros; contrató Sportmonks; y recorta el periodo A a lo disponible (desde 2005/06) en lugar de esperar a los permisos; y añade un control con las competiciones europeas. Las dos cosas están en el protocolo v1.1, que Luis aprobó el 9 de diciembre.
- **Puerta de la tarea 8, pasada el 9 de diciembre:** Luis confirmó las fuentes principales y completó a mano, en `datos/correcciones.csv`, los ocho partidos que faltaban de la Premier 2020/21.
- **Plan 2b, a 10 de diciembre:** tareas 9a a 9f hechas: el plan 2b está completo. `datos/intermedio/sportmonks_europa/` lleva las tres competiciones europeas desde la fase de grupos (8.107 partidos y 50.032 recuentos), cifradas en `datos/ciego/partidos_europa.parquet` y `recuentos_europa.parquet` con los mismos códigos de equipo que la liga. `datos/intermedio/consolidado/` reúne las cinco ligas (59.079 partidos, 33.996 con árbitro) y `datos/ciego/` lo lleva cifrado, ya con el árbitro y con los penaltis de Sportmonks: 484.781 recuentos. **Los penaltis de La Liga 2024/25 están en cuarentena** por decisión de Luis del 10 de diciembre: entran tal cual en lo consolidado y nada los usa hasta que el cotejo de la tarea 10 les aplique una regla general y a ciegas, la misma para todas las ligas y temporadas. Los eventos de Sportmonks dan 78 goles de penalti y 26 fallados; su estadística, 130 penaltis; el volcado de Transfermarkt, 106 goles; la segunda descarga, del 10 de diciembre, no cambia nada (`sportmonks temporadas --de-nuevo`).
- **Tarea 10 (cotejo), a 10 de diciembre:** hecho (`arbitraje.cotejo`, `analisis/002-cotejo-fuentes/`). Luis aprobó la regla del 10 %: en penaltis y expulsiones falla la fuente que cuenta al menos un 10 % menos que la otra en una liga y temporada. Fallan los penaltis de Sportmonks en la Premier 2008/09, la Bundesliga 2014/15 y las cinco ligas en 2024/25, y las expulsiones de football-data.co.uk en la Premier 2025/26. A Sportmonks le faltan además expulsiones en 2017/18 en las cinco ligas, lo que toca al control europeo. Desde la versión 1.4 del protocolo una fuente solo falla frente a otra de un proveedor distinto (`otro_proveedor` en `no_aptas.csv`).
- **Tarea 12 (tasas base), a 10 de diciembre:** hecha (`analisis/003-tasas-base/`). La capa ciega está al día.
- **Fuentes de recambio, a 10 de diciembre:** las estadísticas por equipo de Sportmonks (`sportmonks ingerir_estadisticas`) y el European Soccer Database (`kaggle_esd ingerir`) están en el esquema común y cotejados. Hay una fuente que pasa el cotejo para casi todo lo que falla: las estadísticas para los penaltis de 2024/25, el European Soccer Database para los de la Premier 2008/09 y la Bundesliga 2014/15, y el volcado para las expulsiones de la Premier 2025/26. Los penaltis de La Liga 2023/24 (107 en los eventos, 123 en las estadísticas) siguen saliendo de los eventos.
- **Tarea 11, hecha el 10 de diciembre como Desviación 4 (protocolo v1.4),** que Luis aprobó a las 12:17: `consolidar` toma de su fuente de recambio las ocho ligas y temporadas de `consolidar.RECAMBIOS` (lista cerrada); lo consolidado y `datos/ciego/` están rehechos (484.781 recuentos) y las tasas base, recalculadas. Todo contraste que use una liga y temporada con recambio se repite sin ella; el de los penaltis de La Liga 2023/24, con las estadísticas. En el control europeo salen de su medida las expulsiones de 2017/18 y los penaltis de 2024/25.
- **Plan 3 (`docs/planes/plan-03.md`), aprobado por Luis el 10 de diciembre y completo,** con sus doce precisiones (lo que el protocolo deja a quien construye; ninguna lo cambia) y su alcance: Elo, modelo, anomalías, placebos de A y B, hipótesis C, control europeo y potencia. Fuera del plan: barrido, árbitros y la robustez europea con la misma fuente en los dos lados. Tiene dos puertas de Luis: antes de ejecutar sobre `datos/ciego` y antes de la potencia.
- **Plan 3, parte I, hecha el 10 de diciembre:** tareas 1 a 11, solo con datos sintéticos. Módulos nuevos: `agregados` (guardia de salida), `elo`, `tabla`, `variantes`, `modelo`, `placebos`, `mecanismo`, `europa` y `potencia_real`; `consolidar` y `ciego` ya saben llevar los recuentos alternativos (penaltis de La Liga 2023/24 de las estadísticas). Nada se ha ejecutado sobre `datos/ciego`.
- **Revisión independiente de la capa ciega, 10 de diciembre:** un revisor aparte repasó los adaptadores, `casar_por_resultados`, `consolidar`, `cotejo` y `ciego`. Veredicto: con arreglos. **Arreglado el hallazgo 2, con su prueba y con los documentos que dio Luis:** dos partidos que la fuente da por terminados se resolvieron en los despachos, uno de la Ligue 1 2016/17, suspendido en el descanso, y uno de la Serie A 2012/13, que no empezó. Están en `datos/despachos.csv` por su identificador de Sportmonks (`correcciones.cargar_despachos`); el adaptador les da el estado `despachos` y ningún recuento (`sportmonks.leer`), y `consolidar` lo propaga. Rehechos lo intermedio de Sportmonks, lo consolidado, `datos/ciego`, el cotejo y las tasas base: dos partidos cambian de estado y dejan de entrar en el Elo, salen dos filas de penaltis, las dos con cero (484.779 recuentos), y fallan las mismas ligas y temporadas. Los documentos son de prensa y acreditan la suspensión, no la resolución. Además, `recuentos_europa` sigue llevando las expulsiones de 2017/18 y los penaltis de 2024/25, que la v1.4 saca de la medida: el modelo tiene que excluirlas. **Arreglados con su prueba, por orden de Luis, los hallazgos 1 y 3:** en los eventos de Sportmonks, un penalti anotado dos veces en el mismo minuto, o fallado y seguido de un gol de penalti del mismo equipo a dos minutos o menos, cuenta una vez (`sportmonks._penaltis`), y un jugador expulsado cuenta una vez por partido (`sportmonks._expulsiones`). Rehechos lo intermedio de Sportmonks, lo consolidado, `datos/ciego`, el cotejo y las tasas base: en la capa ciega bajan 28 penaltis de liga (de 2010/11 a 2023/24) y, en Europa, 8 expulsiones y 2 penaltis; ni partidos ni filas cambian, y fallan las mismas ligas y temporadas. De los 28 penaltis, 21 coinciden ahora con la segunda fuente, 5 coincidían antes y 2 en ningún caso. La tarea 13 del plan 3 hay que repetirla sobre esta capa. **Arreglado el hallazgo 4, con su prueba y con la variante que eligió Luis:** una tarjeta de banquillo sin jugador no cuenta (`sportmonks._suyos`); la que no es de banquillo sí, porque quitarlas todas dejaba las amarillas de liga de 2024/25 por debajo de las de football-data.co.uk (`analisis/002-cotejo-fuentes/amarillas_sin_jugador.csv`). En `recuentos_europa` bajan 64 amarillas en 2024/25 y 33 en 2025/26; lo demás de la capa ciega no cambia. **Arreglados en el código, con su prueba (hallazgos 5 a 8):** el gol tras el rechace de un penalti ya no cuenta como gol de penalti en el volcado; `leer_estadisticas` no da ceros de una medida que la liga y temporada no trae; `casar_por_resultados` no vota si dos partidos de la fuente reclaman el mismo de la referencia; y `correcciones.validar` rechaza lo que ningún adaptador aplica. Regenerados ese día lo intermedio del volcado y de las estadísticas, `volcado_temporadas.csv` y las tablas del análisis 002: fallan las mismas ligas y temporadas, y lo consolidado y `datos/ciego` no cambian. **`matriz.csv` regenerado el 10 de diciembre, con dos arreglos con su prueba que aprobó Luis:** la matriz mide cada fuente del esquema común contra el calendario de la liga, menos los partidos que la fuente da por no jugados (`viabilidad.del_calendario`), y no contra los partidos que trae; y `sportmonks_estadisticas` y `sportmonks_europa` cuentan como tablas de la fuente Sportmonks (`viabilidad.fuente_de`). Son 4.054 filas: las 2.685 de antes, de las que solo cambian 14 de Sportmonks por los dos partidos de los despachos, sin que ninguna cambie de apta, y 1.369 de tablas ingeridas después. La Serie A 2011/12 del European Soccer Database sigue sin ser apta (358 partidos de 380). El resumen del análisis 001 gana cien líneas y no cambia ninguna; `tasas.csv` y `excluidos.csv` no cambian.
- **Plan 3, parte II, hecha el 10 de diciembre:** Luis pasó la puerta 1. Las tareas 12 y 13 se repitieron sobre la capa ciega rehecha por la revisión (484.779 recuentos, no los 484.781 que espera el plan): `consolidar` y `ciego` reproducen las huellas que constaban y `tasas.py` no cambia `tasas.csv` (commit `a1221c1`). El análisis 004 (`analisis/004-elo-y-modelo/`: `ajuste.py`, `resumen.py` y README) está hecho, solo con agregados; lo que va por club queda en `datos/modelo/`, fuera de git. Lo que no cuadra: el modelo no acierta los recuentos de expulsiones, faltas y amarillas de los partidos muy desiguales (en expulsiones de liga, 11 de 20 celdas de campo y decil de Elo fuera de dos desviaciones). En el saldo, que es lo que usa el contraste, se compensa en penaltis, expulsiones y amarillas por falta (ninguna celda fuera) y no en faltas (6 de 20). La media del Elo baja hasta 1434,53 en la Serie A y la binomial negativa no convergía en 5 de los 31 ajustes, donde quedaba Poisson (era un fallo numérico, arreglado en la revisión final). Cambiar el modelo sería una desviación.
- **Plan 3, parte III, hecha el 10 de diciembre:** Luis pasó la puerta 2. La primera ejecución de `analisis/005-potencia-real/potencia.py` dejó cinco tasas de rechazos sin efecto fuera del margen de 0,02 a 0,10 que pedía el plan, entre ellas 0,1007 en expulsiones de la hipótesis A. La causa (`causa.py` y `causa.csv`, exploratorio y a ciegas) es la escala: el estadístico era la anomalía media por partido, los comparables salen de todas las ligas, y la varianza esperada del estadístico de un club de La Liga era entre 1,42 y 1,60 veces la de un conjunto típico de sus comparables. De ahí la Desviación 5. Con el estadístico tipificado (`modelo.varianza_del_saldo`, `placebos.tipificado`, `potencia_real.potencia`) se repitieron las tareas 13 y 14: los agregados del análisis 004 no cambian y, en los seis contrastes primarios, la tasa sin efecto queda entre 0,0432 y 0,0513. **Quedan por debajo del margen** las faltas de A y de B (0,0007 y 0,0005: la varianza de sus anomalías de temporada es 3,495 veces la que espera el modelo) y las amarillas por falta del control europeo (0 en A, que solo tiene 9 clubes y queda como descriptivo, y 0,0174 en B). **Efecto detectable 8 de cada 10 veces** (`potencia.csv`; la razón por la que se multiplica el recuento que favorece al club): en A, de 1,40 a 1,55 en penaltis y de 1,40 a 1,50 en expulsiones; en B, de 1,45 a 1,65 y de 1,65 a 1,75; en C, de 2,05 a 2,50 y de 2,60 a 2,80; en el control europeo, de 1,90 en adelante, y algún club no llega ni con 3. Un resultado nulo en C o en el control europeo dice muy poco. Ninguna correlación intraclase supera 0,2 (la mayor, 0,1896 en faltas). El control europeo conserva el estadístico por partido y no se ha comprobado su escala. Todo está en el README del análisis 005, cuya tabla sustituye a la del análisis 000 para leer la fase 4.
- **Revisión final del plan 3, 10 de diciembre:** un revisor aparte repasó todo el plan contra el protocolo v1.5. Veredicto: con arreglos, ningún hallazgo crítico; el estadístico tipificado, los contrastes, la hipótesis C y el control europeo hacen lo que dice el protocolo. **Arreglado con su prueba:** (1) la binomial negativa no convergía por el criterio de parada y porque la verosimilitud perdía precisión con la dispersión cerca de cero; ahora la alternancia para por la verosimilitud y, si la dispersión cae en su límite inferior, el ajuste es el de Poisson (`modelo._binomial_negativa`). Repetidos `ajuste.py`, `resumen.py`, `potencia.py` y `causa.py`: convergen los 31 ajustes, no cambia ninguna familia ni ningún coeficiente y las tablas del análisis 005 salen idénticas; (2) un estadístico no finito detiene el contraste (`placebos.valor_p`, `placebos.puesto`, `europa.contraste`) en vez de dar el valor p mínimo; (3) un partido jugado sin goles detiene el Elo en vez de contar como victoria visitante. **Corregida la lectura del control europeo** en el README 005: con 35 comparables solo rechaza si el club es el más extremo de 36, así que sin efecto debería rechazar una vez de cada 36, y los penaltis del periodo B (0,0693) y las expulsiones del A (0,058) rechazan de más. **Pendiente de Luis:** si el control europeo se tipifica también; sería la Desviación 6 y solo cabe antes del desvelado. **Para el plan de la fase 4:** `modelo.saldos` lleva `alfa=0.0` por defecto y hay que pasarle el del ajuste; los periodos del control europeo y la robustez «solo fase de grupos» viven solo en los scripts; el protocolo no dice sobre qué conjunto se calcula la correlación intraclase (el código usa los comparables de cada contraste); la guardia `agregados` deja pasar un código pegado con guion bajo; `calibracion.csv` lleva celdas europeas de campo neutral con 5 a 21 filas.
- **Siguiente:** Luis decide si hay Desviación 6 para el control europeo y publica la v1.5 (push de `dev`, fusión en `master` y etiqueta `protocolo-v1.5`). Después, con plan propio, la fase 4: congelar el código con la etiqueta `metodo-v1.0`, el desvelado y los contrastes A, B y C. Siguen sin hacer, fuera del plan 3, el barrido, los árbitros y la robustez europea con la misma fuente en los dos lados. La fase 2 y la fase 3 están cerradas.
- **Diseño aprobado:** `docs/diseno.md`, versión 2.
- **Git:** remoto público en `github.com/luissancho/datos-arbitraje`. Ramas: `master` (por defecto) y `dev`. Se trabaja en `dev`.

Actualiza esta sección al cerrar cada sesión de trabajo.

## Las diez reglas

1. **Lee antes de actuar.** Esta sección de estado y `PROTOCOLO.md`. Hasta que exista `PROTOCOLO.md` sellado, manda `docs/diseno.md`.
2. **Clasifica cada petición:** confirmatoria (está en el protocolo), exploratoria o fuera de protocolo. Lo que quede fuera se anota en `DESVIACIONES.md` antes de ejecutarse.
3. **A ciegas hasta la fase 4.** Equipos y árbitros solo con códigos anónimos. No calcules ni muestres resultados del Barcelona ni de ningún árbitro con nombre antes del desvelado. Si Luis lo pide antes, recuérdale la regla y ofrece la versión a ciegas.
4. **Todo número sale de código versionado** en este repositorio. Nunca de cálculo mental ni de memoria.
5. **Toda cifra lleva** su denominador, sus comparables y su probabilidad corregida por comparaciones múltiples.
6. **No atribuir intención.** La lista de palabras vetadas está en `arbitraje.VOCABULARIO_VETADO`. La causa judicial sigue abierta y rige la presunción de inocencia. Una anomalía estadística no prueba corrupción.
7. **Lo incómodo, primero.** El trabajo nace de la sospecha de un trato favorable al Barcelona. Todo resultado que no la respalde, sea nulo, contrario o no concluyente, se dice lo primero y sin rodeos. Los nulos se publican igual que los positivos.
8. **Antes de publicar,** skill `auditoria-anomalia`. Para redactar el hilo, skill `hilo-arbitraje`.
9. **Fuentes.** No se sortean barreras contra robots ni condiciones de uso. Cada descarga se anota en `datos/manifest.csv` con fecha y huella. Los volcados en bruto de fuentes restrictivas no se suben.
10. **Nada sale sin permiso.** `git push`, etiquetas y publicaciones requieren el visto bueno expreso de Luis cada vez. Los tuits los publica él.

## Hipótesis

| | Hipótesis nula | Periodo |
|---|---|---|
| A. Época | El FC Barcelona no recibió en Liga un trato arbitral distinto del esperable para un equipo de su nivel y estilo | Expulsiones: 2005/06–2017/18. Penaltis: 2006/07–2017/18 |
| B. Persistencia | Lo mismo, después de los pagos | 2018/19–2025/26 |
| C. Mecanismo | Tras 2018, el trato no difiere entre partidos con árbitros en activo antes de 2018 (campo o VAR) y partidos con árbitros llegados después | 2018/19–2025/26 |

Contraste bilateral, α = 0,05. Solo liga; fuera las copas y la temporada en curso. Las competiciones europeas entran solo en el control secundario de la sección 14 del protocolo.

**Pregunta que motiva el trabajo:** si hubo anomalías favorables al Barcelona entre 2001 y 2018, y si desde 2018 queda algún sesgo medible, concentrado o no en los árbitros que ya estaban en Primera entonces. Es una pregunta que se contrasta, no un punto de partida.

## Fases

| Fase | Entregable | Se mira algún resultado con nombre |
|---|---|---|
| 0 | Configuración y andamiaje | No |
| 1 | Protocolo v1.0 sellado e hilo de "las reglas" | No |
| 2 | Viabilidad de fuentes, ingesta y validación cruzada, a ciegas | No |
| 3 | Modelo, placebos y potencia, a ciegas | No |
| 4 | Desvelado y contrastes A, B y C | Sí |
| 5 | Árbitros: test colectivo y después individuos con seudónimo | Sí |
| 6 | Barrido europeo y publicaciones | Sí |

## Estructura

```
PROTOCOLO.md      prerregistro; versión 1.5 (etiquetas protocolo-v1.0 a protocolo-v1.4; la de la v1.5 la pone Luis)
DESVIACIONES.md   cambios posteriores al sellado
RESULTADOS.md     tabla única; todos los contrastes, salgan como salgan
datos/            manifest.csv y tablas agregadas; datos/raw/ no se sube
src/arbitraje/    paquete Python
analisis/NNN-…/   una carpeta por análisis: pregunta, código, resultado, veredicto
publicaciones/    cada hilo con el commit que lo respalda
docs/             diseño y planes
tests/            pruebas; vigilan estructura, vocabulario y sellado
```

## Comandos

```bash
pip install -e ".[dev]"   # instalar
pytest -v                 # pruebas
ruff check .              # estilo

python -m arbitraje.fuentes.football_data descargar   # baja los CSV y los anota en el manifiesto
python -m arbitraje.fuentes.football_data nombres     # propone equivalencias para nombres nuevos
python -m arbitraje.fuentes.football_data ingerir     # normaliza y muestra el calendario
python -m arbitraje.consolidar   # reúne las fuentes en datos/intermedio/consolidado, con las de recambio de la v1.4; se detiene si un árbitro no tiene clave
python -m arbitraje.ciego         # ciega lo consolidado, ya con árbitro; exige la sal sellada
python -m arbitraje.fuentes.sportmonks europa   # competiciones europeas al esquema común, desde la fase de grupos
python -m arbitraje.ciego --europa               # las ciega, con los códigos de equipo de la liga
python -m arbitraje.fuentes.sportmonks ingerir_estadisticas   # penaltis y rojas de las estadísticas por equipo
python -m arbitraje.fuentes.kaggle_esd ingerir   # European Soccer Database al esquema común
python analisis/002-cotejo-fuentes/cotejo.py     # coteja las fuentes partido a partido y escribe sus tablas
python analisis/002-cotejo-fuentes/amarillas_sin_jugador.py   # amarillas de liga de Sportmonks frente a football-data.co.uk, con tres reglas para las tarjetas sin jugador
python analisis/003-tasas-base/tasas.py          # tasas por partido y temporadas que entran en cada medida
python analisis/004-elo-y-modelo/ajuste.py      # Elo y modelo sobre la capa ciega; solo agregados, lo demás a datos/modelo/
python analisis/004-elo-y-modelo/resumen.py     # comprobaciones del Elo, del modelo y de la calibración
python analisis/005-potencia-real/potencia.py   # potencia con el método real y falsos positivos; solo rangos entre clubes
python analisis/005-potencia-real/causa.py      # por qué se salen del margen algunas tasas de falsos positivos
```

## Convenciones

- Textos y mensajes de commit en español.
- Identificadores de código en español sin tildes.
- Python ≥ 3.11, DuckDB y Parquet para los datos.
- Primero la prueba que falla, después el código.
- Código bajo MIT, textos bajo CC BY 4.0.
