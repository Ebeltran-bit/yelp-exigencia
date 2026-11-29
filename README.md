# ¿Qué distingue a una reseña exigente de Yelp?

Práctica «Tu analista de Big Data con IA» (Seminario Big Data con IA). Análisis de las 700.000
reseñas de [`Yelp/yelp_review_full`](https://huggingface.co/datasets/Yelp/yelp_review_full) con
DuckDB, Claude Code y un modelo de Hugging Face, hecho para que cualquiera pueda repetirlo.

- Pregunta y subpreguntas: [question.md](question.md)
- Informe con resultados, limitaciones y errores de la IA: [report.md](report.md)
- Reglas para Claude: [CLAUDE.md](CLAUDE.md) · Skills: [.claude/skills/](.claude/skills/)

## Requisitos

Git, [uv](https://docs.astral.sh/uv/getting-started/installation/) y unos 4 GB libres (carpeta `data/` ≈ 2,2 GB,
modelo ≈ 700 MB, PyTorch). Para trabajar con Claude, [Claude Code](https://code.claude.com/docs/en/setup).
uv instala Python 3.12 y las versiones exactas de `uv.lock`; no hace falta nada más.

## Repetir el análisis paso a paso

Todos los comandos se lanzan **desde la raíz del repositorio**.

1. Instalar el entorno:

   ```bash
   uv sync
   ```

2. Descargar los datos (≈ 320 MB, revisión fijada) y crear `data/analysis.duckdb` con la tabla `reviews`
   (decodifica los escapes del texto en `text_clean`). Termina con fallo si no hay 650.000 + 50.000 filas:

   ```bash
   uv run scripts/download_data.py
   ```

3. Calcular los indicadores de texto por reseña (tabla `review_features`, léxicos en `scripts/features.sql`):

   ```bash
   uv run scripts/build_features.py
   ```

4. *(Opcional, lento: unos 21 minutos en una CPU i7 de 6 núcleos)* Volver a clasificar la muestra de 2.000 reseñas con el modelo.
   Sus predicciones ya están en `results/model_predictions.csv`; con `--check` se comprueba que salen iguales:

   ```bash
   uv run scripts/classify_sample.py --check
   ```

5. Ejecutar todas las consultas de `queries/` y comparar con las huellas del autor. Tiene que terminar en
   **REPRODUCIBLE**:

   ```bash
   uv run scripts/reproduce.py --check
   ```

6. Comprobaciones independientes (recalcula cifras con Python en vez de DuckDB y cuadra totales):

   ```bash
   uv run scripts/verify.py
   ```

Para trabajar con una muestra pequeña mientras se prueba algo: `uv run scripts/download_data.py --max-rows 5000`
(después vuelve a ejecutarlo sin `--max-rows` para el análisis real; `reproduce.py --check` fallará con la muestra).

## MCP de DuckDB (solo lectura)

`.mcp.json.example` configura el servidor `mcp-server-motherduck@1.1.0` sobre `data/analysis.duckdb`
**en solo lectura** (es el modo por defecto y no se pasa `--read-write`), con un máximo de 200 filas y
20.000 caracteres por respuesta para no gastar cuota. No contiene rutas de ningún ordenador. Para usarlo:

```bash
uv run scripts/make_mcp_config.py
```

Crea `.mcp.json` (ignorado por Git) con la ruta absoluta de tu copia. Abre `claude` en la raíz del
repositorio, acepta el servidor `duckdb` y compruébalo con `/mcp`.

## Estructura

| Ruta | Contenido |
|---|---|
| `scripts/download_data.py` | Descarga (revisión fijada), une train y test, añade `row_id` y `stars`, limpia el texto |
| `scripts/features.sql`, `scripts/build_features.py` | Indicadores por reseña: temas, intensidad, intención de volver |
| `scripts/classify_sample.py` | Modelo `nlptown/bert-base-multilingual-uncased-sentiment` sobre la muestra de `queries/07` |
| `scripts/reproduce.py` | Ejecuta `queries/*.sql`, guarda `results/*.csv` y sus huellas |
| `scripts/verify.py` | Recalcula cifras por otro camino y guarda `results/verificacion.csv` |
| `queries/` | Una consulta por resultado, numeradas en el orden del informe |
| `results/` | Resultados que respaldan cada cifra del informe, huellas y veredictos de la revisión manual |

## Datos y licencia

Los datos **no** están en el repositorio: se descargan con el paso 2. Los términos de Yelp solo permiten
uso no comercial. `results/` guarda únicamente agregados, `row_id` y fragmentos de 160 caracteres de
80 reseñas para la revisión manual.
