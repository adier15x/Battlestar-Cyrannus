# Hurricane, Eagle, Slicer, Blitzer y Mole

![Comparación de los cinco modelos de tienda y sus vistas cenitales](muestra.png)

La lámina muestra texturas. Para revisar las formas, abre la [fila sin nombres en escala de grises](gris.png). Para comprobar la dirección de disparo sobre un casco oscuro, abre los [giros sobre la Glaive](pruebas/Glaive-giros.png). Los enlaces de la tabla llevan a capturas completas de la tienda en el motor.

## Cómo distinguir las cinco torretas

La rama `arte/torretas-tercera-serie` parte de [b2f7a9b de la PR #32](https://github.com/adier15x/Battlestar-Cyrannus/pull/32), rama `arte/torretas-segunda-serie`. Elegí dos baterías de largo alcance, dos de alcance medio y una herramienta de minería colonial. En los archivos de datos, los modelos estándar de Hurricane, Eagle, Slicer y Blitzer aparecen en 26, 47, 28 y 20 entradas `turret`. Blitzer-P aparece en otras cinco. Mole tiene un montaje de fábrica.

| Modelo | Lectura a tamaño de tienda | Estándar | Versión -P |
|---|---|---|---|
| Hurricane | Tambores laterales y seis tubos agrupados. Los aros definen el conjunto giratorio. | [Antes](pruebas/antes-Hurricane.png) · [Ahora](pruebas/despues-Hurricane.png) | [Antes](pruebas/antes-Hurricane-P.png) · [Ahora](pruebas/despues-Hurricane-P.png) |
| Eagle | La culata se abre en dos alas con doble franja roja. Un freno rectangular remata el cañón largo. | [Antes](pruebas/antes-Eagle.png) · [Ahora](pruebas/despues-Eagle.png) | [Antes](pruebas/antes-Eagle-P.png) · [Ahora](pruebas/despues-Eagle-P.png) |
| Slicer | Dos filos largos y curvos dejan libre el eje del tubo. La luz roja sigue la junta interior. | [Antes](pruebas/antes-Slicer.png) · [Ahora](pruebas/despues-Slicer.png) | [Antes](pruebas/antes-Slicer-P.png) · [Ahora](pruebas/despues-Slicer-P.png) |
| Blitzer | Tres escamas por costado, dos cámaras rojas y una boca gruesa. Reduje la emisión para conservar el reflejo metálico de las abrazaderas. | [Antes](pruebas/antes-Blitzer.png) · [Ahora](pruebas/despues-Blitzer.png) | [Antes](pruebas/antes-Blitzer-P.png) · [Ahora](pruebas/despues-Blitzer-P.png) |
| Mole | Las barras de acero enlazan la cuna amarilla con el cabezal de percusión. Los anillos de bronce dejan visible la parte móvil. | [Antes](pruebas/antes-Mole.png) · [Ahora](pruebas/despues-Mole.png) | Sin variante |

En la tienda anterior, `fit_store` creaba el relieve a partir de la vista plana. El borde continuo cerraba la silueta de las cinco armas. En Blitzer había además un pequeño fragmento aislado debajo del aro. Las guías planas de las cuatro -P atravesaban los paneles. Ahora el plato queda bajo la recámara y las variantes añaden guías con soportes tridimensionales. Los seis tubos de Hurricane son una decisión visual. El arma conserva su único origen de disparo.

## Vista cenital y contraste

La [investigación inicial](../REFERENCIAS.md) explica el problema de proporciones y el [protocolo](../PRUEBAS.md#por-qué-la-captura-pierde-detalle) sigue el recorrido de cada textura hasta la pantalla. En estas cinco armas la antigua recomposición por franjas de `fit_ballistic` dejaba entre cinco y siete filas antes de los hombros. Redibujé la planta directamente en coordenadas del PNG. Los seis tubos de Hurricane se resumen en dos reflejos y una abrazadera. En Eagle y Slicer se retrasa el cuerpo. En Blitzer se refuerza el ancho del tubo y en Mole se abren las guías claras alrededor del eje.

| Equipo | Silueta antes → ahora | Filas libres | Ancho mediano | Contraste Halberd | Contraste Glaive | Radio final |
|---|---|---|---|---|---|---|
| Hurricane | 18×22 → 20×21 | 6 → 8 | 3,5 → 6 | 57,4 → 87,0 | 38,9 → 85,5 | 7,63 |
| Eagle | 22×27 → 24×24 | 7 → 11 | 4 → 6 | 61,1 → 89,3 | 51,1 → 88,0 | 8,90 |
| Slicer | 16×22 → 18×24 | 5 → 9 | 4 → 4 | 60,5 → 90,4 | 44,9 → 93,2 | 8,06 |
| Blitzer | 22×22 → 24×24 | 7 → 7 | 4 → 6 | 59,3 → 79,5 | 48,2 → 84,7 | 8,06 |
| Mole | 18×18 → 20×21 | 6 → 9 | 2 → 6 | 49,9 → 94,9 | 29,2 → 90,2 | 7,50 |

[medir.py](../medir.py) usa píxeles de textura con alfa ≥128. Cuenta desde la primera fila visible hasta justo antes de ocupar el 60 % del ancho máximo y mide la mediana del número de píxeles ocupados en ese tramo. El contraste es la diferencia absoluta media de luminosidad (0–255) al superponer el PNG a cada casco. Esta medición precede al filtrado de pantalla. El radio, en unidades de juego, alcanza la esquina visible más alejada del pivote.

Los cinco lienzos siguen midiendo 26×58. Arriba queda la boca (13, 21), ocho píxeles por delante del pivote (13, 29). A media escala y zoom 1 la diferencia equivale al `hardpoint offset` de 4 unidades de los nueve equipos. Cada pareja conserva el montaje compartido y su proyectil original.

## Resultados en Endless Sky 0.11.4

El [banco](../banco.cpp) enlaza el código de [v0.11.4](https://github.com/endless-sky/endless-sky/tree/406661ebc4920816d02ac66e7e89e18554cfe0c8) con una entrada de prueba. Las capturas se leen con `glReadPixels` en Debian 13, SDL2, Xvfb 1440×900×24, Mesa 25.0.7 y llvmpipe. Ventana de 1320×800, interfaz al 100 %, zoom de vuelo 1 y filtro lineal. SDL no pudo ajustar la sincronización vertical. Se registró cada fase por paso de simulación.

La tienda de prueba muestra los nueve artículos y la Halberd de fábrica. En vuelo se aísla un único equipo compatible en cada nave. Las láminas usan recortes del motor sin HUD a escala real y ampliaciones 6× por vecino más próximo. Los ángulos de partida son 0°, 90°, 180°, 270° y 45°. Se comprueban reposo, giro de al menos 10° sin proyectil nuevo, disparo y paso siguiente.

| Casco y puerto en los datos de la nave | Casos por versión | Imágenes |
|---|---:|---|
| Colonial Halberd, clara con rojo (−28,0813, −32,8833) | 50 | [Comparación](pruebas/Halberd.png) · [Cinco rumbos](pruebas/Halberd-giros.png) |
| Colonial Glaive, oscura con amarillo (0, −12,65985) | 50 | [Comparación](pruebas/Glaive.png) · [Cinco rumbos](pruebas/Glaive-giros.png) |
| Cylon Jormung (0, −249,1) | 25 | [Comparación](pruebas/Jormung.png) · [Cinco rumbos](pruebas/Jormung-giros.png) |

**[Registro de vuelo](pruebas/vuelo.csv).** Cada casco colonial recibió los nueve equipos y la Proton Turret de referencia. Las imágenes de la Proton se reservaron para el análisis local. La Jormung probó Slicer, Blitzer, sus -P y la Mole como herramienta compatible. Los 125 casos dieron trazas idénticas antes y después. El desplazamiento del pivote fue inferior a 0,001 unidades y el error medido de origen del proyectil fue cero en todos los casos.

El puerto más próximo queda a 20,7509 unidades en Halberd, 23,0712 en Glaive y 73,845 en Jormung. Dos copias del mayor radio de la serie, el de Eagle, dejan unas 2,95 unidades de separación en el peor de esos pares. Es una cota geométrica para estos cinco diseños. Excluye fogonazos y otros equipos.

**[Extracción de hierro con Mole](pruebas/hierro.webp)** · [156 pasos de simulación](pruebas/mina.csv). Semilla 42, veta de hierro a 190 unidades de la Halberd. Nueve impactos desde el paso 8 hasta el 104, separados por doce pasos. En el 105 aparecen tres bultos con quince unidades. En el 156 quedan diez fuera y cinco en la bodega. Los balances coinciden en ambas versiones. La secuencia WebP sin pérdidas conserva un fotograma por paso a 20 fps, un tercio de la velocidad nominal.

**Validación.** El primer control detectó que el antialias aclaraba demasiado la abertura de la Eagle. Oscurecí el centro de la boca en Eagle y Hurricane y repetí el ensayo. El validador sin modificaciones comprobó 738 PNG, 118 archivos originales de datos, 23 efectos y 41 contornos de montaje. El AppImage oficial de 0.11.4.0 cargó ambos perfiles con `--parse-assets`. Coincidieron byte por byte los listados de armas (385 líneas) y naves (1 148). Dos regeneraciones completas reprodujeron las imágenes, datos, fuentes e inventarios sin diferencias.

**Pendiente.** Reconocimiento humano sin etiquetas, monitor HiDPI físico, GPU dedicada y campaña manual en el ejecutable de distribución. Las capturas pertenecen al banco gráfico de la versión indicada. Se usaron perfiles temporales y se conservaron las partidas personales.

## Fuentes, rutas y reproducción

- [Catálogo](catalogo.tsv) y [datos balísticos](../../../../data/bsgo_ballistic_arsenal.txt) en las líneas 625, 656, 751, 973, 1004, 1258, 1289, 1480 y 1511. Los archivos usan el ID en minúsculas, con guiones y espacios convertidos en guiones bajos.
- `images/outfit/cyrannus_arsenal/` contiene las nueve miniaturas de 180×180 y sus versiones `@2x` de 360×360. `images/hardpoint/cyrannus/` contiene los cinco montajes estándar a 1×. Los cambios de arte del juego se limitan a estos 23 PNG. Los datos, sonidos y efectos permanecen intactos.
- [modelos.py](modelos.py) define las piezas en Blender 4.3.2 con Cycles, CPU y 64 muestras. Usa [cámara, luces y soporte](../estudio.py) y [materiales y piezas comunes](../segunda/modelos.py). Los nueve maestros transparentes de 540×540 están junto al script. [cenital.py](../cenital.py) dibuja la planta por separado. [preparar.py](../../preparar.py) ya consulta el registro común de chasis.
- Para el siguiente diseño, sigue la [guía del artista](../README.md#guía-para-el-siguiente-artista). Comprueba el píxel exacto de la boca tras reducir el PNG. Un buen contraste de conjunto puede ocultar una abertura demasiado clara.

Desde la raíz del complemento, usar las [dependencias del protocolo común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento). Fijar rutas absolutas para `ES` (checkout del motor v0.11.4), `APP` (AppImage extraído) y `TMP` (directorio temporal vacío externo). El paso de Blender es opcional. Para comparar bytes, usar los maestros incluidos, ya que Cycles puede variar según la plataforma.

```bash
D=docs/arsenal_propio
T=$D/torretas
S=$T/tercera
export PYTHONDONTWRITEBYTECODE=1
git worktree add --detach "$TMP/serie2" b2f7a9b18e4e7548cbc531292e255c0448f59c67
git worktree add --detach "$TMP/historico" d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef
# blender -b -t 4 --python-exit-code 1 -P "$S/modelos.py"
python "$T/exportar.py" --tercera
python "$T/segunda/lamina.py" --tercera "$TMP/serie2"
python "$T/medir.py" --tercera "$TMP/serie2" "$PWD"
python "$D/validar.py" --base "$TMP/historico" --juego "$ES"
```

Para repetir la doble regeneración y los listados, seguir los bloques de `preparar.py` y `listar` del protocolo común. Usar `"$TMP/serie2"` como perfil anterior y `"$TMP/historico"` solo como base histórica. Reproducir las capturas con el mismo banco para ambos árboles.

```bash
bash "$T/compilar.sh" "$ES" "$TMP/banco" "$APP"
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export TORRETAS_TSV="$PWD/$S/catalogo.tsv"
xvfb-run -a -s "-screen 0 1440x900x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$TMP/serie2" "$TMP/antes3"
xvfb-run -a -s "-screen 0 1440x900x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$PWD" "$TMP/despues3"
python "$T/evidencia.py" --tercera "$TMP/antes3" "$TMP/despues3"
unset TORRETAS_TSV
```
