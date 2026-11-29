"""
Comprobaciones independientes de los resultados guardados en results/.

    uv run scripts/verify.py

No reutiliza el SQL del análisis: vuelve a calcular algunas cifras por otro camino
(Python + json.loads + re en lugar de DuckDB + json_extract_string + RE2) y cuadra totales.
Guarda el detalle en results/verificacion.csv y termina con fallo si algo no cuadra.
"""

import json
import re
import statistics
import sys

import duckdb
import pandas as pd

from common import DATABASE_PATH, RESULTS_DIR, TABLE

PERSONAL = re.compile(r"\b(service|staff|server|servers|waiter|waiters|waitress|waitresses|employee|employees"
                      r"|cashier|cashiers|bartender|bartenders|host|hostess)\b")
NO_VOLVERA = re.compile(r"\b(never (again|coming back|going back|go back|come back|return|returning)"
                        r"|won'?t be (back|returning|coming back|going back)"
                        r"|won’t be (back|returning|coming back|going back)"
                        r"|will not be (back|returning)|not (coming|going) back)\b")
# Misma exclusión que t_volver en features.sql (frases con duda o condición hasta fin de oración).
DUDA = re.compile(r"\b(doubt|don'?t think|don’t think|do not think|not sure|unsure|wonder if|unless|if)\b[^.!?]{0,60}")

checks = []


def check(name, expected, obtained, tolerance=0.0):
    ok = abs(expected - obtained) <= tolerance
    checks.append({"comprobacion": name, "esperado": expected, "obtenido": obtained, "cuadra": ok})
    print(f"[{' OK ' if ok else 'FALLO'}] {name}: esperado {expected}, obtenido {obtained}")


def result(name):
    return pd.read_csv(RESULTS_DIR / f"{name}.csv")


def main():
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as connection:
        raw = connection.sql(f"SELECT row_id, stars, text FROM {TABLE} ORDER BY row_id").fetchall()

    # 1. Cuadre de totales entre ficheros de resultados.
    perfil = result("00_perfil")
    total = int(perfil.loc[perfil["split"] == "TOTAL", "n"].iloc[0])
    check("filas en reviews = 700.000 (ficha del dataset)", 700_000, len(raw))
    check("00_perfil: TOTAL = suma de grupos", int(perfil.loc[perfil["split"] != "TOTAL", "n"].sum()), total)
    for name in ["02_longitud_por_estrellas", "03_temas_por_estrellas", "05_intensidad_por_estrellas"]:
        check(f"{name}: suma de n = total", total, int(result(name)["n"].sum()))
    check("04_temas_controlando_longitud: suma de n = total", total,
          int(result("04_temas_controlando_longitud")["n"].sum()))

    # 2. Recalcular con otro motor: json.loads de Python en vez de json_extract_string de DuckDB,
    #    y el módulo re de Python en vez de RE2.
    by_star = {s: {"n": 0, "personal": 0, "no_volvera": 0, "words": []} for s in range(1, 6)}
    for _, stars, text in raw:
        clean = " ".join(json.loads('"' + text + '"').split())
        lower = clean.lower()
        group = by_star[stars]
        group["n"] += 1
        group["personal"] += bool(PERSONAL.search(lower))
        group["no_volvera"] += bool(NO_VOLVERA.search(DUDA.sub(" ", lower)))
        group["words"].append(len(clean.split(" ")))

    temas = result("03_temas_por_estrellas").set_index("stars")
    intensidad = result("05_intensidad_por_estrellas").set_index("stars")
    longitud = result("02_longitud_por_estrellas").set_index("stars")
    for stars, group in by_star.items():
        check(f"{stars}★ % personal (Python re)", float(temas.loc[stars, "pct_personal"]),
              round(100 * group["personal"] / group["n"], 1), tolerance=0.05)
        check(f"{stars}★ reseñas no_volvera (Python re)", int(intensidad.loc[stars, "n_no_volvera"]),
              group["no_volvera"])
        check(f"{stars}★ mediana de palabras (Python)", float(longitud.loc[stars, "mediana_palabras"]),
              float(statistics.median(group["words"])))

    # 3. El modelo: la muestra tiene 400 por estrella y las predicciones cubren toda la muestra.
    predictions = pd.read_csv(RESULTS_DIR / "model_predictions.csv")
    sample = result("07_muestra_modelo")
    check("muestra del modelo: filas", 2000, len(sample))
    check("muestra del modelo: mínimo por estrella", 400, int(sample["stars"].value_counts().min()))
    check("predicciones = muestra (mismos row_id)", 2000,
          len(set(predictions["row_id"]) & set(sample["row_id"])))
    # Se comparan RECUENTOS, no porcentajes: 1.209/2.000 = 60,45 % y DuckDB redondea a 60,5
    # mientras Python redondea a 60,4 (redondeo del medio distinto, no un error de datos).
    matrix = result("08_modelo_matriz_confusion").set_index("estrellas_reales")
    diagonal = sum(int(matrix.loc[s, f"pred_{s}"]) for s in range(1, 6))
    exact = int((predictions["pred_stars"] == predictions["stars"]).sum())
    check("aciertos exactos: diagonal de 08 = recuento en pandas", diagonal, exact)
    acierto = result("09_modelo_acierto").set_index("estrellas_reales")
    check("09 % exacto total = diagonal / 2000 (±0,05 por redondeo)", float(acierto.loc["TOTAL", "pct_exacto"]),
          100 * diagonal / len(predictions), tolerance=0.051)

    pd.DataFrame(checks).to_csv(RESULTS_DIR / "verificacion.csv", index=False, lineterminator="\n")
    failed = [c for c in checks if not c["cuadra"]]
    print(f"\n{len(checks) - len(failed)} de {len(checks)} comprobaciones cuadran -> results/verificacion.csv")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
