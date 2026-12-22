# Arsenal propio de Cyrannus

**[Serie 08 · Carabina de abordaje y Undertow](torretas/octava/README.md)** · El inventario incluye ahora la carabina del Archivo y un montaje propio para la torre de extracción. [Ver la muestra](torretas/octava/muestra.png).

**[Arsenal de naves · séptima serie](torretas/septima/README.md)** · Las siete series cubren las 177 fichas y los 41 montajes locales. Consulta la [selección visual](torretas/septima/muestra.png), los [últimos nueve montajes](torretas/septima/montajes.png) y las comparativas de cada familia.

**[Piloto visual de torretas](torretas/README.md)** · Falcon, Jugulator y Honey Badger usan modelos de Blender en tienda y dibujos cenitales propios en vuelo. La guía incluye las variantes mejoradas, el exportador y pruebas en Endless Sky 0.11.4.

Edición ES. Base `d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef`. Motor Endless Sky 0.11.4, fuente `406661ebc4920816d02ac66e7e89e18554cfe0c8`.

| Equipo local | IDs | Cobertura |
| --- | ---: | --- |
| Baterías balísticas | 36 | 20 diseños de montaje, con chasis compartidos entre base y `-P` |
| Baterías de misiles | 24 | 12 diseños de montaje, compartidos por cada par Shield y Hull |
| Cañones balísticos fijos | 18 | Sus puertos y separaciones originales, miniaturas y proyectiles nuevos |
| Lanzadores y tubos, incluidos los dos de AGFFA | 58 | Miniaturas, proyectiles, iconos y efectos donde los usa el motor |
| Municiones y cargadores | 23 | Miniaturas diferentes por ID |
| Láseres, minería, EW02 y Remos | 18 | Diez montajes adicionales, efectos y proyectiles en las referencias activas |
| Carabina de abordaje | 1 | Miniatura de Archive Breach Carbine, sin montaje exterior |
| **Total** | **178** | **42 diseños de montaje, 175 miniaturas nuevas y 3 conservadas** |

El [inventario CSV](inventario.csv) contiene 794 referencias por ID con ruta, procedencia, evidencia, estado y destino. Los mapas históricos sugerían ubicaciones en `outfit/cyrannus_visual/` o recursos de boss.loot. Las rutas de la definición activa y los archivos efectivos determinan el origen de cada fila. El primer commit del repositorio, `77c4796`, incorporó esos mapas y varias rutas locales con prefijo `bc_` sin atribución por imagen. [Fuentes propuestas](../../Visual_Equipment_02_sources.txt) · [Mapa histórico](../../visual_equipment_mapping.txt) · [Créditos históricos de boss.loot](../../credits_boss_loot.txt)

Seis armas de Endless Sky aparecen en instalaciones de fábrica y conservan sus identificadores y gráficos globales. El inventario las marca como heredadas. La revisión de las definiciones efectivas tampoco encontró submuniciones en el conjunto local ni en las seis armas heredadas. Los 23 efectos copiados conservan el comportamiento completo de sus originales. Los dos fogonazos BSG usan dibujos separados de los proyectiles. [Inventario](inventario.csv) · [Audio](audio.csv)

## Fuentes y reproducción

Croquis y alcance de producción en [Dirección artística y créditos](CREDITOS.md). Las ilustraciones originales cenitales están en [fuentes](fuentes/). El [manifiesto](recursos.json) conserva fotogramas, tamaños y sufijos de mezcla tomados de Endless Sky y del complemento.

Se necesitan Python 3, Pillow y NumPy. Usa un checkout de la base y la raíz de recursos de la distribución 0.11.4. Ejecuta desde la raíz de la rama.

```bash
python docs/arsenal_propio/preparar.py --base "$BASE_ES" --juego "$ES_0114"
python docs/arsenal_propio/validar.py --base "$BASE_ES" --juego "$ES_0114"
```

El validador comprueba todo el directorio de datos contra la base con las sustituciones autorizadas aplicadas, comprueba los efectos copiados y verifica el manifiesto, la cobertura por ID, sRGB, transparencia, tamaños y secuencias. Los modelos cenitales se exportan usando el centro de giro y la boca física original. En torretas dobles, los dos tubos enmarcan la salida del único disparo centrado. En las baterías de misiles la salida está alrededor del centro de giro. Se conserva la geometría de los puertos. Seis láseres usan un lienzo centrado de 40 píxeles de alto para alcanzar su salida física original. Los perfiles de los 41 montajes son distintos a 1×. [Antes y después de la revisión visual](ajustes-visuales.jpg)

## Validación

[Resultados y comandos](PRUEBAS.md) · [Antes y después](ajustes-visuales.jpg) · [Comparación inicial de la Talon](talon-en-vuelo.jpg) · [Lámina estática](montajes.jpg) · [Capturas de vuelo actualizadas](vuelo-revision.jpg)
