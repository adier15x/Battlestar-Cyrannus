# Mediciones de balance y mecánicas

Se toman como referencia Endless Sky **0.11.4** y su commit `406661ebc4920816d02ac66e7e89e18554cfe0c8`. La comparación de campaña usa como base `98f9e7a79ac792e37971dc1d9b940e122b3e700b`. Todas las pruebas crean perfiles desechables.

[Datos de campaña](campana-resultados.csv) · [Datos de los ensayos con el motor](motor-resultados.csv)

[Progresión de compra y ensayos de las variantes de patrulla](PATRULLAS.md)

## Campaña

Los inicios Colonial y Cylon pasaron en la base y en la expansión. Los cuatro perfiles conservaron 3.100.000 créditos y aceptaron el informe inicial correspondiente. Se completó «La veta y la factura» en la versión base y con el depósito intermodal en cada facción, tras comprobar que la misión vuelve a ofrecerse al rechazarla. El perfil equipado parte con el depósito ya instalado y su precio descontado.

| Ruta | Saltos | Bodega de fábrica → con depósito | Combustible al llegar de fábrica → con depósito |
|---|---:|---:|---:|
| Kestrel Basin → Alecto Fields → Tylium Steps | 2 | 50 → 43 t | 100 → 255 |
| Vector Quarry → Ash Refinery | 1 | 50 → 43 t | 200 → 355 |

El depósito aporta 155 unidades de reserva por 37.000 créditos y 7 t de bodega. Las cuatro entregas activaron el estado de misión cumplida y abonaron la recompensa de 35.000 créditos brutos. Los CSV registran el combustible justo antes de aterrizar.

### Resistencia y autonomía

| Comparación con armamento y casco de producción | Fábrica | Equipado |
|---|---:|---:|
| Glaive contra Jugulator, impactos hasta quedar incapacitada | 30 | 32 con Cerbero |
| Glaive contra Jugulator, tiempo hasta quedar incapacitada | 29,02 s | 31,02 s con Cerbero (+6,9 %) |
| Hel contra Tempest, impactos hasta quedar incapacitada | 99 | 110 con Umbral |
| Hel contra Tempest, tiempo hasta quedar incapacitada | 98,02 s | 109,02 s con Umbral (+11,2 %) |
| Rhino tras 30 s de empuje, combustible restante desde 580 | 580 | 580 con el módulo auxiliar EW02; 364,79 con Ascua |
| Rhino tras 30 s de empuje, saltos disponibles | 5 | 5 con el módulo auxiliar EW02; 3 con Ascua |

En el Rhino, Ascua gastó 215,21 unidades de tylium con empuje continuo. La batería terminó en 1.109,50 unidades de energía, frente a 1.106,50 de fábrica y 1.107,45 con el módulo auxiliar EW02. La carga de trabajo apenas descargó las baterías y permite medir el coste en autonomía. La prueba de presión aplica impactos de armas de producción a su cadencia nativa, con todos los disparos acertados y desde el estado de fábrica.

## Mecánicas

El ejecutable de ensayo enlaza los objetos C++ del motor del tag indicado. Carga los datos vanilla y el plugin español en un perfil temporal. Se fijan posiciones, dotación, estímulos, semilla y número de pasos para poder comparar. La compilación utiliza las fuentes originales del motor.

### Estados

Se aplica un pulso de daño a un casco equipado y a otro idéntico de fábrica. Se mide la intensidad inicial y el tiempo hasta bajar de una unidad. Brasa amortigua el impacto térmico inicial. Crisalida conserva la intensidad inicial y acelera su eliminación.

| Estado y equipo | Intensidad inicial de fábrica → equipado | Duración de fábrica → equipado |
|---|---:|---:|
| Ionización · Ítaca | 40 → 25,32 | 6,13 → 5,37 s |
| Quemadura · Brasa | 30 → 19,74 | 5,65 → 4,95 s |
| Quemadura · Crisalida | 30 → 30 | 5,65 → 2,82 s |
| Fuga · Sutura | 30 → 20 | 5,65 → 4,98 s |
| Corrosión · Sutura | 30 → 22,06 | 5,65 → 5,13 s |
| Interferencia de armas · Malla Fría | 30 → 21,43 | 5,65 → 5,08 s |

Una Spectre recibió además 50 pulsos térmicos de 1.200 unidades durante 5 s y reposó otros 5 s. Caldera aumentó el límite de calor un 5,5 % y registró el pico más bajo. Trama dejó el menor calor residual tras el reposo.

| Configuración | Capacidad térmica | Primer impacto | Pico | Tras el reposo |
|---|---:|---:|---:|---:|
| Fábrica | 65.300 | 1,84 % | 78,52 % | 57,14 % |
| Caldera | 68.900 | 1,74 % | 74,62 % | 54,52 % |
| Trama | 66.200 | 1,81 % | 76,25 % | 54,00 % |

