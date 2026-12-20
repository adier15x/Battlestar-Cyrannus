# Pruebas de las tres torretas

[Decisión visual y rutas](README.md) · [Fuentes externas y método de medición](REFERENCIAS.md)

## Evidencia y alcance

Debian 13 x86-64, pantalla Xvfb de 1440×900×24, SDL2 en ventana de **1320×800**, interfaz 100 %, zoom de vuelo 1,0, texturas con interpolación lineal y reducción de gráficos desactivada. OpenGL 4.5 con Mesa 25.0.7 y llvmpipe LLVM 19.1.7. SDL no pudo cambiar la sincronización vertical bajo Xvfb. Las medidas se toman por pasos de simulación.

La distribución [Endless Sky 0.11.4.0](https://github.com/endless-sky/endless-sky/releases/tag/v0.11.4) se usó para la carga y los listados. SHA-256 de `usr/bin/endless-sky` extraído del AppImage, `0c7e17cea06fa7edc00aa185f9466118412c754af84caccb6c22fe176f59d0ea`. Para la parte gráfica compilé los objetos originales de [406661eb](https://github.com/endless-sky/endless-sky/tree/406661ebc4920816d02ac66e7e89e18554cfe0c8) y enlacé [banco.cpp](banco.cpp) en lugar de `main.cpp`. El banco reutiliza [motor.cpp](../auditoria/motor.cpp), genera las máscaras escaladas como `GameLoadingPanel`, crea jugadores de prueba en memoria, carga los recursos y lee el framebuffer mediante `glReadPixels`. Las únicas adiciones al perfil son Cyrannus y un escenario temporal con tienda, sistema y blanco. La selección de artículos y los mandos se automatizan.

**Tienda.** Capturas completas de `OutfitterPanel` con la misma Halberd de fábrica. Filtro de instalados desmarcado. La tienda temporal solo oferta la muestra. Se conserva el nombre inglés de los IDs del complemento.

| Selección | Base | Propuesta | Observación a 1× |
|---|---|---|---|
| Falcon | [Antes](pruebas/antes-Falcon.png) | [Después](pruebas/despues-Falcon.png) | Se ven muñón, cuerpo claro y tubo libre. |
| Falcon-P | [Antes](pruebas/antes-Falcon-P.png) | [Después](pruebas/despues-Falcon-P.png) | Dos guías con puentes rojos sobre la caja. |
| Jugulator | [Antes](pruebas/antes-Jugulator.png) | [Después](pruebas/despues-Jugulator.png) | Las dos conchas envuelven la recámara y convergen delante. |
| Jugulator-P | [Antes](pruebas/antes-Jugulator-P.png) | [Después](pruebas/despues-Jugulator-P.png) | Guías metálicas sobre ambas conchas. |
| Honey Badger | [Antes](pruebas/antes-Honey-Badger.png) | [Después](pruebas/despues-Honey-Badger.png) | Pistones claros entre defensas de trabajo, boca gruesa. |

**Vuelo.** Cada caso instala un arma, tras comprobar `CanAdd`, y deja libres las demás posiciones para aislar su imagen. Los puertos son los de la nave original. Se orienta el casco para que el arma repose en el rumbo indicado. Se introduce un blanco 38° fuera del eje, se da fuego primario y se captura el giro al superar 10° sin proyectil nuevo, el siguiente disparo y el paso posterior. Se registra el ángulo real en cada fase. Las imágenes muestran recortes a 1× y 6× de las listas de dibujo y de proyectiles de `Engine`, sin HUD. El 6× replica cada píxel. El color de fondo se fija al limpiar el framebuffer.

| Casco | Montaje probado, coordenadas de datos | Casos por estado | Evidencia |
|---|---|---:|---|
| Colonial Halberd, claro con marcas rojas | (−28.0813, −32.8833) | 30 | [1× y 6×](pruebas/Halberd.png) · [cinco rumbos](pruebas/Halberd-giros.png) |
| Colonial Glaive, oscuro con amarillo | (0, −12.65985) | 30 | [1× y 6×](pruebas/Glaive.png) · [cinco rumbos](pruebas/Glaive-giros.png) |
| Cylon Jormung | (0, −249.1) | 5 | [1× y 6×](pruebas/Jormung.png) · [cinco rumbos](pruebas/Jormung-giros.png) |

[Resultados de los 65 casos](pruebas/vuelo.csv). En cada uno se verificaron reposo, giro, disparo y salida en pasos distintos. Las dos primeras naves probaron los cinco IDs y Proton Turret en 0°, 90°, 180°, 270° y 45°. La Jormung probó Jugulator. Las trazas numéricas de ambos árboles coincidieron. La diferencia del centro del puerto entre fases fue inferior a 0,001 unidades. El error de boca registrado fue cero en todos. Las hojas solo contienen los casos de Cyrannus. Las capturas con Proton quedaron locales.

**Vecinos.** La menor separación entre centros desde el puerto probado fue 20,7509 en la Halberd, 23,0712 en la Glaive y 73,845 en la Jormung. Tomé la esquina más alejada de los píxeles de alfa ≥128 y la mitad de su distancia al pivote para convertirla a unidades de juego. Radios de 7,16, 9,22 y 9,62 en Falcon, Jugulator y Honey Badger. Hasta dos copias de la mayor caben en el par más cercano, con 1,51 unidades libres como mínimo. Es una cota geométrica de estas piezas en los puertos ensayados. No incluye fogonazos ni garantiza espacio para cualquier otro equipo.

**Minería.** [Secuencia WebP sin pérdidas](pruebas/hierro.webp) · [registro de cada paso](pruebas/mina.csv). Semilla 42, Halberd con Honey Badger, una veta real de hierro a 190 unidades. Desde la colocación inicial hasta la recogida solo se dan mandos de disparo, giro y avance. El piloto sigue el bulto más próximo mediante `AI::PickUp`. La veta empieza en 1659,29. Impactos en los pasos 11, 31 y 51. En el 52 aparecen tres bultos con 15 unidades. En el 105 quedan 10 fuera y entran 5 en la bodega. La misma contabilidad se cumple antes y después. El WebP recorta el centro del framebuffer de la propuesta y reproduce un fotograma por paso a 20 fps, un tercio de la velocidad nominal de 60 pasos/s. Sin interpolación ni saltos de posición.

## Por qué la captura pierde detalle

- [Outfit.cpp](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Outfit.cpp) carga `thumbnail`. [OutfitterPanel](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/OutfitterPanel.cpp) usa `DrawThumbnail` de [ShopPanel](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/ShopPanel.cpp#L294) con zoom 1 en la cuadrícula y el detalle.
- [Weapon](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Weapon.cpp#L118) separa `sprite` de `hardpoint sprite`. [Ship](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Ship.cpp#L2221) dibuja el arma centrada en el puerto rotado por el casco y le suma su ángulo. [Drawable](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Drawable.cpp#L70) aplica 0,5 × zoom × escala a cada dimensión. Una silueta de 16×21 se proyecta a unos 8×10,5 píxeles a zoom 1. El ángulo cero mira arriba. No se debe centrar a partir de la caja opaca.
- [Hardpoint](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Hardpoint.cpp#L289) divide por dos las coordenadas del puerto al construirlo. Al disparar suma el desplazamiento rotado antes de la dispersión. [Weapon.cpp](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Weapon.cpp#L248) convierte `4` en (0, −4). De ahí `29 − 2×4 = 21`. Comparé la posición del proyectil recién creado más media velocidad de la nave con esa boca. [BatchDrawList](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/shader/BatchDrawList.cpp#L63) dibuja adelantando media velocidad del proyectil. El centro de la estela puede quedar delante de la boca.
- [ImageSet](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/image/ImageSet.cpp#L121) organiza las rutas por nombre, fotograma, resolución y máscara. Una ruta posterior puede sustituir el mismo índice. [Sprite](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/image/Sprite.cpp#L137) usa la dimensión de 1× y sube la textura 2× cuando hay un juego válido. Los cinco pares de tienda están completos. Los tres montajes solo tienen 1×. [ImageBuffer](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/image/ImageBuffer.cpp#L561) premultiplica el color por alfa. Comprobé los bordes y la ausencia de recorte opaco.
- [El filtro de texturas](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/image/Sprite.cpp#L43) alterna GL_LINEAR y GL_NEAREST. En Proton, el tubo fino también se suaviza sobre la Glaive. Al quitar la interpolación reaparecen dientes y cambian los píxeles visibles en diagonal. Mantuve el filtro normal para la comparación. Ampliar después de capturar solo agranda los mismos píxeles.

## Reproducción desde la raíz del complemento

Python 3, NumPy, Pillow 13.0 y fuentes DejaVu Sans para las láminas. Blender 4.3.2 en CPU para editar los volúmenes. Los maestros incluidos permiten regenerar los PNG sin Blender. `ES` es el checkout v0.11.4 del juego. `APP` es la raíz extraída del AppImage. `TMP` debe ser un directorio temporal vacío fuera del complemento.

```bash
D=docs/arsenal_propio
T=$D/torretas
export PYTHONDONTWRITEBYTECODE=1
git worktree add --detach "$TMP/antes" dde6bbcd40f51d06a17e74864ae20a95c3ed72e7
git worktree add --detach "$TMP/historico" d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef
# Solo para reeditar los renders. A y B son bocetos locales opcionales.
blender -b -t 4 -P "$T/estudio.py" -- A B falcon jugulator honey falcon-p jugulator-p
python "$T/lamina.py" "$TMP/antes"
python "$T/exportar.py"
python "$D/validar.py" --base "$TMP/historico" --juego "$ES"
python "$T/medir.py" "$TMP/antes" "$PWD" "$ES" "$RUMSKIB" "$ZOURA" "$PIRATE"
```

Los renders de Cycles pueden variar con la plataforma. Para comprobar los bytes desde los maestros versionados, omitir los comandos de Blender y de la lámina. El siguiente ensayo ejecuta el exportador general en una copia limpia y compara ambas pasadas con la propuesta.

```bash
git worktree add --detach "$TMP/regen" HEAD
for n in 1 2; do
  python "$D/preparar.py" --repo "$TMP/regen" --base "$TMP/historico" --juego "$ES"
  git -C "$TMP/regen" diff --exit-code
  (cd "$TMP/regen" && find images -type f -print0 | sort -z | xargs -0 sha256sum) >"$TMP/png$n"
done
cmp "$TMP/png1" "$TMP/png2"
```

En las dos regeneraciones de prueba se compararon `images/`, `data/`, `fuentes/`, manifiesto e inventarios con la propuesta. Diferencia vacía. El validador verificó 738 PNG, 118 archivos originales de datos, 23 efectos y 41 contornos distintos. El binario de distribución completó `--parse-assets` sin errores en ambos perfiles de Cyrannus. Se compararon byte por byte las 385 líneas de armas y las 1 148 de naves.

```bash
listar() {
  local perfil="$1" plugin="$2"
  mkdir -p "$perfil/plugins"
  ln -s "$plugin" "$perfil/plugins/Prueba"
  local -a juego=("$APP/AppRun" -r "$APP" -c "$perfil" --tq-threads 2)
  "${juego[@]}" --parse-assets
  "${juego[@]}" --weapons > "$perfil/armas"
  "${juego[@]}" --ships --loaded --variants > "$perfil/naves"
}
export SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null LIBGL_ALWAYS_SOFTWARE=1
listar "$TMP/p0" "$TMP/antes"
listar "$TMP/p1" "$PWD"
cmp "$TMP/p0/armas" "$TMP/p1/armas"
cmp "$TMP/p0/naves" "$TMP/p1/naves"
# Para las referencias, llamar a listar una vez por plugin, en perfiles distintos.
```

Para enlazar el banco se necesitan los objetos del motor, SDL2 y las dependencias de desarrollo indicadas por el juego. Aquí se usó GCC C++20, objetos sin optimizar, con `-fno-access-control` solo en el banco. El script de compilación usa las bibliotecas del AppImage y las cabeceras de desarrollo del sistema (SDL2, OpenGL, GLEW, OpenAL, FLAC++, MAD, AVIF, PNG, JPEG, UUID, minizip y zlib). La unidad incluye el antiguo punto de entrada rebautizado, que GCC puede advertir que termina sin devolver valor. Esa función no se invoca.

```bash
bash "$T/compilar.sh" "$ES" "$TMP/banco" "$APP"
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
for estado in antes propuesta control; do
  plugin="$PWD"
  filtro=1
  if [ "$estado" = antes ]; then plugin="$TMP/antes"; fi
  if [ "$estado" = control ]; then filtro=0; fi
  FILTRO=$filtro xvfb-run -a -s "-screen 0 1440x900x24" bash "$T/ensayo.sh" \
    "$TMP/banco" "$ES" "$plugin" "$TMP/run-$estado"
done
python "$T/evidencia.py" "$TMP/run-antes" "$TMP/run-propuesta"
```

**Pendiente.** Revisión humana sin nombres, pantalla HiDPI física, hardware gráfico dedicado y recorrido manual de campaña en el ejecutable distribuido. El banco reproduce la carga, tienda y simulación gráfica en un escenario de prueba. La ausencia de cambios en datos y la igualdad de listados respaldan la compatibilidad, pero no se abrió una partida personal. Las comparativas externas y los perfiles de trabajo se excluyen de la PR.
