# Informe: ¿qué rasgos del texto distinguen las reseñas exigentes de Yelp?

## 1. Pregunta

En las reseñas de Yelp, ¿qué rasgos del texto distinguen a las reseñas exigentes (1-2 estrellas) de las
generosas (4-5 estrellas)? Subpreguntas en [question.md](question.md).

## 2. Datos

- Origen: Hugging Face `Yelp/yelp_review_full`, revisión `c1f9ee93…` (fijada en `scripts/download_data.py`).
  Términos de Yelp: uso no comercial.
- **n = 700.000 reseñas** (650.000 train + 50.000 test, se analizan juntas), **140.000 por estrella**,
  sin textos nulos, vacíos ni repetidos (`results/00_perfil.csv`). No se descarta ninguna fila.
- Columnas: solo texto y estrellas. No hay negocio, ciudad, fecha ni usuario.

## 3. Método

1. `download_data.py` une train y test, añade `row_id` y `stars = label + 1` y **decodifica el texto**,
   que viene con escapes de JSON escritos como caracteres (`results/01_trampas_formato.csv`):
   350.784 de 700.000 reseñas llevan `\n` literal, 125.990 `\"` y 16.473 acentos como `é`.
2. `build_features.py` + `features.sql` crean un indicador 0/1 por reseña para 6 temas, exclamaciones,
   mayúsculas y la intención de volver / no volver. Se cuentan **reseñas**, no menciones.
3. Consultas `queries/02`-`06` sobre las 700.000 reseñas; `queries/07`-`09` sobre una muestra
   estratificada de 2.000 (400 por estrella) clasificada con `nlptown/bert-base-multilingual-uncased-sentiment`.
4. Revisión manual de 80 coincidencias (`queries/10`, veredictos en `results/revision_manual_veredictos.csv`,
   precisión en `results/11_precision_lexicos.csv`).
5. `reproduce.py --check` → REPRODUCIBLE; `verify.py` → 26 de 26 comprobaciones cuadran (`results/verificacion.csv`).

## 4. Resultados

**Respuesta corta.** Las reseñas exigentes son más largas, hablan más de **esperas**, del **gerente/dueño**
y de **no volver**, y usan más palabras en MAYÚSCULAS. Las generosas usan más exclamaciones y
«will be back». Personal y precio aparecen en todos los niveles: su diferencia es menor o depende de la
longitud. Un modelo que solo lee el texto acierta la estrella exacta en el 60,5 % de los casos y a ±1 en el 94,3 %.

### 4.1 Longitud (subpregunta 1) — `results/02_longitud_por_estrellas.csv`

| Estrellas | n | Mediana de palabras | P25-P75 |
|---|---|---|---|
| 1 | 140.000 | 109 | 57-198 |
| 2 | 140.000 | 117 | 64-201 |
| 3 | 140.000 | 108 | 59-184 |
| 4 | 140.000 | 95 | 50-165 |
| 5 | 140.000 | 75 | 40-136 |

Las reseñas de 5 estrellas son las más cortas; la de 2 estrellas, la más larga.

### 4.2 Temas (subpregunta 2) — `results/03_temas_por_estrellas.csv` y `results/04_…`

% de reseñas que mencionan cada tema (n = 140.000 por fila):

| Estrellas | Personal | Espera | Precio | Limpieza | Comida | Gerencia |
|---|---|---|---|---|---|---|
| 1 | 51,7 | 33,0 | 35,6 | 8,4 | 38,1 | 19,9 |
| 2 | 53,1 | 26,7 | 41,6 | 8,3 | 52,9 | 9,6 |
| 3 | 48,0 | 19,9 | 41,1 | 8,3 | 52,0 | 5,0 |
| 4 | 46,0 | 16,2 | 35,5 | 8,1 | 48,8 | 4,7 |
| 5 | 44,5 | 13,5 | 26,4 | 7,2 | 39,1 | 7,4 |

**Controlando la longitud** (`queries/04`, mismo tramo de palabras):

- **Espera**: la diferencia se mantiene en todos los tramos. 1-50 palabras: 13,0 % en 1★ (n = 29.894) frente a
  3,8 % en 5★ (n = 46.800). 201+ palabras: 57,7 % (n = 34.304) frente a 35,6 % (n = 18.115).
- **Gerencia**: se mantiene. 201+ palabras: 36,7 % en 1★ frente a 14,6 % en 5★. Forma de U: sube otra vez en
  5★; en la revisión manual, 8 de 10 menciones en 5★ eran elogios al gerente o al dueño.
- **Personal**: en reseñas cortas **la diferencia desaparece** (1-50 palabras: 34,1 % en 1★ y 36,0 % en 5★;
  51-100: 44,4 % y 43,3 %). Solo aparece en reseñas largas (201+: 70,6 % y 61,1 %). La diferencia global
  (51,7 % frente a 44,5 %) se debe en buena parte a que las de 1★ son más largas.
- **Precio y comida**: máximos en 2-3★ (precio 41,6 % y 41,1 %; comida 52,9 % y 52,0 %), no en 1★.
  Las reseñas de 1★ hablan menos de la comida que las de 2-3★ en todos los tramos.
