# Verificación del arsenal

Base de datos del complemento `d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef`. Endless Sky **0.11.4.0** en Linux con SDL2 y OpenGL por software. Código fuente del motor `406661ebc4920816d02ac66e7e89e18554cfe0c8`. SHA-256 del ejecutable de la distribución `0c7e17cea06fa7edc00aa185f9466118412c754af84caccb6c22fe176f59d0ea`.

## Carga, recursos y datos

`--parse-assets` devolvió código 0 y `Parse completed with no error(s).` en ambos checkouts, con perfiles limpios y Cyrannus como único complemento. La diferencia entre los logs son la hora de sesión y el perfil. `--weapons` coincidió byte por byte en 385 líneas. `--ships --loaded --variants` coincidió en 1 148 líneas. El validador cotejó 118 archivos de datos de la base, 23 efectos copiados y 738 PNG. Comprobó 36/36 baterías balísticas y 24/24 baterías de misiles.

```bash
for repo in "$BASE_ES" "$PROPUESTA_ES"; do
    perfil=$(mktemp -d)
    mkdir "$perfil/plugins"
    ln -s "$repo" "$perfil/plugins/Battlestar-Cyrannus"
    export SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null LIBGL_ALWAYS_SOFTWARE=1
    export XDG_CACHE_HOME="$perfil/cache"
    "$ES_0114/AppRun" -r "$ES_0114" -c "$perfil" --tq-threads 2 --parse-assets
    "$ES_0114/AppRun" -r "$ES_0114" -c "$perfil" --tq-threads 2 --weapons > "$perfil/armas.csv"
    "$ES_0114/AppRun" -r "$ES_0114" -c "$perfil" --tq-threads 2 --ships --loaded --variants > "$perfil/naves.csv"
done
```

Los proyectiles conservan el tamaño y los sufijos de mezcla. La revisión de la PR #29 corrige el desfase de las cinco torretas láser que usaban un lienzo de 7 × 18 píxeles. Su boca original quedaba 9 píxeles fuera de la imagen. El R4 de 14 × 36 alcanzaba justo el borde y su primer dibujo cubría 412 píxeles opacos. Los seis lienzos pasan a 40 píxeles de alto, con el mismo ancho, escala y pivote. El centro queda en la fila 20 y la boca en la fila 2. El nuevo R4 cubre 158 píxeles opacos. Las baterías balísticas conservan la salida en la fila 21 y los lanzadores, en el pivote. El validador comprueba 41 contornos distintos con alfa ≥128, el punto físico, el contraste de las aberturas, la diferencia de anchura entre medias y pesadas y las guías `-P` en las miniaturas de 180 × 180.

## Simulación y compra

`ensayar.cpp` se enlazó contra el motor 0.11.4 y devolvió código 0 en la base y en la candidata. Sobre veintidós combinaciones de nave y arma probó las orientaciones 0°, 75° y 210°. Verificó el punto de aparición del proyectil, el giro, los fotogramas, el consumo de munición, el daño configurado y el enganche de Remos con un bulto de carga. Los datos mecánicos del ensayo coincidieron después de excluir únicamente las rutas de sprite impresas.

Thunderbolt Shield registra 2145 de escudo y 845 de casco. Su par Hull invierte los valores. Punisher Shield registra 1815 de escudo y 715 de casco, invertidos en Hull. Las dos baterías consumen una carga por disparo en las combinaciones probadas. Deluge consumió tres cargas por ráfaga y Saturation XL, cuatro, con ambas clases de carga. En ambos estados del juego, la prueba de láser minero cargó el proyectil y constató que puede colisionar con minerales y que inflige daño minero; el ensayo no mide tiempos de extracción de una veta.

