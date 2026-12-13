# Némesis y escuadrones recurrentes

Base española `a8e6fcde2c4ec2c169f17d3503897162fc813437`. Las correcciones se aplican a ambas facciones en Endless Sky 0.11.4. Se conservaron los seis identificadores de Némesis y los nombres de los eventos médicos que se guardan en las partidas. [Base española](https://github.com/adier15x/Battlestar-Cyrannus/commit/a8e6fcde2c4ec2c169f17d3503897162fc813437) · [Auditoría anterior de rivalidades](../beyond_the_frontier/SISTEMA_NEMESIS.md)

## Dependencias

| Tramo | Estado y conexiones |
| --- | --- |
| Sitio de Ragnar XV y Lost Routes XVII | El convoy principal habilita la investigación. En cada facción, el segundo transporte de Ragnar aporta una rama del registro de pasajeros. Ahora es posible informar si queda atrás. Si se pierde por destrucción o captura, XVII conserva su rama del señuelo. |
| Lost Routes XVIII, Hera Gateway | XVII completada y reputación de la facción no negativa. La escolta es obligatoria. Desafiar impone destruir o capturar el caza. Proteger permite dejarlo escapar. La pérdida de la nave del rival persiste si se repite la misión. |
| Lost Routes XIX, Armisticio | XVIII completada y tres días desde el informe. Un único rival debe caer si queda pendiente. Si el rival ya cayó y la misión se repite, queda el mensajero. |
| Lost Routes XX, Ragnar Belt | XIX completada y cinco días desde el informe. En duelo hay un buque de línea hostil. En tregua se protege al buque de línea y se neutralizan los dos atacantes. La finalización marca `closed`. Aborto y fallo eliminan la elección de tregua de ese intento. |
| Lost Routes XXI y Undertow | XXI conserva el requisito habitual de XX completada. Undertow cruza ese requisito con `truce` para dar apoyo del oficial de relevo. Se mantuvo la compatibilidad con partidas completadas antes de que existiera `closed`. |
| Rutas y despliegues del escuadrón | Operaciones iniciales, Convoy Fantasma, Ragnar, Lost Routes XVII, campaña de sector y Changing Front, progresión de vuelo, Undertow, Lantern, Meridian, custodia, logística, defensa de sector y Wayfarer. La reserva del vuelo también protege comisiones y variantes que consultan `deployed`. |

La rivalidad reacciona a decisiones y pérdidas mediante ramas predefinidas. La IA nativa pilota cada nave. XVIII registra `challenge` y la primera pérdida. En XIX, la campaña Colonial presenta a Kestrel en otro casco, con un diálogo específico si se registró una captura en Hera. En la campaña Cylon, la pérdida de la Capitana Mara Venn da paso a la Teniente Tamsin Roe. Una inhabilitación sola se queda como estado táctico. `kill` de un NPC admite destrucción o captura del jugador. Una destrucción por terceros cuenta para el objetivo cuando el motor entrega el evento. La Kestrel antagonista usa `bsg nemesis colonial …`. Nora «Kestrel» Venn usa `bsg wing colonial kestrel …`; las dos identidades conservan estados separados. Bastion sigue sin infraestructura de resurrección para las bajas de Mnemosyne. [Objetivos y eventos de NPC](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/NPC.cpp)

## Ciclo del escuadrón

El mismo flujo se aplica a Kestrel, Patch, Glass y Match (Peregrine) y a Vector, Murmur, Facet y Ember (Mnemosyne). El despliegue pertenece al vuelo y la salud pertenece a cada piloto.

```mermaid
flowchart LR
    A[Asignación del vuelo] --> B[Piloto disponible]
    B --> C[Despliegue autorizado]
    C --> D[Inhabilitado y en recuperación]
    C --> E[Baja confirmada]
    C --> F[Desaparecido o capturado]
    D --> G[Reparación del casco]
    G --> D
    D --> H[Alta médica al vencer el plazo]
    D --> E
    D --> F
    F --> I[Custodia verificada e intercambio]
    I --> D
    H --> B
    E --> J[Memorial registrado una vez]
    B --> K[Conversación de amistad]
    K --> J
```

| Estado | Lectura y escritura |
| --- | --- |
| `assigned` | Asignación del vuelo en la base de su facción. La escolta y la elección de un explorador en logística también la comprueban. |
| `deployed` | Se reserva al aceptar un despliegue. La misión propietaria libera la reserva al completar, abortar o fallar. El control invisible de aterrizaje de partidas antiguas solo libera reservas que carecen de una misión propietaria activa. |
| `damaged`, `recovering`, `recovery due` | Inhabilitar abre una recuperación y guarda el día de alta. La asistencia quita el daño del casco. En el siguiente punto de reevaluación de NPC, una escolta en recuperación se retira del despliegue. |
| `dead`, `missing` | Una destrucción confirma la baja. Una captura deja abierto el expediente. Cancelan estados intermedios. Custodia verificada e intercambio permiten el regreso de un desaparecido cuando procede. |
| `returned` | Aviso de alta pendiente de presentar en el puerto correspondiente. Solo puede activarlo una recuperación que haya vencido y cuyo piloto siga disponible. Un nuevo ingreso médico consume el aviso anterior. |
| `trusted`, `notified` | La conversación de amistad habilita un recuerdo personal en el memorial. La presentación del memorial conserva su marca de notificación. Patch y Murmur incorporados tarde reciben el expediente de la baja sin consumir su futuro memorial. |

## Hallazgos y correcciones

| Clasificación | Evidencia y cambio |
| --- | --- |
| Error confirmado · recuperación | Los ocho eventos ponían `returned` a 1 sin comprobar la muerte o captura. Una baja y una recuperación pendiente podían coexistir. Ahora el evento valida la salud y el plazo, y los manejadores limpian las marcas temporales de bajas. |
| Riesgo confirmado en la lógica · recuperación concurrente | El alta antigua podía resolver una recuperación posterior. El nuevo día de alta se comprueba con la fecha del motor. Una reparación local conserva la convalecencia. |
| Error confirmado · sala del vuelo | La escena ocupada usaba «cualquier piloto presente», mientras la vacía aparecía con «cualquier baja». Ahora las dos condiciones son complementarias e incluyen la recuperación. |
| Error confirmado · disponibilidad | Las escoltas en ciertos trabajos de logística podían aparecer antes de la asignación. Se agregó la condición en las variantes afectadas y en la elección de explorador. Varias presentaciones y la escena de Glass en el arco veterano requerían el estado correcto del hablante. La pista de Glass tiene una versión de archivo. |
| Error confirmado · incorporación tardía | Patch y Murmur se registraban como fallecidos y notificados en la misma escena. Ahora el memorial conserva su propia marca. Si el expediente ya refleja desaparición o recuperación, la incorporación respeta ese estado. |
| Inconsistencia narrativa · Ragnar XV | Un transporte anunciado como opcional seguía siendo obligatorio mientras viviera. Sigue siendo escoltable. Puede quedarse en el sistema sin atascar el informe del convoy principal. La pérdida por captura o destrucción sigue abriendo su pista en XVII. |
| Riesgo potencial · bloqueo heredado | Las misiones de despliegue actuales tenían salida en éxito y fallo; el motor usa el fallo como respaldo de aborto. Dos retiros de una orden antigua limpiaban la reserva aunque esa orden no fuera su propietaria. Se quitó esa limpieza indiscriminada y se creó una recuperación de reservas huérfanas en aterrizajes. |
| Comportamiento intencional · encuentros excluyentes | Un NPC cuyas condiciones de aparición fallan no impone su objetivo. Las variantes de XIX y XX conservan este funcionamiento. XVIII y XIX expresan también la resolución necesaria con condiciones propias, y XIX conserva la pérdida al reintentar. |
| Comportamiento intencional · eventos repetidos | El motor vuelve a ejecutar el mismo evento cuando se programa de nuevo. El bloqueo a una sola ejecución se aplica a cada manejador de NPC instanciado, no al nombre global del evento. |
| Limitación del motor · partidas activas | El motor guarda las misiones ya instanciadas junto con acciones de NPC. Se reconocen los eventos médicos pendientes por su nombre y los objetivos base se conservan. Un despliegue antiguo activo puede conservar los manejadores y objetivos con los que se guardó hasta que se cierre o reintente. |
| Limitación de datos históricos · memorial | Una partida antigua con Patch o Murmur ya marcado como `notified` puede reflejar tanto una incorporación tardía como un memorial visto. Se conserva esa marca para evitar avisos duplicados. |

Se revisaron los archivos enumerados en la solicitud, además de `changing_front.txt`, `operation_meridian.txt`, `war_logistics.txt`, `operaciones_cyrannus.txt`, `cylon_operations.txt`, `free_berths.txt`, las comisiones y cambios de casco y los trabajos de Frontier que leen la reserva de vuelo. El análisis estructural inspecciona todo `data/`, agrupa las variantes por piloto y misión y coteja la lista de propietarios de la reserva. Las conversaciones históricas, expedientes, récords y memoriales pueden seguir mencionando personas ausentes. [Auditor general](../campaign_evolution/auditar.py) · [Validador del sistema](verificar.py) · [Motor 0.11.4](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/PlayerInfo.cpp)

## Reproducir

```sh
python3 docs/nemesis_escuadrones/verificar.py
python3 docs/campaign_evolution/auditar.py --repo . --vanilla /ruta/squashfs-root --out /tmp/cyrannus-nemesis-estatica --strict
python3 docs/nemesis_escuadrones/probar_motor.py /ruta/squashfs-root/AppRun /ruta/squashfs-root --out /tmp/cyrannus-nemesis-motor
```

El ejecutor nativo usa perfiles temporales y deja un registro por escenario en el directorio de salida. Se puede añadir `--case` varias veces. La [guía en español](PRUEBAS_JUGADORES_ES.md) y la [guía en inglés](PLAYER_TESTS_EN.md) describen los recorridos manuales que amplían los escenarios dirigidos.