- **Limpieza**: diferencias de 1,6 puntos o menos entre estrellas dentro de cada tramo: no distingue niveles.

### 4.3 Intensidad e intención (subpregunta 3) — `results/05_intensidad_por_estrellas.csv`

| Estrellas | n | % con «!» | «!» por 100 palabras | % con MAYÚSCULAS | % no volverá (n) | % volverá (n) |
|---|---|---|---|---|---|---|
| 1 | 140.000 | 43,0 | 1,04 | 28,6 | 11,76 (16.469) | 0,40 (555) |
| 2 | 140.000 | 31,5 | 0,52 | 19,5 | 6,51 (9.116) | 0,75 (1.054) |
| 3 | 140.000 | 33,2 | 0,56 | 15,5 | 1,05 (1.465) | 2,20 (3.085) |
| 4 | 140.000 | 49,9 | 1,06 | 16,1 | 0,12 (163) | 6,10 (8.535) |
| 5 | 140.000 | 62,1 | 1,84 | 19,3 | 0,10 (137) | 7,11 (9.959) |

- Las exclamaciones forman una U: más en 5★ (62,1 %), después 1★ (43,0 %), mínimo en 2-3★.
  La exclamación marca emoción, no enfado.
- Las MAYÚSCULAS sí son más propias de 1★ (28,6 % frente a 15,5-19,5 % en el resto).
- «No volveré» es el rasgo más polarizado: 11,76 % en 1★ y 0,10 % en 5★. Ojo con los niveles 4-5:
  la revisión manual muestra que allí casi todo es falso positivo (§5).

### 4.4 Las reseñas de 3 estrellas (subpregunta 4) — `results/06_tres_estrellas.csv`

Exigentes = 1-2★ (n = 280.000), tres = 3★ (n = 140.000), generosas = 4-5★ (n = 280.000).
Posición 0 = como las exigentes, 1 = como las generosas.

| Indicador | Exigentes | 3★ | Generosas | Posición |
|---|---|---|---|---|
| Espera | 29,9 | 19,9 | 14,9 | 0,66 |
| No volverá | 9,1 | 1,0 | 0,1 | 0,90 |
| Personal | 52,4 | 48,0 | 45,3 | 0,62 |
| Volverá | 0,6 | 2,2 | 6,6 | 0,27 |
| Mediana de palabras | 113 | 108 | 84 | 0,17 |
| Exclamación | 37,3 | 33,2 | 56,0 | −0,22 |
| Mayúsculas | 24,1 | 15,5 | 17,7 | 1,34 |
| Precio | 38,6 | 41,1 | 31,0 | −0,32 |

Las de 3★ **no son un punto medio**: se parecen a las generosas en las quejas (espera, no volver) pero a las
exigentes en la longitud y en que no dicen que volverán. Son las menos emocionales (menos exclamaciones y
mayúsculas que ambos extremos) y las que más hablan de precio: una reseña «tibia» que razona más que se queja.
Comida y limpieza no se interpretan (diferencia entre extremos < 2 puntos).

### 4.5 Texto frente a estrellas (subpregunta 5) — `results/08_…` y `results/09_modelo_acierto.csv`

Muestra estratificada, n = 2.000 (400 por estrella):

| Estrellas reales | n | % acierto exacto | % a ±1 estrella | Sesgo medio (pred − real) |
|---|---|---|---|---|
| 1 | 400 | 74,0 | 95,0 | +0,33 |
| 2 | 400 | 51,0 | 91,0 | +0,33 |
| 3 | 400 | 47,0 | 94,0 | +0,15 |
| 4 | 400 | 53,0 | 95,8 | +0,10 |
| 5 | 400 | 77,3 | 95,5 | −0,32 |
| **Total** | **2.000** | **60,5** | **94,3** | **+0,12** |

El texto basta para distinguir los extremos (74,0 % y 77,3 %), pero los niveles intermedios se confunden con
sus vecinos: de 400 reseñas de 2★, el modelo puso 106 en 3★; de 400 de 4★, 125 en 5★. Errores graves
(1★ ↔ 5★) son raros: 3 reseñas de 1★ predichas como 5★ y 6 de 5★ como 1★.

## 5. Limitaciones

- **Reparto artificial**: 140.000 por estrella. Nada aquí dice qué proporción de reseñas reales es negativa.
- **Sin metadatos**: no se puede separar restaurantes de médicos, ciudades o años. Lo que parece un rasgo de
  la exigencia puede ser un rasgo del tipo de negocio.
- **Léxicos imperfectos** (`results/11_precision_lexicos.csv`, 10 fragmentos por caso, revisados por Claude y
  pendientes de confirmar por quien entrega):
  no volverá en 1★ 10/10; **en 4-5★ 1/10** (hipótesis, dobles negaciones, otros locales); volverá en 5★ 10/10,
  en 1-2★ 5/10; espera en 1★ 7/10, en 5★ 5/10 (duraciones y distancias); personal en 1★ 9/10.
  Consecuencia: los porcentajes de espera y de volver/no volver en los niveles donde son raros están
  **inflados por falsos positivos**; las diferencias entre extremos son, si acaso, mayores de lo que se ve.
  Con 10 fragmentos por caso la precisión es solo orientativa.
