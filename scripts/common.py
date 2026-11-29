"""Rutas y ajustes compartidos por todos los scripts. Todas relativas a la raíz del repositorio."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PARQUET_PATH = DATA_DIR / "reviews.parquet"
DATABASE_PATH = DATA_DIR / "analysis.duckdb"
QUERIES_DIR = ROOT / "queries"
RESULTS_DIR = ROOT / "results"
TABLE = "reviews"

# Modelo de sentimiento de 1 a 5 estrellas (el mismo del seminario).
SENTIMENT_MODEL = "nlptown/bert-base-multilingual-uncased-sentiment"
SENTIMENT_MODEL_REVISION = "main"
SAMPLE_SIZE = 2000
SAMPLE_SEED = 42

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")

# Las consolas antiguas de Windows rompen las tildes.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def format_int(number):
    """Separador de miles español: 650.000."""
    return f"{number:,}".replace(",", ".")
