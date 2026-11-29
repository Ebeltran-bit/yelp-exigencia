-- 00. Perfil: filas por partición y estrellas, nulos y vacíos.
-- Responde: ¿cuántas reseñas hay y cómo se reparten? (base de todas las demás n)
SELECT split, stars,
       count(*) AS n,
       count(*) - count(text) AS n_text_null,
       count(*) FILTER (WHERE trim(text) = '') AS n_text_vacio,
       count(DISTINCT row_id) AS n_row_id_distintos,
       count(DISTINCT text) AS n_textos_distintos
FROM reviews
GROUP BY ALL
UNION ALL
SELECT 'TOTAL', NULL, count(*), count(*) - count(text),
       count(*) FILTER (WHERE trim(text) = ''), count(DISTINCT row_id), count(DISTINCT text)
FROM reviews
ORDER BY split, stars NULLS LAST;
