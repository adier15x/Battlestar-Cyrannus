# Serie 08 · Carabina de abordaje y torre Undertow

Sobre la [serie 07 en cf4b312](https://github.com/adier15x/Battlestar-Cyrannus/commit/cf4b3123bde9a8cc72ac1c3e0d21cedd6643034c), rama de partida `arte/arsenal-final`. Esta serie añade una miniatura en dos resoluciones y un montaje de vuelo. Las dos líneas funcionales del complemento son referencias a imágenes.

![Carabina del Archivo y torre Undertow. Abajo, fotogramas de la Eclipse](muestra.png)

La parte superior combina las texturas propias. La inferior muestra recortes del motor ampliados 4× sin interpolar.

## Carabina del Archivo

[Archive Breach Carbine](../../../../data/palimpsest.txt#L89-L98) reutilizaba la imagen genérica de un rifle láser. Su nueva silueta muestra una culata abierta, una célula de energía y una mira elevada. Las piezas de cerámica clara y latón y los anillos violetas la vinculan con la [lanza del Archivo](../../../../images/outfit/cyrannus_arsenal/archive_lance.png). El encuadre deja libre el nombre en la cuadrícula.

- [Tienda antes](pruebas/tienda-antes.png) · [Tienda ahora](pruebas/tienda-ahora.png). La carabina está seleccionada en ambos paneles.
- [Modelo editable de Blender](carabina.py) · [Render maestro](carabina.png). Cámara ortográfica, tres luces de área, Blender 4.3.2 y Cycles CPU con 64 muestras. La escena se reconstruye por código.
- Texturas en [180×180](../../../../images/outfit/cyrannus_arsenal/archive_breach_carbine.png) y [360×360](../../../../images/outfit/cyrannus_arsenal/archive_breach_carbine@2x.png). El exportador reduce el maestro de 720×720 a 360 y después a 180. Conserva el coste de 190 000 créditos, el ataque de abordaje de 2,6 y la defensa de 1,55.

## Torre de extracción Undertow

La [definición](../../../../data/undertow_prelude.txt#L25-L48) ya tenía giro y proyectil. Faltaba la imagen que [Ship.cpp](https://github.com/endless-sky/endless-sky/blob/406661ebc4920816d02ac66e7e89e18554cfe0c8/source/Ship.cpp#L2222-L2241) coloca sobre cada puerto. El desplazamiento de la boca sigue en cero. La lente ámbar está centrada en el pivote y las guías blancas señalan hacia delante sin tapar el haz. El [dibujo cenital](piezas.py) genera un [PNG de 26×30](../../../../images/hardpoint/cyrannus/undertow_extraction_turret.png) a resolución nativa. La miniatura de tienda de la serie anterior sigue intacta.

| Nave | Puertos de fábrica | Antes | Ahora | Secuencia con un ejemplar aislado |
|---|---:|---|---|---|
| Husk | 2 | [Casco](pruebas/Husk-antes.png) | [Casco](pruebas/Husk-ahora.png) | [Cinco rumbos](pruebas/undertow-2.png) |
| Maw | 4 | [Casco](pruebas/Maw-antes.png) | [Casco](pruebas/Maw-ahora.png) | [Cinco rumbos](pruebas/undertow-3.png) |
| Eclipse | 6 | [Casco](pruebas/Eclipse-antes.png) | [Casco](pruebas/Eclipse-ahora.png) | [Cinco rumbos](pruebas/undertow-4.png) |

**Energía de fábrica.** En 90 pasos con el disparo primario activo, la Eclipse produjo 15 disparos de extracción. Husk y Maw produjeron cero en ambas versiones. Carecen de almacenamiento y alcanzaron 18,2 y 44 unidades de energía respectivamente, frente a las 88 del disparo. En las pruebas aisladas de esas dos naves el banco instaló una LP036a temporal. Los perfiles de fábrica se capturaron antes, con todo su equipamiento original. No se cambió el balance de las naves.

## Verificación

[Registro común de ambas versiones](pruebas/trazas.txt) · [Banco de pruebas](../septima/banco.cpp) · [Comparación de capturas](evidencia.py).

- Endless Sky 0.11.4, Linux, Xvfb 2048×1280, Mesa 25.0.7 llvmpipe. Interfaz al 100 %, zoom 1, filtro lineal, semilla 42. El banco lee el framebuffer a 1880×1110 en tienda y 1320×800 en vuelo. SDL avisó que no podía cambiar la sincronización vertical. Las mediciones usan pasos del motor.
- **35 ensayos por versión** en 0°, 90°, 180°, 270° y 45°. Los 25 de Undertow incluyen las tres naves de la tabla y las coloniales [Halberd](pruebas/undertow-0.png) y [Glaive](pruebas/undertow-1.png). Los diez controles con Proton Turret en [Halberd](pruebas/control-0.png) y [Glaive](pruebas/control-1.png) conservaron idénticos píxeles en reposo.
- En todas las secuencias aisladas hubo giro y disparo. Error de salida cero y deriva del pivote inferior a 0,001. En las tres vistas de fábrica, las diferencias se limitan a una zona de 20×20 píxeles alrededor de cada uno de los doce puertos. Las trazas coinciden exactamente. En las filas `FABRICA` se registran nave, disparos, energía máxima observada y coste por disparo. El formato de `CASO` sigue la [cabecera de la serie 07](../septima/pruebas/casos.csv).
- El AppImage 0.11.4.0 analizó los recursos sin errores. Los listados de armas y naves conservaron idénticos bytes. El validador verificó 741 PNG, 118 archivos de datos y 42 siluetas distintas. Dos regeneraciones completas reprodujeron inventario, datos y los 741 PNG. Quedan fuera la campaña manual y las pruebas en GPU dedicada y pantalla HiDPI física.

## Reproducción

Usar el [entorno de la guía común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento). Desde la raíz del complemento, definir rutas absolutas para `TMP` (directorio vacío externo), `ES` (fuentes de Endless Sky 0.11.4) y `APP` (AppImage extraído). El maestro incluido permite omitir Blender.

```bash
set -eu
D=docs/arsenal_propio
T=$D/torretas
S=$T/octava
export PYTHONDONTWRITEBYTECODE=1
git worktree add --detach "$TMP/serie7" cf4b3123bde9a8cc72ac1c3e0d21cedd6643034c
git worktree add --detach "$TMP/historico" d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef
# Para editar el modelo
# blender -b -t 4 --python-exit-code 1 -P "$S/carabina.py"
python "$T/exportar.py" --octava
python "$D/validar.py" --base "$TMP/historico" --juego "$ES"
bash "$T/compilar.sh" "$ES" "$TMP/banco" "$APP" "$T/septima/banco.cpp"
export TORRETAS_TSV="$PWD/$S/catalogo.tsv"
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
    "$TMP/banco" "$ES" "$TMP/serie7" "$TMP/anterior"
xvfb-run -a -s "-screen 0 2048x1280x24" bash "$T/ensayo.sh" \
    "$TMP/banco" "$ES" "$PWD" "$TMP/actual"
python "$S/evidencia.py" "$TMP/anterior" "$TMP/actual"
```

Para verificar las dos regeneraciones y los listados del AppImage, seguir los bloques de `preparar.py` y `listar` de la [guía común](../PRUEBAS.md#reproducción-desde-la-raíz-del-complemento) con `"$TMP/serie7"` como versión anterior. La ruta nueva del montaje se inserta en el bloque del arma a partir del proyectil original. El inventario identifica esa fila como «añadido» porque no existía textura que sustituir.
