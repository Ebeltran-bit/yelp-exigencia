"""
Descarga Yelp/yelp_review_full de Hugging Face y construye la base DuckDB del análisis.

Salida (carpeta data/, que NO se sube a GitHub):
    data/download/...           los dos Parquet originales (train y test)
    data/reviews.parquet        todas las filas con row_id, split y stars
    data/analysis.duckdb        base con la tabla `reviews`

Uso (desde la raíz del repositorio):
    uv run scripts/download_data.py                 # dataset completo (700.000 filas)
    uv run scripts/download_data.py --max-rows 5000 # muestra pequeña para pruebas

La revisión del dataset está fijada (REVISION): si el autor cambia los datos en
Hugging Face, este script sigue descargando exactamente los mismos.
"""

import argparse
import sys
from pathlib import Path

import duckdb
from huggingface_hub import hf_hub_download

from common import DATA_DIR, DATABASE_PATH, PARQUET_PATH, ROOT, TABLE, format_int

DATASET = "Yelp/yelp_review_full"
# Commit de Hugging Face comprobado el 29/11/2026.
REVISION = "c1f9ee939b7d05667af864ee1cb066393154bf85"
FILES = {
    "train": "yelp_review_full/train-00000-of-00001.parquet",
    "test": "yelp_review_full/test-00000-of-00001.parquet",
}
EXPECTED_ROWS = {"train": 650_000, "test": 50_000}


def download():
    """Descarga los dos ficheros (solo la primera vez) y devuelve {split: ruta}."""
    paths = {}
    for split, name in FILES.items():
        print(f"  Descargando {name} (solo la primera vez)...")
        paths[split] = Path(hf_hub_download(DATASET, name, repo_type="dataset",
                                            revision=REVISION, local_dir=DATA_DIR / "download"))
    return paths


def build(paths, max_rows=None):
    """Une train y test en un Parquet con row_id y crea la tabla `reviews`."""
    # label va de 0 a 4 y significa 1 a 5 estrellas: se guarda también `stars`
    # para que nadie tenga que acordarse del desfase.
    # row_id estable: el orden de los ficheros (train, luego test) y el orden de las
    # filas dentro de cada Parquet. file_row_number lo garantiza aunque DuckDB lea en paralelo.
    union = " UNION ALL ".join(
        f"SELECT '{split}' AS split, {i} AS file_order, file_row_number, label, text "
        f"FROM read_parquet('{path.as_posix()}', file_row_number = true)"
        for i, (split, path) in enumerate(paths.items())
    )
    limit = f" LIMIT {max_rows}" if max_rows else ""
    PARQUET_PATH.parent.mkdir(parents=True, exist_ok=True)
    duckdb.sql(f"""
        COPY (
            SELECT row_number() OVER (ORDER BY file_order, file_row_number) AS row_id,
                   split, label, CAST(label + 1 AS TINYINT) AS stars, text
            FROM ({union})
            ORDER BY row_id{limit}
        ) TO '{PARQUET_PATH.as_posix()}' (FORMAT parquet, COMPRESSION zstd)
    """)

    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()
    with duckdb.connect(str(DATABASE_PATH)) as connection:
        # `text` trae escapes de JSON escritos como texto: \n (en el 50 % de las reseñas),
        # \" , é (acentos), \r y \\. Sin decodificarlos, "\n\nservice" no casa con
        # \bservice\b y "café" casa con \bcaf\b. Se decodifica el texto como cadena
        # JSON y se colapsan los espacios; `text` se conserva intacto para comprobar.
        connection.sql(f"""
            CREATE TABLE {TABLE} AS
            WITH decoded AS (
                SELECT *, json_extract_string(CAST('"' || text || '"' AS JSON), '$') AS decoded
                FROM read_parquet('{PARQUET_PATH.as_posix()}')
            )
            SELECT row_id, split, label, stars, text,
                   regexp_replace(trim(decoded), '\\s+', ' ', 'g') AS text_clean,
                   len(string_split(regexp_replace(trim(decoded), '\\s+', ' ', 'g'), ' ')) AS n_words
            FROM decoded
            ORDER BY row_id
        """)
        rows = connection.sql(f"SELECT split, count(*) FROM {TABLE} GROUP BY split ORDER BY split").fetchall()
    return dict(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--max-rows", type=int, help="quedarse solo con las N primeras filas (pruebas)")
    args = parser.parse_args()

    counts = build(download(), max_rows=args.max_rows)
    total = sum(counts.values())
    print(f"  {DATABASE_PATH.relative_to(ROOT).as_posix()}: tabla `{TABLE}` con {format_int(total)} filas "
          + ", ".join(f"{k}={format_int(v)}" for k, v in counts.items()))
    if not args.max_rows and counts != EXPECTED_ROWS:
        sys.exit(f"[FALLO] Se esperaban {EXPECTED_ROWS} filas y hay {counts}. Revisa la descarga.")
    if args.max_rows:
        print("  Aviso: base RECORTADA para pruebas. Para el análisis final ejecuta sin --max-rows.")


if __name__ == "__main__":
    main()
