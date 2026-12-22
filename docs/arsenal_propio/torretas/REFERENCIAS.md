# Qué se lee en tienda y qué sobrevive en vuelo

Abrí las dos vistas a tamaño de textura y amplié las siluetas para contar filas. La [guía CreatingOutfits](https://github.com/endless-sky/endless-sky/wiki/CreatingOutfits#outfit-graphics) orienta las torretas hacia arriba a la izquierda, elevadas sobre el plano. Los archivos fijados abajo mandan para los números. Las comparativas con imágenes ajenas quedan en el taller local. Las rutas de la tabla son relativas a `images/`, con extensión `.png`. El signo † indica que el mismo directorio también incluye `@2x.png`. Los enlaces de cada miniatura abren el original de tienda y los del montaje abren la vista cenital.

## Procedencia y decisiones

**E · [Endless Sky v0.11.4](https://github.com/endless-sky/endless-sky/blob/406661ebc4920816d02ac66e7e89e18554cfe0c8/data/human/weapons.txt)** · `406661ebc4920816d02ac66e7e89e18554cfe0c8` · [Créditos](https://github.com/endless-sky/endless-sky/blob/v0.11.4/copyright)

- Proton deja ver el pasador lateral detrás de un tubo largo. Adopto ese apoyo y el escalón entre el tubo y la camisa. Su rojo oscuro casi desaparece sobre una cubierta oscura.
- Heavy Laser y Quad Blaster abren un hueco entre los brazos. En el primero la base se ve por debajo del puente, en el segundo los dos bloques azules esconden parte del dentado. En vuelo se distinguen dos líneas, resulta difícil contar cuatro emisores. Reservo el hueco real para armas múltiples.
- Mining Laser apila bandas de abrazadera amarillas delante de la caja. La plataforma ancha se mantiene abajo y la estría se pierde en vuelo. Tomo el color funcional para Honey Badger y evito un pedestal de igual anchura que toda la cuna.
- Las cuatro usan una cámara elevada que deja ver simultáneamente el techo y la cara lateral del soporte. Las miniaturas de Proton, Heavy Laser y Quad Blaster son de Becca Tommaso sobre obra de Michael Zahniser, con Nate Graham también en Proton. El montaje Proton es de Nate Graham. Para Heavy y Quad se aplica el crédito general de imágenes a Michael Zahniser. Ambas vistas de Mining Laser son de Saugia sobre Zahniser y Tommaso.

**R · [Rumskib](https://github.com/TheGiraffe3/rumskib/blob/cba8835b35076ea0fc5e571b344496dc39aec1e1/data/weapons.txt)** · `cba8835b35076ea0fc5e571b344496dc39aec1e1` · [Créditos](https://github.com/TheGiraffe3/rumskib/blob/cba8835b35076ea0fc5e571b344496dc39aec1e1/copyright)

La Single apoya un haz fino en un cojinete voluminoso. La Triple baja el plato, ensancha el cuerpo y escalona las bocas. Su ángulo de cámara muestra el frente y las perforaciones de las bocas. La Quad vuelve al pedestal alto con dos parejas superpuestas. En planta se reduce la profundidad a carriles, en especial en la Quad. Adopto el incremento de soporte con el peso. Descarto la presentación casi horizontal de Single y Quad porque se aleja de la cuadrícula. Single y la miniatura Quad son de Kitteh. La Triple es de Loyse. El montaje Quad procede del juego base. El crédito del juego para bene-dictator, sobre Zahniser con detalle de Saugia, dice literalmente `images/outfit/gat?turret?hardpoint*`. No adjudico por extensión la ruta distinta bajo `hardpoint/`. Sin otra entrada específica queda el crédito general de imágenes. Las Gatling emplean submuniciones con desplazamientos propios, sin `hardpoint offset` explícito.

**Z · [Zoura’s Outfits Expanded](https://github.com/AvianGeneticist/Zoura-s-Outfits-Expanded/blob/8b9817bd5d5774dd48b0c794435c610240010d62/data/human/syndicate%20weapons.txt)** · `8b9817bd5d5774dd48b0c794435c610240010d62` · [Créditos](https://github.com/AvianGeneticist/Zoura-s-Outfits-Expanded/blob/8b9817bd5d5774dd48b0c794435c610240010d62/copyright)

Covalent lleva dos cuellos separados sobre un solo bloque de retroceso. Frente al tubo único de Proton conserva 17 filas libres frente a 14 con la regla de abajo. Las dos líneas rojas sobreviven mejor que las estrías del bloque. Adopto el contraste entre cuello y caja. Descarto duplicar la boca para una batería con salida única central. Las dos imágenes específicas son de bene-dictator sobre obras de Michael Zahniser, Nate Graham y Tommaso Becca, según el orden del archivo. Comparte `projectile/proton` con el juego.

**P · [Pirate Expansion](https://github.com/beccabunny/Pirate-Expansion/blob/7baa6c1ac166875d254a93c361b5723b1cb70b36/data/pirate%20outfits.txt)** · `7baa6c1ac166875d254a93c361b5723b1cb70b36` · [Créditos](https://github.com/beccabunny/Pirate-Expansion/blob/7baa6c1ac166875d254a93c361b5723b1cb70b36/copyright)

Javelin separa la batería de puntas del plato con un cuello negro. Barrage llena el ancho y gana altura con dos masas. En planta las puntas se funden con el lanzador y la junta central sobrevive mejor que los dientes. Adopto la sombra entre niveles y descarto una matriz de pequeñas bocas como señal de dirección. Becca Tommaso acredita las miniaturas como derivadas de Michael Zahniser y los montajes quedan bajo su crédito general. Ambos usan `projectile/javelin`. Javelin **coincide en ID y rutas con el juego base**. En el perfil Pirate se cargó el registro de 35 000 en Turrets, con desplazamiento 5 en los datos, frente a 110 000 y 9 en [el original](https://github.com/endless-sky/endless-sky/blob/v0.11.4/data/human/weapons.txt).

## Inventario visual

| Fuente y nombre exacto | Miniatura | Montaje | Tienda | Vuelo | Alfa > 50 % |
|---|---|---|---:|---:|---:|
| E · Proton Turret | [outfit/proton turret](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/outfit/proton%20turret.png) | [hardpoint/proton turret](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/hardpoint/proton%20turret.png) | 130×150 | 20×43 | 14×27 |
| E · Heavy Laser Turret | [outfit/heavy laser turret](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/outfit/heavy%20laser%20turret.png) | [hardpoint/heavy laser turret](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/hardpoint/heavy%20laser%20turret.png) | 130×150 | 16×34 | 12×22 |
| E · Quad Blaster Turret | [outfit/quad blaster turret](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/outfit/quad%20blaster%20turret.png) | [hardpoint/quad blaster turret](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/hardpoint/quad%20blaster%20turret.png) | 150×160 | 14×36 | 10×23 |
| E · Mining Laser Turret | [outfit/mining laser turret](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/outfit/mining%20laser%20turret.png) | [hardpoint/mining laser turret](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/hardpoint/mining%20laser%20turret.png) | 150×170 | 16×38 | 14×24 |
| R · Rumskib Single Gatling Turret | [outfit/gat turret single](https://github.com/TheGiraffe3/rumskib/blob/cba8835b35076ea0fc5e571b344496dc39aec1e1/images/outfit/gat%20turret%20single.png)† | [hardpoint/gat turret single](https://github.com/TheGiraffe3/rumskib/blob/cba8835b35076ea0fc5e571b344496dc39aec1e1/images/hardpoint/gat%20turret%20single.png)† | 170×170 | 16×34 | 13×22 |
| R · Rumskib Triple Gatling Turret | [outfit/gat turret triple](https://github.com/TheGiraffe3/rumskib/blob/cba8835b35076ea0fc5e571b344496dc39aec1e1/images/outfit/gat%20turret%20triple.png) | [hardpoint/gat turret triple](https://github.com/TheGiraffe3/rumskib/blob/cba8835b35076ea0fc5e571b344496dc39aec1e1/images/hardpoint/gat%20turret%20triple.png) | 200×200 | 16×32 | 14×18 |
| R · Rumskib Quad Gatling Turret | [outfit/gat turret quad](https://github.com/TheGiraffe3/rumskib/blob/cba8835b35076ea0fc5e571b344496dc39aec1e1/images/outfit/gat%20turret%20quad.png)† | [hardpoint/gat turret hardpoint](https://github.com/endless-sky/endless-sky/blob/v0.11.4/images/hardpoint/gat%20turret%20hardpoint.png) | 170×170 | 16×34 | 14×22 |
| Z · Covalent Proton Turret | [outfit/covalent proton turret](https://github.com/AvianGeneticist/Zoura-s-Outfits-Expanded/blob/8b9817bd5d5774dd48b0c794435c610240010d62/images/outfit/covalent%20proton%20turret.png)† | [hardpoint/covalent proton turret](https://github.com/AvianGeneticist/Zoura-s-Outfits-Expanded/blob/8b9817bd5d5774dd48b0c794435c610240010d62/images/hardpoint/covalent%20proton%20turret.png)† | 170×170 | 18×50 | 16×32 |
| P · Javelin Turret | [outfit/javelin turret](https://github.com/beccabunny/Pirate-Expansion/blob/7baa6c1ac166875d254a93c361b5723b1cb70b36/images/outfit/javelin%20turret.png)† | [hardpoint/javelin turret](https://github.com/beccabunny/Pirate-Expansion/blob/7baa6c1ac166875d254a93c361b5723b1cb70b36/images/hardpoint/javelin%20turret.png)† | 150×140 | 15×15 | 13×13 |
| P · Barrage Turret | [outfit/barrage turret](https://github.com/beccabunny/Pirate-Expansion/blob/7baa6c1ac166875d254a93c361b5723b1cb70b36/images/outfit/barrage%20turret.png)† | [hardpoint/barrage turret](https://github.com/beccabunny/Pirate-Expansion/blob/7baa6c1ac166875d254a93c361b5723b1cb70b36/images/hardpoint/barrage%20turret.png)† | 150×150 | 15×15 | 15×15 |

Las dos rutas son propias de la fuente indicada salvo la Quad de Rumskib, que enlaza al juego, y la coincidencia de Javelin ya señalada. Las derivaciones artísticas figuran en los créditos de cada fuente.

## Lectura cuantitativa de los PNG normales

`P` es el centro del lienzo en píxeles de textura. `Δ motor` se expresa en unidades de mundo hacia delante, con X a la derecha cuando hay dos números. En el archivo el eje vertical crece hacia abajo. La distancia visible desde el pivote hasta la primera fila es `Py − fila`. El punto físico y la primera fila visible pueden diferir incluso en los gráficos de referencia.

| Arma | P | Δ motor | Fila | Libre | Ancho | Halberd | Glaive |
|---|---|---|---:|---:|---:|---:|---:|
| Proton | 10, 21.5 | 14 | 2 | 14 | 3 | 54.5 | 37.5 |
| Heavy Laser | 8, 17 | 8 | 1 | 10 | 4.5 | 67.8 | 38.7 |
| Quad Blaster | 7, 18 | 9 | 0 | 9 | 2 | 56.6 | 42.7 |
| Mining Laser | 8, 19 | 0.7, 8 | 2 | 11 | 4 | 68.7 | 36.4 |
| Single | 8, 17 | — | 2 | 9 | 3 | 54.6 | 36.3 |
| Triple | 8, 16 | — | 5 | 5 | 6 | 83.0 | 53.0 |
| Quad | 8, 17 | — | 2 | 9 | 6 | 59.1 | 32.0 |
| Covalent | 9, 25 | 14 | 1 | 17 | 8 | 45.8 | 58.0 |
| Javelin | 7.5, 7.5 | 5 | 1 | 1 | 1 | 62.0 | 25.6 |
| Barrage | 7.5, 7.5 | 5 | 0 | 2 | 3.5 | 53.4 | 28.9 |

[medir.py](medir.py) cuenta por fila los píxeles de alfa ≥128. El primer recuento que alcanza el 60 % del máximo delimita el hombro del cuerpo. **Libre** cuenta filas anteriores desde la primera con tinta. **Ancho** es la mediana del número de píxeles ocupados en esas filas. Suma todos los tubos sin contar los huecos. En Covalent son aproximadamente cuatro por tubo y en la Quad Gatling tres por carril. Para los lanzadores solo mide la punta de la silueta. Es una aproximación repetible a la proporción visual, sensible a los collares anchos y al umbral.

**Contraste** es la media de |Y compuesto − Y casco| dentro de la máscara, escala 0–255, con Y = 0.2126R + 0.7152G + 0.0722B sobre canales sRGB. Composición alfa sobre PNG de casco normal a escala de datos, Lanczos, sin rotar y con el centro redondeado al píxel del puerto. Uso `cyrannus_halberd_new` a 1.471861 y (−28.0813, −32.8833), `bsg_user_glaive` a 0.84399 y (0, −12.65985). Estas dos columnas miden contraste de textura, no aplican filtrado de GPU ni predicen por sí solas la lectura del tubo.

## Carga en perfiles independientes

Se ejecutaron `--parse-assets` y `--weapons` del AppImage 0.11.4 en un directorio nuevo por complemento. Las seis armas de los complementos aparecieron en sus respectivas tablas. Rumskib completó el análisis sin errores. Zoura informó de marcadores de mezcla antiguos y de píxeles ausentes en `effect/magnetic flare/{medium,small}`. Pirate informó de conversaciones en `slave missions.txt` y paisajes ausentes, incluidos `land/land1` y `land/land14`. Ambos devolvieron `Parse completed with at least one error(s).`. Las diez parejas de imágenes se pudieron abrir, incluida la referencia compartida. No se ensayaron sus campañas ni la convivencia con Cyrannus.
