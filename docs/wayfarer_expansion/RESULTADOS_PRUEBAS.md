# Pruebas de Wayfarer

Se utilizó la AppImage oficial de Endless Sky 0.11.4 para Linux, que informa `0.11.4.0`. El código de referencia del motor es el tag `v0.11.4`. Los ensayos parten de perfiles desechables con condiciones concretas de propiedad, instalación, reserva y fecha. Los del tablón y adquisición usan una copia que desactiva las ofertas competidoras. La misión ensayada conserva sus condiciones y acciones de producción. En DRADIS el piloto de prueba tiene alcance de escaneo ampliado para verificar la selección del remolcador, el evento de escaneo y la certificación.

## Reproducción

Ejecutar desde la raíz del repositorio. `ES_APP` es la carpeta extraída de la AppImage, `ES_SRC` es el checkout del motor en `v0.11.4` y `ES_CONFIG` es un perfil aislado con este complemento como único plugin de juego.

```sh
SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null \
  "$ES_APP/AppRun" -r "$ES_APP" -c "$ES_CONFIG" --parse-assets
SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null \
  "$ES_APP/AppRun" -r "$ES_APP" -c "$ES_CONFIG" --ships --loaded --variants
python3 docs/campaign_evolution/auditar.py --repo . --vanilla "$ES_SRC" \
  --strict --out "$ES_LOG/auditoria"
python3 docs/wayfarer_expansion/probar.py --engine "$ES_APP/AppRun" \
  --resources "$ES_APP" --source "$ES_SRC" --out "$ES_LOG/wayfarer" \
  profit halt ceiling long-absence new-ledger pickup advance-pickup locked \
  damaged-pickup not-due unclaimed
python3 docs/wayfarer_expansion/probar.py --engine "$ES_APP/AppRun" \
  --resources "$ES_APP" --source "$ES_SRC" --out "$ES_LOG/wayfarer" \
  offer no-money occupied order advanced-order abort cancel-build industry scanner \
  recon refinery evacuation deposit withdraw fund-supplies doctrine
python3 docs/wayfarer_expansion/probar.py --engine "$ES_APP/AppRun" \
  --resources "$ES_APP" --source "$ES_SRC" --out "$ES_LOG/wayfarer" \
  defense-abort repair recovery-abort recovery meridian
bash docs/campaign_evolution/probar_motor.sh "$ES_APP/AppRun" "$ES_APP"
python3 docs/nemesis_escuadrones/probar_motor.py "$ES_APP/AppRun" "$ES_APP" \
  --repo . --out "$ES_LOG/nemesis" --workers 2 \
  --case colonial_recovery --case cylon_recovery \
  --case colonial_legacy_recovery --case cylon_legacy_recovery \
  --case colonial_abort_truce --case cylon_abort_truce \
  --case colonial_second_loss --case cylon_second_loss
```

El ejecutor registra un `motor.log` por caso y facción. Se considera aprobado si la AppImage termina correctamente y escribe la marca `WF_PASS` correspondiente. Los casos de oferta comprueban además la presencia o ausencia del encargo en las ofertas que el motor guardó en una instantánea temporal.

## Evidencia

Las pruebas de esta revisión se realizaron con la actualización orbital de `main` en `b99e13a`. Los ensayos iniciales que fallaban al pulsar «Aceptar» estaban dejando abierto el Despacho de Cirano encima del tablón. La aceptación manual del Raptor en la AppImage y la repetición automatizada confirmaron la secuencia de cierre del boletín y aceptación.

