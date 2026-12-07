# datos-arbitraje: anomalías estadísticas en el arbitraje de las cinco grandes ligas

> **Estado: fase 0.** El protocolo no está sellado y todavía no se ha calculado ni mirado ningún resultado.

Investigación abierta sobre si el arbitraje en España durante el siglo XXI muestra anomalías estadísticas, con el caso Negreira como motivo, y cómo se comparan con las de la Premier League, la Bundesliga, la Serie A y la Ligue 1.

## Las reglas, antes de empezar

1. **El método se publica antes que los datos.** Hipótesis, medidas, modelo y umbrales quedan fijados en [`PROTOCOLO.md`](PROTOCOLO.md) y sellados con una etiqueta de git antes de calcular nada.
2. **Se publica todo.** Cada contraste prerregistrado aparece en [`RESULTADOS.md`](RESULTADOS.md), salga a favor, en contra o nulo.
3. **Los cambios dejan rastro.** Cualquier modificación del protocolo tras el sellado se anota en [`DESVIACIONES.md`](DESVIACIONES.md).
4. **Análisis a ciegas.** Equipos y árbitros se tratan con códigos anónimos hasta que el método está congelado.
5. **Una anomalía no es una prueba.** Un resultado estadístico indica un trato distinto del esperable. No demuestra intención, causa ni delito. La causa judicial sigue abierta y rige la presunción de inocencia.

## Qué se contrasta

| | Hipótesis nula | Periodo |
|---|---|---|
| **A. Época** | El FC Barcelona no recibió en Liga un trato arbitral distinto del esperable para un equipo de su nivel y estilo | 2001/02–2017/18 |
| **B. Persistencia** | Lo mismo, después de los pagos | 2018/19–2025/26 |
| **C. Mecanismo** | Tras 2018, el trato no difiere entre partidos con árbitros en activo antes de 2018 y partidos con árbitros llegados después | 2018/19–2025/26 |

Además, un barrido de todos los equipos de las cinco ligas y un análisis de árbitros, ambos exploratorios. El detalle está en [`docs/diseno.md`](docs/diseno.md).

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