### Abordaje y escaneo

- En Star Barge con tres tripulantes por bando, `CaptureOdds` dio un 17,38 % de captura sin equipo, 41,23 % con tres equipos de brecha Centurión en ataque y 8,76 % con tres equipos de la Infantería Colonial en defensa. Equipar seis unidades ofensivas con tres tripulantes dio el mismo 41,23 %.
- Aduana completó el escaneo de carga a 150 unidades en 110 fotogramas (1,83 s) frente a 130 (2,17 s) del escáner base. A 280 unidades, el escáner base terminó en 177 fotogramas y Aduana quedó fuera de alcance.
- En una inspección de carga aislada con la autoridad de prueba y seguridad 1, cuatro toneladas de contrabando activaron una multa en el control sin Dársena. Con Dársena, los casos de cero, una y cuatro toneladas pasaron sin multa. A cinco toneladas se activó la multa. Se usó una mercancía sintética de una tonelada por unidad con un valor de multa fijo.

### Salvamento

Se usó el mismo Accord Engineering Tender, quieto, con una caja de 4 t. El banco ejecuta la tracción, la colisión con la silueta y la transferencia de carga del motor para un solo remolcador.

| Distancia inicial | Remos | Tractor de referencia |
|---|---|---|
| 170 | 4 t en 1,60 s, con 79,2 unidades de energía | 4 t en 1,77 s, con 220,5 unidades de energía |
| 280 | Fuera de alcance | 4 t en 3,08 s, con 386,4 unidades de energía |

En el caso a 170, Remos gastó un 64 % menos de energía de tracción. El control sin tractor y el control con Remos y bodega llena dejaron la caja intacta y no consumieron energía de tracción.

### Reparación en cubierta

| Portanaves y equipo | Caza | Casco recuperado en 0,5 s | Tiempo para recuperar 50 de casco |
|---|---|---:|---:|
| Colonial Battlestar · Control de Cubierta | Viper Mk II | 26,08 | 0,97 s |
| Colonial Battlestar · Argos | Viper Mk II | 32,68 | 0,77 s |
| Colonial Battlestar · Argos, portanaves con 35 de daño | Viper Mk II | 0,58 | 1,32 s |
| Cylon Basestar · Mantenimiento Grav | Cylon Raider (Hangar) | 29,08 | 0,87 s |
| Cylon Basestar · Argos | Cylon Raider (Hangar) | 32,68 | 0,77 s |

Cada caza desplegado recuperó 11,64 puntos de casco en 10 segundos gracias a su reparación propia. El portanaves consumió primero su capacidad de reparación en su propio casco. Se usaron las variantes embarcables, cuya categoría coincide con las bahías de ambos portanaves. La configuración del Basestar con Argos se midió tras instalar el módulo en un perfil de ensayo con una toma compatible.

### Alcance de los resultados

El valor `-1` en una duración indica que la acción quedó sin terminar en la ventana del ensayo. Los segundos se calculan a 60 fotogramas por segundo. El balance se circunscribe a los equipos, configuraciones y rutas ensayados. Las campañas completas, maniobras en combate, dispersión de armas y enfrentamientos entre flotas quedan pendientes.

## Reproducción

Requiere Python 3.10 o posterior, un compilador compatible con C++20, CMake 3.25 o posterior y las dependencias oficiales de compilación del motor. `ES_SOURCE` apunta al checkout de fuentes de la versión indicada. El directorio de recursos debe contener `data/`, `images/` y `sounds/`. La AppImage extraída aporta el ejecutable de campaña.

```bash
CHECK=$(mktemp -d)
ES_SOURCE=/ruta/endless-sky-v0.11.4
APP=/ruta/endless-sky/squashfs-root
SUITE=docs/outfits_expansion/mediciones
export PYTHONDONTWRITEBYTECODE=1

git worktree add --detach "$CHECK/base" 98f9e7a
LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
  python3 "$SUITE/campana.py" --base "$CHECK/base" --engine "$APP/AppRun" \
  --source "$ES_SOURCE" --resources "$APP" --out "$CHECK/campana" --entregas

cmake -S "$SUITE" -B "$CHECK/build" -DES_SOURCE="$ES_SOURCE" -DCMAKE_BUILD_TYPE=Debug
cmake --build "$CHECK/build" --target ensayos_motor -j 4
mkdir -p "$CHECK/native/plugins"
ln -s "$(pwd)" "$CHECK/native/plugins/Battlestar-Cyrannus"
SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null XDG_CACHE_HOME="$CHECK/cache" \
  "$CHECK/build/ensayos_motor" -r "$APP" -c "$CHECK/native" > "$CHECK/motor.csv"
```
