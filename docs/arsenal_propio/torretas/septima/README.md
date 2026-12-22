# Serie 07 · Torretas y armamento de Cyrannus

Las cifras y capturas de este informe corresponden a [cf4b312](https://github.com/adier15x/Battlestar-Cyrannus/commit/cf4b3123bde9a8cc72ac1c3e0d21cedd6643034c). Para reproducir sus controles de vuelo, usar ese commit. La [serie 08](../octava/README.md) incorpora después la imagen de Undertow que aquí aún estaba ausente.

Esta serie completa el catálogo local. Las seis anteriores aportaron 60 miniaturas y 32 montajes. Aquí se suman **114 miniaturas y nueve montajes**. De los [177 artículos locales](../../README.md), 174 tienen ilustraciones de estas siete series y tres conservan su arte documentado. Hay 41 siluetas de vuelo. Las seis armas heredadas del juego base mantienen sus gráficos globales.

Partí de [`arte/torretas-sexta-serie` en 13b2024](https://github.com/adier15x/Battlestar-Cyrannus/commit/13b20241e2eb26c846b02cb6756f38549295f655) en la edición española. La rama de entrega es `arte/arsenal-final`.

![Selección de 16 texturas nuevas de tienda](muestra.png)

La selección y las comparativas son composiciones de las texturas exportadas. Para ver el resultado dentro del motor, abre las capturas de la tabla. El [mosaico sin nombres](sin-nombres.png) permite revisar los perfiles en gris en el orden del [catálogo](catalogo.tsv).

## Tienda

En la sexta serie, la misma caja de dos largueros se repetía en varios láseres y la culata dominaba la vista. En la [captura previa de los láseres](pruebas/tienda07-antes.png) se aprecia especialmente en R2, R2Dual y R2Heavy. Giré la cámara para ver las lentes, abrí espacio entre los tubos y dejé el plato giratorio por debajo de los costados. Los cañones fijos llevan patines de anclaje. Las dos guías de latón identifican las versiones mejoradas `-P`.

En las lanzaderas se ven las ojivas montadas sobre raíles o dentro de celdas. Wasp y Hydra llevan seis puntas, con bastidor recto en la primera y carenado curvo en la segunda. El collar cian ancho distingue escudo y las dos bandas ámbar distinguen casco en los pares BSG. La disposición de las puntas es ilustrativa. La capacidad y la salva siguen las definiciones del juego.

| Comparativa 1× | Fichas | Tienda antes | Tienda ahora |
|---|---:|---|---|
| [Autocañones](autocanones.png) | 18 | [01](pruebas/tienda01-antes.png) · [02](pruebas/tienda02-antes.png) | [01](pruebas/tienda01-ahora.png) · [02](pruebas/tienda02-ahora.png) |
| [Cargadores](cargadores.png) | 11 | [03](pruebas/tienda03-antes.png) | [03](pruebas/tienda03-ahora.png) |
| [Lanzadores](lanzadores.png) | 34 | [04](pruebas/tienda04-antes.png) · [05](pruebas/tienda05-antes.png) · [06](pruebas/tienda06-antes.png) | [04](pruebas/tienda04-ahora.png) · [05](pruebas/tienda05-ahora.png) · [06](pruebas/tienda06-ahora.png) |
| [Láseres y extracción](laseres.png) | 13 | [07](pruebas/tienda07-antes.png) | [07](pruebas/tienda07-ahora.png) |
| [Láseres mineros](mineria.png) | 2 | [08](pruebas/tienda08-antes.png) | [08](pruebas/tienda08-ahora.png) |
| [Ojivas, misil y torpedo](ojivas.png) | 12 | [09](pruebas/tienda09-antes.png) | [09](pruebas/tienda09-ahora.png) |
| [Tubos](tubos.png) | 24 | [10](pruebas/tienda10-antes.png) · [11](pruebas/tienda11-antes.png) | [10](pruebas/tienda10-ahora.png) · [11](pruebas/tienda11-ahora.png) |
| Remos y los dos equipos de guerra electrónica, conservados | 3 | [12](pruebas/tienda12-antes.png) | [12](pruebas/tienda12-ahora.png) |

## Montajes de vuelo

![Comparación de los nueve dibujos cenitales a 1× y 6×](montajes.png)

Los [dibujos nativos](piezas.py) dejan a la vista el casco entre los tubos. Los seis láseres conservan la salida 18 píxeles por delante del pivote, incluso los dobles con un solo origen físico. Los dos mineros mantienen la lente un píxel a la derecha y diez hacia delante. Las pinzas de Remos rodean la lente a ocho píxeles del centro. La [torre de extracción Undertow](../../../../data/undertow_prelude.txt#L25-L47) gira y dispara, pero carece de `hardpoint sprite` en la definición del juego. Recibe miniatura y prueba de uso. Los cañones y tubos fijos también conservan sus puertos originales.

Cada enlace muestra los mismos ángulos en ambas versiones. Cada par incluye el recorte a escala real y los acercamientos 4× de reposo, giro, activación y salida. En Remos, el haz se activa ya en el primer paso de giro y la última columna registra la recogida.

| Equipo | Colonial Halberd | Colonial Glaive | Cylon Jormung |
|---|---|---|---|
| BC Cylon Dual | [Ver](pruebas/bc_cylon_dual_laser_turret-0.png) | [Ver](pruebas/bc_cylon_dual_laser_turret-1.png) | [Ver](pruebas/bc_cylon_dual_laser_turret-2.png) |
| G2 Dual | [Ver](pruebas/g2dual_laser_turret-0.png) | [Ver](pruebas/g2dual_laser_turret-1.png) | — |
| R2 | [Ver](pruebas/r2_laser_turret-0.png) | [Ver](pruebas/r2_laser_turret-1.png) | — |
| R2 Dual | [Ver](pruebas/r2dual_laser_turret-0.png) | [Ver](pruebas/r2dual_laser_turret-1.png) | — |
| R2 Heavy | [Ver](pruebas/r2heavy_laser_turret-0.png) | [Ver](pruebas/r2heavy_laser_turret-1.png) | — |
| R4 Dual | [Ver](pruebas/r4dual_turbolaser_turret-0.png) | [Ver](pruebas/r4dual_turbolaser_turret-1.png) | — |
| Minero colonial | [Ver](pruebas/bc_col_mining_laser_turret-0.png) | [Ver](pruebas/bc_col_mining_laser_turret-1.png) | — |
| Minero cylon | [Ver](pruebas/bc_cyl_mining_laser_turret-0.png) | [Ver](pruebas/bc_cyl_mining_laser_turret-1.png) | [Ver](pruebas/bc_cyl_mining_laser_turret-2.png) |
| Extracción Undertow | [Ver](pruebas/undertow_extraction_turret-0.png) | [Ver](pruebas/undertow_extraction_turret-1.png) | — |
| Proton Turret del juego base | [Ver](pruebas/control-0.png) | [Ver](pruebas/control-1.png) | — |

Remos recogió una unidad de hierro en el paso 51 en los cinco rumbos de [BSG Colonial Ore Miner](pruebas/remos-0.png) y [BSG Prospecting Skiff](pruebas/remos-1.png).

## Pruebas y límites

El [banco gráfico](banco.cpp) utiliza [Endless Sky 0.11.4](https://github.com/endless-sky/endless-sky/tree/406661ebc4920816d02ac66e7e89e18554cfe0c8) y un perfil de pruebas aislado por versión. Debian 13, Xvfb 2048×1280×24, SDL2, OpenGL 4.5 sobre Mesa 25.0.7 llvmpipe, interfaz al 100 %, zoom 1 y filtro lineal. SDL avisó que no podía ajustar la sincronización vertical. Se midieron pasos de simulación. Las capturas proceden de `glReadPixels`. La tienda temporal muestra los 117 artículos por grupos con una Halberd a 1880×1110 y una selección por pantalla. Los recortes de vuelo proceden de una ventana de 1320×800.

- **[540 casos por versión](pruebas/casos.csv)** con semilla 42 y ángulos de 0°, 90°, 180°, 270° y 45°. Coincidieron todas las trazas de los 94 equipos utilizables y el control Proton Turret. Los 420 ensayos fijos se reparten entre Minerva (410), Rhino (5) y Marauder (5). Los 120 de torreta corresponden a Halberd (50), Glaive (50), Jormung (10) y las dos naves de Remos (10).
- **Primer uso.** En 530 casos con proyectil, el error medido en la boca fue cero. Las 290 pruebas con munición consumieron una unidad por caso. El tractor recuperó diez muestras en diez ensayos. La deriva del pivote se mantuvo por debajo de 0,001 unidades. En el CSV, 10000 indica que el puerto carece de otra torreta vecina. El paso de uso se cuenta desde la colocación del objetivo y el paso final incluye el de reposo.
- **Espacio libre.** El radio máximo hasta la esquina del píxel con alfa ≥128 más lejano es 9,055 unidades. Dos copias caben incluso en la menor separación probada, 20,751 en Halberd, frente a 23,071 en Glaive y 73,845 en Jormung. Los 100 recortes en reposo de los nueve montajes cambiaron dentro de un cuadrado central de 24×24. Los 20 de Undertow y Proton permanecieron idénticos.
- **Integración.** El AppImage oficial 0.11.4.0 analizó los recursos sin errores. Los listados de armas (385 líneas) y naves (1148 líneas) coincidieron byte a byte. El validador cotejó 738 PNG, 118 archivos de datos y 41 contornos distintos. Dos regeneraciones coincidieron con la propuesta y entre sí. El cambio conserva los datos, sonidos, proyectiles y efectos.
- **Límites.** Se comprobó el primer uso y la recogida de Remos. Quedan fuera la campaña manual, las salvas completas de cada arma fija, una pantalla HiDPI física, una GPU dedicada y la evaluación humana a ciegas. La [extracción continua con Honey Badger](../PRUEBAS.md) pertenece al piloto anterior.

## Fuentes y reproducción

El [taller de Blender](modelos.py) usa la [iluminación del piloto](../estudio.py) y los materiales, carcasas y perfiles de las series anteriores. Editar `profiles` para los cañones, `systems` para las lanzaderas y `municion` para cambiar los tamaños de ojiva. El encuadre ortográfico reserva espacio para los rótulos. Blender 4.3.2, Cycles en CPU, 18 muestras, tres rebotes y [114 maestros RGBA de 432×432](maestros/). Cada maestro se reduce a 360×360 y de ahí a 180×180. Para un montaje nuevo, comprobar el desplazamiento en el [manifiesto](../../recursos.json), dibujar hacia arriba y ensayar en ambos cascos. Véanse la [guía de diseño](../README.md#guía-para-el-siguiente-artista) y las [referencias de escala y autoría](../REFERENCIAS.md).

Las 237 texturas modificadas son 228 archivos de `images/outfit/cyrannus_arsenal/<clave>{,@2x}.png` y nueve de `images/hardpoint/cyrannus/<clave>.png`. Las claves de tienda figuran en la tercera columna de [catalogo.tsv](catalogo.tsv), salvo el último grupo conservado. El [exportador](../exportar.py) imprime las 123 rutas activas sin sufijos. [cenital.py](../cenital.py) también atiende la regeneración general. [compilar.sh](../compilar.sh) permite indicar el archivo del banco en el cuarto argumento y conserva el anterior por defecto.

Desde la raíz del complemento, usar las [dependencias del protocolo común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento) y rutas absolutas para `ES` (fuente 0.11.4), `APP` (AppImage extraído) y `TMP` (carpeta vacía fuera del complemento). Los maestros incluidos permiten omitir Blender y evitan las variaciones de Cycles entre plataformas.

```bash
set -eu
D=docs/arsenal_propio
T=$D/torretas
S=$T/septima
export PYTHONDONTWRITEBYTECODE=1
git worktree add --detach "$TMP/serie6" 13b20241e2eb26c846b02cb6756f38549295f655
git worktree add --detach "$TMP/historico" d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef
# Opcional para reeditar las escenas. Tras -- se admiten grupos o claves.
# blender -b -t 4 --python-exit-code 1 -P "$S/modelos.py" -- laseres mineria
python "$T/exportar.py" --septima
python "$S/lamina.py" "$TMP/serie6"
python "$D/validar.py" --base "$TMP/historico" --juego "$ES"
bash "$T/compilar.sh" "$ES" "$TMP/banco" "$APP" "$S/banco.cpp"
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export TORRETAS_TSV="$PWD/$S/catalogo.tsv"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
    "$TMP/banco" "$ES" "$TMP/serie6" "$TMP/previo"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
    "$TMP/banco" "$ES" "$PWD" "$TMP/actual"
python "$S/evidencia.py" "$TMP/previo" "$TMP/actual"
```

Para las dos regeneraciones y los listados oficiales, repetir los bloques de `preparar.py` y `listar` del [protocolo común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento) con `"$TMP/serie6"` como versión anterior.
