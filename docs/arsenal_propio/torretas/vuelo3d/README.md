# Las 42 torretas en vuelo

Rama local `arte/vuelo-modelos-tienda` sobre `fb9409a`. El paquete completo de la edición española contiene 42 pares de PNG de vuelo a 1× y 2×. Se mantienen los siete diseños de la primera muestra. Los otros 35 siguen el mismo proceso en Blender. El parche ligero se aplica sobre la carpeta del complemento **con las ocho series de tienda ya instaladas**. Extraerlo en el directorio de plugins y permitir que se combinen las carpetas. Si se parte de una edición anterior, usar el paquete completo y dejar una sola copia del complemento activo.

## Cambios para revisión

Las 70 entradas de equipo comparten 42 montajes. Se incluyen 16 cañones militares, 12 baterías lanzamisiles, 6 láseres y 8 equipos de trabajo, entre ellos cuatro cañones industriales, dos láseres de minería, Remos y Undertow. Las variantes -P, Hull y Shield reutilizan el montaje de su familia. No se modifican el contenido de data, las miniaturas, las estadísticas, el sonido, los proyectiles ni las misiones.

- [taller.py](taller.py) reconstruye las mallas de la tienda con los constructores de las siete primeras series. Remos se modeló a partir de la ilustración industrial que ya figuraba en el complemento. El tambor de tracción, los resguardos amarillos y el bobinado tienen geometría propia.
- [Los perfiles de vuelo](./__init__.py) ajustan el tamaño del metal y su posición para cada chasis. La cámara mira desde +Z y las bocas apuntan a +Y. Los dos láseres de minería conservan un desplazamiento lateral de un píxel de textura. La compuerta central de misiles y el emisor central de Undertow señalan el origen de disparo. Los dos tamaños salen directamente de los maestros de [plantas](plantas).
- [preparar.py](../../preparar.py) escribe el manifiesto y emplea la nueva ruta de [cenital.py](../cenital.py). Para añadir otra pieza, comprobar primero el origen en los datos, añadir su constructor y su perfil, renderizar, comprobar el radio de giro y revisar las salidas a tamaño nativo en el motor. Las bases de datos y la tienda se mantienen independientes.

## Verificación en Endless Sky 0.11.4

Linux x86-64, Xvfb, Mesa llvmpipe, 1800 × 1376, interfaz al 100 %, filtrado lineal, sin reducción de gráficos. Se comparó el complemento de las ocho series con el paquete final descomprimido. El banco emplea el código del motor de 0.11.4 con semilla 42, sin el panel de navegación. Prueba las posiciones 0°, 45°, 90°, 180° y 270°, con un segundo pase a 0° y zoom normal en el primer casco de cada equipo. En 0° y 45° utiliza zoom de inspección de 2,9×. Los otros tres ángulos se ensayan a 1×.

| Comprobación | Resultado |
|---|---|
| Datos y texturas | 783 PNG del arsenal y 118 archivos de datos validados. 42 siluetas distintas. Las 84 texturas coincidieron tras dos exportaciones adicionales desde los maestros. |
| Banco de disparo | 811 casos con cañones, baterías y Proton Turret, incluidos 11 controles. 135 casos de equipos especiales, con 11 recogidas por tracción. Los 946 casos coincidieron entre versiones. |
| Consumo | 324 registros de carga y 302 registros de salvas idénticos. |
| Giro | Se midió el radio hasta la esquina más lejana de los píxeles con alfa ≥ 128 en ambos tamaños. Para cada modelo el doble del radio quedó por debajo de la distancia al puerto más próximo en los casos ensayados. |
| Capturas | 42 pares de imágenes de vuelo distintas entre versiones. La galería usa los recortes reales de 128 × 128 a escala normal y detalles ampliados de 72 × 72. Las imágenes de tienda son los PNG del complemento. |
| Paquetes | Las dos descargas incluyen los mismos 84 PNG. Los 14 archivos de la muestra inicial siguen idénticos. Los demás archivos instalables son los de la edición española de partida. |

**Límites.** A 1× se pierde detalle fino. El proyectil original puede ocultar una batería al salir. Se probaron puestos compatibles de varios cascos, sin cubrir todas las combinaciones posibles ni el dispositivo del jugador. Como en la [octava serie](../octava/README.md), las Husk y Maw de fábrica alcanzan 18,2 y 44 unidades frente a las 88 necesarias para disparar la extractora. Se verificó el montaje aislado con una LP036a temporal en el banco. La Eclipse de fábrica registró 15 disparos en 90 pasos. El paquete no incluye la batería de prueba.

## Reproducción

Desde la raíz del complemento con Blender 4.3.2 y Python con NumPy y Pillow. Los maestros ya están incluidos. Para reexportar solo los montajes, basta la segunda instrucción. La validación usa la base histórica d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef y ES apunta a las fuentes de v0.11.4.

```bash
t=docs/arsenal_propio/torretas
blender -b -t 4 --python-exit-code 1 -P "$t/vuelo3d/taller.py"
python -B "$t/vuelo3d/exportar42.py"
python -B docs/arsenal_propio/validar.py --base "$HISTORICO" --juego "$ES"
```

El banco requiere OpenGL, un escritorio de al menos 1800 × 1376 y las dependencias de [compilar.sh](../compilar.sh). ANTES y DESPUES son las rutas absolutas a las dos carpetas de complemento. Usar directorios de ensayo nuevos. En el entorno de desarrollo se enlazaron objetos ya compilados del mismo motor.

```bash
python "$t/vuelo3d/banco42.py" /tmp/prueba42.cpp
bash "$t/compilar.sh" "$ES" /tmp/prueba42 "$APPIMAGE_EXTRAIDO" /tmp/prueba42.cpp
export TORRETAS_TSV="$PWD/$t/vuelo3d/catalogo.tsv"
export LD_LIBRARY_PATH="$APPIMAGE_EXTRAIDO/usr/lib"
bash "$t/ensayo.sh" /tmp/prueba42 "$ES" "$ANTES" /tmp/original42
bash "$t/ensayo.sh" /tmp/prueba42 "$ES" "$DESPUES" /tmp/nuevo42
python -B "$t/vuelo3d/comparar.py" /tmp/original42 /tmp/nuevo42 /tmp/informe42
```

La [primera muestra de siete modelos](PILOTO.md) conserva sus propias cifras y pruebas históricas.
