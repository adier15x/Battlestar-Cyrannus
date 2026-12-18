# Dirección artística y créditos

La dirección parte de la lámina aportada por el mantenedor y de los dos pilotos aprobados, Saber y Eradicator. Se generaron láminas originales con OpenAI para los 32 chasis de la primera entrega. La Talon se revisó a partir del piloto colonial para conservar el metal gris trabajado, las marcas granate, las lámparas ámbar hundidas y el detalle de las uniones. Se cambiaron los extremos cuadrados por manguitos compactos de acero y se ajustó la lectura de los tubos sobre el casco. La lámina de pesadas usa el mismo tratamiento frontal.

| Fuente | Chasis |
| --- | --- |
| `pilotos.png` | Saber y Eradicator recreadas a partir de los pilotos visuales aprobados |
| `talon.png` | Talon revisada |
| `coloniales-medias.png` y `coloniales-pesadas.png` | Otras baterías coloniales balísticas |
| `cylon-medias.png` y `cylon-pesadas.png` | Otras baterías Cylon balísticas |
| `industriales.png` | Mole, Gutter, Honey Badger y Augur |
| `misiles-coloniales*.png` y `misiles-cylon*.png` | Baterías rotatorias de misiles |

El encargo de generación especificó elementos aislados con transparencia, luz de estudio, cámara ortográfica cenital, disparo vertical y metal trabajado. Las coloniales presentan blindaje facetado, guías de retroceso y franjas granate. Las Cylon usan placas curvas de aleación pulida, juntas de grafito y luz roja contenida. Las industriales dejan a la vista el bastidor y los protectores ocres. Se solicitaron cascos más pesados para las versiones de línea y celdas visibles para las lanzaderas. Cada lámina almacena las celdas de entrada y `arte.py` registra qué diseño usa cada ID. Las celdas sin asignación no se exportan.

Las miniaturas de estas baterías reutilizan el mismo arte, proyectado oblicuamente con sombreado del canto. El relieve reconstruido conserva las placas de la vista cenital. Las miniaturas de armas fijas, municiones y demás equipos parten de las mallas paramétricas originales de [modelar.py](modelar.py). [renderizar.py](renderizar.py) dibuja proyectiles, iconos y efectos a partir de parámetros. Cada par de miniaturas comparte el mismo render a 360 × 360. Los insertos de tienda distinguen chasis `-P` y las cargas Shield y Hull.

Las ilustraciones documentadas de EW02 y Remos siguen acreditadas en sus entregas originales. El registro de sonido enumera los archivos heredados con su origen cuando está documentado. Se conservaron los créditos históricos y los recursos anteriores, que pueden tener consumidores fuera del arsenal revisado. [Créditos EW02](../electronic_warfare/02_implementacion/CREDITOS_GRAFICOS.md) · [Créditos de equipamiento especializado](../outfits_expansion/CREDITOS_GRAFICOS.md) · [Dependencias gráficas de misiles](../../MISILES-creditos.txt) · [Audio](audio.csv)
