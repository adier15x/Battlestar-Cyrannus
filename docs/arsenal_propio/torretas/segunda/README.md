# Claw, Tempest, Biter, Crippler y Augur

![Comparativa de las miniaturas y los cinco montajes](muestra.png)

La lámina combina texturas sobre fondo uniforme. Para juzgar el perfil sin ayuda del color, abre la [prueba en gris sin rótulos](gris.png). Para comprobar la puntería, mira [el giro sobre la Glaive](pruebas/Glaive-giros.png). Las capturas del motor se describen más abajo.

Esta serie parte de [d41d16c de la PR #30](https://github.com/adier15x/Battlestar-Cyrannus/pull/30), rama `arte/torretas-piloto-0114`. El trabajo nuevo está en `arte/torretas-segunda-serie`. Elegí cuatro baterías habituales y una herramienta minera Cylon. En los archivos de datos hay 32 entradas de montaje `turret` para Claw, 64 para Tempest, 42 para Biter y 51 para Crippler en sus versiones estándar. Augur permite contrastar el diseño industrial con la Honey Badger colonial.

## Qué cambia en tienda

En la base de esta serie las nueve miniaturas aún pasaban por `fit_store` y `relief`. La pared oscura que creaba el apilado de capas unía el plato al blindaje. Incluso en las versiones -P, las guías añadidas antes de girar la imagen quedaban dentro del mismo perímetro. Los nuevos modelos dejan ver aire entre el tubo y el soporte, y ocultan parte de la base bajo la culata. La cámara ortográfica apunta a la misma cara en toda la serie.

| Modelo | Decisión de forma | Tienda estándar | Variante de tienda |
|---|---|---|---|
| Claw | Dos placas cortas dejan libre el tubo. La articulación lateral marca el eje de elevación. | [Antes](pruebas/antes-Claw.png) · [Ahora](pruebas/despues-Claw.png) | [Antes -P](pruebas/antes-Claw-P.png) · [Ahora -P](pruebas/despues-Claw-P.png) |
| Tempest | Dos cajas de munición ensanchan la culata. Los pistones flanquean la recámara. | [Antes](pruebas/antes-Tempest.png) · [Ahora](pruebas/despues-Tempest.png) | [Antes -P](pruebas/antes-Tempest-P.png) · [Ahora -P](pruebas/despues-Tempest-P.png) |
| Biter | Las dos mandíbulas curvas abrazan el núcleo rojo. La boca queda por delante de ambas. | [Antes](pruebas/antes-Biter.png) · [Ahora](pruebas/despues-Biter.png) | [Antes -P](pruebas/antes-Biter-P.png) · [Ahora -P](pruebas/despues-Biter-P.png) |
| Crippler | Un tubo largo y dos aletas abiertas hacia atrás distinguen la pesada de la Biter aun en gris. | [Antes](pruebas/antes-Crippler.png) · [Ahora](pruebas/despues-Crippler.png) | [Antes -P](pruebas/antes-Crippler-P.png) · [Ahora -P](pruebas/despues-Crippler-P.png) |
| Augur | Un cabezal estriado y dos guías expuestas identifican la herramienta. Las bandas negras siguen la curva de las defensas amarillas. | [Antes](pruebas/antes-Augur.png) · [Ahora](pruebas/despues-Augur.png) | Sin variante |

Cada enlace de tienda abre el fotograma completo de `OutfitterPanel` con cuadrícula y selección. El escenario de ensayo ofrece solo los nueve artículos. Las variantes -P tienen sus propios refuerzos modelados en 3D y conservan el montaje de vuelo compartido con la estándar.

## Qué se distingue al apuntar

`fit_ballistic` comprimía los hombros y el tubo en la misma franja. Redibujé las cinco vistas cenitales con el cañón hacia arriba. En Claw se duplica el ancho mediano del tramo delantero. En Biter se estrecha para separar el eje de las mandíbulas. En Tempest se mantienen siete filas libres y se refuerza el contraste. En Crippler el cuerpo retrocede cuatro filas. Augur conserva una boca ancha con dos toques de amarillo.

| Modelo | Silueta antes → ahora | Filas libres | Ancho mediano | Contraste Halberd | Contraste Glaive | Radio final |
|---|---|---|---|---|---|---|
| Claw | 18×19 → 18×21 | 6 → 8 | 2 → 4 | 53,2 → 81,8 | 31,2 → 78,5 | 6,58 |
| Tempest | 24×26 → 24×23 | 7 → 7 | 5 → 6 | 62,2 → 91,1 | 54,6 → 98,4 | 9,30 |
| Biter | 18×20 → 18×22 | 6 → 7 | 6,5 → 4 | 56,2 → 72,5 | 36,5 → 74,4 | 7,16 |
| Crippler | 22×27 → 22×26 | 7 → 11 | 4 → 4 | 68,1 → 77,8 | 56,8 → 86,5 | 9,43 |
| Augur | 22×27 → 24×24 | 7 → 8 | 4 → 6 | 60,9 → 73,9 | 49,8 → 75,9 | 8,50 |

[Medición](../medir.py) en píxeles de textura con alfa ≥128. Las filas libres van desde la primera fila visible hasta antes de alcanzar el 60 % del ancho máximo ocupado. El ancho mediano cuenta píxeles ocupados en ese tramo. El contraste mide la media de la diferencia absoluta de luminosidad (0–255) al componer sobre cada casco. Mejora en los diez pares. El filtrado y el giro pueden suavizar esos bordes en pantalla. Véanse el [estudio de diez referencias](../REFERENCIAS.md) y el [recorrido por el código del motor](../PRUEBAS.md#por-qué-la-captura-pierde-detalle).

Los cinco lienzos conservan 26×58, pivote (13, 29) y boca (13, 21). El motor aplica media escala a zoom 1, de modo que los ocho píxeles de textura equivalen a las cuatro unidades de `hardpoint offset` de los nueve equipos. La primera fila visible de las pesadas pasó de 20 a 21 al retirar el labio exterior. El origen físico sigue en la misma posición.

## Pruebas en Endless Sky 0.11.4

El [banco gráfico](../banco.cpp) se enlazó con los objetos del [motor v0.11.4](https://github.com/endless-sky/endless-sky/tree/406661ebc4920816d02ac66e7e89e18554cfe0c8). Se usaron Debian 13, Xvfb 1440×900×24, SDL2, ventana de 1320×800, interfaz al 100 %, zoom 1, filtro lineal y Mesa 25.0.7 con llvmpipe. SDL avisó que no podía cambiar la sincronización vertical. El banco lee el framebuffer y mide pasos de simulación. Las láminas de vuelo reúnen recortes sin HUD a escala real y ampliaciones por vecino más próximo.

| Casco y puerto en coordenadas de datos | Equipos | Casos por versión | Antes y después |
|---|---|---:|---|
| Colonial Halberd, clara con rojo (−28,0813, −32,8833) | Nueve equipos y Proton Turret | 50 | [1× y 6×](pruebas/Halberd.png) · [Giros](pruebas/Halberd-giros.png) |
| Colonial Glaive, oscura con amarillo (0, −12,65985) | Nueve equipos y Proton Turret | 50 | [1× y 6×](pruebas/Glaive.png) · [Giros](pruebas/Glaive-giros.png) |
| Cylon Jormung (0, −249,1) | Biter, Crippler, sus -P y Augur | 25 | [1× y 6×](pruebas/Jormung.png) · [Giros](pruebas/Jormung-giros.png) |

**[125 casos comparados](pruebas/vuelo.csv).** En 0°, 90°, 180°, 270° y 45° se comprobó reposo, giro de al menos 10°, disparo y paso posterior. Cada equipo ocupó el mismo puerto antes y después. Todas las trazas coincidieron, con variación del pivote inferior a 0,001 y error de origen registrado de cero. La Proton sirvió de control en los dos cascos coloniales. Sus imágenes quedan en local.

El radio se mide en unidades de juego hasta la esquina más lejana de la silueta. La distancia mínima al vecino fue de 20,7509 en Halberd, 23,0712 en Glaive y 73,845 en Jormung. Dos copias de Crippler, la mayor de las cinco, dejan aproximadamente 1,89 unidades en el par más cercano incluso al girar. Esta comprobación geométrica excluye fogonazos y otros equipos.

**[Extracción continua con Augur](pruebas/hierro.webp)** · [Registro de los 104 pasos](pruebas/mina.csv). Halberd, semilla 42, veta de hierro. Impactos en los pasos 11, 31 y 51. En el 52 aparecen dos bultos con diez unidades. En el 104 quedan cinco fuera y cinco en bodega. El resultado coincide en ambas versiones. El WebP reproduce cada paso de la propuesta a 20 fps, un tercio de la velocidad nominal.

**Carga y regeneración.** El AppImage oficial 0.11.4.0 completó `--parse-assets` en perfiles separados. Los listados de armas (385 líneas) y naves (1 148) coincidieron byte a byte. El validador comprobó 738 PNG, 118 archivos de datos originales, 23 efectos y 41 contornos. Dos exportaciones completas desde los maestros versionados reprodujeron las imágenes, los datos, las fuentes y los inventarios sin diferencias.

**Regresión de la primera serie.** Al ejecutar el banco sin `TORRETAS_TSV`, los 65 casos originales y la extracción con Honey Badger reprodujeron las trazas de la PR #30. Al repetir la segunda serie se obtuvieron los mismos fotogramas en todos los pasos capturados.

**Pendiente de revisión humana.** Reconocimiento a ciegas, pantalla HiDPI física, GPU dedicada y recorrido manual de campaña con el ejecutable distribuido. Las capturas proceden del banco gráfico automatizado. No se abrió ninguna partida personal.

## Archivos y reproducción

Los [nueve identificadores](catalogo.tsv) se mantienen en [los datos balísticos](../../../../data/bsgo_ballistic_arsenal.txt). Los nombres de archivo pasan a minúsculas con espacios y guiones convertidos en guiones bajos. Solo se sustituyen 23 PNG del juego.

- `images/outfit/cyrannus_arsenal/` contiene nueve miniaturas de 180×180 y sus nueve versiones `@2x` de 360×360.
- `images/hardpoint/cyrannus/` contiene cinco PNG estándar a 1×. Cada -P usa el de su pareja. Los proyectiles, efectos, sonidos, atributos, disponibilidad y demás datos quedan intactos.
- [modelos.py](modelos.py) construye los sólidos en Blender y comparte cámara, iluminación y materiales de [estudio.py](../estudio.py). Los nueve maestros RGBA de 540×540 quedan junto al script. [cenital.py](../cenital.py) dibuja independientemente los montajes. [preparar.py](../../preparar.py) reconoce las dos series al exportar el arsenal.

Desde la raíz del complemento, usar las [dependencias y rutas del protocolo](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento). `TMP` es un directorio temporal vacío fuera del proyecto, `ES` apunta al código v0.11.4 y `APP` al AppImage extraído. Fijar los tres con rutas absolutas.

```bash
D=docs/arsenal_propio
T=$D/torretas
S=$T/segunda
export PYTHONDONTWRITEBYTECODE=1
git worktree add --detach "$TMP/piloto" d41d16c0a3bb9f7c2962fc558fcdd72f67a1e929
# Solo para remodelar. Cycles puede variar según la plataforma.
# blender -b -t 4 --python-exit-code 1 -P "$S/modelos.py"
python "$T/exportar.py" --segunda
python "$S/lamina.py" "$TMP/piloto"
python "$T/medir.py" "$TMP/piloto" "$PWD"
```

Para validar y repetir las dos exportaciones generales, seguir el [protocolo común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento) con `d80e31a` como base histórica del validador y `"$TMP/piloto"` como versión anterior para los listados. Para reproducir las capturas de esta serie, usar el mismo binario de prueba para ambos árboles.

```bash
bash "$T/compilar.sh" "$ES" "$TMP/banco" "$APP"
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export TORRETAS_TSV="$PWD/$S/catalogo.tsv"
xvfb-run -a -s "-screen 0 1440x900x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$TMP/piloto" "$TMP/antes2"
xvfb-run -a -s "-screen 0 1440x900x24" bash "$T/ensayo.sh" \
  "$TMP/banco" "$ES" "$PWD" "$TMP/despues2"
python "$T/evidencia.py" --segunda "$TMP/antes2" "$TMP/despues2"
unset TORRETAS_TSV
```

Para otra torreta, empieza por la [guía de proporciones y lectura](../README.md). Fija la boca antes de dibujar el cuerpo. Comprueba la silueta en gris y en diagonal sobre ambos cascos. Si se pierde el tubo, contrasta sus bordes o retrasa los hombros antes de tocar el tamaño del lienzo.
