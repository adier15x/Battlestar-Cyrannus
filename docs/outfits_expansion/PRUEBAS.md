# Pruebas y reproducción

La base fue el `main` español en `98f9e7a79ac792e37971dc1d9b940e122b3e700b`. Las ejecuciones usaron la AppImage oficial x86-64 de Endless Sky 0.11.4, compilada en `406661ebc4920816d02ac66e7e89e18554cfe0c8`, con SDL fuera de pantalla y perfiles temporales. Los logs indicados se generan en el directorio que se pasa al ejecutor.

| Verificación | Tipo | Resultado y evidencia |
|---|---|---|
| Integridad de los datos y recursos en base y expansión | Motor | PASS. `--parse-assets` informó `Parse completed with no error(s).` en ambas revisiones. |
| Miniaturas de la expansión ES | Motor y comparación de archivos | PASS. El motor cargó las 30 referencias. Los 60 PNG coinciden con el lote aprobado y cubren las dos resoluciones de cada equipo. El inventario previo y el CSV de balance coincidieron con los resultados anteriores. [Hoja de contacto](miniaturas-es.jpg) |
| Auditor estructural de campañas en base y expansión | Estático | PASS. 1.079 misiones y cero errores. Se mantienen 4 avisos de licencia sin origen, 22 patrones repetidos y 12 recompensas atípicas de la base. El checker añade 28 avisos por tildes y caracteres UTF-8 del texto nuevo. Los IDs nuevos son ASCII y el motor carga esos textos. |
| Inventario, IDs, clasificación funcional, recursos, tiendas, licencias y configuración | Estático y exportación nativa | PASS. 236 IDs de base, 30 nuevos, 8 conceptos propios y 30 configuraciones representativas. [Inventario](inventario-previo.csv) · [Balance](balance.csv) |
| Licencia, compra, intento de segunda unidad y venta de Fénix | Motor | PASS. Sin licencia se rechazó la compra. Con licencia se instaló una unidad. El canal de defensa impidió una segunda y se liberó al vender. `licencia-y-acumulacion.log`. |
| Instalación de Argos con y sin toma de servicio | Motor | PASS. El mismo outfit y la misma certificación se probaron en dos configuraciones aisladas. La toma cambió el resultado y su capacidad se agotó al instalar. `sin-toma-de-hangar.log`, `con-toma-de-hangar.log`. |
| Combustible de Ascua durante el vuelo | Motor | PASS. El perfil salió con 12 de combustible y el convertidor agotó la reserva indicada. La tasa de conversión del outfit estaba cargada y la nave permaneció operativa. `consumo-tylium.log`. |
| Reparación operativa de Fénix y casco incapacitado | Motor | PASS. En el ensayo con daño controlado el casco aún operativo recuperó integridad tras cesar el daño y gastó combustible. El casco incapacitado permaneció por debajo del umbral y conservó su combustible. `recuperacion.log` y `recuperacion-incapacitada.log`. |
| Recuperación autónoma de la primera versión de Fénix, descartada | Motor | FAIL en la propuesta inicial. Un casco incapacitado conservó sus 300 de combustible y siguió incapacitado. La comparación de recursos del motor rechaza un gasto de casco cero cuando su disponibilidad es negativa. Se sustituyó el equipo experimental por reparación retardada operativa. |
| Inicio/retorno del registro Colonial y Cylon | Regresión de motor | PASS. Escenarios existentes `Audit Registry Colonial Return` y `Audit Registry Cylon Return`. `registry-colonial.log`, `registry-cylon.log`. |
| Guardado anterior y operaciones de hangar de fábrica | Regresión de motor | PASS. `EW02 Legacy Save` y `CE carrier`. El escenario de hangar lanzó y recuperó dos cazas. `legacy.log`, `carrier.log`. |
| Inicios Colonial y Cylon y primera entrega de suministro de ambas facciones | AppImage oficial | PASS en la base y en la expansión. Comparación de bodega, combustible y créditos con el depósito intermodal. [Mediciones de campaña](mediciones/README.md#campaña) |
| Duración de estados, presión de combate, temperatura, abordaje, escaneo, contrabando, salvamento y reparación de cazas acoplados | Banco enlazado con el motor | PASS en los siete grupos de ensayos controlados. [Resultados y reproducción](mediciones/README.md) |
| Transferencia o captura de un equipo instalado, guardado de un casco con Argos, progresión completa, dispositivos móviles y todas las ramas de compañeros/Némesis | Motor | NOT RUN. Los datos anteriores conservan sus bytes. Las pruebas de registro y del guardado anterior cubren únicamente sus fixtures. |

PASS identifica una comprobación ejecutada. FAIL indica una comprobación que se ejecutó y falló. BLOCKED identifica un escenario que no llegó a medir su objetivo. NOT RUN identifica un escenario sin ejecución. La PR queda en borrador para revisión de balance y de los casos pendientes.

## Reproducir

Desde la rama de la expansión, usa el AppImage extraído y un checkout de las fuentes del tag `v0.11.4` para sus preferencias de integración. Las pruebas crean una configuración por caso. Los datos de ensayo permanecen en `docs/` y los usa exclusivamente el ejecutor mediante un plugin temporal.

```bash
APP=/ruta/endless-sky/squashfs-root
ES_SOURCE=/ruta/fuentes/endless-sky
CHECK=$(mktemp -d)
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export PYTHONDONTWRITEBYTECODE=1

git worktree add --detach "$CHECK/base" 98f9e7a
python3 docs/outfits_expansion/validar.py \
  --base "$CHECK/base" --repo . --engine "$APP/AppRun" --resources "$APP" \
  --out "$CHECK/estatico"

python3 docs/outfits_expansion/pruebas.py \
  --repo . --engine "$APP/AppRun" --resources "$APP" --source "$ES_SOURCE" \
  --out "$CHECK/motor" licencia-y-acumulacion sin-toma-de-hangar con-toma-de-hangar consumo-tylium recuperacion recuperacion-incapacitada
```

Pasa `recuperacion recuperacion-incapacitada` al mismo ejecutor para los dos estados del casco con Fénix. Los registros existentes de EW02 se reproducen con [sus fixtures](../electronic_warfare/02_implementacion/README.md#pruebas-de-tienda) y el caso de portanaves con [el ejecutor de combate](../combat_evolution/RESULTADOS_PRUEBAS.md#reproducción).

### Validación manual pendiente

1. En un perfil de prueba, visita Picon con una Glaive y Bastion Service Array con una Liche o Spectre. Compra un módulo de defensa por casco y prueba otro del mismo canal. Completa las rutas de certificación de cada facción y comprueba Fénix, Argos, Centurión de puente y Umbral en su taller.
2. Repite los ensayos de protección contra una nave maniobrando y registra los Estados al impacto y al recuperarse. Incluye una salida de combate con Fénix y el salto de salida de una nave de alto consumo con Ascua.
3. En un abordaje, recorre el diálogo de asalto y defensa con el equipo portátil.
4. Guarda y carga un portanaves con Argos, véndelo y vuelve a instalarlo. Repite una transferencia a un casco sin toma y verifica que el juego rechaza instalarlo.
