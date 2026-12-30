# Dificultad de la campaña española

**La defensa de Ragnar en la VII merece la primera revisión de equilibrio.** Incluso con la escuadrilla, la Scythe consiguió ventaja en 1 de 20 ensayos y la Banshee en 2 de 20. En la XV importan la protección del primer transporte y la decisión de la XI. El combate final de la XXV dio mejores resultados con el equipo de la etapa.

Se probaron las dos rutas desde la academia hasta el cierre del cruce de los Zha'kor en Endless Sky 0.11.4. Se mantuvieron las fuerzas, los pagos y las condiciones de victoria originales. Los resultados miden la respuesta de la IA en situaciones controladas. Una partida humana continua, con economía, desplazamientos y decisiones libres, queda fuera de esta prueba.

## Resultados con la nave de cada etapa

Cada fracción indica cuántos combates acabaron con ventaja táctica. Los grupos pequeños sirven para detectar encuentros que conviene repetir.

| Encuentro | Colonial | Cylon | Qué cambia |
|---|---:|---:|---|
| III, sin escuadrilla → con ella | 0/5 → 5/5 | 4/5 → 4/5 | La intercepción colonial castiga volar en solitario. |
| IV, sin escuadrilla → con ella | 2/5 → 5/5 | 0/5 → 5/5 | Mantener el apoyo ayuda a proteger el prototipo. |
| Veterano 3, sin escuadrilla → con ella | 0/5 → 5/5 | 0/5 → 5/5 | Los dos cazas veteranos dependen del apoyo en esta formación. |
| VII, sin escuadrilla → con ella | 0/20 → 1/20 | 1/20 → 2/20 | Deben sobrevivir el prototipo y el remolcador. |
| VII, escolta avanzada con escuadrilla | 2/20 | 1/20 | Mejorar el casco por sí solo tiene poco efecto. |
| XV, con escuadrilla, transmisión → silencio en la XI | 2/20 → 5/20 | 3/20 → 10/20 | La decisión cambia los refuerzos de ambos bandos. |
| XX, duelo → tregua | 5/5 → 5/5 | 0/5 → 5/5 | La Fenrir sufre especialmente en el duelo. |
| XXII, rescate en Coldwell | 2/5 | 3/5 | Todos los reveses se debieron a la pérdida de la nave de socorro. |
| XXIV, primera variante | 5/5 | 5/5 | El blanco quedó inutilizado. Falta el abordaje. |
| XXV, cuatro formaciones juntas | 16/20 | 14/20 | Las variantes combinan tregua y escuadrilla. |

En la **VII**, con escuadrilla, la insignia quedó fuera de combate 10 veces en la ruta colonial y 11 en la cylon. Se perdió una nave protegida en otras 9 y 7, respectivamente. Conviene interceptar a los cazas cerca del remolcador. Antes de reducir el daño enemigo, probaría la posición inicial de la escolta con un piloto humano.

En la **XV**, el primer transporte tiene que regresar. Perder el segundo altera la XVII. La comparación con Battlestar y Basestar en la variante de silencio con escuadrilla dio 13/20 y 16/20. Todas sus derrotas se debieron a la pérdida del transporte. La potencia de fuego no garantiza la evacuación.

## Avance y sensores

- Los dos inicios pasaron la prueba de compra y activación del primer informe del proyecto. Se comprobaron 86 escalas por bando, incluidas las misiones I a XXV, servicio, asignaciones, Jano 06A, levantamiento, Archivo, frente y cierre del cruce. Las 172 devolvieron oferta, aceptación y espacio disponible en el motor.
- Para cada escala se prepara el puerto, la nave y un estado favorable derivado de las misiones anteriores. Se proyectan los eventos sin esperar su plazo, se fijan las asignaciones, 3.100.000 créditos y reputación 20. No se ejecutan todas las conversaciones, los trayectos, las bajas persistentes ni los finales alternativos. Las operaciones secundarias independientes y los trabajos repetibles no forman parte del itinerario.
- La auditoría estática abarcó las 1.098 misiones del complemento, con cero errores estructurales. Los avisos de revisión sobre licencias internas, patrones, recompensas y texto siguen siendo independientes de las pruebas de vuelo.
- Se comprobaron 25 misiones de escaneo de carga y 7 de equipamiento. En las 32, la versión anterior rechazaba el sensor alternativo y aceptaba el genérico en la bodega. Tras el cambio pasaron los 192 casos de aceptación, seis por misión. Se probaron el genérico instalado, Aduana o DRADIS pasivo según el objetivo, DRADIS integrado, el tipo equivocado, la pieza en bodega y la ausencia de sensor. La Vanir de control se preparó sin el DRADIS de serie y con una torreta antimisiles menos.
- En la Aesir y la Fenrir de serie hay que liberar espacio para el espectrómetro Aduana. Se retiró una torreta antimisiles pesada para comprobar la instalación. Los combates usan siempre la configuración de fábrica.

## Cómo leer el banco de combate

[Resumen por etapa y nave](resumen.tsv) · [Misiones de sensores](sensores.tsv) · [Mapa de campañas](../MAPA_CAMPANAS.md)

