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

Los proyectiles usan el tamaño original y los fotogramas conservan su sufijo de mezcla. Los seis modelos de láser con offset vertical de 9 unidades usan marcos de 18 o 36 píxeles originales. Los cinco de 18 píxeles tenían la boca física fuera del marco. El R4 de 36 píxeles sitúa la boca justo en el borde. Se ajustó el sprite hasta el límite del lienzo y se registró el desfase preexistente. El juego sigue calculando el origen con sus offsets originales. Para la Talon y las demás baterías de desplazamiento 4, la boca se posiciona en el píxel 21 de la altura original de 58. Los misiles de batería usan offset cero.

## Simulación y compra

`ensayar.cpp` se enlazó contra el motor 0.11.4 y devolvió código 0 en la base y en la candidata. Sobre dieciséis combinaciones de nave y arma probó las orientaciones 0°, 75° y 210°. Verificó el punto de aparición del proyectil, el giro, los fotogramas, el consumo de munición, el daño configurado y el enganche de Remos con un bulto de carga. Los datos mecánicos del ensayo coincidieron después de excluir únicamente las rutas de sprite impresas.

Thunderbolt Shield registra 2145 de escudo y 845 de casco. Su par Hull invierte los valores. Punisher Shield registra 1815 de escudo y 715 de casco, invertidos en Hull. Las dos baterías consumen una carga por disparo en las combinaciones probadas. Deluge consumió tres cargas por ráfaga y Saturation XL, cuatro, con ambas clases de carga. En ambos estados del juego, la prueba de láser minero cargó el proyectil y constató que puede colisionar con minerales y que inflige daño minero; el ensayo no mide tiempos de extracción de una veta.

La prueba de tienda compró la Talon y verificó la instalación por ID. El segundo ensayo cargó la partida anterior creada por el motor usando la base y reconoció una Jotunn con las seis Talon instaladas. Las pruebas de vuelo generan una partida anterior reproducible en el perfil temporal de la base. Para compilar el ensayo, añade el archivo al proyecto del motor, con las mismas cabeceras, opciones C++20 y objetos de motor que un ejecutable de integración. Excluye el objeto de `main.cpp` del motor y conserva sus dependencias de enlace.

```bash
python docs/arsenal_propio/probar_vuelo.py --repo "$BASE_ES" --juego "$ES_0114" \
  --codigo-motor "$CODIGO_ES" --salida "$PRUEBAS/base" colonial-capital
python docs/arsenal_propio/probar_tienda.py --juego "$ES_0114" --codigo-motor "$CODIGO_ES" \
  --salida "$PRUEBAS/tienda" --partida "$PARTIDA_ANTERIOR"
```

## Capturas del motor

[La Talon sobre una Jotunn](talon-en-vuelo.jpg) muestra el original, el PNG de vuelo y un fotograma del framebuffer capturado en la prueba del motor. La parte ampliada procede del mismo fotograma. Incluye un proyectil a la derecha de las piezas de proa. La prueba completó despegue, mando de giro y fuego en ambas secuencias. El motor dibujó la torreta; el script solo leyó los píxeles de la ventana.

Los vídeos o capturas de taller que muestran el modelo grande sirven para evaluar dirección artística. La captura del motor sirve para comprobar su lectura sobre el casco a pocos píxeles.

Los ensayos gráficos completaron las cinco clases exigidas. La [hoja de vuelo](vuelo.jpg) reúne Colonial Maul y Jotunn, Cylon Wraith y Jormung y Colonial Miner, junto con el BSG Colonial Ore Miner. La [lámina de montajes](montajes.jpg) muestra por separado los archivos base y nuevos a tamaño original y al doble, con fondos claro y oscuro.
