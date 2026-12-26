# Torretas de Cyrannus

**[Catálogo actual · 42 montajes de vuelo en 3D](vuelo3d/README.md)** · [Fuentes de Blender](vuelo3d/taller.py) · [Exportador](vuelo3d/exportar42.py)

## Primera muestra de tres torretas

**[Serie 08 · Carabina de abordaje y Undertow](octava/README.md)** · [Miniatura y giro en vuelo](octava/muestra.png). La nueva torre eleva el total a 42 montajes y la carabina suma una ficha de abordaje a las 177 del arsenal de naves.

Este informe describe la primera serie de la PR #30. La [segunda serie](segunda/README.md) añade Claw, Tempest, Biter, Crippler y Augur. La [tercera serie](tercera/README.md) incorpora Hurricane, Eagle, Slicer, Blitzer y Mole. La [cuarta serie](cuarta/README.md) completa las siete baterías balísticas restantes e incorpora tres lanzamisiles. La [quinta serie](quinta/README.md) completa los lanzamisiles medianos y pesados. La [sexta serie](sexta/README.md) añade los cuatro XL y completa [las doce torretas de misiles](sexta/arsenal.png). Las seis series reúnen 32 chasis y 60 artículos de tienda.

La [séptima serie](septima/README.md) completa el arsenal local con 114 miniaturas y nueve montajes más. El catálogo suma **41 siluetas de vuelo y 177 fichas de tienda**, incluidas las tres ilustraciones conservadas. [Selección de la serie](septima/muestra.png) · [Comparativa de montajes](septima/montajes.png)

**Propongo retrasar la caja y dejar el tubo por delante del blindaje.** La Falcon gana dos filas libres y duplica el ancho visible del tubo. Jugulator conserva un perfil curvo aun sin rojo. En Honey Badger los resguardos amarillos enmarcan las guías de retroceso. La decisión pendiente es si las tres familias se leen bien a escala de juego antes de extender el método.

![Miniaturas del proyecto a tamaño de textura, con prueba en gris](muestra.png)

Lámina de PNG de tienda. De izquierda a derecha, Falcon, Jugulator y Honey Badger. [Tienda en el motor](pruebas/despues-Falcon.png) · [Vuelo en Halberd](pruebas/Halberd.png) · [Vuelo en Glaive](pruebas/Glaive.png) · [Minería continua](pruebas/hierro.webp) · [Diez referencias, medidas y autoría](REFERENCIAS.md) · [Protocolo reproducible](PRUEBAS.md)

## De dónde sale el efecto de insignia

