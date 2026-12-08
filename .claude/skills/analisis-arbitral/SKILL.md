---
name: analisis-arbitral
description: Ejecutar un análisis o calcular una cifra de la investigación sobre arbitraje (penaltis, expulsiones, tarjetas, faltas, árbitros, comparaciones entre equipos o ligas) siguiendo el protocolo prerregistrado. Usar siempre que Luis pida un dato, un contraste, una comparación o un "mira a ver si…" dentro del proyecto Fútbol Datos o del repositorio de arbitraje.
---

# Análisis arbitral

Hasta que exista `PROTOCOLO.md` sellado, manda `docs/diseno.md` (en el proyecto de Claude, `diseno-proyecto.md`).

El valor de esta investigación está en que nadie pueda decir que el resultado se buscó. Cada paso de abajo existe para cerrar una vía por la que un análisis honesto acaba pareciendo, o siendo, una selección interesada.

## Antes de calcular

1. **Lee el estado** (`CLAUDE.md`, sección Estado, o `estado.md` en el proyecto) y el protocolo.
2. **Clasifica la petición** y díselo a Luis en una línea:
   - *Confirmatoria:* figura en el protocolo tal cual.
   - *Exploratoria:* no figura, pero usa las medidas y el modelo del protocolo.
   - *Fuera de protocolo:* cambia medidas, ventanas, comparables o modelo. Anótala en `DESVIACIONES.md` antes de ejecutarla.
3. **Comprueba la fase.** Antes de la fase 4 no se calcula ni se muestra nada con nombre de equipo o de árbitro. Si la petición lo exige, explica por qué todavía no y ofrece la versión con códigos anónimos.
4. **Comprueba los datos.** Solo se usan ficheros anotados en `datos/manifest.csv`. Si falta una fuente, se descarga y se anota primero, sin sortear barreras contra robots.

## El cálculo

- Crea `analisis/NNN-titulo-corto/` con un `README.md` (pregunta, clasificación, datos, método, resultado, veredicto) y el script que lo reproduce.
- Usa el modelo de lo esperable del protocolo. No inventes otro para la ocasión.
- La ventana, la medida y los comparables se fijan antes de ejecutar y se escriben en el README antes que el resultado.
- En un análisis exploratorio, la corrección por comparaciones múltiples se aplica sobre toda la rejilla de la que sale el hallazgo, no sobre el caso llamativo.
- Ningún número se escribe a mano: todos salen del script.

## Después

1. Añade la fila a `RESULTADOS.md`, también si el resultado es nulo.
2. Resume a Luis en este orden: lo que no respalde la sospecha que motiva el trabajo, lo que la respalde, lo que no se puede concluir. Cada cifra con su denominador, sus comparables y su probabilidad corregida.
3. Recuerda que nada es publicable hasta pasar por `auditoria-anomalia`.
4. Actualiza el estado.

## Lo que no se hace

- Probar varias ventanas o medidas y quedarse con la que sale.
- Presentar un hallazgo exploratorio como confirmación.
- Omitir un contraste porque no salió.
