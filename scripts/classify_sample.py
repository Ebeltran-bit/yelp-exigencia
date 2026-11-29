"""
Clasifica con un modelo de Hugging Face la muestra de queries/07_muestra_modelo.sql
(400 reseñas por estrella) y guarda las predicciones en results/model_predictions.csv.

Uso (desde la raíz del repositorio):
    uv run scripts/classify_sample.py           # clasifica y guarda (unos minutos en CPU)
    uv run scripts/classify_sample.py --check   # vuelve a clasificar y compara con el CSV guardado

El modelo NO lee las estrellas: solo el texto. Lo que se guarda es una PREDICCIÓN y
siempre se presenta junto a su error medido (queries/08 y 09).
Se guardan solo row_id, estrellas reales y predichas: ningún texto del dataset.
"""

import argparse
import sys
import time

import duckdb
import pandas as pd

from common import (
    DATABASE_PATH,
    QUERIES_DIR,
    RESULTS_DIR,
    SENTIMENT_MODEL,
    SENTIMENT_MODEL_REVISION,
    format_int,
)

OUTPUT = RESULTS_DIR / "model_predictions.csv"


def load_sample():
    sample_sql = (QUERIES_DIR / "07_muestra_modelo.sql").read_text(encoding="utf-8").rstrip().rstrip(";")
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as connection:
        return connection.sql(f"""
            SELECT s.row_id, s.stars, r.text_clean
            FROM ({sample_sql}) s JOIN reviews r USING (row_id)
            ORDER BY s.row_id
        """).df()


def classify(texts):
    import torch
    from transformers import pipeline

    torch.manual_seed(0)
    classifier = pipeline("sentiment-analysis", model=SENTIMENT_MODEL, revision=SENTIMENT_MODEL_REVISION,
                          device=-1)
    # truncation=True: el modelo solo ve los primeros 512 tokens (limitación documentada en report.md).
    outputs = classifier(list(texts), truncation=True, max_length=512, batch_size=16)
    # Las etiquetas son "1 star", "2 stars"...
    return [int(o["label"].split()[0]) for o in outputs], [round(o["score"], 3) for o in outputs]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="comparar con results/model_predictions.csv")
    args = parser.parse_args()

    if not DATABASE_PATH.exists():
        sys.exit("[FALLO] No existe data/analysis.duckdb. Ejecuta antes: uv run scripts/download_data.py")
    sample = load_sample()
    print(f"  Muestra: {format_int(len(sample))} reseñas "
          + ", ".join(f"{k}★={v}" for k, v in sample["stars"].value_counts().sort_index().items()))

    start = time.time()
    predicted, scores = classify(sample["text_clean"])
    print(f"  Clasificadas en {time.time() - start:.0f} s con {SENTIMENT_MODEL}")
    result = pd.DataFrame({"row_id": sample["row_id"], "stars": sample["stars"],
                           "pred_stars": predicted, "score": scores})

    if args.check:
        saved = pd.read_csv(OUTPUT)
        merged = saved.merge(result, on="row_id", suffixes=("_guardado", "_nuevo"))
        same = (merged["pred_stars_guardado"] == merged["pred_stars_nuevo"]).sum()
        print(f"  Predicciones iguales a las guardadas: {same} de {len(saved)}")
        sys.exit(0 if same == len(saved) == len(result) else 1)

    RESULTS_DIR.mkdir(exist_ok=True)
    result.to_csv(OUTPUT, index=False, lineterminator="\n")
    print(f"  Guardado {OUTPUT.relative_to(OUTPUT.parent.parent).as_posix()}")


if __name__ == "__main__":
    main()
