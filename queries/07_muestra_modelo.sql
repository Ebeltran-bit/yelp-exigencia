-- 07. Muestra para el modelo de sentimiento: 400 reseñas por estrella (2.000 en total).
-- Aleatoria pero determinista: orden por hash(row_id, 42), no USING SAMPLE ni LIMIT
-- (las filas vienen agrupadas por negocio, así que LIMIT no es una muestra).
SELECT row_id, stars, n_words
FROM reviews
QUALIFY row_number() OVER (PARTITION BY stars ORDER BY hash(row_id, 42), row_id) <= 400
ORDER BY row_id;