La prueba de tienda compró la Talon y verificó la instalación por ID. El segundo ensayo cargó la partida anterior creada por el motor usando la base y reconoció una Jotunn con las seis Talon instaladas. Las pruebas de vuelo generan una partida anterior reproducible en el perfil temporal de la base. En la revisión también se instalaron Thunderbolt y Remos en copias de prueba de una Jotunn y un Colonial Miner. El caso Saturation usa la Basestar de fábrica, con comprobación de consumo de ojivas tras el disparo en ambos lanzadores de prueba. Para compilar el ensayo, añade el archivo al proyecto del motor, con las mismas cabeceras, opciones C++20 y objetos de motor que un ejecutable de integración. Excluye el objeto de `main.cpp` del motor y conserva sus dependencias de enlace.

```bash
python docs/arsenal_propio/probar_vuelo.py --repo "$BASE_ES" --juego "$ES_0114" \
  --codigo-motor "$CODIGO_ES" --salida "$PRUEBAS/base" colonial-capital
python docs/arsenal_propio/probar_tienda.py --juego "$ES_0114" --codigo-motor "$CODIGO_ES" \
  --salida "$PRUEBAS/tienda" --partida "$PARTIDA_ANTERIOR"
```

## Capturas del motor

[La primera propuesta de la Talon sobre una Jotunn](talon-en-vuelo.jpg) muestra el original, el PNG de vuelo y un fotograma del framebuffer capturado en la prueba del motor. La parte ampliada procede del mismo fotograma y permite ver los casquillos centrales entre las guías laterales. La prueba completó despegue, mando de giro y fuego en ambas secuencias. El motor dibujó la torreta; el script solo leyó los píxeles de la ventana.

Los vídeos o capturas de taller que muestran el modelo grande sirven para evaluar dirección artística. La captura del motor sirve para comprobar su lectura sobre el casco a pocos píxeles.

Los ensayos gráficos de la primera propuesta completaron las cinco clases exigidas. La [hoja de vuelo inicial](vuelo.jpg) reúne Colonial Maul y Jotunn, Cylon Wraith y Jormung y Colonial Miner, junto con el BSG Colonial Ore Miner. La [lámina de montajes](montajes.jpg) muestra por separado los archivos base y nuevos a tamaño original y al doble, con fondos claro y oscuro.

La [comparación de esta revisión](ajustes-visuales.jpg) enfrenta ocho ejemplos de la propuesta original `e94e22c6` y el arte corregido. La cruz verde marca el origen calculado con el desplazamiento del arma y el tamaño efectivo del PNG.

En los perfiles de la revisión pasaron siete pruebas gráficas. Las dos baterías de misiles se probaron con consumo de ojivas, los dos láseres dobles dispararon sobre los fletadores de fábrica y las dos capitales probaron sus torretas pesadas. La Remos se montó en una minera y el ensayo de simulación confirmó su enganche en tres orientaciones. [Capturas de la revisión](vuelo-revision.jpg)

## Auditoría independiente de la revisión `d67592b`

Corrección gráfica `044e256`. La base `d80e31a`, la revisión recibida y la candidata se ejecutaron en árboles separados. El inventario de datos, los puertos de fábrica y las tablas del binario oficial coinciden. La frase previa sobre igualdad de los ensayos se refiere a la física. El banco imprime la ruta y las dimensiones del sprite. La auditoría los conserva en un CSV de arte separado.

La candidata reprodujo las 36 extracciones de la base en silicio, hierro y platino, con semillas 42, 43 y 44. El motor registró la rotura, los bultos y las unidades en bodega. Las 315 corridas de combate y tractor coinciden con la base, con conteo de munición por ID y daño aplicado. En tienda se confirmaron 13 compras y ventas, traslado de la Remos y reapertura de partida seguida de despegue y daño a una veta.

Los recorridos completos de vuelo y minería en el binario oficial siguen pendientes. La PR permanece en borrador. El informe incluye los comandos, A01–A11, T01–T10, resultados por caso y capturas crudas. [Auditoría y reproducción](auditoria/README.md) · [Matriz](auditoria/matriz.csv) · [Extracción](auditoria/mediciones/mineria.csv)
