# Cinco lanzamisiles de escolta y asedio

![Shield, Hull, montajes cenitales y miniaturas anteriores](muestra.png)

[Prueba sin nombres en gris](gris.png) · [Tienda en Endless Sky](pruebas/despues-Trebuchet-Shield.png) · [Vuelo en Aesir](pruebas/Aesir-giros.png) · [Fuentes 3D](modelos.py) · [Dibujos cenitales](../cenital.py)

La quinta serie parte de [ad17cc5, PR #34](https://github.com/adier15x/Battlestar-Cyrannus/pull/34), rama `arte/torretas-cuarta-serie`. La rama `arte/torretas-quinta-serie` completa el grupo mediano con Medium Support e incorpora las cuatro baterías pesadas del [arsenal de misiles](../../../../data/bsgo_missile_arsenal.txt). Los cuatro modelos XL quedan fuera de esta serie.

## Lectura en tienda

La lámina superior es una composición de texturas. El dibujo anterior de [arte.py](../../arte.py) concentraba la luz en la plataforma circular y la abertura central. Al reducirlo, las tres versiones Cylon se parecían entre sí. En esta serie se ven las ojivas por delante del soporte. Las dos Heavy Missile se distinguen por la disposición de los contenedores, incluso en gris. Shield lleva una banda celeste y Hull dos ámbar. La cantidad de puntas visibles en la ilustración es fija y no representa la capacidad ni el tamaño de una salva.

Las celdas de la tabla enlazan con capturas del motor. Los nombres completos están en el [catálogo de prueba](catalogo.tsv).

| Batería | Perfil | Shield | Hull |
|---|---|---|---|
| Colonial Heavy Missile | Contenedores octogonales paralelos, bandas rojas y sensor entre las ojivas. | [Antes](pruebas/antes-Colonial-H-Shield.png) · [Ahora](pruebas/despues-Colonial-H-Shield.png) | [Antes](pruebas/antes-Colonial-H-Hull.png) · [Ahora](pruebas/despues-Colonial-H-Hull.png) |
| Colonial Trebuchet | Misil largo de asedio con aletas rojas de cola y dos brazos de elevación. | [Antes](pruebas/antes-Trebuchet-Shield.png) · [Ahora](pruebas/despues-Trebuchet-Shield.png) | [Antes](pruebas/antes-Trebuchet-Hull.png) · [Ahora](pruebas/despues-Trebuchet-Hull.png) |
| Cylon Medium Support | Tres dardos en escalón sobre un ala curva de cromo. | [Antes](pruebas/antes-Support-Shield.png) · [Ahora](pruebas/despues-Support-Shield.png) | [Antes](pruebas/antes-Support-Hull.png) · [Ahora](pruebas/despues-Support-Hull.png) |
| Cylon Heavy Missile | Dos ojivas oscuras superpuestas y una coraza alta con ranuras rojas. | [Antes](pruebas/antes-Cylon-H-Shield.png) · [Ahora](pruebas/despues-Cylon-H-Shield.png) | [Antes](pruebas/antes-Cylon-H-Hull.png) · [Ahora](pruebas/despues-Cylon-H-Hull.png) |
| Cylon Eviscerator | Punta de lanza entre costillas de acero y dos hojas curvadas hacia atrás. | [Antes](pruebas/antes-Eviscerator-Shield.png) · [Ahora](pruebas/despues-Eviscerator-Shield.png) | [Antes](pruebas/antes-Eviscerator-Hull.png) · [Ahora](pruebas/despues-Eviscerator-Hull.png) |

**Guía de modelado.** [Blender 4.3.2 y Cycles](modelos.py) generan diez maestros transparentes de 540×540 a 64 muestras en CPU. Se reutilizan la [luz y la plataforma](../estudio.py), los materiales y las [piezas de la serie anterior](../cuarta/modelos.py). Para exponer la separación de los tubos pesados se mira desde el cuarto delantero y se gira la cámara sobre su eje óptico. Conviene comprobar la cuadrícula real antes de fijar el encuadre. En la primera prueba la punta roja de Trebuchet se superponía al rótulo. Al reducir la ocupación del eje mayor al 81,7 % y bajar la proyección, el margen superior pasó de 44 a 84 píxeles en el maestro.

## Lectura en vuelo

El juego sigue cargando un montaje de 15×15 por chasis, compartido por Shield y Hull. El pivote y el origen de disparo coinciden en (7,5 px, 7,5 px), en el centro del píxel de índices (7, 7). El desplazamiento sigue en cero. Para preservar la dirección a escala pequeña, [cenital.py](../cenital.py) dibuja las puntas, las aletas y los espacios entre ellas directamente a resolución nativa. La vista superior de la pesada Cylon muestra el misil superior y las bandas transversales.

[Medición](../medir.py) con alfa ≥128. El contraste es la diferencia absoluta media de luminosidad de la textura sobre el casco en su puerto inicial, de 0 a 255, antes del filtro del motor. Aumenta en las diez combinaciones. El radio en unidades de juego alcanza la esquina más alejada de la silueta a zoom 1.

| Modelo | Silueta anterior → actual | Aesir | Vanir | Radio |
|---|---|---|---|---|
| Heavy Missile colonial | 15×13 → 15×15 | 87,8 → 97,4 | 53,9 → 100,5 | 4,65 |
| Trebuchet | 13×15 → 15×15 | 90,6 → 101,7 | 56,4 → 109,1 | 4,96 |
| Medium Support | 11×9 → 15×14 | 88,9 → 117,3 | 52,8 → 100,7 | 4,96 |
| Heavy Missile Cylon | 11×15 → 15×14 | 86,5 → 118,6 | 55,6 → 100,9 | 4,96 |
| Eviscerator | 14×11 → 15×15 | 87,7 → 107,8 | 48,1 → 108,8 | 5,30 |

## Pruebas en Endless Sky 0.11.4

El [banco gráfico](../banco.cpp) usa el [motor 406661eb](https://github.com/endless-sky/endless-sky/tree/406661ebc4920816d02ac66e7e89e18554cfe0c8) en Debian 13 con SDL2, Xvfb 2048×1280×24 y Mesa 25.0.7 llvmpipe. Ambas versiones se capturaron con `glReadPixels` a 1320×800, interfaz 100 %, zoom 1 y filtrado lineal. SDL avisó de que no pudo ajustar la sincronización vertical. Se comparan pasos de simulación. En tienda se seleccionó Aesir y se ofrecieron los diez equipos en un mercado temporal. En vuelo se aisló un arma compatible por caso.

| Casco | Equipo y controles | Casos por versión | Capturas a 1× y 6× |
|---|---|---:|---|
| Colonial Halberd | Medium Support y Proton Turret | 15 | [Reposo](pruebas/Halberd.png) · [Giros](pruebas/Halberd-giros.png) |
| Colonial Glaive | Medium Support y Proton Turret | 15 | [Reposo](pruebas/Glaive.png) · [Giros](pruebas/Glaive-giros.png) |
| Colonial Aesir | Diez variantes y Proton Turret | 55 | [Reposo](pruebas/Aesir.png) · [Giros](pruebas/Aesir-giros.png) |
| Colonial Vanir | Diez variantes y Proton Turret | 55 | [Reposo](pruebas/Vanir.png) · [Giros](pruebas/Vanir-giros.png) |
| Cylon Jormung | Seis variantes Cylon | 30 | [Reposo](pruebas/Jormung.png) · [Giros](pruebas/Jormung-giros.png) |

Halberd y Glaive admiten la batería mediana. Para las pesadas se seleccionaron puertos con capacidad pesada en los [datos de flota](../../../../data/flotas_bsgo.txt). En un ensayo preliminar con Colonial Gungnir, el primer puerto (0,1214, −258,9905) caía en una zona transparente de la nave en ambas versiones. Se mantuvo la nave intacta y se repitió la comparación en Vanir. La tabla solo cuenta el ensayo definitivo.

**[Registro de vuelo](pruebas/vuelo.csv).** Se compararon 170 casos por versión a 0°, 90°, 180°, 270° y 45°. Las cuatro fases corresponden a reposo, giro de al menos 10° sin un nuevo proyectil, disparo y paso siguiente. Los registros coinciden entre versiones. El centro varió menos de 0,001 unidades y el error de origen registrado fue cero. Las veinte capturas de control por fase con Proton Turret se conservan solo en local. El filtrado también atenúa sus detalles pequeños. Véanse las [pruebas de escala y filtrado](../PRUEBAS.md#por-qué-la-captura-pierde-detalle).

**[Comprobación de cargas](pruebas/cargas.csv).** Por versión se dispararon 50 ojivas medianas y 100 pesadas, la mitad de cada grupo Shield y la otra mitad Hull. Se comprobó la capacidad y el inventario pasó de una unidad a cero. El misil puede ocultar el montaje al salir. El ensayo cubre la salida y el consumo de munición, sin evaluar la precisión terminal.

**Separación.** La menor distancia al centro del puerto vecino fue de 17,4757 unidades en Vanir. Incluso con dos Eviscerator queda un margen de unas 6,87 unidades al descontar los dos radios. Esta cota excluye los proyectiles y equipos externos a la serie.

**Integración.** El AppImage oficial 0.11.4.0 cargó los dos árboles sin errores de análisis y reprodujo los mismos listados de armas y naves (385 y 1 148 líneas). El validador comprobó 738 PNG, 118 archivos originales de datos, 23 efectos y 41 contornos distintos. Dos regeneraciones generales desde los maestros reprodujeron las imágenes, los datos y los inventarios. Con el nuevo lector se reprodujeron también los 60 archivos de evidencia de la serie 04.

**Pendiente.** La legibilidad en gris requiere una evaluación humana. No se ensayaron una pantalla HiDPI física, una GPU dedicada ni una campaña manual. La prueba usa perfiles temporales.

## Rutas y reproducción

Se actualizan 25 PNG de juego. Cada nombre de la lista lleva un montaje en `images/hardpoint/cyrannus/<nombre>.png` y cuatro miniaturas en `images/outfit/cyrannus_arsenal/<nombre>_{shield,hull}{,@2x}.png` de 180 y 360 píxeles. El [manifiesto](../../recursos.json) conserva las rutas y variantes originales. Los datos, el balance, las misiones, los proyectiles, los efectos y el audio permanecen intactos.

- `colonial_heavy_missile_battery`
- `colonial_trebuchet_battery`
- `cylon_medium_support_battery`
- `cylon_heavy_missile_battery`
- `cylon_eviscerator_battery`

Desde la raíz del complemento, preparar las [dependencias del protocolo común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento). Usar rutas absolutas para `TMP` (carpeta de trabajo vacía fuera del complemento), `ES` (fuentes de Endless Sky v0.11.4) y `APP` (AppImage extraído). Los maestros incluidos permiten repetir la exportación sin depender de las diferencias de renderizado de Cycles entre equipos.

```bash
D=docs/arsenal_propio
T=$D/torretas
S=$T/quinta
export PYTHONDONTWRITEBYTECODE=1
git worktree add --detach "$TMP/serie4" ad17cc55b0a4b1c86a8b558e958bca271134f457
git worktree add --detach "$TMP/historico" d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef
# Para reeditar los diez maestros
# blender -b -t 4 --python-exit-code 1 -P "$S/modelos.py"
python "$T/exportar.py" --quinta
python "$S/lamina.py" "$TMP/serie4"
python "$T/medir.py" --quinta "$TMP/serie4" "$PWD"
python "$D/validar.py" --base "$TMP/historico" --juego "$ES"
bash "$T/compilar.sh" "$ES" "$TMP/banco" "$APP"
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export TORRETAS_TSV="$PWD/$S/catalogo.tsv"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$TMP/serie4" "$TMP/antes5"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$PWD" "$TMP/despues5"
python "$T/evidencia.py" --quinta "$TMP/antes5" "$TMP/despues5"
unset TORRETAS_TSV
```

Para la regeneración completa y los listados, seguir los bloques de `preparar.py` y `listar` del protocolo común usando `"$TMP/serie4"` como versión anterior. Para ampliar la serie, consultar la [guía de diseño](../README.md#guía-para-el-siguiente-artista) y las [referencias de proporción y autoría](../REFERENCIAS.md).
