# Catálogo de fuentes de datos

Es el catálogo que cita la sección 4 del protocolo. El veredicto de cada fuente, que decide si el código puede descargar de ella, está en `datos/fuentes.csv`: mientras una fuente figure como `pendiente` o `no permitido`, `arbitraje.descarga` se niega a pedirle nada.

## Comprobaciones del 7 de diciembre de 2026

Hechas antes de sellar el protocolo, para saber qué existía. "Comprobado" significa que se pidió la página o el fichero y se miró su contenido. No se guardó ningún dato de partidos.

| Fuente | Qué da | Cobertura comprobada | Acceso | Pendiente |
|---|---|---|---|---|
| football-data.co.uk | Por partido: resultado, tiros, tiros a puerta, faltas, córners, amarillas, rojas | La Liga desde 2005/06; Premier desde 2000/01, con árbitro; Bundesliga 2000/01, 2001/02 y desde 2003/04; Serie A desde 2005/06; Ligue 1 sin estadísticas al menos hasta 2006/07. Resultados desde 1993/94. No trae penaltis | CSV directo, responde | Precisar el inicio de Ligue 1; comprobar si el árbitro de Serie A viene relleno |
| Transfermarkt | Penaltis uno a uno por temporada; lista de árbitros por temporada | Selector de temporadas hasta 1928. Árbitros de La Liga: 24 en 2001/02, 25 en 2005/06 | Responde, pero mostró verificación humana a la tercera petición seguida. No se sortea | Completitud de penaltis antiguos; árbitro por partido; vía de acceso legítima |
| Volcado abierto de Transfermarkt (`dcaribou/transfermarkt-datasets`) | Partidos y eventos: goles, tarjetas, cambios | No comprobada | GitHub y Kaggle | Licencia; temporadas cubiertas; si incluye árbitro y penaltis señalados |
| Understat | Tiros con xG | La página de La Liga 2014 responde | Responde | Cobertura real por liga al descargar |
| ClubElo | Elo histórico de clubes | No responde (tiempo de espera agotado) | No | Decidido: Elo propio a partir de resultados |
| BDFutbol | Fichas de partido de La Liga, con árbitro | No comprobada | Bloqueado por Cloudflare desde la nube | Probar desde el Mac, sin sortear barreras |
| FBref | Solo estadísticas básicas | Sin datos avanzados desde enero de 2026 | | Descartada para toques en área |
| Árbitro de VAR por partido | | Sin fuente localizada | | Buscar: designaciones de la RFEF, prensa |

## Consecuencias para el diseño

- **La Liga 2001–2005:** solo penaltis, expulsiones y resultados.
- **Toques en área:** se sustituyen por tiros y, desde 2014/15, xG.
- **Riesgo principal:** árbitro y penaltis por partido antes de la década de 2010. Es la primera tarea de la fase 2 y puede recortar el alcance.

## Condiciones de uso

Pendiente. Se rellena en la tarea 3 del plan 2, fuente a fuente, con la cláusula que decide y su enlace.
