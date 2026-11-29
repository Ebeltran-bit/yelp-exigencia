-- 10. Muestras para revisar A MANO los léxicos (falsos positivos). 10 por caso, deterministas.
-- El fragmento es la columna m_* de review_features: la coincidencia con ~70 caracteres a cada lado,
-- tal como la vio el patrón (minúsculas, sin las frases excluidas). No se guarda la reseña entera.
-- El veredicto de cada fila está en results/revision_manual_veredictos.csv (escrito a mano).
WITH casos AS (
    SELECT 'a) no_volvera en 1 estrella' AS caso, row_id, stars, m_no_volvera AS fragmento FROM review_features WHERE no_volvera = 1 AND stars = 1
    UNION ALL SELECT 'b) no_volvera en 4-5 estrellas', row_id, stars, m_no_volvera FROM review_features WHERE no_volvera = 1 AND stars >= 4
    UNION ALL SELECT 'c) volvera en 5 estrellas', row_id, stars, m_volvera FROM review_features WHERE volvera = 1 AND stars = 5
    UNION ALL SELECT 'd) volvera en 1-2 estrellas', row_id, stars, m_volvera FROM review_features WHERE volvera = 1 AND stars <= 2
    UNION ALL SELECT 'e) tema_espera en 1 estrella', row_id, stars, m_espera FROM review_features WHERE tema_espera = 1 AND stars = 1
    UNION ALL SELECT 'f) tema_espera en 5 estrellas', row_id, stars, m_espera FROM review_features WHERE tema_espera = 1 AND stars = 5
    UNION ALL SELECT 'g) tema_personal en 1 estrella', row_id, stars, m_personal FROM review_features WHERE tema_personal = 1 AND stars = 1
    UNION ALL SELECT 'h) tema_gerencia en 5 estrellas', row_id, stars, m_gerencia FROM review_features WHERE tema_gerencia = 1 AND stars = 5
)
SELECT caso, row_id, stars, fragmento
FROM casos
QUALIFY row_number() OVER (PARTITION BY caso ORDER BY hash(row_id, 42), row_id) <= 10
ORDER BY caso, row_id;
