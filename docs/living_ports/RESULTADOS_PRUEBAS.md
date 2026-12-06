# Resultados de pruebas

## Análisis estático y automatizado

| Prueba | Resultado |
| --- | --- |
| Inventario de puertos, noticias e imágenes | 100 destinos, 371 definiciones de noticias, 110 combinaciones de uso y recurso. Cero referencias gráficas portuarias ausentes. |
| Auditoría geométrica | Cero variantes fuera de los límites adoptados para aterrizaje, puerto, escena o retrato. Cero paisajes y retratos en carpetas que se difieren sin solicitud de carga. |
| Acceso a contenido nuevo | Todos los orígenes y destinos están en el mapa. Los cuatro contactos tienen `offers missions`, los seis encargos tienen tablón y todas las ubicaciones de los boletines nuevos tienen el servicio de noticias. |
| Rutas | Los seis encargos tienen una ruta de uno o dos saltos en el grafo inicial. |
| Texto jugable | Cero tildes, diéresis, eñes y marcadores auditados en nombres y párrafos de puerto o noticias. Los registros de Living Ports están en ASCII. |
| Auditoría general de campaña | Cero errores estructurales con `--strict`. Siguen las dos advertencias ajenas a puertos ya presentes en la base. |

## Motor oficial en Linux

- **Validación de recursos.** La AppImage oficial 0.11.4 completó `--parse-assets` sin errores en la base y en Living Ports.
- **Inicios.** El motor creó los pilotos colonial y cylon con las condiciones esperadas. Las cuatro fechas quedaron pendientes a 6, 7, 12 y 14 días del comienzo normal. La suite de Campaign Evolution también confirmó los inicios y su evento de escasez.
- **Encuentro y fechas.** Con un perfil aislado que comienza en Forgewater el 24 de noviembre, el motor activó las dos aperturas e indicó que el cierre de Picon quedaba a cuatro días. Se visitó el puerto, se escuchó a Iria y el motor guardó la condición del encuentro.
- **Partida anterior.** La prueba cargó un guardado sintético en Forgewater sin las condiciones nuevas. Verificó la conservación de la ubicación y que los nuevos eventos fechados no se añadieran automáticamente.
- **Interfaz.** Se observó el paisaje de Forgewater dentro del panel, con el boletín y los botones legibles, en escritorios virtuales Linux de 1280 × 800 y 1600 × 900. El motor dibujó respectivamente sus diseños estrecho y normal. La validación visual de Android sigue pendiente.

## Reproducción

Requiere Python 3, Pillow, los datos oficiales del tag `v0.11.4` y la AppImage o un ejecutable oficial con sus recursos.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/living_ports/auditar_puertos.py \
  --repo . --vanilla /ruta/endless-sky-0.11.4 --out /tmp/living-ports-audit --strict
PYTHONDONTWRITEBYTECODE=1 python3 docs/campaign_evolution/auditar.py \
  --repo . --vanilla /ruta/endless-sky-0.11.4 --out /tmp/living-ports-campaign --strict
bash docs/campaign_evolution/probar_motor.sh /ruta/AppRun /ruta/recursos
bash docs/living_ports/probar_puertos.sh /ruta/AppRun /ruta/recursos
```

Para recalcular la base, usa el mismo auditor con `--repo` apuntando al árbol de `ca05d8f` y omite `--strict` para conservar el inventario de los problemas visuales. El inventario de imágenes versionado concatena ambas fases.

La suite usa perfiles temporales y la automatización interna de Endless Sky. Se distingue la oferta de contenido verificada por datos de la interacción real ejecutada en Forgewater. Los contratos se comprobaron estáticamente hasta su ruta y requisitos. Quedan pendientes los recorridos completos de los seis contratos en juego, la comprobación de los cierres tras avanzar el calendario y la medición de memoria y rendimiento móvil. [Releases oficiales](https://github.com/endless-sky/endless-sky/releases/tag/v0.11.4)
