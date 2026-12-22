# Dirección artística y créditos

## Arsenal distribuido · series 01 a 08

Las 175 miniaturas de tienda de estas series proceden de escenas originales de Blender. Los 42 montajes de vuelo tienen dibujo cenital propio. La última serie incorpora la carabina del Archivo y la torre de extracción Undertow. La miniatura de Remos y las dos de EW02 conservan sus créditos originales. Las [fuentes de las ocho series](https://github.com/adier15x/Battlestar-Cyrannus/tree/4fc5e5934e7ffc3a0c573cb53dbde15c3d81720c/docs/arsenal_propio/torretas) incluyen escenas por código, iluminación y comparaciones.

## Proceso artístico de la primera entrega

La dirección parte de la lámina aportada por el mantenedor y de los dos pilotos aprobados, Saber y Eradicator. Se generaron láminas originales con OpenAI para los 32 chasis de la primera entrega. La revisión posterior conserva el metal trabajado, las marcas granate y las luces ámbar de las coloniales, la aleación pulida y el rojo de las Cylon y las estructuras ocres industriales. El arte de las pesadas deja visibles dos guías o alimentadores alrededor de una sola boca. Las baterías de misiles usan celdas de almacenamiento y un pozo de lanzamiento centrado. Remos conserva su miniatura aprobada e incorpora un montaje cenital basado en el mismo aro tractor.

| Fuente | Chasis |
| --- | --- |
| `pilotos.png` | Saber y primera iteración de la Eradicator basadas en los pilotos aprobados |
| `talon.png` | Iteración previa de la Talon, conservada como referencia de la revisión |
| `coloniales-medias.png` y `coloniales-pesadas.png` | Baterías coloniales balísticas, incluida la Talon revisada |
| `cylon-medias.png` y `cylon-pesadas.png` | Baterías Cylon balísticas, incluida la Eradicator revisada |
| `industriales.png` | Mole, Gutter, Honey Badger y Augur |
| `misiles-coloniales*.png` y `misiles-cylon*.png` | Baterías rotatorias de misiles |
| `remos.png` | Vista cenital del aro tractor, basada en la miniatura original de Remos |

El encargo de generación especificó elementos aislados con transparencia, luz de estudio, cámara ortográfica cenital, disparo vertical y metal trabajado. Las coloniales presentan blindaje facetado, guías de retroceso y franjas granate. Las Cylon usan placas curvas de aleación pulida, juntas de grafito y luz roja contenida. Las industriales dejan a la vista el bastidor y los protectores ocres. Se solicitaron cascos más pesados para las versiones de línea y celdas visibles para las lanzaderas. Cada lámina almacena las celdas de entrada y `arte.py` registra qué diseño usa cada ID. Las celdas sin asignación no se exportan.

Las miniaturas de estas baterías reutilizan el mismo arte, proyectado oblicuamente con sombreado del canto. El relieve reconstruido conserva las placas de la vista cenital. Las miniaturas de armas fijas, municiones y demás equipos parten de las mallas paramétricas originales de [modelar.py](https://github.com/adier15x/Battlestar-Cyrannus/blob/dde6bbcd40f51d06a17e74864ae20a95c3ed72e7/docs/arsenal_propio/modelar.py). [renderizar.py](https://github.com/adier15x/Battlestar-Cyrannus/blob/dde6bbcd40f51d06a17e74864ae20a95c3ed72e7/docs/arsenal_propio/renderizar.py) dibuja proyectiles, iconos y efectos a partir de parámetros. Cada par de miniaturas comparte el mismo render a 360 × 360. Las guías reforzadas de retroceso se componen antes de proyectar las miniaturas `-P`. Los insertos traseros distinguen las cargas Shield y Hull. [Perfiles de vuelo](https://github.com/adier15x/Battlestar-Cyrannus/blob/dde6bbcd40f51d06a17e74864ae20a95c3ed72e7/docs/arsenal_propio/montajes.py)

Las ilustraciones documentadas de EW02 y Remos siguen acreditadas en sus entregas originales. El registro de sonido enumera los archivos heredados con su origen cuando está documentado. Se conservan los créditos históricos. Los recursos de entrada anteriores a la migración están en la [base del generador](https://github.com/adier15x/Battlestar-Cyrannus/tree/d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef). [Créditos EW02](../electronic_warfare/02_implementacion/CREDITOS_GRAFICOS.md) · [Créditos de equipamiento especializado](../outfits_expansion/CREDITOS_GRAFICOS.md) · [Dependencias gráficas de misiles](../../MISILES-creditos.txt) · [Audio](audio.csv)
