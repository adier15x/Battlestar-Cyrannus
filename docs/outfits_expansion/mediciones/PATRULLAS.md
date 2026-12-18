# Balance de patrullas y progresión de compra

Pruebas de la edición ES en Endless Sky 0.11.4, revisión del motor 406661eb. El candidato de integración reúne las guardias orbitales y las tiendas de la primera entrega. El motor de pruebas usa perfiles desechables. [PR de las tiendas](https://github.com/adier15x/Battlestar-Cyrannus/pull/26)

## Campañas Colonial y Cylon

El motor inició las dos campañas con una asignación de 3.100.000 créditos, compró una nave en la academia y aceptó el informe inicial. A precio de fábrica, el remanente es de 1.060.000 créditos con el Viper o el Raider, 585.000 con el Raptor (Artillery) y 579.000 con el Heavy Raider (Artillery).

Las dos rutas de «La veta y la factura» se completaron con y sin el depósito intermodal. También se probó una compra en cada uno de los seis puertos. Las compras de Hermes en Picon y de Umbral en Cylon Foundry solo pasaron con la certificación de su propia facción.

Se usó ese remanente como presupuesto fijo en los puntos de control de cada campaña. Cada cifra indica cuántos modelos del inventario añadido se pueden adquirir por separado y cuáles caben en las naves de fábrica.

| Etapa | Colonial | Cylon |
|---|---|---|
| Puertos de paso | 3 modelos en Caprica Highport y 4 en el dique de Forgewater | 2 en Vector Quarry y 4 en Ash Refinery |
| Montaje directo en la nave de reconocimiento de academia | 1 de 3 en Caprica Highport y 4 de 4 en Forgewater | 0 de 2 en Vector Quarry y 4 de 4 en Ash Refinery |
| Montaje directo en el interceptor de academia | 1 de 3 en Caprica Highport y 3 de 4 en Forgewater | 0 de 2 en Vector Quarry y 2 de 4 en Ash Refinery |
| Astillero antes de la certificación | 0 de 6 en Picon | 0 de 5 en Cylon Foundry |
| Astillero con certificación de la facción | 6 de 6 en Picon, con 4 montajes directos en el Raptor (Artillery) | 5 de 5 en Cylon Foundry, con 4 montajes directos en el Heavy Raider (Artillery) |

En Vector Quarry, el Heavy Raider (Artillery) ya ocupa su canal de sensores con DRADIS integrado. Su analizador mineral es una sustitución. El Raider carece de canal de sensores. Tras certificarse, los dos interceptores de academia tienen cero montajes directos entre las nuevas opciones militares. El cuello de botella en estos perfiles es el casco y sus canales.

La certificación Colonial se concede al completar «El manifiesto de Leda». La Cylon se concede al completar «El inventario de las tres copias». Se comprobó que las dos misiones se ofrecen y se pueden aceptar con Aduana, DRADIS integrado o el escáner estándar instalados. El requisito comprueba la capacidad de escanear carga de la nave insignia. La comparación comercial carga el estado anterior y posterior a la certificación como puntos de control. [Precios, compra y montaje por modelo](mercado-patrullas.csv)

## Encuentros de patrulla

La prueba arrancó en los sistemas reales con tráfico activo. Entre las dos fases, el ensayo activó la certificación de la facción contraria a la guardia observada. Así se comprobó que el hito desbloquea también las veteranas enemigas. Las etapas tienen distinta duración y registran apariciones observadas.

| Sistema y etapa | Regular | Escolta | Inspección | Reconocimiento | Veterana electrónica | Veterana de recuperación |
|---|---:|---:|---:|---:|---:|---:|
| Picon, antes | 15 | 7 | 1 | 9 | 0 | 0 |
| Picon, después | 56 | 25 | 10 | 11 | 3 | 8 |
| Cylon Foundry, antes | 14 | 4 | 0 | 6 | 0 | 0 |
| Cylon Foundry, después | 73 | 29 | 6 | 13 | 7 | 6 |

**Escaneos.** La IA de una patrulla completa recibió un objetivo no hostil a una distancia fija. La nave con sensores lideró cada formación. Aduana completó el escaneo de carga a 150 unidades en 110 fotogramas (1,83 s) en ambas facciones. A 280 unidades quedó fuera de alcance. A esa distancia, el DRADIS Colonial escaneó equipos en 310 fotogramas (5,17 s). El Cylon escaneó carga en 132 (2,20 s) y equipos en 299 (4,98 s). La prueba exige que funcionen los dos canales del DRADIS Cylon.

**Abordajes.** Se calculó con CaptureOdds la probabilidad de que el jugador capture la variante de inspección, con dos tripulantes por bando. El atacante llevaba dos equipos de su propia facción. El escenario compara al mismo defensor con y sin su equipo de abordaje.

| Objetivo NPC | Captura sin equipo defensivo | Captura con equipo defensivo |
|---|---:|---:|
| Raptor de inspección Colonial | 33,61 % | 22,93 % |
| Heavy Raider de inspección Cylon | 23,33 % | 18,78 % |

**Combate.** Tras un impacto de 450 al casco y cuatro segundos de tregua, Fénix recuperó 79,28 puntos de casco en el Raptor (6,48 en su control) y consumió 20,30 unidades adicionales de tylium. Grav recuperó 51,48 puntos en el Heavy Raider (6,48 en su control). En ocho duelos de IA contra IA, con dos semillas y montajes emparejados, la nave Cylon incapacitó primero a la Colonial en los ocho casos. Añadir Fénix o Grav no cambió el vencedor de estos cruces concretos. La reparación medida corresponde a una pausa entre impactos.

Durante la auditoría, el Heavy Raider también ganó seis duelos con las configuraciones de patrulla anteriores al borrador. Los controles incluyeron el intercambio de bandos en el banco y un cañón común.

[Escaneos, abordaje y recuperación](motor-patrullas.csv) · [Duelos por semilla y montaje](duelos-patrulla.csv)

## Reproducción

Compila el banco y vincula el checkout del candidato de integración como único plugin de Cyrannus. [Instrucciones de mediciones](README.md)

~~~bash
export SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null
"$CHECK/build/ensayos_motor" --patrullas -r "$APP" -c "$CHECK/native"
"$CHECK/build/ensayos_motor" --certificaciones -r "$APP" -c "$CHECK/native"
"$CHECK/build/ensayos_motor" --mercado-patrullas -r "$APP" -c "$CHECK/native"
python3 "$SUITE/duelos_patrulla.py" --engine "$APP/AppRun" \
  --source "$ES_SOURCE" --resources "$APP" --out "$CHECK/duelos"
~~~
