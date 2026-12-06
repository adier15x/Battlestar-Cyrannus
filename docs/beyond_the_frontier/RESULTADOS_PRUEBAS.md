# Resultados de pruebas

Se ejecutó Endless Sky 0.11.4.0 para Linux mediante el AppImage oficial extraído, con perfiles temporales. Se usaron los datos originales del motor y el árbol de Cyrannus. Los ensayos de fases intermedias cargan los hitos previos que indican sus archivos de prueba.

| Prueba | Resultado observado |
|---|---|
| Carga nativa de todos los recursos | `--parse-assets` terminó sin errores tras corregir las referencias de mensajes. |
| Regresión de ambas carreras | Los escenarios vanilla de prueba del complemento seleccionaron Colonial y Cylon, conservaron el saldo y programaron el evento de Forgewater. |
| Acuerdos iniciales y oposición | En Tauron y Murmur se completaron el traslado, el acuerdo temprano y, en escenarios separados, la elección que abre la persecución. |
| Dos oleadas y cese | Los dos ensayos navegaron por los sistemas correspondientes, comprobaron la ausencia de la primera oleada antes de fecha, activaron ambas etapas y escaparon para informar. Para acelerar la prueba se adelantó la fecha guardada tras verificar el intervalo. |
| Retirada definitiva | En ambos puertos de resolución se firmó un acuerdo. Un salto posterior a un sistema elegible mantuvo el encuentro cerrado. |
| Guardado y carga | El piloto de Obsidian despegó después de firmar. Al volver a arrancar el motor, los datos guardados conservaron el cierre, la decisión y el estado del encuentro de firma. |
| Convoy | Se abordó Cuarto Farol en Alecto y se entregó la lectura en Kestrel. Un segundo escenario transportó tres testigos y comprobó la rama de acta reservada. |
| El nodo silencioso | Se asistió a Faro-12. El cotejo de Red Silo, la entrega en Cold Crucible y la firma se comprobaron con un piloto preparado para esa fase. |
| Vigil, Pelagos y Dark Sound | Se completaron el aterrizaje de Vigil, el depósito de sus registros, la entrega final de bancos de Demeter y el transporte de Quilla-17 con su resolución de custodia. |
| Obsidian | Se hizo el trayecto de cotejo por Murmur y se entregó el precinto en Obsidian. |
| Lantern y Electronic Warfare | Spectre con DRADIS de fábrica pudo aceptar el encargo de inspección. Un casco sin escáner quedó bloqueado. La entrega de la llave y su decisión se comprobaron en otro perfil. También se trasladó a los cuatro evacuados desde Lantern hasta Asterion vía Sector Cylon. |
| Hallazgos | El aterrizaje en Cinder Frost registró su hallazgo. Se detectó la señal de Lantern al saltar y se entregó su lectura en el puerto. |
| Regresiones estáticas | Cero errores estructurales entre 1.046 misiones. Las alertas de licencias internas, fotogramas del ion, patrones y recompensas vienen de la base. Se verificaron 30 misiones añadidas, 27 noticias localizadas, el grafo de dependencias, las rutas enlazadas, el cierre de las persecuciones y los caracteres ASCII de los archivos nuevos. |

Los 23 escenarios del ejecutor llegaron a su marcador durante la validación iterativa. Se comprobó, además, la recarga del perfil de Obsidian. La verificación de sucesión usa una marca de pérdida preparada para estudiar el segundo encuentro. Los cuatro perfiles de decisión de origen, dos recorridos de persecución y dos cierres emplean el motor real. La suite no representa partidas completas de campaña. Quedan pendientes sesiones manuales y en Android, completar el escaneo de Ferrum y la escolta industrial completa, y recorrer todas las combinaciones de decisiones y estados de guerra.

## Reproducir

Desde la raíz de la rama, con un checkout temporal de la base y el AppImage extraído:

```sh
git worktree add --detach /tmp/cyrannus-frontier-base 5d077404fea78a15398f2f9cdf9a3e5fe9d404ee
python3 docs/beyond_the_frontier/verificar.py --base /tmp/cyrannus-frontier-base
PYTHONDONTWRITEBYTECODE=1 python3 docs/campaign_evolution/auditar.py \
  --repo . --vanilla /ruta/squashfs-root --out /tmp/cyrannus-frontier-estatica --strict
python3 docs/beyond_the_frontier/probar_motor.py /ruta/squashfs-root/AppRun /ruta/squashfs-root \
  --out /tmp/cyrannus-frontier-motor
```

Se puede añadir `--case` más de una vez para repetir casos concretos. Los registros de la suite incluyen un marcador individual por escenario completado.
