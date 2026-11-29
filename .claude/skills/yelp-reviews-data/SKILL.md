---
name: yelp-reviews-data
description: Conocimiento del dataset Yelp/yelp_review_full (tabla reviews y review_features de data/analysis.duckdb) - columnas, calidad, trampas del texto escapado, reparto artificial de estrellas y limitaciones. Úsala siempre que la pregunta trate de las reseñas de Yelp, sus estrellas o su texto.
---

# Dataset de reseñas de Yelp (yelp_review_full)

Una fila = una reseña en inglés. Origen: Hugging Face `Yelp/yelp_review_full`, revisión fijada en
`scripts/download_data.py`. Licencia: términos de Yelp, solo uso no comercial.

## Tablas (data/analysis.duckdb)
| Tabla | Qué es |
|---|---|
| `reviews` | `row_id` (clave, 1..700000), `split` (train/test), `label` (0-4), `stars` (1-5 = label + 1), `text` (original), `text_clean` (decodificado), `n_words` |
| `review_features` | Una fila por reseña con indicadores 0/1 de temas, intensidad e intención. Definidos SOLO en `scripts/features.sql` |

## Cifras de referencia (comprobadas, ver results/00_perfil.csv y 01_trampas_formato.csv)
| Dato | Valor |
|---|---|
| Reseñas | 700.000 (train 650.000, test 50.000) |
| Por estrella | 140.000 exactas en cada una (130.000 train + 10.000 test) |
| Texto nulo o vacío | 0 |
| Textos repetidos exactos | 0 |
| Con `\n` literal | 350.784 (50,1 %) |
| Con `\uXXXX` (acentos escapados) | 16.473 |
| Mediana de palabras | 100 |

Si un cálculo tuyo contradice esta tabla, revisa el cálculo antes de seguir.

## Trampas conocidas
1. **El texto viene con escapes de JSON escritos como caracteres**: `\n` (barra + n, no salto real),
   `\"`, `é`, `\r`, `\\`. Consecuencias si usas `text`:
   - `\n\nservice` no casa con `\bservice\b`: se pierden 9.033 reseñas con «service».
   - `café` parece «caf» sin acento, pero los acentos NO se perdieron: están escapados.
   Usa siempre `text_clean` (decodificado con `json_extract_string` en `download_data.py`).
   Aun así, el `\b` de DuckDB (RE2) es solo ASCII: `\bcaf\b` casa con «café» también en `text_clean`.
   Además 33 reseñas ya traen «caf» sin la é desde el origen («Pyramid Caf...»).
2. **`label` va de 0 a 4**. Usa `stars` (1-5). `label = 4` son 5 estrellas.
3. **Reparto artificial**: 140.000 por estrella. El dataset se construyó equilibrado para entrenar
   modelos. Prohibido decir «el X % de las reseñas de Yelp son negativas».
4. **Filas agrupadas por negocio**: las filas 1-6 son del mismo médico. `LIMIT n` NO es una muestra.
   Muestrea con `QUALIFY row_number() OVER (PARTITION BY stars ORDER BY hash(row_id, 42), row_id) <= N`.
5. **Sin metadatos**: no hay negocio, categoría, ciudad, fecha ni usuario. No se puede hablar de
   restaurantes frente a médicos, de ciudades ni de evolución temporal.
6. **Etiquetas con ruido**: hay reseñas de una palabra («Great» con 1 estrella, row_id 548) y 3.136
   reseñas de menos de 5 palabras. En la revisión manual apareció una reseña claramente negativa con
   5 estrellas (row_id 604444).
7. **Longitud**: las de 1 estrella son más largas (mediana 109 palabras frente a 75 en las de 5), así que
   mencionan más temas por pura extensión. Compara temas dentro del mismo tramo de longitud (`queries/04`).
8. **«wait», «hour», «minutes» no siempre son espera**: «can't wait to come back» (7.910 reseñas),
   «wait staff», «happy hour», horarios («opening hours») y distancias («5 minutes from»).
   `features.sql` los quita antes de buscar. Aun así la precisión medida es parcial (`results/11`).
9. **«will be back» no siempre es intención del autor**: «I doubt I will go back», citas del camarero.
   `features.sql` quita la frase tras doubt/don't think/if/unless. Precisión en `results/11`.
10. Partición `train`/`test`: es un reparto para modelos, no una diferencia real. Se analizan juntas.
