# Pregunta de investigación

**En las reseñas de Yelp, ¿qué rasgos del texto distinguen a las reseñas exigentes (1-2 estrellas) de las generosas (4-5 estrellas)?**

Dataset: [`Yelp/yelp_review_full`](https://huggingface.co/datasets/Yelp/yelp_review_full), 700.000 reseñas en inglés (650.000 de train + 50.000 de test) con su puntuación de 1 a 5 estrellas.
Solo hay dos columnas: el texto y las estrellas. No hay negocio, ciudad, fecha ni usuario, así que la pregunta se limita a lo que dice el texto.

## Subpreguntas

1. **Longitud.** ¿Cambia la longitud de la reseña (en palabras) según las estrellas? → `queries/02`
2. **Temas.** ¿Qué temas (personal/servicio, espera, precio, limpieza, comida, gerencia) aparecen en más reseñas exigentes que generosas? ¿Se mantiene la diferencia al comparar reseñas de la misma longitud? → `queries/03`, `queries/04`
3. **Intensidad e intención.** ¿Qué marcas de intensidad (exclamaciones, palabras en MAYÚSCULAS) y qué frases de intención («never again», «will be back») acompañan a cada nivel? → `queries/05`
4. **El punto medio.** ¿Las reseñas de 3 estrellas se parecen más, en estos rasgos, a las exigentes o a las generosas? → `queries/06`
5. **Texto frente a estrellas.** ¿Un modelo de sentimiento que solo lee el texto llega a las mismas estrellas que puso el cliente? ¿En qué niveles falla más? → `queries/07`, `queries/08`, `queries/09`

## Qué NO puede responder este dataset

- Qué proporción real de reseñas de Yelp es negativa: el dataset está **equilibrado a propósito** (140.000 reseñas por estrella).
- Diferencias por tipo de negocio, ciudad o año: esas columnas no existen.
- Causas: que un tema aparezca más en las reseñas de 1 estrella no prueba que sea la causa de la mala puntuación.
