# Propulsores de Cyrannus en vuelo

La revisión parte de `fix/anclajes-y-escala` en `257d866` y se probó con Endless Sky 0.11.4. El archivo [zzzz_propulsores.txt](../data/zzzz_propulsores.txt) se carga después de las fichas originales. Los 199 modelos móviles transmiten sus puntos y efectos a 29 variantes. Se mantienen los dos objetos estáticos, las armas, los equipos y los valores de movimiento.

## Familias

El diseño corresponde al casco y su procedencia. Cambiar de propietario o gobierno no recolorea un motor. Las naves de mando Wayfarer conservan el estilo de su astillero. Los transportes sin adscripción usan el civil, y los cascos de Free Berths, Blackglass y Accord usan el independiente.

| Familia | Configuraciones | Apariencia | Cuadros/s |
| --- | ---: | --- | ---: |
| Colonial | 95 | Chorro azul con núcleo cian y diamantes de choque | 17 |
| Cylon | 95 | Filo doble rojo que converge hacia la punta | 21 |
| Civil | 21 | Penacho ámbar de borde suave | 14 |
| Independiente | 9 | Dos canales de plasma turquesa | 16 |
| Zha'kor / Undertow | 6 | Filamentos violetas que se cruzan | 12 |
| Guardianes de archivos | 2 | Espina dorada con pulsos índigo | 10 |

## Cambiar una tobera

En [Ship.cpp](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Ship.cpp), el primer punto de motor de una nueva definición vacía las tres listas. Mantén juntas las salidas de avance, reversa y giro. Usa el centro de la imagen como origen, con X hacia la derecha e Y hacia popa. Las coordenadas escritas en los datos son dos veces las del juego. Al medir sobre un PNG, aplica la escala del casco y descuenta los márgenes transparentes. Para una tobera entre alas busca el borde local, aunque haya otra parte del casco más atrás.

El cuarto campo de cada punto es su zoom. Modifica todas las capas de ese punto, incluida la del equipo original. El atributo `scale` de cada llama permite afinar por separado ancho y largo de la capa nueva. La imagen mide 96 × 512 píxeles y tiene la boca en el centro. El eje útil de la estela ocupa aproximadamente 244 píxeles. El juego aplica la escala, el zoom y un factor de 0,5. En el arranque, el ancho crece con el cuadrado y la longitud con el cubo de la fracción de potencia.

Hay dos salidas activas por giro. Para girar a la izquierda, la de proa expulsa hacia la derecha y la de popa hacia la izquierda. El otro par hace lo inverso. Las diez configuraciones con reversa tienen dos salidas frontales cada una. Defender y Valkyrie mantienen puntos de reserva sin empuje de reversa de serie. Las naves Archive siguen usando su poscombustión instalada.

## Regenerar las secuencias

El generador original calcula ocho fases periódicas por familia sin leer imágenes externas. Los archivos con signo `+` se mezclan de forma aditiva. Desde la raíz, con C++17 y libpng 1.6, ejecuta lo siguiente en un árbol de trabajo limpio.

```sh
c++ -std=c++17 -O2 tools/propulsores.cpp -lpng -o /tmp/cyrannus-motores
/tmp/cyrannus-motores
git diff --stat -- images/effect/cyrannus/motores/
git hash-object data/zzzz_propulsores.txt
```

Si se aprueba un cambio de arte, añade los PNG al índice y calcula `git write-tree --prefix=images/effect/cyrannus/motores/`. Actualiza `ENGINE_TREE` y, si cambió la geometría, `ENGINE_BLOB` en el empaquetador. Sigue [las pruebas de distribución](DISTRIBUCION.md). El instalador verifica la lista completa de cuadros y los identificadores Git. La compresión de libpng puede variar según el entorno.

## Verificación visual

Con una instalación limpia, compara Hel y Gungnir al arrancar y al soltar el acelerador. Vigila el centro de Jotunn y Vanir, los laterales de Aesir y los dos motores de Anchor y Eclipse. En el Prospecting Skiff la llama debe quedar claramente por debajo de la longitud del casco. Gira a ambos lados, prueba la reversa en Colonial Freighter y comprueba que al cesar las maniobras se apaguen los chorros. Una nave guardada con su geometría anterior puede conservarla. Prueba con un ejemplar nuevo antes de diagnosticar una instalación.

El ensayo de referencia usa el dibujado OpenGL del juego con zoom de 1,25× y equipo inicial. Compara la imagen sin llama con cada salida por separado. Para el hueco se usa una diferencia de 16/255 en algún canal y opacidad de casco de 128/255, descontando un píxel de vecindad. El brillo relativo compara el contraste acumulado con el de la llama aislada. El largo se divide por el alto visible del casco. Los cortes de revisión son más de dos unidades de hueco, menos del 60 % de brillo o una longitud de al menos el 65 % del casco a potencia plena. El ensayo cubre seis instantes de avance y comprueba por separado las dos direcciones de giro, la reversa y la activación de la poscombustión. Los efectos de equipos personalizados pueden alterar el resultado.
