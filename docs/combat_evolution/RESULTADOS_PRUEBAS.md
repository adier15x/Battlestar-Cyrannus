# Resultados de pruebas

Entorno de ejecución. Linux x86-64 con la AppImage oficial de Endless Sky **0.11.4**. Cada ensayo real usa un perfil temporal y el código nativo de IA.

| Prueba | Resultado |
| --- | --- |
| Carga inicial y final con `--parse-assets` | Completada sin errores en las dos revisiones. |
| Exportación de naves equipadas y variantes con `--ships --loaded --variants` | 221 modelos concordantes. Una instancia en línea reconstruida. |
| Exportación de armas y equipamientos | Parámetros de fábrica contrastados con `--weapons`, `--outfits --all` y el catálogo de astilleros. |
| Laboratorio en modo estricto | Sin capacidad negativa de equipamiento, motores, monturas, canales o procesador. Se preservan las claves de naves y equipos, las licencias, las monturas y las bahías. |
| Texto jugable | Las líneas nuevas o reemplazadas de `data/` son ASCII. |
| Auditor general de campaña | Cero errores estructurales. Dos avisos del auditor general referidos a `projectile/ion bolt`. El recurso existe con fotogramas con sufijo `^N` en los datos oficiales y la carga de recursos no falló. |
| Inicios colonial y cylon | El motor creó ambos pilotos con 3.100.000 créditos y mantuvo planeado el evento de Forgewater. Los cuatro modelos de inicio se pueden comprar con ese presupuesto. |
| Tienda, sustitución y límite informático | La compra de DRADIS cylon actualizó los atributos, el canal ocupado bloqueó el segundo DRADIS y la venta liberó el canal para instalar el colonial. |
| Licencia y guardado anterior | La tienda bloqueó Hermes sin certificación y lo instaló tras concederla. Un Raptor de un guardado anterior cargó con su presupuesto antiguo de cero. |
| Portanaves | El Battlestar salió con dos Fighter albergados. El motor liberó ambas bahías al desplegar y volvió a ocuparlas tras ordenar el regreso. |

## Combates ejecutados en Endless Sky

Los encuentros instancian los modelos indicados en gobiernos enfrentados y esperan el evento nativo de inhabilitación de uno de ellos. Son ensayos funcionales en un sistema de pruebas, con las armas y equipos de los datos jugables. Los resultados corresponden a una ejecución final por escenario y no estiman probabilidades de victoria.

| Escenario | Resultado observado |
| --- | --- |
| Viper contra Raider | La IA del Viper inhabilitó al Raider. |
| Glaive contra Liche | La IA de la Liche inhabilitó a la Glaive. |
| Vanir contra Hel | La IA de la Hel inhabilitó a la Vanir. |
| Battlestar contra Basestar | La IA del Basestar inhabilitó al Battlestar. |
| Rhino con Proyector de Impulsos contra Heavy Raider | La IA del Heavy Raider inhabilitó al Rhino. El Rhino lleva el emisor real en lugar del lanzador anterior. |

La primera ejecución simultánea agotó el tiempo en algunas instancias y otras terminaron con SIGKILL. Los escenarios se repitieron individualmente, con a lo sumo una prueba gráfica y una serie sin pantalla en paralelo.

## Comparación matemática

`resultados_simulaciones.csv` contiene perfiles con distintas distancias, exposición y demanda de motor para ambos estados. El tiempo publicado estima la suma de la fase de escudo y la de casco tras restar la regeneración, partiendo de valores completos. El modelo advierte cuando el alcance, la munición o la reserva limitan el resultado. Las columnas de estados electrónicos son índices derivados de daño nominal, no tiempo real de interferencia.

En el perfil de carga alta, el reactor compacto instalado en una Glaive estima un déficit de 105 de energía/s. El módulo auxiliar lo reduce a 48 de energía/s y aumenta el calor continuo en 204/s. En la Spectre, la reserva aumenta la energía disponible en 520 y consume 14,4 de energía/s en continuo. En una demanda muy por encima de su reactor, la corriente de mantenimiento puede compensar o superar el tiempo ganado. La reserva ayuda cuando la demanda se concentra en una ventana y el nodo puede recargarse después.

La predicción se distingue del tiempo real. Se mantienen constantes las fracciones de impacto y las distancias. La dispersión, los antimisiles, la zona impactada, el calor del entorno y la decisión de retirarse requieren observarse dentro del juego.

## Reproducción

Requiere Python 3.10 o posterior, la AppImage extraída o un ejecutable oficial de 0.11.4 y el árbol de datos de ese tag con sus pruebas originales.

```bash
ENGINE=/ruta/AppRun
RESOURCES=/ruta/recursos
SOURCE=/ruta/endless-sky-0.11.4
WORK=/tmp/cyrannus-combat-check
mkdir -p "$WORK"
git worktree add --detach "$WORK/reference" 52e7aef
PYTHONDONTWRITEBYTECODE=1 python3 docs/combat_evolution/laboratorio.py \
  --base "$WORK/reference" --final . --engine "$ENGINE" --resources "$RESOURCES" \
  --work "$WORK/exports" --out "$WORK/reports" --strict
for case in interceptors escorts electronic line capitals carrier shop legacy license
do
  PYTHONDONTWRITEBYTECODE=1 python3 docs/combat_evolution/comprobar_motor.py \
    --repo . --engine "$ENGINE" --resources "$RESOURCES" --source "$SOURCE" \
    --out "$WORK/native-tests" "$case" || break
done
bash docs/campaign_evolution/probar_motor.sh "$ENGINE" "$RESOURCES"
PYTHONDONTWRITEBYTECODE=1 python3 docs/campaign_evolution/auditar.py \
  --repo . --vanilla "$SOURCE" --out "$WORK/campaign-audit" --strict
```

Quedan pendientes las sesiones de evaluación con jugadores, repeticiones suficientes para calcular distribución de resultados, mediciones directas de duración y estados de EW durante un combate completo, y las pruebas de Android.