Se ejecutaron **2.110 combates** en 167 formaciones de 85 etapas, 42 coloniales y 43 cylon. Las demás escalas figuran como «solo escala». Cada formación se repitió con la nave de etapa y otra de comparación. En la VII se añadió la escolta avanzada. Las naves de comparación pueden requerir una licencia posterior o no cumplir los requisitos de la misión. En particular, la Aesir y la Fenrir sirven como referencia de potencia en la VII, que exige una escolta.

El generador lee los modelos de los NPC y agrupa en un solo campo los encuentros de cada etapa. Prueba dos conjuntos de decisiones, primero sin escuadrilla y luego con ella, y omite las formaciones idénticas. En la XV las variantes 1 y 3 corresponden a transmitir, la 2 y la 4 a guardar silencio. Las variantes 3 y 4 incluyen la escuadrilla. Las semillas van de 42 a 46, ampliadas hasta 61 en la VII y la XV.

El banco usa movimiento, colisiones, armas, daños e IA del motor. Normaliza personalidades, gobiernos y posiciones. Excluye tráfico, terreno, saltos entre sistemas y objetivos inertes sin combate. Las formaciones aproximan las condiciones de aparición. Los resultados pueden variar ligeramente entre compilaciones o procesos.

| Columna | Cuándo termina el ensayo |
|---|---|
| ventaja | Todos los blancos principales quedan inutilizados o destruidos y se conservan las naves obligatorias. |
| insignia | La nave de prueba queda inutilizada o destruida. |
| perdida | Se destruye un aliado obligatorio. |
| blanco destruido | Se destruye un objetivo que debía inutilizarse o abordarse. |
| limite | Pasan 5.400 pasos, equivalentes a 90 segundos, sin desenlace. |

Una ventaja no acredita la destrucción final de un objetivo, un abordaje, una reparación, un escaneo ni el regreso a puerto.

## Salvamento y custodia en Wayfarer

Estos encargos secundarios tienen una prueba independiente del recorrido principal. En la revisión anterior, el remolcador no se colocaba con las naves de la misión al despegar. Su aparición dependía de una condición que se activaba al entrar en Ragnar Belt. Además, la orden `staying` impedía seguir a la insignia hasta Wayfarer Hollow.

En las dos rutas, el remolcador espera averiado en Ragnar Belt. Selecciónalo y usa la orden de abordaje para repararlo. Espera a que entre en Wayfarer Hollow antes de aterrizar en Wayfarer Anchorage. La facción del remolcador debe ser amistosa o neutral al contratar el rescate para que el abordaje cuente como asistencia. La recompensa sigue siendo de 100.000 créditos. Si ya tenías el encargo antiguo activo, cancélalo y vuelve a aceptarlo después del plazo de siete días de juego desde la aceptación original. El motor conserva en cada partida la definición de las misiones ya aceptadas.

El modo `salvamento` del banco comprueba 36 casos en el motor. Se ejecutan entrega, pérdida y abandono para cada uno de los dos rescates y los diez intercambios. En los rescates se comprueban la aparición en Ragnar, la espera, la reparación mediante `Ship::Board`, los saltos del remolcador con la IA del juego, el pago, la liberación de la escuadrilla y el evento de reapertura. Se simulan el contacto de abordaje y los saltos de la insignia. El interceptor se retira de la prueba de navegación.

En los intercambios se comprueban la reserva de un prisionero, su devolución en caso de pérdida o cancelación, el escaneo de carga obligatorio, el pago de 60.000 créditos y el estado del personal recuperado. Los eventos de escaneo y destrucción se inyectan directamente en la misión. Estas pruebas no reproducen los controles de vuelo ni el combate.

## Repetir las pruebas

Desde la raíz del repositorio, definir BUILD con la compilación Ninja de Endless Sky 0.11.4 y RES con la carpeta de recursos de esa misma versión. Se necesita GCC o Clang con C++20. Solo la unidad del banco se compila con `-fno-access-control`.

```bash
set -eu
D="$PWD/docs/campaign_evolution/dificultad"
OUT=$(mktemp -d)
mkdir -p "$OUT/config/plugins/ZZBanco/data"
ln -s "$PWD" "$OUT/config/plugins/Battlestar-Cyrannus"
cp "$D/campo.txt" "$OUT/config/plugins/ZZBanco/data/"
python docs/arsenal_propio/auditoria/compilar.py "$BUILD" "$OUT/ensayo" --fuente "$D/combate.cpp"
python "$D/ruta.py" "$OUT"
export SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null LIBGL_ALWAYS_SOFTWARE=1
echo salvamento | "$OUT/ensayo" -c "$OUT/config" -r "$RES" > "$OUT/salvamento.log"
for grupo in Colonial Cylon sensores; do
    "$OUT/ensayo" -c "$OUT/config" -r "$RES" < "$OUT/$grupo.in" > "$OUT/$grupo.log"
done
"$OUT/ensayo" -c "$OUT/config" -r "$RES" < "$OUT/escenarios.tsv" > "$OUT/resultados.tsv"
python "$D/verificar.py" "$OUT"
echo "$OUT/resumen.tsv"
```

El verificador exige una respuesta por cada entrada y comprueba los resultados de oferta, aceptación, espacio y sensores. No impone un porcentaje de victorias. Para localizar las formaciones concretas se pueden consultar los archivos generados ruta.tsv y escenarios.tsv.
