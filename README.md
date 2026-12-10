# datos-arbitraje: anomalías estadísticas en el arbitraje de las cinco grandes ligas

> **Estado: protocolo v1.4 sellado el 10 de diciembre de 2026** (la versión 1.0 es del día 8 y las 1.1, 1.2 y 1.3, del día 9; lo que cambió está en [`DESVIACIONES.md`](DESVIACIONES.md)). Hay datos descargados y medidos por liga y temporada. Todavía no se ha calculado ningún resultado.

Investigación abierta sobre si el arbitraje en España durante el siglo XXI muestra anomalías estadísticas, con el caso Negreira como motivo, y cómo se comparan con las de la Premier League, la Bundesliga, la Serie A y la Ligue 1.

## Las reglas, antes de empezar

1. **El método se publica antes que los datos.** Hipótesis, medidas, modelo y umbrales quedan fijados en [`PROTOCOLO.md`](PROTOCOLO.md) y sellados con una etiqueta de git antes de calcular nada.
2. **Se publica todo.** Cada contraste prerregistrado aparece en [`RESULTADOS.md`](RESULTADOS.md), salga a favor, en contra o nulo.
3. **Los cambios dejan rastro.** Cualquier modificación del protocolo tras el sellado se anota en [`DESVIACIONES.md`](DESVIACIONES.md).
4. **Análisis a ciegas.** Equipos y árbitros se tratan con códigos anónimos hasta que el método está congelado.
5. **Una anomalía no es una prueba.** Un resultado estadístico indica un trato distinto del esperable. No demuestra intención, causa ni delito. La causa judicial sigue abierta y rige la presunción de inocencia.

## Sello del protocolo

| | |
|---|---|
| Versión | 1.4 |
| Etiqueta de git | `protocolo-v1.4` (las versiones anteriores llevan `protocolo-v1.0`, `protocolo-v1.1`, `protocolo-v1.2` y `protocolo-v1.3`) |
| Huella SHA-256 de `PROTOCOLO.md` | `1c7cd42adc7a9b04c9994274f749bad10aa4cce8683b306e600b9566498a1e5c` |
| Huella SHA-256 de la sal del análisis a ciegas | `d756c6a3f5bd5c7bfb8a17f5d2013196c9c32fbaef03acec112073caa29b3f3a` |

Para comprobarlo: `shasum -a 256 PROTOCOLO.md` debe dar la primera huella. La sal se publicará en el desvelado; su SHA-256, calculado sobre la cadena en UTF-8, debe dar la segunda.

## Qué se contrasta

| | Hipótesis nula | Periodo |
|---|---|---|
| **A. Época** | El FC Barcelona no recibió en Liga un trato arbitral distinto del esperable para un equipo de su nivel y estilo | Expulsiones: 2005/06–2017/18. Penaltis: 2006/07–2017/18 |
| **B. Persistencia** | Lo mismo, después de los pagos | 2018/19–2025/26 |
| **C. Mecanismo** | Tras 2018, el trato no difiere entre partidos con árbitros en activo antes de 2018 y partidos con árbitros llegados después | 2018/19–2025/26 |

Los pagos empezaron en 2001, pero ninguna fuente autorizada da esos datos de La Liga antes de 2005/06, así que los primeros años quedan sin analizar.

Además, un control secundario que compara el trato a cada club en su liga y en las competiciones europeas, un barrido de todos los equipos de las cinco ligas y un análisis de árbitros, estos dos exploratorios. El detalle está en [`PROTOCOLO.md`](PROTOCOLO.md); el diseño original, en [`docs/diseno.md`](docs/diseno.md).

## Estructura

```
PROTOCOLO.md      prerregistro
DESVIACIONES.md   cambios posteriores al sellado
RESULTADOS.md     tabla única de resultados
datos/            manifiesto de descargas y tablas agregadas
src/arbitraje/    código
analisis/         una carpeta por análisis
publicaciones/    cada hilo, con el commit que lo respalda
docs/             diseño y planes
tests/            pruebas automáticas
```

## Ejecutar las pruebas

```bash
pip install -e ".[dev]"
pytest -v
```

## Licencias

Código bajo [MIT](LICENSE). Textos, tablas y gráficos bajo [CC BY 4.0](LICENSE-textos). Los datos de terceros conservan las condiciones de su fuente.
