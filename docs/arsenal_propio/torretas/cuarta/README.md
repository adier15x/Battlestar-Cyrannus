# Siete baterías balísticas y tres lanzamisiles

![Texturas de tienda antes y después con los montajes de vuelo](muestra.png)

[Prueba sin rótulos en gris](gris.png) · [Tienda completa](pruebas/despues-Thunderbolt-Shield.png) · [Lanzamientos en la Glaive](pruebas/Glaive-misiles-giros.png) · [Extracción de hierro](pruebas/hierro.webp)

Esta lámina combina texturas. La tienda y las maniobras de las tablas siguientes son capturas del motor. La rama `arte/torretas-cuarta-serie` parte de [fdb66ac de la PR #33](https://github.com/adier15x/Battlestar-Cyrannus/pull/33), rama `arte/torretas-tercera-serie`. Con esta entrega, las cuatro series cubren los veinte chasis balísticos de torreta y tres de misiles del arsenal. Al contar las variantes, son 42 artículos de tienda entre las cuatro series.

## Qué cambia en tienda

En la [base balística](../../../../data/bsgo_ballistic_arsenal.txt) quedaban tres cañones coloniales, tres Cylon y la minera Gutter. Los [lanzamisiles medianos](../../../../data/bsgo_missile_arsenal.txt) permiten ensayar el lanzamiento en los mismos puertos con ambas ojivas. El [catálogo](catalogo.tsv) enumera los 19 identificadores de esta serie.

El relieve de [arte.py](../../arte.py) acentuaba el borde exterior de los dibujos planos. Las seis versiones -P superponían guías a esa superficie. En los lanzadores, un pequeño inserto de color distinguía Shield y Hull. Ahora el plato queda por debajo de la mecánica. Los refuerzos, los raíles y las ojivas tienen espesor propio. La proyección ortográfica y las luces siguen la [guía de las torretas anteriores](../README.md#guía-para-el-siguiente-artista).

| Modelo | Señal visual | Estándar | Variante -P |
|---|---|---|---|
| Saber | Caja de alimentación a babor y freno corto rectangular. | [Antes](pruebas/antes-Saber.png) · [Ahora](pruebas/despues-Saber.png) | [Antes](pruebas/antes-Saber-P.png) · [Ahora](pruebas/despues-Saber-P.png) |
| Talon | Pinzas de blindaje con puntas rojas y camisa perforada. | [Antes](pruebas/antes-Talon.png) · [Ahora](pruebas/despues-Talon.png) | [Antes](pruebas/antes-Talon-P.png) · [Ahora](pruebas/despues-Talon-P.png) |
| Cyclone | Cuatro tubos en dos abrazaderas, depósitos laterales y transmisión alta. El origen de disparo sigue siendo único. | [Antes](pruebas/antes-Cyclone.png) · [Ahora](pruebas/despues-Cyclone.png) | [Antes](pruebas/antes-Cyclone-P.png) · [Ahora](pruebas/despues-Cyclone-P.png) |
| Mauler | Lente roja central entre dos piezas de coraza redondeadas. | [Antes](pruebas/antes-Mauler.png) · [Ahora](pruebas/despues-Mauler.png) | [Antes](pruebas/antes-Mauler-P.png) · [Ahora](pruebas/despues-Mauler-P.png) |
| Shredder | Tres láminas por lado y una guarda abierta que deja ver el núcleo del tubo. | [Antes](pruebas/antes-Shredder.png) · [Ahora](pruebas/despues-Shredder.png) | [Antes](pruebas/antes-Shredder-P.png) · [Ahora](pruebas/despues-Shredder-P.png) |
| Eradicator | Dos cápsulas rojas y una boca ancha con anillos de acero. | [Antes](pruebas/antes-Eradicator.png) · [Ahora](pruebas/despues-Eradicator.png) | [Antes](pruebas/antes-Eradicator-P.png) · [Ahora](pruebas/despues-Eradicator-P.png) |
| Gutter | Las defensas curvas amarillas protegen las tuberías de cobre y el cabezal estriado. | [Antes](pruebas/antes-Gutter.png) · [Ahora](pruebas/despues-Gutter.png) | Sin variante |

## Segunda versión de los lanzamisiles

![Los tres lanzadores Shield rediseñados, las variantes Hull y la primera versión de Shield](lanzamisiles.png)

En la [primera versión de la serie](https://github.com/adier15x/Battlestar-Cyrannus/commit/3d5c3c0a012c32b1feae719663c262ff0abcf12b) dominaba la misma abertura circular en los tres modelos. Esta revisión distingue cada uno por su perfil. Arriba está el nuevo diseño Shield. Debajo se ven la nueva versión Hull y la antigua Shield. Las tablas y las capturas de «Antes» siguen comparando con la base de la PR #33.

Thunderbolt y Punisher llevan una banda celeste para Shield y dos ámbar para Hull. En Mangonel los aros de las celdas cargadas y la óptica central identifican la variante. La tienda muestra una configuración fija de cada modelo. La cantidad de misiles visibles en la ilustración es independiente del inventario.

| Lanzador | Señal visual | Shield · celeste | Hull · ámbar |
|---|---|---|---|
| HD-M50 Thunderbolt | Dos misiles a la vista sobre raíles articulados, con aletas rojas. | [Antes](pruebas/antes-Thunderbolt-Shield.png) · [Ahora](pruebas/despues-Thunderbolt-Shield.png) | [Antes](pruebas/antes-Thunderbolt-Hull.png) · [Ahora](pruebas/despues-Thunderbolt-Hull.png) |
| Mangonel | Dos bloques inclinados de seis celdas hexagonales con ojivas intercaladas. | [Antes](pruebas/antes-Mangonel-Shield.png) · [Ahora](pruebas/despues-Mangonel-Shield.png) | [Antes](pruebas/antes-Mangonel-Hull.png) · [Ahora](pruebas/despues-Mangonel-Hull.png) |
| Punisher | Dos mandíbulas de cromo con luces rojas envuelven un torpedo Cylon. | [Antes](pruebas/antes-Punisher-Shield.png) · [Ahora](pruebas/despues-Punisher-Shield.png) | [Antes](pruebas/antes-Punisher-Hull.png) · [Ahora](pruebas/despues-Punisher-Hull.png) |

## Dos orígenes de disparo

**Cañones.** En la base, `fit_ballistic` adaptaba el tubo y el cuerpo por franjas. En los siete dibujos quedaban entre seis y siete filas libres. Los nuevos montajes cenitales mantienen el lienzo de 26×58, el pivote (13, 29) y la boca (13, 21). A zoom 1 la media escala del motor convierte esos ocho píxeles en las cuatro unidades de `hardpoint offset` originales.

**Misiles.** `fit_missile` reducía la pieza completa e insertaba una abertura centrada. Los tres montajes nuevos se dibujan sobre 15×15 con el origen de lanzamiento en el centro del píxel de índices (7, 7), a 7,5 píxeles de cada borde. El desplazamiento en los datos es cero. La nariz, los laterales y el extremo trasero indican hacia dónde apunta cada plataforma. Cada versión Hull conserva la planta de su pareja Shield. Las celdas son señales visuales y la capacidad la fijan exclusivamente los datos del juego.

[Medición de texturas](../medir.py) con alfa ≥128. Las filas libres van desde el primer píxel visible hasta antes de que la ocupación horizontal alcance el 60 % del máximo. El ancho es la mediana de píxeles ocupados en esas filas. Estas dos medidas solo describen tubos. El contraste mide la diferencia absoluta media de luminosidad (0–255) al componer sobre cada casco, antes del filtrado del motor. Los veinte pares mejoran. Véanse las [referencias de proporción y autoría](../REFERENCIAS.md) y el [análisis del dibujo en pantalla](../PRUEBAS.md#por-qué-la-captura-pierde-detalle).

| Equipo | Silueta antes → ahora | Filas libres | Ancho | Halberd | Glaive | Radio final |
|---|---|---|---|---|---|---|
| Saber | 16×19 → 18×20 | 6 → 8 | 2 → 6 | 51,5 → 95,5 | 35,9 → 91,7 | 7,81 |
| Talon | 24×25 → 24×22 | 7 → 8 | 4 → 6 | 60,9 → 87 | 50,8 → 92,5 | 8,6 |
| Cyclone | 24×23 → 24×24 | 7 → 9 | 5 → 8 | 58,2 → 93 | 50,6 → 92,9 | 9,01 |
| Mauler | 18×18 → 20×22 | 6 → 8 | 3 → 6 | 52,6 → 77,6 | 34 → 77,8 | 7,21 |
| Shredder | 18×21 → 20×23 | 6 → 9 | 3 → 6 | 58,8 → 90 | 44,8 → 94,3 | 7,83 |
| Eradicator | 24×25 → 24×24 | 7 → 7 | 4 → 8 | 62,2 → 80,7 | 57,3 → 86,4 | 8,6 |
| Gutter | 18×21 → 20×23 | 6 → 8 | 2 → 6 | 55,9 → 81,5 | 36,5 → 85,7 | 7,57 |
| Thunderbolt | 11×11 → 15×15 | — | — | 54,6 → 89,1 | 31,6 → 88,1 | 4,65 |
| Mangonel | 14×11 → 15×13 | — | — | 51,8 → 91,2 | 31,4 → 76,6 | 4,65 |
| Punisher | 11×14 → 15×15 | — | — | 49,5 → 93,9 | 36,4 → 79,1 | 4,96 |

## Pruebas en Endless Sky 0.11.4

El [banco gráfico](../banco.cpp) se enlaza con los objetos del [motor 406661eb](https://github.com/endless-sky/endless-sky/tree/406661ebc4920816d02ac66e7e89e18554cfe0c8). Debian 13, Xvfb 2048×1280×24, SDL2, Mesa 25.0.7 y llvmpipe. Interfaz 100 %, zoom de vuelo 1 y filtro lineal. SDL avisó que no podía ajustar la sincronización vertical. La prueba usa pasos de simulación.

El banco lee el framebuffer con `glReadPixels`. La ventana de tienda de 1880×1110 permite incluir las dos categorías completas junto a la selección y la Halberd de fábrica. La tienda temporal ofrece solo la muestra. En vuelo se vuelve a 1320×800 para ambos árboles. Las vistas de vuelo son recortes sin HUD a escala real y ampliaciones 6× por vecino más próximo.

| Nave y puerto en coordenadas de datos | Casos por versión | Baterías | Variantes -P | Lanzamisiles |
|---|---:|---|---|---|
| Colonial Halberd, clara con rojo (−28,0813, −32,8833) | 100 | [Reposo](pruebas/Halberd-baterias.png) · [Giros](pruebas/Halberd-baterias-giros.png) | [Reposo](pruebas/Halberd-premium.png) · [Giros](pruebas/Halberd-premium-giros.png) | [Reposo](pruebas/Halberd-misiles.png) · [Giros](pruebas/Halberd-misiles-giros.png) |
| Colonial Glaive, oscura con amarillo (0, −12,65985) | 100 | [Reposo](pruebas/Glaive-baterias.png) · [Giros](pruebas/Glaive-baterias-giros.png) | [Reposo](pruebas/Glaive-premium.png) · [Giros](pruebas/Glaive-premium-giros.png) | [Reposo](pruebas/Glaive-misiles.png) · [Giros](pruebas/Glaive-misiles-giros.png) |
| Cylon Jormung (0, −249,1) | 45 | [Reposo](pruebas/Jormung-baterias.png) · [Giros](pruebas/Jormung-baterias-giros.png) | [Reposo](pruebas/Jormung-premium.png) · [Giros](pruebas/Jormung-premium-giros.png) | [Reposo](pruebas/Jormung-misiles.png) · [Giros](pruebas/Jormung-misiles-giros.png) |

**[245 casos de vuelo](pruebas/vuelo.csv).** Cada casco colonial probó los 19 equipos y la Proton Turret de referencia. Sus capturas de control se conservan solo en local. Jormung probó las seis variantes de cañones Cylon, Gutter y las dos versiones de Punisher. Se aísla un arma compatible en el mismo puerto. Para 0°, 90°, 180°, 270° y 45° se registran reposo, giro de al menos 10° sin proyectil nuevo, primer disparo posterior y paso siguiente. Las trazas coincidieron, la variación del centro fue inferior a 0,001 unidades y el error registrado en el origen del proyectil fue cero.

**[70 lanzamientos](pruebas/cargas.csv).** El banco comprueba la capacidad, carga una ojiva compatible y selecciona el arma secundaria. Espera al giro antes de dar la orden de lanzamiento, ya que un misil guiado puede salir antes de que el montaje se oriente. Hubo 35 disparos con BSG Medium Shield Warhead y 35 con BSG Medium Hull Warhead por versión. En cada caso el inventario pasó de uno a cero. En las capturas el proyectil puede ocultar el centro del montaje durante la salida.

**Comprobación frente a la primera versión de la serie.** Tras el rediseño se repitieron los 245 casos. Los registros de puertos, disparos, cargas y minería coincidieron con los de `3d5c3c0`. Esta revisión cambia 15 PNG de juego, las seis parejas de miniaturas y tres montajes. Las capturas de tienda se renovaron para los 19 artículos porque todos muestran la cuadrícula completa.

**Separación.** El radio mide la distancia hasta la esquina más alejada de la silueta, convertida a unidades de juego. Las distancias mínimas al puerto vecino fueron 20,7509 en Halberd, 23,0712 en Glaive y 73,845 en Jormung. Dos copias de Cyclone, la mayor de esta serie, dejan unas 2,73 unidades libres incluso en el par más próximo. Esta cota excluye fogonazos y equipos ajenos a la muestra.

**[Minería con Gutter](pruebas/hierro.webp)** · [Registro continuo](pruebas/mina.csv). Halberd, semilla 42 y veta de hierro a 190 unidades. Nueve impactos desde el paso 8 hasta el 104, separados por doce pasos. En el 105 aparecieron cuatro bultos con 16 unidades. En el 154 quedaron 11 fuera y entraron cinco en bodega. Los balances coinciden. El WebP sin pérdidas reproduce los 154 recortes a 20 fps, un tercio de la velocidad nominal.

**Integración.** El AppImage oficial de 0.11.4.0 completó `--parse-assets` en dos perfiles separados. Las 385 líneas de armas y 1 148 de naves coincidieron byte a byte. El validador comprobó 738 PNG, 118 archivos originales de datos, 23 efectos y 41 siluetas de vuelo. Dos regeneraciones generales desde los maestros reprodujeron las imágenes, datos, fuentes e inventarios sin diferencias. Al procesar de nuevo las capturas anteriores con el lector actualizado, se reprodujeron los 27 archivos de evidencia de la tercera serie.

**Pendiente.** Reconocimiento humano sin nombres, pantalla HiDPI física, GPU dedicada y recorrido manual de campaña en el binario distribuido. Se usaron jugadores temporales. Las pruebas de lanzadores cubren la salida y el consumo de munición, sin evaluar la precisión terminal de los misiles.

## Reproducción

Los cambios de arte del juego se limitan a 48 PNG. En `images/outfit/cyrannus_arsenal/` hay 19 miniaturas de 180×180 y sus pares `@2x` de 360×360. En `images/hardpoint/cyrannus/` hay diez montajes de 1×. Las rutas exactas están en [recursos.json](../../recursos.json) y las imprime el exportador de la serie. Se conservan los datos, IDs, munición, disponibilidad, efectos, sonidos y atributos.

[modelos.py](modelos.py) construye la geometría con Blender 4.3.2 y Cycles CPU a 64 muestras. Usa la [iluminación y la cámara](../estudio.py), las [piezas comunes](../segunda/modelos.py) y el [soporte inclinado](../tercera/modelos.py). La cámara de Mangonel mira desde delante para mostrar las doce celdas. El encuadre de cada lanzador se calcula al proyectar los vértices de las mallas y reservar un 6 % de margen a cada lado del eje mayor. Los 19 maestros transparentes de 540×540 están junto al script. [cenital.py](../cenital.py) define la vista de vuelo y el registro de chasis consultado por [preparar.py](../../preparar.py).

Desde la raíz del complemento, seguir las [dependencias y rutas del protocolo común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento). Usar rutas absolutas para `TMP` (directorio temporal vacío fuera del complemento), `ES` (motor v0.11.4) y `APP` (AppImage extraído). Para reproducir los bytes usar los maestros incluidos. Cycles puede variar entre plataformas.

```bash
D=docs/arsenal_propio
T=$D/torretas
S=$T/cuarta
export PYTHONDONTWRITEBYTECODE=1
git worktree add --detach "$TMP/serie3" fdb66acfdfc2664ca341b82531b174ac929f94af
git worktree add --detach "$TMP/historico" d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef
# Solo para reeditar los sólidos
# blender -b -t 4 --python-exit-code 1 -P "$S/modelos.py"
python "$T/exportar.py" --cuarta
python "$S/lamina.py" "$TMP/serie3"
# La lámina de revisión lee los tres maestros Shield de 3d5c3c0 desde el historial de Git.
python "$S/lanzamisiles.py"
python "$T/medir.py" --cuarta "$TMP/serie3" "$PWD"
python "$D/validar.py" --base "$TMP/historico" --juego "$ES"
```

Para repetir la regeneración general y los listados, usar los bloques de `preparar.py` y `listar` del protocolo común con `"$TMP/serie3"` como complemento anterior. Para las capturas, ejecutar el mismo banco en ambos árboles. El lector acepta PPM o PPM comprimido con gzip.

```bash
bash "$T/compilar.sh" "$ES" "$TMP/banco" "$APP"
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export TORRETAS_TSV="$PWD/$S/catalogo.tsv"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$TMP/serie3" "$TMP/antes4"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$PWD" "$TMP/despues4"
python "$T/evidencia.py" --cuarta "$TMP/antes4" "$TMP/despues4"
unset TORRETAS_TSV
```
