# Resultados de la auditoría de naves

Se usó Endless Sky 0.11.4.0, AppImage oficial Linux con SHA-256 `9d86f4da134672c191dfdfe5681bea60daa3e42a7928f6e1696406edfca45b22`. La base española es `94f60014b96a25d672605ccc37f6b8013d1d9e1a`. El último commit con cambios jugables es `08bf4d9b825e5bc4d12c3011ee6a9fad70bfb32e`. [Versión del motor](https://github.com/endless-sky/endless-sky/releases/tag/v0.11.4)

## Comprobaciones estáticas y del motor

| Comando o comprobación | Código | Resultado |
| --- | ---: | --- |
| `python3 -B docs/campaign_evolution/auditar.py --repo RUTA --vanilla ../squashfs-root --out SALIDA --strict` | 0 antes y después | 1.079 misiones, 2.808 dependencias y cero errores estructurales. Los 38 hallazgos preexistentes permanecen. El inventario de misiones, las dependencias y los hallazgos coinciden al omitir líneas desplazadas. |
| `AppRun --resources RECURSOS --config PERFIL --ships --loaded --variants` y `cmp` | 0 antes y después | 1.139 filas de naves cargadas, idénticas byte a byte. Los 80 modelos y variantes de las transferencias figuran en el catálogo. |
| `python3 -B docs/ship_rewards_audit/inventariar.py --ships EXPORTACION --out INVENTARIO.csv` | 0 | Las 186 transferencias del árbol coinciden con la búsqueda por línea. El inventario total incluye 46 filas de contexto. |
| `python3 -B docs/ship_rewards_audit/verificar.py --base ../spanish-ship-baseline` | 0 | 68 nombres y 24 guardas modificados. Los demás nodos de juego coinciden. |
| `bash docs/campaign_evolution/probar_motor.sh ../squashfs-root/AppRun ../squashfs-root` | 0 antes y después | El recurso nativo cargó sin errores. Los inicios Colonial y Cylon compraron la primera nave y aceptaron la incorporación. |

## Escenarios nativos de entrega y compatibilidad

| Escenario | Resultado |
| --- | --- |
| Modernización ligera Colonial y Cylon, dos opciones por facción | Pasaron las cuatro. Se comprobó un solo casco del modelo de la opción elegida, el nombre persistido, el ID y el UUID. Las naves y el piloto salieron del puerto con la asignación. |
| Aplazar modernización ligera | Pasó en ambas facciones. Las dos variantes entregables seguían ausentes y el registro de asignación no se activó. |
| Modernización de escolta | Pasó antes y después en ambos bandos con las ofertas de campaña restauradas en guardados de prueba. Se registró el reemplazo con su UUID, y la Scythe o la Wraith ya poseída siguió presente. La rama actual guardó Juramento de Picon y Erebo. |
| Ascenso 05 | Pasó en ambas facciones con la licencia correspondiente y un solo casco. Resolute y Continuum mantuvieron sus nombres en los guardados. |
| Aceptación del préstamo de evaluación 1 | Pasó con las ofertas reales de Colonial y Cylon. El motor activó la misión, entregó un casco y dejó la nave previa en la flota. Se verificaron el nombre, el ID y el UUID tras el despegue. |
| Creación de guardados de préstamo | Pasó en ambas facciones con el nodo real de entrega en una misión auxiliar aislada. El guardado registra el modelo y enlaza el ID con su UUID. En la base el nombre es Unidad de evaluacion 1. En el lote los nombres son Peregrine E-01 y Mnemosyne E-01. |
| Devolución con un préstamo estacionado y otra nave activa | Se reprodujo el bloqueo en ambas facciones en la base. Con el lote, el motor retiró el casco asignado y cerró el expediente. |
| Préstamo renombrado junto a otro casco del mismo modelo | La base conservó el expediente y ambos cascos estacionados. Con el lote salió únicamente el UUID prestado. El guardado preservó el casco legítimo y su nombre. |
| Préstamo como última nave activa | Pasó antes y después en ambas facciones. La guarda conserva el casco y mantiene el expediente pendiente. |
| Estado posterior a una pérdida | Pasó antes y después en ambas facciones. El motor cerró el expediente al cargar un perfil preparado sin el casco ni su UUID y conservó la nave habitual. |

Las pruebas de devolución parten de pilotos creados y guardados en la revisión anterior. Usan solo copias aisladas. Se prepara el estado de estacionamiento, nombre o pérdida y se repone en la cola de ofertas el nodo de campaña correspondiente, con su condición y su acción íntegras. En una partida el motor vuelve a calcular esa cola al aterrizar. El escenario deja al motor ofertar y ejecutar el nodo y lee la flota en el nuevo guardado. Los guardados externos que ya tengan una oferta en caché pueden conservar la versión anterior hasta la siguiente escala que regenere ofertas. La prueba de pérdida representa el estado posterior a una pérdida, una captura del casco o una venta. La acción que produjo ese estado no se simula como completada.

Las ejecuciones exploratorias que intentaron abrir el préstamo y la modernización directamente desde un piloto nuevo terminaron en aserciones de oferta o agotaron el tiempo de interacción. Las ejecuciones se conservaron con sus perfiles y salidas. El motor también emitió avisos de máscaras de colisión repetidas durante algunos casos de recarga, tanto en la base como con el lote.

## Pendientes

- Pendiente completar el objetivo de una evaluación de punta a punta y ejecutar la devolución normal, el aborto manual y la venta, captura o destrucción en vuelo. Las pruebas de devolución verifican los estados guardados posteriores y los 24 bloques se cotejaron estáticamente.
- Pendientes la transferencia de carga y equipos personales con cantidades observadas tras la retirada, la repetición de adjudicaciones durante una campaña completa, y volar o saltar con cada modelo como insignia. Los despegues ejecutados y el catálogo de equipo son evidencia parcial de uso.
- Pendiente una partida histórica externa con un prototipo identificado por `bsg13 … line hull`. Los nombres personalizados de los préstamos ya guardados se conservaron hasta la retirada por UUID.

## Reproducción

Desde la raíz del complemento, con el AppImage extraído en `../squashfs-root` y destinos de resultados nuevos.

```sh
mkdir -p ../spanish-ship-baseline ../perfil-naves/plugins
git archive 94f60014b96a25d672605ccc37f6b8013d1d9e1a | tar -x -C ../spanish-ship-baseline
ln -s "$(pwd)" ../perfil-naves/plugins/Battlestar-Cyrannus
../squashfs-root/AppRun --resources ../squashfs-root --config ../perfil-naves --ships --loaded --variants > ../naves.csv
python3 -B docs/ship_rewards_audit/inventariar.py --ships ../naves.csv --out ../INVENTARIO.csv
cmp ../INVENTARIO.csv docs/ship_rewards_audit/INVENTARIO.csv
python3 -B docs/ship_rewards_audit/verificar.py --base ../spanish-ship-baseline
python3 -B docs/campaign_evolution/auditar.py --repo . --vanilla ../squashfs-root --out ../campana-naves --strict
bash docs/campaign_evolution/probar_motor.sh ../squashfs-root/AppRun ../squashfs-root
python3 -B docs/ship_rewards_audit/probar_motor.py ../squashfs-root/AppRun ../squashfs-root --out ../entregas-naves
python3 -B docs/ship_rewards_audit/probar_motor.py ../squashfs-root/AppRun ../squashfs-root --repo ../spanish-ship-baseline --original --case colonial_seed --case cylon_seed --out ../semillas-prestamos
python3 -B docs/ship_rewards_audit/probar_devoluciones.py ../squashfs-root/AppRun ../squashfs-root --seeds ../semillas-prestamos --repo ../spanish-ship-baseline --original --out ../devoluciones-base
python3 -B docs/ship_rewards_audit/probar_devoluciones.py ../squashfs-root/AppRun ../squashfs-root --seeds ../semillas-prestamos --out ../devoluciones-nuevas
python3 -B docs/ship_rewards_audit/probar_motor.py ../squashfs-root/AppRun ../squashfs-root --repo ../spanish-ship-baseline --original --case colonial_stock --case cylon_stock --out ../semillas-flota
python3 -B docs/ship_rewards_audit/probar_ofertas.py ../squashfs-root/AppRun ../squashfs-root --seeds ../semillas-flota --out ../prestamos-y-modernizaciones
```

Cada ejecutor conserva `test.log`, preferencias, definición del caso y perfiles guardados en su destino. El código 0 indica que pasaron las condiciones y la inspección del guardado cuando correspondía. Los perfiles se crean y se usan como datos temporales del ensayo. Quedan fuera de la rama.