- **Solo inglés y patrones ASCII**: el `\b` de DuckDB no reconoce letras acentuadas como parte de palabra.
- **Modelo**: entrenado con reseñas de productos (no de Yelp), solo lee los primeros 512 tokens y se evaluó en
  2.000 reseñas. Se tardó 1.275 s en CPU en clasificarlas; ejecutarlo en otro ordenador puede dar alguna
  predicción distinta (`classify_sample.py --check` lo mide).
- **Asociación, no causa**: que el gerente aparezca más en 1★ no significa que cause la mala nota.
- **Ruido de etiquetas**: hay reseñas negativas con 5★ (row_id 604444) y 3.136 reseñas de menos de 5 palabras.

## 6. Cómo se ha comprobado cada resultado

| Resultado | Comprobación |
|---|---|
| Totales (700.000; 140.000 por estrella) | Ficha del dataset + `verify.py`: la suma de n de 00, 02, 03, 04 y 05 da 700.000 |
| Limpieza del texto | 0 fallos de decodificación en 700.000; `queries/01` compara antes/después |
| % personal y «no volverá» por estrella | Recalculados en `verify.py` con Python `json.loads` + `re` (otro decodificador y otro motor de expresiones regulares): coinciden en las 5 estrellas |
| Medianas de longitud | Recalculadas en Python: coinciden |
| Léxicos | Revisión manual de 80 fragmentos (`queries/10`, `results/11`) |
| Efecto de la longitud | `queries/04`: misma comparación dentro de cada tramo |
| Modelo | Diagonal de la matriz (1.209) = recuento en pandas; muestra con 400 por estrella |
| Reproducibilidad | `reproduce.py --check` → REPRODUCIBLE (huellas en `results/fingerprints.json`) |
| MCP | Probado: la lectura devuelve 140.000 por estrella y un `CREATE TABLE` se rechaza por solo lectura |

## 7. Errores de la IA detectados y corregidos

| # | Qué hizo mal Claude | Cómo se detectó | Qué se cambió para que no vuelva a pasar |
|---|---|---|---|
| 1 | Primeras búsquedas sobre `text` sin limpiar: `\bservice\b` perdía 9.033 reseñas por el `\n` literal | Perfilado: 350.784 reseñas con `\n` literal | Columna `text_clean`; regla 1 de CLAUDE.md; skill `yelp-reviews-data` |
| 2 | Afirmó que los acentos se habían perdido («caf» en 844 reseñas, recuento de la exploración sobre `text` sin pasar a minúsculas; no está en `results/`) | Al buscar todas las barras invertidas aparecieron 16.473 reseñas con `é` | Decodificación JSON completa del texto |
| 3 | Después afirmó que la decodificación arreglaba `\bcaf\b`; era falso (1.349 → 1.354) | `queries/01` mostró que la cifra casi no cambiaba; una prueba aislada confirmó que el `\b` de DuckDB es solo ASCII | Corregido en CLAUDE.md y la skill; aviso de no usar `\b` con palabras acentuadas |
| 4 | Copió en CLAUDE.md medianas de longitud de una prueba sobre texto sin limpiar (108/74 en vez de 109/75) y un recuento incompleto de «can't wait» (6.019 en vez de 7.910) | Al cuadrar la documentación con `results/02` y `results/01` | Regla 12: ninguna cifra que no salga de `results/`, nunca de la exploración |
| 5 | Léxico de espera con falsos positivos («wait staff», «happy hour», horarios, distancias) y de «volverá» con negaciones («I doubt I will go back») | Revisión manual de la primera versión del léxico (unos 4 de 10 correctos en espera 5★ y 3 de 10 en volverá 1-2★; esa muestra no se conservó porque cambió con el léxico) | Exclusiones en `features.sql`; nueva revisión sobre la muestra vigente (5/10 y 5/10); precisión publicada en `results/11` |
| 6 | La consulta de revisión mostraba el fragmento de la **primera** aparición de la palabra, no la que había casado (enseñaba «wait staff» ya excluido) | Al leer los fragmentos, uno contradecía la exclusión recién añadida | La tabla guarda el contexto que vio el patrón (`m_*`), y la revisión lo lee de ahí |
| 7 | `verify.py` marcó fallo 60,5 frente a 60,4 en el acierto del modelo | Era 1.209/2.000 = 60,45: DuckDB y Python redondean distinto el medio | La verificación compara recuentos, no porcentajes redondeados |
| 8 | Sumas con decimales (`16568.0`) en los CSV | Al leer `results/05` | `CAST(sum(...) AS BIGINT)` en las consultas |

## 8. Cómo reproducirlo

```bash
uv sync
uv run scripts/download_data.py
uv run scripts/build_features.py
uv run scripts/reproduce.py --check
uv run scripts/verify.py
# opcional (≈ 20 min en CPU): uv run scripts/classify_sample.py --check
```
