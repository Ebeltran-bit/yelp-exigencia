---
name: text-indicators
description: Método para medir rasgos de texto libre (temas, palabras clave, intensidad, frases) en cientos de miles de filas con DuckDB y compararlos entre grupos sin errores de conteo. Úsala cuando haya que contar palabras o temas en texto, comparar menciones entre grupos o clasificar texto con un modelo.
---

# Indicadores de texto con DuckDB

## Método
1. **Limpia antes de buscar.** Decodifica escapes (`\n`, `\"`, `\uXXXX`) y colapsa espacios. Comprueba
   con un recuento antes/después que la limpieza cambia lo que esperas (ej.: `queries/01`).
2. **Un indicador = 0/1 por documento.** Se cuentan RESEÑAS que mencionan, no menciones. El % es
   `100 * avg(indicador)` y siempre va con `count(*)` (n).
3. **Palabras completas**: `regexp_matches(lower(text_clean), '\b(word1|word2)\b')`. Nunca
   `LIKE '%wait%'` (encuentra «waiter», «await»). Ojo: `\b` también corta en la barra de `\n`.
4. **Léxico en un único fichero** (`scripts/features.sql`), materializado en una tabla con una fila por
   documento. Las consultas leen esa tabla; no copian patrones (salvo la de revisión manual, que lo avisa).
5. **Sustantivos neutros para temas** («service», «price»), no adjetivos de opinión («rude», «delicious»):
   si el léxico ya lleva la opinión, el resultado «sale negativo» por construcción.
6. **Excluye usos que invierten el sentido** antes de buscar (ej.: «can't wait» en el tema espera).
7. **Controla la longitud**: un texto largo menciona más de todo. Repite la comparación por tramos fijos de
   palabras (1-50, 51-100, 101-200, 201+) y di si la diferencia se mantiene.
8. **Revisa a mano** 10 coincidencias deterministas por indicador dudoso (`queries/10`) y anota los falsos
   positivos en el informe.
9. **Comprueba por otro camino**: recalcula algunas cifras con Python `re` + `json.loads`
   (`scripts/verify.py`) y cuadra que las n sumen el total.

## Clasificar texto con un modelo
- Muestra estratificada y determinista (`hash(row_id, 42)`), nunca `LIMIT`.
- El modelo solo ve los primeros 512 tokens (`truncation=True`): dilo.
- Una predicción no es un dato: preséntala SIEMPRE con su error medido contra la etiqueta real
  (acierto exacto, a ±1 y sesgo medio, con n).
- No guardes textos del dataset en `results/`, solo `row_id` y predicciones.

## Antes de dar una cifra
- ¿Sobre cuántas reseñas (n)? ¿Es % de reseñas o recuento de menciones?
- ¿Se mantiene al comparar textos de longitud parecida?
- ¿Está en `results/*.csv` y lo repite `uv run scripts/reproduce.py --check`?
