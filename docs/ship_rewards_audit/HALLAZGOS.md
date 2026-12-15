# Auditoría de entregas y nombres de naves

La base de la auditoría es `94f60014b96a25d672605ccc37f6b8013d1d9e1a` en `main`, árbol `2c29347cbda67eafef814feb689478fefb378428`. El clon estaba limpio y alineado con `origin/main`. Se trabajó en `fix/auditoria-entrega-naves` y con el AppImage oficial de Endless Sky 0.11.4.0. [Base auditada](https://github.com/adier15x/Battlestar-Cyrannus/tree/94f60014b96a25d672605ccc37f6b8013d1d9e1a)

## Cobertura

Se recorrieron las 1.079 misiones del árbol completo con el parser de campaña. La comprobación independiente por línea concilió cada nodo `give ship` y `take ship` con el archivo fuente. Hay **186 transferencias declaradas en 135 misiones**, 40 entregas y 49 retiradas de cada facción, y 8 entregas reservadas a pruebas. El inventario incluye una nave inicial del perfil de prueba y 45 NPC vinculados a objetivos de abordaje de naves a la deriva o captura explícita. Los avisos `on capture` de NPC representan el evento y sus efectos. La captura emergente de naves mediante abordaje queda sujeta al motor y no se cuenta como una recompensa del guion. [Inventario](INVENTARIO.csv)

Cada transferencia apunta a un modelo definido y presente en el catálogo nativo. Se cruzaron las cantidades, las opciones con licencias, los disparadores, las condiciones, las ramas de diálogo y los IDs emparejados por modelo o variante. Las 24 evaluaciones tienen un ID por préstamo y dos retiradas por modelo, una al completar la misión y otra al devolverlo tras una interrupción. Las 48 retiradas convencionales de `zz_cyrannus_ship_exchange13.txt` y las dos de custodia de Meridian tienen el ID en la acción de retirada.

El catálogo de naves cargadas muestra tripulación requerida, literas, combustible, masa, espacios, potencia, velocidad y bahías por modelo. El inventario incorpora esos valores. Es una comprobación de configuración de fábrica. Verificar combustible, equipamiento, carga y capacidad de salto de un casco concreto requiere su estado en el guardado. Los ocho cazas añadidos por control de pruebas están documentados como aparatos de hangar.

## P0 · Préstamo estacionado tras interrumpir la evaluación

La misión de devolución buscaba el casco por ID y permitía retirarlo con `unconstrained`, incluso estacionado o fuera del sistema. Su filtro anterior exigía dos naves activas y presentes. Con el préstamo estacionado y una nave propia activa, el motor dejaba pendiente la devolución. El indicador `bsg32 trial active` seguía bloqueando otras asignaciones y evaluaciones.

Se conserva la ruta anterior de dos naves activas. Se añade la ruta en que hay una nave activa de otro modelo. El filtro actúa solo en los 24 expedientes `Trial … Return`. Con únicamente el préstamo activo, el expediente sigue pendiente y el casco permanece disponible. La operación `take ship` coincide por modelo e ID del UUID guardado. Si el jugador renombró el casco, la retirada no compara ese nombre. [Resultado de los casos con guardados aislados](RESULTADOS_PRUEBAS.md) · [Selección de cascos en el motor](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/ShipManager.cpp)

## P1 · Dos retiradas de prototipos de procedencia histórica

`BSG13 Colonial Return line 1` y `BSG13 Cylon Return line 1` piden `bsg13 colonial line hull` y `bsg13 cylon line hull`. La campaña actual no registra esos IDs en ninguna entrega. Development 07 presenta los prototipos como NPC; las comisiones de línea posteriores usan `bsg14 … line hull` para otros cascos. El motor solo ejecuta esas retiradas si el UUID asociado al ID existe. Se conservan los filtros como compatibilidad para un posible guardado previo que contenga el ID. Quitar el filtro permitiría retirar un prototipo legítimo del mismo modelo. No se obtuvo un guardado histórico que contenga esos IDs.

## P2 · Nombres genéricos de servicio

Los nombres ahora quedan definidos en 44 entregas permanentes que antes recibían un nombre aleatorio. Los 24 préstamos reciben indicativos de vuelo y mantienen su número. Los cascos con nombres narrativos adecuados y los nombres técnicos de la zona de pruebas se conservan. La comparación estructural valida que solo cambiaron los nombres de entrega y las 24 guardas. [Tabla antes y después](NOMBRES.md)

## Intercambios, alcance y límites

- Las modernizaciones entregan el nuevo casco en una rama de conversación que registra el avance. La entrega del casco anterior ocurre por separado y requiere el ID del casco asignado, una nave sustituta elegible y autorización. `Ragnar Legacy`, `Afterlight`, Resolute y Continuum conservan sus nombres. En Meridian, la retirada depende de la autorización voluntaria y del expediente de custodia.
- Las licencias siguen siendo condiciones de las opciones y compras cuando así lo especifica el guion. `give ship` no compra una nave ni valida su licencia de astillero. La auditoría conserva los datos de concesión, los requisitos, los importes y la elección de variante.
- Endless Sky empareja la retirada por modelo e ID. Con `with outfits` aplica el tratamiento del motor a los equipos de la variante y el stock. En una retirada de servicio se mantiene el aviso de desmontar los equipos personales. Queda pendiente verificar en una partida completa la conservación efectiva de carga y módulos añadidos en cada situación.
- La venta y la pérdida del casco borran su correspondencia en el motor. La campaña separa el cierre por pérdida del expediente de devolución. El caso de pérdida en un guardado preparado comprueba el cierre del expediente. Vender o perder el casco durante una partida real de prueba sigue pendiente.
- El motor antiguo y el actual distinguen el modelo y el nombre del casco guardado. Los cambios se aplican a entregas nuevas. El lote conserva los IDs y las claves persistentes.
