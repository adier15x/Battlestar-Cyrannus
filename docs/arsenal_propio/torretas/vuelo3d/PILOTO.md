# Siete torretas con la geometría de la tienda

Propuesta para revisión visual sobre `fb9409a` en la rama `arte/vuelo-modelos-tienda`. Se cambia la vista en vuelo de Falcon, Jugulator, Gutter, Honey Badger, G2Dual, HD-M50 Thunderbolt y Punisher. Falcon-P, Jugulator-P y las cargas Hull/Shield siguen compartiendo la planta de su familia. Son siete montajes para once entradas. Los tubos fijos, la munición y las miniaturas conservan el arte anterior.

El exportador antiguo de [cenital.py](../cenital.py) dibuja formas planas independientes de la cámara de tienda. El detalle en el cañón y las defensas desaparecía aunque la textura tuviera más resolución. [taller.py](taller.py) vuelve a construir la geometría de [estudio.py](../estudio.py), [cuarta](../cuarta/modelos.py) y [séptima](../septima/modelos.py). La cámara de Blender apunta al eje Z y el cañón a +Y. Se refuerzan las juntas, las bandas y las ranuras de Falcon y el visor rojo de Jugulator. La luz lateral y la exposición reducida ayudan a integrar la cerámica con el casco.

Los PNG de [plantas](plantas) son renders, no capturas del juego. [El ajuste por modelo](./__init__.py) fija las proporciones, el borde y la sombra y produce dos tamaños. El centro del lienzo sigue siendo el eje de giro. Las balísticas mantienen un lienzo de 26 × 58 y boca en (13, 21). El G2Dual pasa de 7 × 40 a 18 × 40, con los dos emisores alrededor del eje común. Para los misiles se agranda la envolvente de 15 × 15 a 22 × 28 o 22 × 30 y se conserva la salida central en la compuerta. No se alteran las coordenadas en los datos. En Endless Sky 0.11.4 se pueden consultar Ship.cpp (drawHardpoint), Hardpoint.cpp (HardpointOffset) e image/Sprite.cpp para la colocación y resolución.

## Reproducir desde la raíz del complemento

Con Blender 4.3.2, Python, Pillow y NumPy. Los maestros están incluidos. Solo hace falta volver a ejecutar Blender si se modifica la geometría.

```bash
t=docs/arsenal_propio/torretas
blender -b -t 4 --python-exit-code 1 -P "$t/vuelo3d/taller.py"
python -B docs/arsenal_propio/preparar.py --base "$HISTORICO" --juego "$ES"
python -B docs/arsenal_propio/validar.py --base "$HISTORICO" --juego "$ES"
```

HISTORICO corresponde a d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef y ES a las fuentes de 0.11.4. En esta revisión se regeneraron dos veces los 14 PNG de las siete rutas mediante preparar.render y se compararon los SHA-256. El validador completo aceptó 748 PNG, 118 archivos de datos y 42 siluetas distintas. Para otra torreta, añadir el constructor y el perfil en MODELOS, conservar el ancla de disparo y verificar el radio de giro en ambos tamaños antes de reexportar.

## Banco de vuelo

Debian x86-64, Xvfb, Mesa llvmpipe, 1320 × 800, interfaz al 100 %, filtrado lineal, sin reducción. Se usa el motor instrumentado de [banco.cpp](../banco.cpp). El script cambia el recorte para guardar PNG y permite inspeccionar un zoom de prueba de 2,9×. Se necesita libpng y el entorno de compilación de [la primera serie](../PRUEBAS.md). Usar perfiles nuevos en cada ejecución.

```bash
python "$t/vuelo3d/ensayo.py" /tmp/vuelo.cpp
bash "$t/compilar.sh" "$ES" /tmp/vuelo "$APPIMAGE_EXTRAIDO" /tmp/vuelo.cpp
for grupo in cañones misiles; do
    export TORRETAS_TSV="$PWD/$t/vuelo3d/$grupo.tsv"
    for escala in 1 2.9; do
        ESCALA="$escala" TIENDA=1 bash "$t/ensayo.sh" /tmp/vuelo "$ES" "$PWD" "/tmp/prueba-$grupo-$escala"
    done
done
```

Repetir con la instalación anterior en lugar de PWD. Las pruebas realizadas compararon los registros PUERTO, BOCA, CARGA y MINA. Se ensayaron 0°, 90°, 180°, 270° y 45°. Los recortes de muestra corresponden a 0° y 45°. Las cifras incluyen la Proton Turret de control.

| Prueba antes y después | Casos | Resultado |
|---|---:|---|
| Cañones y láser a escala normal | 95 | Error de origen cero |
| Cañones y láser a 2,9× | 95 | Mismos giros y disparos |
| Baterías de misiles a 2,9× | 110 | Mismo origen y consumo |

Se probaron Halberd, Glaive y Jormung en puertos compatibles. Para misiles se añadieron Aesir y Vanir. El radio máximo a alfa ≥ 128, medido desde el pivote en unidades de juego, fue 10,03 para cañones y láser y 7,81 para misiles redondeado hacia arriba. La separación mínima observada fue 20,75 y 17,47 respectivamente. La Honey Badger recogió cinco unidades de hierro en el paso 105. Las siete capturas de selección de tienda de cañones y láser coincidieron byte por byte. También se cotejaron las posiciones y recuentos de disparos de la Halberd normal y avanzada en doce combinaciones de velocidad y zoom.

Las ampliaciones de la comparativa muestran recortes del motor. A 1× se pierde detalle fino. Los proyectiles originales pueden ocultar el lanzador al salir. Quedan por comprobar los demás cascos, el resto de los montajes y la lectura en el dispositivo del jugador.
