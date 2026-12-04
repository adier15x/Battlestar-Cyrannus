# Plan de implementación

La rama parte de `86a45ab1634f7ad80a9fe175be69287be6573bda`. La unidad de revisión es un módulo funcional. Los CSV se generan con el mismo auditor sobre el estado inicial y el final.

| Módulo | Cambio delimitado | Verificación |
|---|---|---|
| A | Auditor, plazos de hiperespacio, preparación para escaneos y activación temprana del refuerzo de Tylium | Inventario completo, referencias y carga del motor |
| B | Graduación, primeras órdenes y asignación de nuevas partidas | Precios de las cuatro naves de academia y avisos de destino |
| C–D | Dos operaciones asimétricas en rutas conocidas | Objetivos, salidas, estados y reparaciones al reintentar |
| E–F | Información de carrera, requisitos de mando y opciones de especialización | Acciones nativas y conservación de las licencias y comisiones existentes |
| G–H | Mercado, despachos y consecuencias regionales; historia civil en C y recuperación Cylon en D | Fechas, condiciones de noticias, política de recuperación y preservación del tráfico |
| I | Auditoría final, comparación, pruebas, parche incremental | Carga del motor, pruebas autorizadas y verificación del ZIP |

## Riesgos registrados antes de modificar

- Reducir la asignación de academia altera la liquidez de pilotos nuevos. Se vuelve a calcular el precio equipado en los dos astilleros. Las cuentas de pilotos existentes se conservan porque el saldo se define en `start`.
- Los cambios de plazos y oferta afectan nuevas instancias. Las misiones activas de partidas guardadas se deserializan con sus parámetros guardados. Evitamos migraciones que cambien objetivos o fechas de una misión en curso.
- Una operación de mando puede pedir una capacidad real al aceptar. Hay que distinguir la capacidad de la nave insignia de haber recibido un rango; conservar alternativas de escolta cuando el objetivo lo permite.
- Las nuevas incidencias regionales están limitadas en espacio y tiempo. La fase de recuperación repone el precio base; se preservan astilleros, gobiernos, saltos y activos originales.
- Los identifi­cadores y estados existentes permanecen estables. Los estados añadidos usan un prefijo propio. El parche incluye los archivos cambiados y se aplica sobre la revisión base.
