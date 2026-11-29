-- Indicadores por reseña (una fila por reseña, clave row_id).
-- ÚNICO sitio donde se definen los léxicos: todas las consultas de queries/ leen esta tabla.
-- Se buscan palabras completas (\b) sobre text_clean en minúsculas, nunca LIKE '%...%'.
-- Cada indicador es 0/1 por reseña: se cuentan RESEÑAS que mencionan, no menciones.
-- Las columnas m_* guardan la coincidencia con ~70 caracteres de contexto TAL COMO LA VIO el patrón
-- (en minúsculas y sin las frases excluidas), para revisarla a mano (queries/10). '' = sin coincidencia.
CREATE OR REPLACE TABLE review_features AS
WITH base AS (
    SELECT row_id, split, stars, n_words, text_clean, lower(text_clean) AS t
    FROM reviews
),
limpio AS (
    SELECT *,
           -- Usos de wait/hour/minutes que NO son esperar (detectados en la revisión manual, queries/10):
           -- "can't wait to come back", "wait staff", "happy hour", horarios y distancias.
           regexp_replace(t,
               '\b((can''?t|can’t|cannot|can not|couldn''?t|couldn’t) wait|wait ?staff|happy hours?|(opening|business|store|open|operating|regular|extended|late|their|its|the) hours|hours of operation|open 24 hours|24 hours|\d+ (minutes?|mins?|hours?) (away|from|drive|walk|down the)|(minute|hour) (drive|walk|away))\b',
               ' ', 'g') AS t_espera,
           -- "doubt I will go back", "don't think we will return": se quita la frase con duda o
           -- condición hasta el final de la oración antes de buscar la intención de volver.
           regexp_replace(t,
               '\b(doubt|don''?t think|don’t think|do not think|not sure|unsure|wonder if|unless|if)\b[^.!?]{0,60}',
               ' ', 'g') AS t_volver
    FROM base
),
coincidencias AS (
    SELECT row_id, split, stars, n_words, text_clean,
           -- Temas (sustantivos neutros, no adjetivos de opinión)
           regexp_extract(t, '.{0,70}(?:\b(service|staff|server|servers|waiter|waiters|waitress|waitresses|employee|employees|cashier|cashiers|bartender|bartenders|host|hostess)\b).{0,70}') AS m_personal,
           regexp_extract(t_espera, '.{0,70}(?:\b(wait|waits|waited|waiting|minutes|mins|hour|hours)\b).{0,70}') AS m_espera,
           regexp_extract(t, '.{0,70}(?:\b(price|prices|priced|pricey|pricy|expensive|overpriced|cheap|cheaper|cost|costs|bill)\b|\$\d).{0,70}') AS m_precio,
           regexp_extract(t, '.{0,70}(?:\b(clean|cleaner|cleanliness|dirty|filthy|unclean)\b).{0,70}') AS m_limpieza,
           regexp_extract(t, '.{0,70}(?:\b(food|dish|dishes|meal|meals|menu)\b).{0,70}') AS m_comida,
           regexp_extract(t, '.{0,70}(?:\b(manager|managers|management|owner|owners|corporate)\b).{0,70}') AS m_gerencia,
           -- Intención de volver / no volver (frases fijas en inglés)
           regexp_extract(t_volver, '.{0,70}(?:\b(never (again|coming back|going back|go back|come back|return|returning)|won''?t be (back|returning|coming back|going back)|won’t be (back|returning|coming back|going back)|will not be (back|returning)|not (coming|going) back)\b).{0,70}') AS m_no_volvera,
           regexp_extract(t_volver, '.{0,70}(?:\b(will (definitely |certainly |surely |absolutely )?be (back|returning|coming back|going back)|(can''?t|can’t|cannot) wait to (go|come|get) back|will (definitely |certainly |surely )?(return|come back|go back))\b).{0,70}') AS m_volvera
    FROM limpio
)
SELECT
    row_id, split, stars, n_words,
    (m_personal <> '')::INT AS tema_personal,
    (m_espera <> '')::INT AS tema_espera,
    (m_precio <> '')::INT AS tema_precio,
    (m_limpieza <> '')::INT AS tema_limpieza,
    (m_comida <> '')::INT AS tema_comida,
    (m_gerencia <> '')::INT AS tema_gerencia,
    -- Intensidad
    (length(text_clean) - length(replace(text_clean, '!', ''))) AS n_exclamaciones,
    contains(text_clean, '!')::INT AS tiene_exclamacion,
    -- Palabra en mayúsculas de 4+ letras (siglas cortas como NYC o BBQ quedan fuera)
    regexp_matches(text_clean, '\b[A-Z]{4,}\b')::INT AS tiene_mayusculas,
    (m_no_volvera <> '')::INT AS no_volvera,
    (m_volvera <> '')::INT AS volvera,
    m_personal, m_espera, m_precio, m_limpieza, m_comida, m_gerencia, m_no_volvera, m_volvera
FROM coincidencias
ORDER BY row_id;
