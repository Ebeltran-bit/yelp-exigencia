"""
Ejecuta todas las consultas de queries/ y comprueba que los resultados no cambian.
(Adaptado de scripts/demo/reproduce.py del repositorio del seminario.)

    uv run scripts/reproduce.py           # ejecuta, guarda results/*.csv y las huellas
    uv run scripts/reproduce.py --check   # ejecuta y compara con results/fingerprints.json

Reglas de una consulta repetible:
  * ORDER BY completo (sin él el orden de filas puede cambiar);
  * sin rutas absolutas ni funciones aleatorias sin semilla;
  * números redondeados en el propio SQL.
"""

import argparse
import hashlib
import json
import os
import sys

import duckdb

from common import DATABASE_PATH, QUERIES_DIR, RESULTS_DIR, ROOT

FINGERPRINTS = RESULTS_DIR / "fingerprints.json"


def fingerprint(csv_text):
    return hashlib.sha256(csv_text.encode("utf-8")).hexdigest()[:16]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="comparar con results/fingerprints.json")
    args = parser.parse_args()

    # Las consultas 08 y 09 leen results/model_predictions.csv con ruta relativa a la raíz.
    os.chdir(ROOT)
    if not DATABASE_PATH.exists():
        print("[FALLO] No existe data/analysis.duckdb. Ejecuta antes download_data.py y build_features.py")
        return 2
    query_files = sorted(QUERIES_DIR.glob("*.sql"))

    expected = {}
    if args.check:
        if not FINGERPRINTS.exists():
            print("[FALLO] No existe results/fingerprints.json: hay que ejecutar antes sin --check")
            return 2
        expected = json.loads(FINGERPRINTS.read_text(encoding="utf-8"))

    RESULTS_DIR.mkdir(exist_ok=True)
    current, failures = {}, 0
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as connection:
        for query_file in query_files:
            name = query_file.stem
            try:
                frame = connection.sql(query_file.read_text(encoding="utf-8")).df()
            except Exception as error:
                print(f"[FALLO] {name}: error al ejecutar -> {str(error).splitlines()[0][:150]}")
                failures += 1
                continue
            csv_text = frame.to_csv(index=False, lineterminator="\n")
            (RESULTS_DIR / f"{name}.csv").write_text(csv_text, encoding="utf-8", newline="\n")
            current[name] = fingerprint(csv_text)
            if not args.check:
                print(f"[ OK  ] {name}: {len(frame)} filas -> results/{name}.csv")
            elif expected.get(name) == current[name]:
                print(f"[ OK  ] {name}: coincide ({len(frame)} filas)")
            else:
                print(f"[FALLO] {name}: NO coincide con la huella guardada")
                failures += 1

    if args.check:
        missing = sorted(set(expected) - set(current))
        for name in missing:
            print(f"[FALLO] {name}: está en las huellas pero no en queries/")
        failures += len(missing)
        print("\nREPRODUCIBLE" if failures == 0 else f"\nNO REPRODUCIBLE ({failures} problema/s)")
    elif failures == 0:
        FINGERPRINTS.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8", newline="\n")
        print("Huellas guardadas en results/fingerprints.json")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