Partida del trabajo en [main, dde6bbcd40f51d06a17e74864ae20a95c3ed72e7](https://github.com/adier15x/Battlestar-Cyrannus/commit/dde6bbcd40f51d06a17e74864ae20a95c3ed72e7), árbol limpio de la edición española. Rama `arte/torretas-piloto-0114`. Revisé el [README del arsenal](../README.md), la [dirección artística](../CREDITOS.md), [pruebas](../PRUEBAS.md) y [auditoría](../auditoria/README.md). El SHA `d80e31a` que pide el validador es la referencia histórica previa al arsenal. Las capturas «antes» corresponden a `dde6bbc`.

**Tienda.** [arte.py](../arte.py) extrae la tercera celda de [coloniales-medias](../fuentes/coloniales-medias.png), la primera de [cylon-pesadas](../fuentes/cylon-pesadas.png) y la tercera de [industriales](../fuentes/industriales.png). Las celdas limpias miden 447×538, 480×607 y 494×574. Ya incluyen un borde cerrado. El original colonial encaja la culata entre alas, el Cylon tiene dos cápsulas luminosas y la herramienta minera lleva cerchas amarillas hasta el perímetro.

En la base, [preparar.py](../preparar.py) busca `tile(..., '-tienda')`. `fit_store` acepta el oblicuo solo cuando existe y el equipo es estándar. No había ninguna lámina con ese sufijo. Pasaban por `relief` las 20 baterías balísticas estándar, sus 16 variantes mejoradas y 24 baterías de misiles. En `-P` se dibujaban antes dos guías planas con `recoil_braces` y se ignoraba incluso un posible oblicuo. El giro de −26° coloca la punta arriba a la derecha. Comprimir la altura al 77 % y apilar 19 copias oscurecidas al 49 % crea una pared alrededor de todo el contorno, incluidas piezas que deberían estar suspendidas. El aro tapa la separación entre soporte y culata. El tubo queda pegado a esa pared. Los cinco renders nuevos evitan esa rama. Los otros 55 casos conservan su proceso.

**Vuelo.** [montajes.py](../montajes.py) medía en la fuente un cuello al 54 % de la anchura máxima y un ancla con las filas al 98,6 %. `fit_ballistic` adaptaba tres franjas entre boca, zona media, pivote y cola. A desplazamiento 4, la transición media queda en 26,36, apenas 5,36 píxeles detrás de la boca. En las pesadas se retrasa además la cabeza 1,1 píxeles y se añade una abertura. El resultado concentra el cuerpo y funde los hombros con la camisa. En las pesadas la fila 20 incluye el labio exterior. La boca física sigue en 21.

| Chasis | Silueta antes → ahora | Filas libres | Ancho mediano | Contraste claro | Contraste oscuro |
|---|---|---:|---:|---:|---:|
| Falcon | 16×23 → 16×21 | 6 → 8 | 2 → 4 | 53.9 → 82.4 | 41.2 → 80.6 |
| Jugulator | 24×23 → 22×26 | 7 → 9 | 4 → 6 | 60.6 → 82.1 | 51.5 → 81.0 |
| Honey Badger | 24×25 → 22×25 | 7 → 8 | 4 → 6 | 58.2 → 81.7 | 47.3 → 70.0 |

Todas conservan PNG de 180×180 y 360×360 en tienda, 26×58 en vuelo, pivote (13, 29) y boca (13, 21). [Método y contraste sobre dos cascos](REFERENCIAS.md). La oclusión visual explica parte de la pérdida. En la Falcon anterior, un tubo de dos píxeles terminaba en una línea de aproximadamente un píxel de pantalla. Al girar podía repartirse entre dos píxeles del casco. También se suaviza la Proton en el mismo puerto. En la primera prueba del rediseño la franja gris aún se confundía con el panel transversal de la Glaive. Aclaré el alma, oscurecí sus lados y retrasé el blindaje. La lectura diagonal sigue siendo más difícil que la vertical, sobre todo con el fogonazo.

## Dos alternativas de Falcon

![A, caja retrasada. B, mantelete estrecho](bocetos.png)

Bocetos 3D y vistas cenitales de estudio. Bajo cada render figuran el PNG, una reducción al 50 % y una ampliación 4× por vecino más próximo. Misma cámara, elevación, escala, extremo del tubo en 4,24 unidades del modelo y boca cenital en (13, 21). A retrasa 0,46 unidades la caja y conserva un mantelete ancho. B estrecha su semiancho de 0,64 a 0,45. B deja ver más base y reduce la cola, pero los hombros avanzados se unen al tubo antes. En A el frente lateral empieza en la fila 28, frente a 26 en B. Elegí A por la distancia visible entre camisa y muñones y por las dos filas adicionales en planta. En el acabado de vuelo retrasé ese frente otra fila, hasta el pivote. El barrido trasero queda dentro del espacio medido.

## Guía para el siguiente artista

1. **Fijar primero el puerto.** Localizar el ID y todas las referencias en los datos activos y en el manifiesto. Medir el lienzo completo, los vecinos, el pivote y la boca. Reservar el margen transparente aunque parezca vacío.
2. **Modelar para la cuadrícula.** En [estudio.py](estudio.py) el tubo apunta hacia +Y con elevación 0,155 rad. La cámara ortográfica está en (−10, −8, 8,8), mira a (0, 0,84, 1,03) y usa escala 6,65. El aro bajo soporta la horquilla. El eje transversal se une al mantelete. La culata sobresale por detrás. Comprobar en gris que el arma se reconoce por su volumen.
3. **Asignar material por tarea.** En Falcon, cerámica clara, ranuras de ventilación, pasadores y franja roja. En Jugulator, dos caparazones de sección variable, intersticio oscuro y diodo estrecho. En Honey Badger, barras de cromo bajo resguardos ocres, pistones y golpes en el canto de trabajo. Las dos versiones `-P` añaden guías tridimensionales de retroceso. La luz cálida modela el canto, la fría separa el metal y el relleno permite leer la culata. Ajustar las tres luces de área y el ruido procedural en la fuente. Sin texturas externas.
4. **Dibujar una planta independiente.** [cenital.py](cenital.py) define las piezas en píxeles nativos con sobremuestreo 8× para el antialias. Usar sombra, reflejo y labio oscuro. Conservar solo señales grandes de la familia. Probar en ambos cascos y en diagonal. Eliminar el rebote de alfa ≤4 antes de exportar el montaje.
5. **Exportar y mirar de nuevo.** Comprobar la tienda sin nombres y los PNG con fondo claro y oscuro. Revisar la captura original a 1× antes del aumento. Si la culata invade otro puerto, devolverla hacia el eje. Si se pierde el tubo, modificar el tono o retrasar el frente. Mantener fijo el origen del disparo.

## Rutas efectivas y alcance

El archivo [bsgo_ballistic_arsenal.txt](../../../data/bsgo_ballistic_arsenal.txt) define los cinco IDs en las líneas 688, 719, 1321, 1417 y 1448. `thumbnail` carga `images/outfit/cyrannus_arsenal/<T>.png` y su par `<T>@2x.png`. `hardpoint sprite` carga `images/hardpoint/cyrannus/<M>.png`, sin segunda textura. Los proyectiles permanecen bajo `images/projectile/cyrannus/`.

| ID exacto | T | M | Proyectil original |
|---|---|---|---|
| Falcon Medium Cannon Battery | `falcon_medium_cannon_battery` | igual a T | `colonial_bsg_colonial_round_ballistic+.png` |
| Falcon-P Medium Cannon Battery | `falcon_p_medium_cannon_battery` | Falcon | igual a Falcon |
| Jugulator Heavy Cannon Battery | `jugulator_heavy_cannon_battery` | igual a T | `cylon_bsg_cylon_round_ballistic+0…3.png` |
| Jugulator-P Heavy Cannon Battery | `jugulator_p_heavy_cannon_battery` | Jugulator | igual a Jugulator |
| Honey Badger Industrial Heavy Cannon Battery | `honey_badger_industrial_heavy_cannon_battery` | igual a T | `industrial_bsg_colonial_round_ballistic+.png` |

Revisé las rutas del juego y del complemento. Hay cinco claves de tienda y tres de montaje, sin duplicados de archivo en esas rutas. En vuelo cada pareja conserva su único dibujo. Las láminas antiguas permanecen intactas. La selección explícita de chasis en [preparar.py](../preparar.py) da prioridad a los prototipos en la regeneración completa. El cambio de arte se limita a **13 PNG**. Sin cambios en datos, audio, disponibilidad, misiones, IDs ni archivos de partida.
