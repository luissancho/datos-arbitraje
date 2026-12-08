# CLAUDE.md

Investigación estadística sobre arbitraje en las cinco grandes ligas europeas, con el caso Negreira como motivo. Aquí el método vale más que cualquier resultado. Este fichero es la versión que manda: si las instrucciones de otra herramienta dicen otra cosa, vale lo que pone aquí.

## Estado

- **Fase actual:** 0 (configuración). Protocolo sin sellar.
- **Plan vigente:** `docs/planes/plan-01.md`. Tarea 5 hecha (`docs/hechos-verificados.md`), con comprobaciones pendientes anotadas al final del documento. Tarea 6 hecha (`analisis/000-potencia-simulada/`). Tarea 7: borrador completo en `PROTOCOLO.md`; falta la aprobación de Luis. Tarea 8 pendiente.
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
| A. Época | El FC Barcelona no recibió en Liga un trato arbitral distinto del esperable para un equipo de su nivel y estilo | 2001/02–2017/18 |
| B. Persistencia | Lo mismo, después de los pagos | 2018/19–2025/26 |
| C. Mecanismo | Tras 2018, el trato no difiere entre partidos con árbitros en activo antes de 2018 (campo o VAR) y partidos con árbitros llegados después | 2018/19–2025/26 |

Contraste bilateral, α = 0,05. Solo liga; fuera copas, competiciones europeas y la temporada en curso.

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
PROTOCOLO.md      prerregistro; sellado con la etiqueta protocolo-v1.0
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
```

## Convenciones

- Textos y mensajes de commit en español.
- Identificadores de código en español sin tildes.
- Python ≥ 3.11, DuckDB y Parquet para los datos.
- Primero la prueba que falla, después el código.
- Código bajo MIT, textos bajo CC BY 4.0.
