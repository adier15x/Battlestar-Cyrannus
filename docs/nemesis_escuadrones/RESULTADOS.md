# Resultados de validación

Base `a8e6fcde2c4ec2c169f17d3503897162fc813437`. Se usó Endless Sky 0.11.4.0 en Linux, con perfiles temporales y los recursos oficiales del AppImage. La [guía manual](PRUEBAS_JUGADORES_ES.md) incluye casos que requieren pilotar, forzar eventos de combate o recorrer decisiones de campaña.

| Comprobación | Método | Resultado |
| --- | --- | --- |
| Carga del complemento | Motor, `--parse-assets` | Carga completada sin errores. |
| Auditoría de campañas | Auditor original, modo estricto | 1.079 misiones y 2.808 dependencias. Cero errores estructurales. Las 38 observaciones preexistentes conservaron su número y categoría. |
| Disponibilidad del vuelo | Validador nuevo sobre los datos jugables | 1.090 variantes con condiciones y manejadores coherentes. Se verificaron las 76 misiones propietarias de la reserva de cada facción y los 256 estados de ocupación por sala. |
| Recursos y balance | Comparación de exportaciones nativas | 1.139 filas de naves o variantes con equipo y 1.174 filas de equipamientos idénticas, con las definiciones del juego base incluidas. |
| Datos originales | Comparación de revisiones | Las 1.077 misiones previas conservan su identificador, pagos y rutas. Coinciden 870 definiciones de naves, equipamientos, flotas, puertos y otros datos principales. |
| Pruebas dirigidas de Némesis y escuadrones | Motor, 15 escenarios por facción | Los 30 escenarios verificaron ofertas, objetivos de NPC, reintentos, fechas, aborto, guardado, recuperación o reserva de vuelo según el caso. |
| Regresión demostrada sobre la base | Motor, mismos escenarios dirigidos | En la base, una baja y una captura marcadas recibían `returned = 1` al vencer el evento. También persistía una reserva sin misión activa. Los escenarios corregidos esperan que esas marcas se limpien. |
| Rivalidades paralelas de Frontier | Motor, escenarios existentes | Las persecuciones `tauron_pursuit` y `echo_pursuit` completaron sus dos fases y el cierre. |

## Alcance de las pruebas dirigidas

Las pruebas de Némesis abren las ofertas reales de XVIII, XIX y XX con perfiles de campaña preparados. El motor genera y serializa los NPC. La prueba lee ese estado para comprobar qué contrincante quedó activo y qué objetivo se asignó. Los reintentos usan marcas de pérdida ya preparadas. Se comprobó el aborto de la tregua con la interfaz del motor y se recargaron partidas con la tregua aún activa. Para el informe final se prepararon copias de los guardados con los objetivos de Ragnar resueltos. Tras volver a aterrizar en la base, el motor completó XX, anotó el cierre y conservó la decisión de tregua o duelo que correspondía. Esta prueba verifica la entrega del informe con los objetivos preparados.

Las pruebas médicas usan las ocho definiciones reales de recuperación, disparadas por misiones de prueba que preparan una baja, una captura, una reparación, un plazo que sigue abierto y un ingreso sin plazo guardado. En las dos facciones se vuelven a programar altas del mismo piloto en tres ciclos. Las muertes y capturas de esos escenarios se representan con estados preparados. Los perfiles se crean y se descartan de forma aislada.

Persisten casos manuales para la destrucción del rival por terceros, la captura física en combate, la pérdida del convoy y los recorridos completos de las campañas, incluida la evacuación opcional de Ragnar XV. La compatibilidad se comprobó mediante estados heredados preparados y lectura de guardados nativos del conjunto de pruebas. Quedan pendientes partidas antiguas de jugadores y Android.
