-- 01. Trampas de formato del texto original y cuánto cambian los recuentos al corregirlas.
-- Responde: ¿por qué hay que usar text_clean y no text? (motivo de las reglas de texto de CLAUDE.md)
SELECT 'a) reseñas con \n literal (barra + n)' AS comprobacion,
       count(*) FILTER (WHERE contains(text, '\n')) AS n_resenas, count(*) AS n_total FROM reviews
UNION ALL SELECT 'b) reseñas con \" (comilla escapada)',
       count(*) FILTER (WHERE contains(text, '\"')), count(*) FROM reviews
UNION ALL SELECT 'c) reseñas con \uXXXX (acentos escapados)',
       count(*) FILTER (WHERE regexp_matches(text, '\\u[0-9a-fA-F]{4}')), count(*) FROM reviews
UNION ALL SELECT 'd) reseñas con salto de línea real en text',
       count(*) FILTER (WHERE contains(text, chr(10))), count(*) FROM reviews
UNION ALL SELECT 'e) reseñas con algún carácter no ASCII en text',
       count(*) FILTER (WHERE regexp_matches(text, '[^\x01-\x7F]')), count(*) FROM reviews
UNION ALL SELECT 'f) reseñas con algún carácter no ASCII en text_clean',
       count(*) FILTER (WHERE regexp_matches(text_clean, '[^\x01-\x7F]')), count(*) FROM reviews
UNION ALL SELECT 'g) \bservice\b sobre text (sin limpiar)',
       count(*) FILTER (WHERE regexp_matches(lower(text), '\bservice\b')), count(*) FROM reviews
UNION ALL SELECT 'h) \bservice\b sobre text_clean',
       count(*) FILTER (WHERE regexp_matches(lower(text_clean), '\bservice\b')), count(*) FROM reviews
UNION ALL SELECT 'i) \bcaf\b sobre text (café mal leído)',
       count(*) FILTER (WHERE regexp_matches(lower(text), '\bcaf\b')), count(*) FROM reviews
UNION ALL SELECT 'j) \bcaf\b sobre text_clean',
       count(*) FILTER (WHERE regexp_matches(lower(text_clean), '\bcaf\b')), count(*) FROM reviews
UNION ALL SELECT 'k) wait/waited/waiting/minutes/hours, sin filtrar',
       count(*) FILTER (WHERE regexp_matches(lower(text_clean), '\b(wait|waits|waited|waiting|minutes|mins|hour|hours)\b')), count(*) FROM reviews
UNION ALL SELECT 'l) reseñas con "can''t wait" (positivo, se excluye de espera)',
       count(*) FILTER (WHERE regexp_matches(lower(text_clean), '\b(can''?t|can’t|cannot|can not|couldn''?t|couldn’t) wait\b')), count(*) FROM reviews
UNION ALL SELECT 'm) reseñas de menos de 5 palabras',
       count(*) FILTER (WHERE n_words < 5), count(*) FROM reviews
ORDER BY comprobacion;
