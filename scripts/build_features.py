"""
Crea la tabla `review_features` (indicadores por reseña) a partir de scripts/features.sql.

Uso (desde la raíz del repositorio, después de download_data.py):
    uv run scripts/build_features.py

Es el ÚNICO paso que escribe en la base, además de la descarga. El análisis
(queries/) y el servidor MCP la abren siempre en solo lectura.
"""

import sys
from pathlib import Path

import duckdb

from common import DATABASE_PATH, format_int

FEATURES_SQL = Path(__file__).resolve().parent / "features.sql"


def main():
    if not DATABASE_PATH.exists():
        sys.exit("[FALLO] No existe data/analysis.duckdb. Ejecuta antes: uv run scripts/download_data.py")
    with duckdb.connect(str(DATABASE_PATH)) as connection:
        connection.sql(FEATURES_SQL.read_text(encoding="utf-8"))
        rows, reviews = connection.sql(
            "SELECT (SELECT count(*) FROM review_features), (SELECT count(*) FROM reviews)"
        ).fetchall()[0]
    print(f"  Tabla `review_features`: {format_int(rows)} filas")
    if rows != reviews:
        sys.exit(f"[FALLO] review_features tiene {rows} filas y reviews {reviews}: deberían coincidir.")


if __name__ == "__main__":
    main()