| Escenario | Resultado observado |
|---|---|
| Carga del complemento | `--parse-assets` terminó sin errores y la auditoría estricta registró 0 errores en 1.098 misiones y 2.808 dependencias. |
| Cascos y equipos instalados | La exportación nativa `--ships --loaded --variants` coincidió byte a byte con la del punto de partida `484c2a1`. La actualización orbital modifica objetos de sistemas y no redefine cascos ni outfits. |
| Tesorería | Liquidación de 30.000 y segundo aterrizaje sin duplicación en ambos bandos. En Colonial también se verificaron el techo de 240.000, la pausa por avería, el primer libro vacío y una sola liquidación tras una ausencia larga. |
| Depósitos y retiros | El despacho Colonial depositó y retiró 50.000, con los saldos esperados. En el despacho Cylon, un depósito financió una unidad de reservas y dejó la tesorería en cero. |
| Tablón y dique | En ambos bandos el motor generó el encargo inicial y lo ocultó cuando faltaban créditos o el dique estaba ocupado. Se completaron de principio a fin los contratos del Raptor, Heavy Raider, Glaive (Advanced) y Spectre (Advanced). La prueba visita al proveedor, devuelve la carga, comprueba el plazo de 4 u 8 días y recibe un solo casco en el atraque previsto. |
| Guardado y recogida | Los cuatro modelos se conservaron al guardar y cargar sin duplicar la entrega. El dique retiene un casco con licencia ausente, plazo pendiente o estación dañada. |
| Abortos y cancelaciones navales | Ambas facciones recuperaron el 80 % al abortar el transporte desde el mapa y el 60 % al cancelar en el despacho tras entregar los materiales. Ambos caminos liberaron el dique. |
| Producción | Ambos bandos completaron el traslado industrial y recibieron 24 municiones o un espectrómetro Aduana. Cada lote consumió una unidad de reservas y activó su intervalo de mantenimiento. |
| Laboratorio DRADIS | Ambas facciones localizaron y escanearon la carga de la Baliza de calibración, volvieron al laboratorio y registraron la certificación. |
| Refinería y enfermería | Ambas facciones transportaron el lote de Ash y repusieron una unidad de reserva. El piloto Colonial atracó con reputación Cylon de −50 gracias al permiso temporal del contrato. Ambas evacuaciones entregaron seis pasajeros en Port Mercy y registraron el pago y el intervalo del siguiente turno. |
| Defensa y reconstrucción | En ambos bandos, el aborto de la defensa registró los daños conservando el dique, el encargo y la liberación del escuadrón. Después se probó la ruta de reparación desde el mando con la barcaza escoltada hasta Wayfarer. La prueba de despacho Colonial activó la doctrina de intercepción. |
| Regresiones de campaña | Ambos inicios compraron la primera nave y recibieron el informe del mando en el astillero. Pasaron los ocho casos seleccionados de Némesis para bajas, convalecencia repetida, partidas heredadas, abortos de tregua y rivales sustitutos. Pasaron ambos guardados de retorno del Registro naval. La ampliación de hangares de Meridian mantuvo el encargo activo de Wayfarer en ambas facciones. |
| Adquisición de Wayfarer | Ambos bandos aceptaron la recuperación original, abordaron el registrador y entregaron el informe de vuelta en su mando. Los casos de aborto liberaron el escuadrón y volvieron a aceptar la misión al regresar al mando. El perfil Colonial sin reclamar mantuvo cerrados el libro y el dique. |
| Tráfico, noticias y paisaje | Se observaron las formaciones con tráfico activo y se verificó el estado de las noticias al cargar guardados anteriores a la expansión. También se comprobó el paisaje del anillo en el juego durante el desarrollo civil. |

## Patrullas con tráfico activo

La AppImage oficial 0.11.4 generó 261 flotas durante el muestreo en Wayfarer Hollow. Se observaron 24.000 fotogramas de simulación por escenario y facción, con la semilla 42, las tasas de tráfico originales y las demás flotas activas. GDB registró las variantes que el propio motor instanció. Las cifras cuentan formaciones nuevas, no naves que ya estaban en el sistema al cambiar de doctrina.

| Doctrina o estado | Colonial | Cylon |
|---|---|---|
| Vigilancia general | Halberd y 2 Viper avanzados (3 grupos). | Liche y 2 Raider avanzados (5 grupos). |
| Intercepción con reservas | Rhino y 2 Viper avanzados (2 grupos). | Marauder y 2 Raider avanzados (4 grupos). |
| Escolta comercial con 2 reservas | Bulk Freighter, Glaive y Raptor (7 grupos). | Logistics Carrier, Spectre y Heavy Raider (5 grupos). |
| Escolta comercial con 1 reserva | Volvió la vigilancia general (5 grupos). | Volvió la vigilancia general (4 grupos). |
| Sin reservas y con intendencia activa | Piquete de 2 Viper (3 grupos). | Piquete de 2 Raider (4 grupos). |
| Estación dañada o actividad por debajo del nivel 3 | 0 grupos doctrinales en cada escenario. | 0 grupos doctrinales en cada escenario. |

Registramos tráfico civil en los siete escenarios de las dos facciones. Las flotas regulares de seguridad y abastecimiento correspondieron al propietario. Los incidentes Cylon se observaron bajo control Colonial.

## Noticias en guardados anteriores a la expansión

Se guardaron perfiles Colonial y Cylon con `main` en `b99e13a`, antes de introducir las condiciones del dique, y se volvieron a abrir con la rama de Wayfarer. Se registraron las noticias que el motor ofrecía en cada estado y el texto que seleccionaba el puerto. Los perfiles de prueba cambiaron las condiciones de forma controlada y la última comprobación provocó una entrega real al atracar.

- Los guardados anteriores mantuvieron sus partes civiles sin mostrar un aviso de nave terminada. El aviso del dique se habilitó al cumplirse el plazo del encargo, desapareció con daños y tras la entrega, y reapareció al restablecer el servicio. El texto indica que la recogida depende de los requisitos del encargo.
- El parte civil correspondiente a cada uno de los cuatro niveles aparece si Wayfarer está en servicio. Durante una avería se retiran esos partes y en Wayfarer aparece el aviso del anillo. Antes del ajuste se seguía publicando el parte de turnos regulares de carga y reparación con el anillo dañado.
- En una terminal externa, el aviso por reservas agotadas aparece desde que se reclama Wayfarer. Los guardados anteriores a la adquisición conservan las otras noticias disponibles sin mostrar ese aviso de suministros.
