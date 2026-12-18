# Auditoría del arsenal español de Cyrannus

La [PR #29](https://github.com/adier15x/Battlestar-Cyrannus/pull/29) sigue en borrador. Base `d80e31a9d809d1f9a4b54476cd6abd5cc9d78cef`, revisión recibida `d67592bdf39f2d5ef2272cc63f0ca715ffb95d78`, corrección gráfica `044e2565d3be5a908214b5510402c15bb06b5253`. El commit documental añade el banco y sus evidencias sobre ese árbol. El diff de `data/` entre la revisión recibida y la corrección está vacío.

## Cambios de arte

- **R2Dual, G2Dual, BC Cylon Dual y R4Dual.** Dos guías legibles convergen en la boca que usa el motor. Las guías Cylon tienen un perfil curvo. R4 mantiene su cuerpo ancho con 160 píxeles de alfa ≥128. El haz dual Cylon tiene un núcleo rosado, con cadencia, lienzo y colisiones originales.
- **BC col y BC cyl Mining Laser Turret.** Cabezal único y bastidores de maquinaria distintos. La Colonial tiene lados rectos y ocre. La Cylon tiene patas curvadas, acabado metalizado e indicadores rojos. Las miniaturas reflejan esa distinción a 1× y @2x.
- **Cylon Heavy Missile Battery.** El cierre alargado refuerza el contraste con el perfil ancho de la homóloga Colonial. La coincidencia entre sus contornos cayó de 0,993 a 0,812 con alfa ≥128. La boca sigue centrada y las versiones Shield/Hull de cada facción usan el mismo montaje.

Las fichas cubren los 20 chasis balísticos, las 12 baterías y los nueve útiles/ópticas restantes. El recorte de casco en la hoja estática usa un puerto de serie identificado. Los puertos sin instalación declarada se prueban en un casco compatible. La copia anotada señala el pivote en ámbar y el origen en turquesa. Los 41 montajes tienen un único PNG nativo de vuelo. El ×2 o ×3 de las láminas es una ampliación de inspección. Las miniaturas sí tienen sus propios recursos @2x. Talon y Eradicator retienen contornos cercanos con materiales y detalles distintos. Se conservó el arte aprobado de Saber, Eradicator, EW02 y Remos. [Láminas de los 41 montajes](laminas/) · [Antes y después](laminas/correcciones.png) · [Orígenes](mediciones/siluetas.csv) · [Pares de siluetas](mediciones/pares-silueta.csv)

## Matriz de aceptación

| ID | Estado | Resultado |
| --- | --- | --- |
| A01 · P0 | APROBADO | AppRun 0.11.4 carga los tres árboles. Las 385 líneas de armas y 1.148 de naves son iguales byte por byte. El diff semántico coteja IDs, equipo de fábrica, puertos, armas, munición, audio y efectos. |
| A02 · P1 | APROBADO | 177 IDs de arsenal, 41 montajes, 174 miniaturas nuevas, 3 conservadas y 6 armas heredadas. Se comprobaron 23 alias de efecto equivalentes y se regeneraron 738 PNG sin diferencias de bytes. |
| A03 · P1 | APROBADO | Fichas de los 41 montajes, alfa, origen, huella y lectura a 1×. El criterio artístico final queda a revisión del mantenedor. |
| A04 · P0 | APROBADO | Puertos y offsets idénticos. Orígenes cotejados con la huella visible. Disparos con puertos reales en cinco rumbos por caso. |
| A05 · P1 | BLOQUEADO | Framebuffer a zoom 1,0 y 1,7. Falta completar los recorridos del binario oficial y comprobar pantalla de alta densidad. |
| A06 · P0 | APROBADO | 315 corridas por estado. Las 24 variantes Shield/Hull de baterías se probaron por separado con consumo por ID, agotamiento, recarga y daño aplicado. |
| A07 · P0 | BLOQUEADO | Rotura y recogida aprobadas en el motor enlazado. La ejecución de contraste del recorrido completo con AppRun no terminó. |
| A08 · P0 | APROBADO | Mineral real con y sin Remos, dentro y fuera de alcance, bodega llena, pérdida de enganche, reenganche y recogida. Coincide con la base. |
| A09 · P0 | APROBADO | Compra de Talon y lectura de partida anterior con AppRun. El banco amplía a 13 IDs, transferencia, cierre y reapertura, despegue y uso real del láser guardado. |
| A10 · P1 | BLOQUEADO | Fuentes, datos e imágenes con hashes. Pendientes las secuencias completas de AppRun y la comprobación en alta densidad. |
| A11 · P0 | APROBADO | PR abierta en borrador. La rama base se conservó. |

[CSV de aceptación](matriz.csv) · [Cobertura y mediciones](mediciones/) · [Registros íntegros](evidencias/) · [SHA-256](SHA256SUMS)

## Minería continua y Remos

El banco enlaza los objetos originales de Endless Sky. En la Prospecting Skiff se sustituye el minero Colonial por el Cylon en su puerto real. Se aíslan tres vetas nativas por corrida, con semillas 42, 43 y 44, dos facciones y dos condiciones de recogida. El motor avanza disparo, colisión, daño, rotura, generación de bultos y entrada en bodega. La tercera veta exige 33,0 a 38,1 segundos de extracción continua a 60 ticks por segundo.

| Mineral | Vetas por estado | Ticks hasta romper | Bultos por veta | Unidades generadas | Unidades recogidas |
| --- | ---: | ---: | ---: | ---: | ---: |
| Silicio | 12 | 216–224 | 2–4 | 10–20 | 5–20 |
| Hierro | 12 | 763–920 | 2–5 | 8–21 | 5–16 |
| Platino | 12 | 1.978–2.283 | 1–3 | 2–11 | 1–11 |

Las 36 filas de cada árbol coinciden en estado inicial, impactos, tiempos, daño, energía, calor, carga y mineral restante. Para controlar la comparación se sustituye el láser por Remos en el mismo puerto durante la recogida de la primera veta. Las otras dos se recogen manualmente en ambas condiciones. Se prueba aproximación oblicua, bodega llena y reanudación tras liberar espacio. Las métricas de comparación corresponden a los perfiles sin renderizado. La visualización registra su propia secuencia, con diferencias de RNG después de la primera veta. Las capturas crudas salen del framebuffer del motor con `glReadPixels`; el aumento de bodega se verifica en la traza. [108 filas](mediciones/mineria.csv) · [Secuencia visual](capturas/mineria.png) · [PNGs completos](capturas/raw/)

## Combate y tienda

El blanco tiene escudo y casco sin regeneración. Cada corrida aísla un equipo y usa 0°, 90°, 180°, 270° o 45° con el casco en movimiento. Las torretas siguen un blanco descentrado. El CSV distingue arma lanzada, colisión y daño aplicado. Las 310 filas de disparo y las cinco de tractor coinciden con la base. Thunderbolt y Punisher consumieron dos unidades por recorrido de agotamiento, Deluge seis y Saturation ocho. El homólogo quedó en tres. Cada cargador se dejó vacío, se volvió a intentar el disparo y se probó de nuevo con una unidad cargada. [Matriz por arma y rumbo](mediciones/combate.csv) · [Capturas Colonial y Cylon](capturas/facciones-vuelo.png)

El panel usa los catálogos de Caprica, Baliza de Virgon, Armistice Customs Ring, Fleet Control y Ash Refinery Anchorage. Los mineros de fábrica carecen de oferta en los catálogos activos. Para medir la venta y el reembolso se habilitaron los dos IDs en un puerto exclusivo del fixture. Se proporcionaron las licencias originales cuando el equipo las exige. La Remos pasa de la escolta a la Jotunn vía bodega. La partida conserva tres naves, el láser, la Remos, munición Shield y tres unidades de hierro. Un segundo proceso carga la partida, la nave despega y se registran 1,9 puntos de daño a una veta. Ambos pilotos guardados son sintéticos. [Tienda](mediciones/tienda.csv) · [Reapertura](evidencias/candidata/reapertura.log) · [Partidas](fixtures/)

## Hallazgos T01–T10

| ID | Resolución |
| --- | --- |
| T01 | Rotura y recogida reales con traza. Pendiente el recorrido completo en AppRun. |
| T02 | La llegada a vuelo se distingue de la aparición de proyectil, colisión y daño. |
| T03 | Contadores separados Shield/Hull, intento vacío y reabastecimiento. |
| T04 | Remos atrae y recoge mineral de una veta. La carga llena deja el mineral fuera. |
| T05 | Se instalaron las armas en puertos de las naves cargadas y se avanzó el motor. Los 22 casos aislados se mantuvieron como referencia. |
| T06 | Se contrastó el origen con la huella. El CSV distingue semejanza de contorno y posición. |
| T07 | Controles de alfa real, fondos contrastantes, ópticas y miniaturas de variantes. |
| T08 | Índices con fase, tick, rumbo, zoom y hash. Las capturas oficiales completas y alta densidad siguen pendientes. |
| T09 | Compra, venta, reembolso, transferencia, cierre, nueva carga y uso posterior para la familia minera del fixture. |
| T10 | Se conservaron por separado rutas/dimensiones, datos de los disparos y tres ángulos del tractor por estado. |

Los avisos de máscara de casco a ciertas escalas se repiten en base y candidata. Las ejecuciones con código 124 se agotaron en el corredor de prueba oficial. El reintento Cylon en serie llegó al vuelo en el binario oficial. La primera serie de vuelo se interrumpió por presión de memoria con varias instancias de carga gráfica simultáneas.

## Reproducción

AppRun corresponde a Endless Sky 0.11.4.0, SHA-256 `0c7e17cea06fa7edc00aa185f9466118412c754af84caccb6c22fe176f59d0ea`. El banco usa la fuente `406661ebc4920816d02ac66e7e89e18554cfe0c8`. El permiso de acceso a estado privado se aplica a la unidad de traducción del banco. Los objetos del juego permanecen intactos. [Entorno](evidencias/entorno.txt)

~~~bash
A=docs/arsenal_propio/auditoria
cmake -S "$FUENTE" -B "$BUILD" -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=OFF
cmake --build "$BUILD" --target EndlessSky
python "$A/compilar.py" "$BUILD" "$TMP/banco"
python "$A/compilar.py" "$BUILD" "$TMP/original" --fuente docs/arsenal_propio/ensayar.cpp
python "$A/casos.py" > "$TMP/casos.tsv"
for repo in "$BASE" "$REVISADA" "$PWD"; do
    estado=$(git -C "$repo" rev-parse --short HEAD)
    python "$A/ejecutar.py" "$repo" "$ES" "$TMP/$estado-mineria" --original "$TMP/original" --banco "$TMP/banco"
    python "$A/ejecutar.py" "$repo" "$ES" "$TMP/$estado-combate" --banco "$TMP/banco" --casos "$TMP/casos.tsv"
done
python "$A/ejecutar.py" "$PWD" "$ES" "$TMP/tienda" --banco "$TMP/banco" --tienda
python "$A/semantica.py" "$BASE" "$PWD" "$ES" "$TMP/diff-visual.csv"
python docs/arsenal_propio/validar.py --base "$BASE" --juego "$ES" --repo "$PWD"
python "$A/laminas.py" "$PWD" "$REVISADA" "$TMP/laminas"
python "$A/mineria_oficial.py" "$PWD" "$ES" "$FUENTE" "$TMP/oficial" colonial
python "$A/mineria_oficial.py" "$PWD" "$ES" "$FUENTE" "$TMP/oficial" cylon
~~~

Para capturar, repetir con `--capturas DIRECTORIO --zoom 1.0` y `--zoom 1.7`. Los índices enlazan las fases con sus PPM. La tabla de cobertura exige la presencia de cada fase por rumbo y caso. El banco sincroniza la cámara del recorrido con el hilo principal para evitar estelas ajenas al vuelo observado. Se conservan PNG sin anotaciones de las fases esenciales. Ejecutar `probar_tienda.py --repo "$PWD" --juego "$ES" --codigo-motor "$FUENTE" --partida "$A/fixtures/partida-base-oficial.txt" --salida "$TMP/tienda-oficial"` para repetir la compra y la partida anterior con AppRun. Para regenerar el arte, ejecutar `preparar.py --base "$BASE" --juego "$ES"` desde un árbol temporal. Comparar rutas, PNG, píxeles decodificados, `recursos.json`, `inventario.csv` y `audio.csv`. En esta máquina las pruebas gráficas oficiales requieren ejecución en serie por memoria. [Capturas](capturas/) · [Regeneración](evidencias/candidata/regeneracion.log)
