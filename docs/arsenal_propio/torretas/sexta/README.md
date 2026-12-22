# Lanzamisiles XL de Cyrannus

![Cuatro baterías XL con sus variantes, vistas de vuelo y diseños anteriores](muestra.png)

[Las 12 baterías de misiles](arsenal.png) · [Sin nombres y en gris](gris.png) · [Tienda en el motor](pruebas/despues-Saturation-Shield.png) · [Modelos 3D](modelos.py) · [Vistas cenitales](../cenital.py)

La rama `arte/torretas-sexta-serie` parte de [47eb7f9 de la PR #35](https://github.com/adier15x/Battlestar-Cyrannus/pull/35), rama `arte/torretas-quinta-serie`. Los cuatro modelos XL completan los doce chasis con montaje giratorio de misiles del [manifiesto](../../recursos.json). Sus 24 variantes de tienda se distribuyen entre las series [04](../cuarta/README.md), [05](../quinta/README.md) y 06. Los tubos fijos y lanzadores de proa mantienen su arte.

## Qué distingue a cada batería

Las ilustraciones anteriores de [arte.py](../../arte.py) daban más espacio al plato de giro que a los misiles. Al reducirlas, los pozos centrales de las dos Cylon se parecían mucho. En las nuevas miniaturas, la posición y el número de ojivas anticipan la salva definida en los [datos de armas](../../../../data/bsgo_missile_arsenal.txt). La banda celeste identifica Shield y las dos ámbar indican Hull. Las ojivas son parte del dibujo de tienda. La cantidad de munición disponible se consulta en el inventario.

Las láminas superiores se componen con las texturas exportadas. Los enlaces de la tabla corresponden a capturas completas del motor, con la batería seleccionada y las otras siete variantes visibles.

| Modelo | Perfil y salva | Shield | Hull |
|---|---|---|---|
| Colonial HD-X40(M) Deluge | Tres misiles en triángulo, con contenedores hexagonales y anillos rojos. | [Antes](pruebas/antes-Deluge-Shield.png) · [Ahora](pruebas/despues-Deluge-Shield.png) | [Antes](pruebas/antes-Deluge-Hull.png) · [Ahora](pruebas/despues-Deluge-Hull.png) |
| Colonial Pegasus | Dos misiles de precisión con puntas de metal y estabilizadores abiertos junto al puente de puntería. | [Antes](pruebas/antes-Pegasus-Shield.png) · [Ahora](pruebas/despues-Pegasus-Shield.png) | [Antes](pruebas/antes-Pegasus-Hull.png) · [Ahora](pruebas/despues-Pegasus-Hull.png) |
| Cylon Saturation XL | Cuatro ojivas oscuras en rombo alrededor de una lente roja. | [Antes](pruebas/antes-Saturation-Shield.png) · [Ahora](pruebas/despues-Saturation-Shield.png) | [Antes](pruebas/antes-Saturation-Hull.png) · [Ahora](pruebas/despues-Saturation-Hull.png) |
| Cylon Basestar | Dos torpedos largos entre arcos de cromo con una cresta roja central. | [Antes](pruebas/antes-Basestar-Shield.png) · [Ahora](pruebas/despues-Basestar-Shield.png) | [Antes](pruebas/antes-Basestar-Hull.png) · [Ahora](pruebas/despues-Basestar-Hull.png) |

**Modelado.** [modelos.py](modelos.py) usa Blender 4.3.2 con Cycles en CPU a 64 muestras. La [iluminación y la plataforma](../estudio.py), las [carcasas](../cuarta/modelos.py) y los [perfiles de las ojivas](../quinta/modelos.py) permiten mantener materiales y escala coherentes. La cámara oblicua frontal descubre el número de misiles en Deluge y Saturation. La posición de las aletas y el puente de Pegasus distinguen su perfil del de Thunderbolt. Se deja libre el 14 % superior para el rótulo de tienda. Los ocho maestros RGBA de 540×540 están junto al script.

## En vuelo

Cada pareja comparte un dibujo cenital de 15×15. [cenital.py](../cenital.py) dibuja las medias siluetas a resolución nativa y las refleja sobre la columna central. Se mantienen el pivote en (7,5 px, 7,5 px) y el desplazamiento de disparo cero. En esta vista se simplifican las aletas y los cuerpos superpuestos. La dirección se reconoce por las puntas delanteras, los huecos entre raíles y las colas.

[Medición de texturas](../medir.py) con alfa ≥128. El contraste es la diferencia media absoluta de luminosidad sobre el casco en el primer puerto, en una escala de 0 a 255 antes del filtrado. Aumentó en los ocho pares. El radio se mide hasta la esquina más alejada a zoom 1, en unidades de juego.

| Modelo | Silueta anterior → actual | Battlestar | Minerva | Radio |
|---|---|---|---|---|
| Deluge | 15×15 → 15×15 | 58,4 → 101,4 | 38,3 → 76,0 | 4,37 |
| Pegasus | 11×15 → 15×15 | 55,9 → 104,3 | 39,8 → 85,5 | 5,30 |
| Saturation XL | 15×13 → 15×15 | 57,2 → 95,4 | 44,9 → 79,7 | 4,37 |
| Basestar | 13×14 → 15×15 | 55,8 → 102,7 | 44,0 → 87,9 | 4,60 |

## Pruebas en Endless Sky 0.11.4

El [banco gráfico](../banco.cpp) se enlazó con el [motor 406661eb](https://github.com/endless-sky/endless-sky/tree/406661ebc4920816d02ac66e7e89e18554cfe0c8). Debian 13, Xvfb 2048×1280×24, SDL2 y Mesa 25.0.7 llvmpipe. Se capturó el framebuffer con `glReadPixels` a 1320×800, interfaz al 100 %, zoom 1 y filtro lineal. SDL avisó que no podía ajustar la sincronización vertical. El registro usa pasos de simulación. La tienda temporal empleó Colonial Battlestar y el [catálogo de ocho variantes](catalogo.tsv).

Se eligieron puertos compatibles con munición XL en un casco colonial claro, otro oscuro y una nave Cylon. En cada versión se aisló el arma en el mismo puerto y se repitió el ensayo a 0°, 90°, 180°, 270° y 45°. Los dos cascos coloniales probaron las ocho variantes y Proton Turret. La nave Cylon probó las cuatro variantes Cylon. Las capturas de Proton quedaron en local.

| Casco | Casos por versión | Distancia al vecino | Capturas a escala real y 6× |
|---|---:|---:|---|
| [Colonial Battlestar](../../../../data/colonial_bsg_agffa.txt) | 45 | 34,9522 | [Reposo](pruebas/Battlestar.png) · [Giro y disparo](pruebas/Battlestar-giros.png) |
| [Colonial Minerva](../../../../data/deadlock_second_wave.txt) | 45 | 49,4530 | [Reposo](pruebas/Minerva.png) · [Giro y disparo](pruebas/Minerva-giros.png) |
| [Cylon Basestar](../../../../data/frente_colonial_cylon.txt) | 20 | 99,1360 | [Reposo](pruebas/Basestar.png) · [Giro y disparo](pruebas/Basestar-giros.png) |

**[110 casos por versión](pruebas/vuelo.csv).** Las hojas muestran reposo, giro de al menos 10° sin disparo nuevo, primer disparo y paso siguiente. Los centros variaron menos de 0,001 unidades. Incluso dos Pegasus en el par más próximo dejan unas 24,35 unidades libres entre siluetas. Esta cota excluye proyectiles y equipos ajenos a la serie. La reducción del motor limita el detalle fino tanto en los lanzadores como en el control. Véase el [análisis de escala y filtrado](../PRUEBAS.md#por-qué-la-captura-pierde-detalle).

**[100 salvas](pruebas/cargas.csv) y [280 misiles por versión](pruebas/salvas.csv).** Se cargó exactamente una salva por caso XL. El blanco se situó a 520 unidades para observar la salva completa. Se verificó el origen de cada misil y el inventario inmediatamente después de cada salida. Los registros de ambas versiones coincidieron. El error de origen registrado fue cero y cada misil consumió una ojiva de la variante seleccionada, 140 Shield y 140 Hull por versión.

| Modelo | Salvas | Pasos de salida | Misiles |
|---|---:|---|---:|
| Deluge | 20 | 16, 28, 40 | 60 |
| Pegasus | 20 | 16, 28 | 40 |
| Saturation XL | 30 | 16, 28, 40, 52 | 120 |
| Basestar | 30 | 16, 28 | 60 |

**Integración.** El AppImage oficial 0.11.4.0 completó el análisis de los recursos sin errores en perfiles separados. Los listados de armas (385 líneas) y naves (1 148 líneas) coincidieron byte a byte. El validador comprobó 738 PNG, 118 archivos originales de datos, 23 efectos y 41 siluetas únicas. Dos regeneraciones completas reprodujeron las mismas imágenes, datos, fuentes e inventarios. El lector actualizado también reprodujo los 32 archivos de evidencia de la quinta serie.

**Pendiente.** La revisión humana de las miniaturas sin nombres, el uso de una pantalla HiDPI física y una GPU dedicada, y la campaña manual quedan fuera de estas pruebas automáticas. El ensayo mide el lanzamiento, la cadencia y el consumo de munición. No se midió la precisión terminal.

## Rutas y reproducción

Los 20 PNG de juego se distribuyen entre `images/hardpoint/cyrannus/<nombre>.png` y `images/outfit/cyrannus_arsenal/<nombre>_{shield,hull}{,@2x}.png`. Cada nombre tiene una textura de vuelo y dos variantes de tienda en 180×180 y 360×360. Se mantienen los identificadores, atributos, munición, proyectiles, sonidos, efectos, misiones y disponibilidad.

- `colonial_hd_x40_m_deluge_battery`
- `colonial_pegasus_battery`
- `cylon_saturation_xl_battery`
- `cylon_basestar_battery`

Desde la raíz del complemento, preparar las [dependencias del protocolo común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento). Usar rutas absolutas para `TMP` (carpeta de trabajo vacía fuera del complemento), `ES` (fuentes de Endless Sky v0.11.4) y `APP` (AppImage extraído). Los maestros incluidos permiten repetir la exportación sin depender de las diferencias de renderizado de Cycles entre equipos.

```bash
D=docs/arsenal_propio
T=$D/torretas
S=$T/sexta
export PYTHONDONTWRITEBYTECODE=1
git worktree add --detach "$TMP/serie5" 47eb7f994b490dff698693765d3b0a7983e968f1
git worktree add --detach "$TMP/historico" d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef
# Para reeditar los ocho maestros
# blender -b -t 4 --python-exit-code 1 -P "$S/modelos.py"
python "$T/exportar.py" --sexta
python "$S/lamina.py" "$TMP/serie5"
python "$T/medir.py" --sexta "$TMP/serie5" "$PWD"
python "$D/validar.py" --base "$TMP/historico" --juego "$ES"
bash "$T/compilar.sh" "$ES" "$TMP/banco" "$APP"
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export TORRETAS_TSV="$PWD/$S/catalogo.tsv"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$TMP/serie5" "$TMP/antes6"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$PWD" "$TMP/despues6"
python "$T/evidencia.py" --sexta "$TMP/antes6" "$TMP/despues6"
unset TORRETAS_TSV
```

Para la regeneración completa y los listados, seguir los bloques de `preparar.py` y `listar` del protocolo común usando `"$TMP/serie5"` como versión anterior. Para ampliar la serie, consultar la [guía de diseño](../README.md#guía-para-el-siguiente-artista) y las [referencias de proporción y autoría](../REFERENCIAS.md).
