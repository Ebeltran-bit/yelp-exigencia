"""
Crea .mcp.json (no se sube a GitHub) a partir de .mcp.json.example.

    uv run scripts/make_mcp_config.py

El ejemplo usa la ruta relativa data/analysis.duckdb. Este script la cambia por la
ruta absoluta de TU copia del repositorio, para que el servidor encuentre la base
aunque Claude Code lo arranque desde otra carpeta. Comprueba además que la
configuración es de solo lectura (sin --read-write).
"""

import json
import sys

from common import DATABASE_PATH, ROOT

EXAMPLE = ROOT / ".mcp.json.example"
OUTPUT = ROOT / ".mcp.json"


def main():
    config = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    args = config["mcpServers"]["duckdb"]["args"]
    if "--read-write" in args:
        sys.exit("[FALLO] .mcp.json.example tiene --read-write: el servidor debe ser de solo lectura.")
    args[args.index("--db-path") + 1] = DATABASE_PATH.as_posix()
    OUTPUT.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"  Creado .mcp.json (solo lectura) apuntando a {DATABASE_PATH.name}")
    if not DATABASE_PATH.exists():
        print("  Aviso: la base aún no existe. Ejecuta download_data.py y build_features.py.")


if __name__ == "__main__":
    main()
