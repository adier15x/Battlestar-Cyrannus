# Auditoría final

Se conservaron todas las misiones existentes y el equipo naval aprobado. Se compararon los árboles de datos por tokens y estructura, sin contar como modificación un desplazamiento de líneas. Se analizaron 1.001 misiones iniciales, se modificaron 76 y se añadieron 5. Tres son operaciones jugables y dos coordinan el mercado de forma invisible.

## Resultados

| Indicador | Inicial | Final |
|---|---:|---:|
| Definiciones de misión | 1.001 | 1.006 |
| Referencias a estados de misión | 2.491 | 2.499 |
| Eventos | 169 | 173 |
| Noticias | 305 | 311 |
| Misiones con escolta de llegada | 74 | 76 |
| Misiones con abordaje | 47 | 48 |
| Misiones con objetivo de destrucción `kill` | 137 | 137 |
| Líneas visibles no ASCII detectadas | 130 | 0 |
| Marcadores de desarrollo detectados | 1 | 0 |
| Plazos sospechosos por hiperenlaces | 1 | 0 |
| Errores estructurales según el auditor | 0 | 0 |

Los descensos de advertencias se calcularon con la misma versión del auditor. El cero de errores estructurales no equivale a cero defectos jugables. Siguen marcados 22 patrones similares, 12 pagos atípicos y cuatro referencias internas de licencia para evaluación manual.

## Qué cambió al jugar

- Se advierte del escáner antes de comprometer la misión. El preludio conserva la alternativa de destruir la baliza sin exigir el escáner a todas las naves.
- La entrega de Tylium puede activar su refuerzo sin esperar un ascenso. El plazo de intercepción cubre el recorrido mínimo de un piloto con hipermotor y la llegada rival se retrasa para que ocurra después de ese plazo.
- El primer servicio sigue el hilo de la graduación y los dos astilleros conservan la alternativa de reconocimiento. La reducción del saldo inicial afecta únicamente a pilotos nuevos.
- Un piloto Colonial salva a civiles y sostiene un relevo de la refinería. Un piloto Cylon aborda un casco intacto y decide quién puede cotejar la orden. El registro compartido favorece la relación con Puertos Libres; la custodia restringida favorece la reputación Cylon.
- Los consejos de línea mantienen la elección táctica con Glaive o Spectre. La evacuación conjunta reserva la función capital para naves con capacidad real y queda fuera del tronco obligatorio.
- Las interrupciones de Forgewater y Obsidian mueven precios distintos y tienen una fecha de finalización incluso si el jugador nunca acepta un contrato. El texto de los puertos ayuda a elegir la ruta y las noticias siguen los estados.

Las calificaciones de `comparacion_antes_despues.csv` son una revisión de diseño, no métricas de telemetría. En particular no se otorga una mejora de rendimiento sin medirla.
