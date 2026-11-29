# Proyecto: ¿qué rasgos del texto distinguen las reseñas exigentes de Yelp?

## Contexto
- Pregunta y subpreguntas: `question.md`. Informe: `report.md`.
- Datos: `data/analysis.duckdb` (no está en Git; se crea con los scripts del README).
  - `reviews`: 700.000 reseñas. Columnas `row_id`, `split`, `label`, `stars`, `text`, `text_clean`, `n_words`.
  - `review_features`: indicadores 0/1 por reseña, definidos en `scripts/features.sql`.
- Skills: `yelp-reviews-data` (el dataset y sus trampas) y `text-indicators` (cómo medir texto).
- Entorno: `uv run ...` desde la raíz. No instales paquetes fuera de `pyproject.toml`.

## Reglas de trabajo (síguelas siempre)

1. **Busca y cuenta palabras solo en `text_clean`, nunca en `text`.**
   Motivo: `text` trae escapes JSON escritos como caracteres: el 50,1 % (350.784) tiene `\n` literal,
   y `\bservice\b` sobre `text` pierde 9.033 reseñas. Los acentos vienen como `é` (16.473 reseñas).
   Ojo además: el `\b` de DuckDB solo entiende ASCII, así que `\bcaf\b` casa con «café»
   (`results/01`): no uses `\b` con palabras que puedan llevar acentos.

2. **Usa `stars` (1-5), nunca `label` (0-4).**
   Motivo: `label = 0` es 1 estrella. Confundirlas desplaza todos los resultados un nivel.

3. **No presentes el reparto de estrellas como un dato del mundo real.**
   Motivo: hay exactamente 140.000 reseñas por estrella; el dataset se equilibró para entrenar modelos.
   Solo se comparan rasgos ENTRE niveles de estrellas, nunca «qué % de reseñas es negativo».

4. **Cuenta reseñas, no menciones, y da n con cada cifra.**
   Motivo: una reseña de 1 estrella puede decir «service» diez veces. Los indicadores son 0/1 por
   `row_id` y el % es `100 * avg(indicador)` junto a `count(*)`.

5. **Palabras completas con `regexp_matches(..., '\b(...)\b')`, nunca `LIKE '%...%'`. Léxicos solo en `scripts/features.sql`.**
   Motivo: `'%wait%'` encuentra «waiter» y «await», y «can't wait to come back» (7.910 reseñas) es
   positivo aunque contenga «wait». Si los patrones se copian en varias consultas, acaban divergiendo.
   Todo léxico nuevo se revisa a mano con `queries/10` y su precisión queda en `results/11`.

6. **Antes de concluir sobre temas, compara dentro del mismo tramo de longitud (`queries/04`).**
   Motivo: las reseñas de 1 estrella tienen mediana de 109 palabras y las de 5, de 75. Una reseña
   más larga menciona más de todo; sin este control, la longitud se confunde con el tema.

7. **Nunca muestrees con `LIMIT`. Usa `hash(row_id, 42)` por estrella (`queries/07`).**
   Motivo: las filas vienen agrupadas por negocio (row_id 1-6 son del mismo médico).
   El orden por hash da la misma muestra en cualquier ordenador con la DuckDB fijada (1.5.6).

8. **Una predicción del modelo no es un dato: preséntala siempre con su error (`queries/09`) y n = 2.000.**
   Motivo: el modelo (nlptown, entrenado con reseñas de productos) solo ve 512 tokens y se equivoca;
   sin el acierto medido contra `stars` no se sabe cuánto.

9. **No hables de negocios, ciudades, categorías ni fechas.**
   Motivo: el dataset no tiene esas columnas. Si una pregunta lo necesita, di que no se puede responder.

10. **Asociación no es causa.** «Las reseñas de 1 estrella mencionan más al gerente» no significa que
    el gerente cause la mala nota (suele aparecer porque el cliente pidió hablar con él tras un problema).

11. **Abre la base en solo lectura** (`duckdb.connect(path, read_only=True)`, MCP sin `--read-write`).
    Motivo: solo `download_data.py` y `build_features.py` escriben; así el análisis siempre se repite
    sobre los mismos datos.

12. **Ninguna cifra en `report.md` que no esté en `results/*.csv`; nunca copies cifras de la exploración.**
    Motivo: en este proyecto las medianas de longitud se copiaron de una prueba sobre `text` sin limpiar
    (108/74) y las buenas eran 109/75. Cada consulta final va en
    Cada consulta final va en `queries/NN_nombre.sql` con `ORDER BY` completo y números redondeados en SQL. Al terminar:
    `uv run scripts/reproduce.py --check` (debe decir REPRODUCIBLE) y `uv run scripts/verify.py`.

## Formato de respuesta
- Primero la respuesta en 2-3 líneas; después la tabla con n; después las limitaciones.
- Termina con «Qué no sé / qué conviene verificar».
- Si te equivocas y lo detectas, apúntalo en la sección de errores de la IA de `report.md`.
