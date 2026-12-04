# Auditoría inicial

Revisión de partida [86a45ab](https://github.com/adier15x/Battlestar-Cyrannus/tree/86a45ab1634f7ad80a9fe175be69287be6573bda), comprobada contra Endless Sky 0.11.4. Se leyó el complemento completo y se clasificaron las 1.001 definiciones de misión. Esta cifra incluye misiones invisibles que aplican estados, encargos repetibles y contenido del laboratorio. El inventario no equivale al número de capítulos jugables.

## Métricas de partida

- 90 archivos en `data/`, tres inicios, 169 eventos, 305 noticias, 65 declaraciones de sistema, 106 de planeta y 116 de flota.
- 2.491 referencias a estados de misión en las fases `to`, incluidas las exclusiones y las alternativas. Ningún ciclo de dependencias positivas directas, misión duplicada ni referencia estructural inválida en las comprobaciones del auditor con datos base.
- Desde los objetivos de NPC y las etapas de misión se cuentan 137 misiones con `kill`, 224 con `save`, 74 con `accompany`, 61 con `assist`, 47 con `board`, 32 con `scan cargo` y 9 con `scan outfits`. Una misión puede contar en varias categorías. La abundancia de `save` también recoge grupos auxiliares, no 224 historias de escolta.
- 22 grupos comparten origen, destino y firma de objetivos dentro de un mismo archivo. Son candidatos para revisión manual, porque las consecuencias y los personajes pueden diferenciarlos.
- 12 pagos fijos superan o igualan cuatro veces la mediana de su archivo. Las operaciones de alto mando, premios de inversión y ayudas del laboratorio requieren contexto antes de rebajar un pago.
- 130 líneas visibles con caracteres no ASCII y una señal de lenguaje de desarrollo según los patrones publicados. Cuatro referencias a `BSG Internal Yard Service` aparecen en componentes internos; se conservan para revisión de la distribución de esos equipos.

## Hallazgos comprobados y efectos

| Caso | Evidencia inicial | Efecto |
|---|---|---|
| Intercepción Cylon de Tylium | `tylium_run.txt:102–142`; seis días fijos. Sector Cylon → Asterion Rim → Ragnar Belt → Forgewater → Tylium Steps → Corredor de Cyrannus son cinco saltos; el informe exige volver. | Bloqueo con la configuración normal de hipermotor. Un motor de salto especial puede cambiar la ruta. |
| Refuerzo que caduca antes del ascenso | `tylium_run.txt:91–96` y `living_universe.txt:2456–2463`. El temporizador anunciaba ocho días, pero la flota pedía el nivel regional 3. | Una entrega temprana puede terminar sin que nunca aparezca la patrulla que anuncia el parte. |
| Escáner sin comprobación | `ghost_convoy.txt:1,897` y `undertow_prelude.txt:354,424`. Dos capítulos requieren carga y dos permiten la vía de equipamiento. | Podía aceptarse una salida o una elección que el equipo actual no podía completar. |
| Financiación de academia | `pilot_starts.txt` daba 5.853.000 créditos después de la rebaja de las naves. La salida cuesta 2.040.000 o 2.453.000 en el motor. | Sobraban 3.400.000–3.813.000 créditos antes del primer servicio. |
| Alcance de la economía | El corredor de Tylium ya tiene mercados rentables, pero mucho tráfico temprano carece de efecto acumulado visible. La guerra logística se concentra en los desbloqueos de Wayfarer y Lantern. | La conexión entre papel del piloto y economía se descubre tarde. |

El análisis de rutas usa enlaces de hiperespacio declarados. Los filtros de reputación, la nave, el combustible, las decisiones y estados simultáneos requieren una partida. El auditor usa archivos actuales y no convierte una advertencia heurística en un bloqueo confirmado.
