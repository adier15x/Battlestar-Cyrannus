# Estado de la auditoría

**Borrador con cobertura parcial.** La [matriz](matriz-casos.csv) distingue resultados ejecutados de subcasos obligatorios pendientes. El [balance de los 30](balance-antes-despues.csv) incluye cada ID, precio, masa, espacio, atributos y su configuración representativa. Los máximos de ese archivo son estimaciones, incluso cuando se verificó una compra individual.

## Hallazgos

- **Nexo.** El texto original afirmaba que el sistema disipaba calor. El outfit declara `heat generation 0.8` y el motor suma esa cifra al calor durante la generación operativa. Se corrigió la descripción en el juego y en el catálogo. Los costes de reparación y regeneración y la generación de 0,8 calor por paso, equivalente a 48/s nominales, conservan sus valores. [Reproducción roja](evidencia/nexo-antes.log) · [Reproducción verde](evidencia/nexo-despues.log)
- **Argos en un Battlestar de partida preexpansión.** Los perfiles guardados en la revisión histórica conservaron las 16 y 24 bahías correspondientes y cero tomas. El taller rechazó la instalación aun con licencia. El motor serializa los atributos base del casco y reutiliza esa copia al cargar. En un casco de adquisición posterior, la compra, el rechazo de la segunda unidad, el reinicio y la venta restauraron la capacidad esperada. La compra, la venta y la recompra se comprobaron con reinicios de proceso en ambos portanaves. El traspaso mediante el stock del taller se conservó al reiniciar, y el intento en una Glaive sin toma se rechazó. [Código de carga y guardado del tag](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Ship.cpp#L922-L1065)
- **Disponibilidad posterior a #20.** Wayfarer añade stock de Banco Atlas y Nexo de forma condicional. Requiere control del bando, laboratorio listo, calibración DRADIS y estación operativa. El catálogo histórico describe los talleres de origen y el validador actual informa estas vías adicionales. [Stock y condiciones](../../../data/wayfarer_expansion.txt)

## Comparaciones ejecutadas

Se verificaron **30 compras y 30 ventas en cada revisión**, con cascos de producción y los talleres del catálogo correspondientes al escenario. El atributo aplicado al comprar y el coste efectivo se comprobaron en el juego. Los 30 resultados de tienda coincidieron entre la base y la candidata. [Atributos y saldos](evidencia/tienda-atributos.csv)

- **Cobertura estática.** El catálogo verifica 30 IDs y 60 PNG. El auditor de campañas revisó 1.098 misiones con cero errores estructurales. Quedaron registrados los avisos históricos y el patrón repetido adicional. [Inventario](evidencia/estatico-final.log) · [Auditoría actual](evidencia/estructura-final.log)
- **Cubierta.** En el banco se probaron ambos portanaves con 0, 1, 2, la mitad y el máximo de cazas, con equipo de fábrica, sin el reparador comparado y con Argos. Los registros incluyen el casco total recuperado, el momento de recuperación de cada caza y los recursos del portanaves. Para un caza con 50 de casco por recuperar, el Battlestar pasó de 26,08 con Control de Cubierta a 32,68 con Argos a los 30 pasos. Con 35 de daño inicial en el portanaves, solo quedaron 0,58 puntos para el caza en la misma ventana. Bajo impactos continuos, Argos dejó el Battlestar con 1.164,8 puntos de daño a los 360 pasos frente a 1.244 de fábrica. El caza acoplado conservó 68,016 puntos de daño en ambas configuraciones en ese momento. El casco del portanaves tiene prioridad. [Mediciones originales](../mediciones/motor-resultados.csv) · [Serie del candidato](evidencia/banco-candidata.csv)
- **Ascua.** Con carga eléctrica controlada y 30 segundos de empuje y giro en el Rhino, el déficit acumulado fue 5.206,5 de fábrica, 3.497,45 con el auxiliar EW02 y 0 con Ascua. Ascua terminó con 364,79 unidades de combustible frente a 580 con los controles. A 120 segundos, el Rhino con Ascua había consumido prácticamente todo el combustible y acumulaba 9.580,5 de déficit eléctrico, frente a 17.267,45 con el auxiliar. En el Halberd, las tres configuraciones cubrieron esa misma carga. El caso demuestra un beneficio en ese Rhino y justifica conservar los valores mientras se completa la comparación con armas reales. [Preexpansión](evidencia/banco-historica.csv) · [Base](evidencia/banco-base.csv) · [Candidato](evidencia/banco-candidata.csv)
- **Umbral de Ascua.** La expectativa inicial del banco falló con 0,119 unidades de combustible. El control obtuvo 0,0045 del sistema en el mismo paso. El motor aplica esa captación antes de comprobar el umbral de 0,12. El banco se corrigió para medir el combustible disponible tras la captación. La variante comprada y guardada ejecutó una prueba nativa de retirada y el juego impidió el salto al faltar combustible. El fixture emparejado de 115 unidades completó los controles de fábrica y auxiliar. La variante de Ascua de ese fixture terminó inicialmente por señal 11. La repetición aislada llegó al despegue, verificó combustible insuficiente y permaneció en el sistema de salida al recibir la orden. La señal inicial no se reprodujo. [Lectura de partida](evidencia/as02-supuesto-original.csv) · [Umbral verificado](evidencia/banco-candidata.log) · [Caso FTL con compra](evidencia/flujos-final-ftl-ascua.log)
- **Canales.** En los dos portanaves, Argos requiere retirar el reparador de fábrica. Una vez instalado, los cascos ensayados admiten Nexo o Ascua de forma individual y rechazan Fénix. En el Rhino ensayado, Ascua es legal con un depósito, Caldera o Helióstato en comprobaciones individuales. El auxiliar EW02, Atlas, Trama y Nexo compiten por potencia. [Presupuestos de instalación](evidencia/compatibilidad-base.csv)
- **Maniobras de Cerbero.** En 10 pares de duelos con IA, la Glaive de fábrica quedó incapacitada 10 veces. Con Cerbero quedó incapacitada 8 veces y en 2 cayó primero la Spectre. La repetición de la semilla 42 dio una incapacitación distinta con Cerbero. El ensayo se mantiene como exploratorio. [Pares](evidencia/duelos10-base.csv) · [Repetición](evidencia/duelos-base.csv)
- **Regresiones.** Pasaron las primeras entregas de suministro Colonial y Cylon con y sin depósito, los registros de ambas facciones, el perfil EW02 anterior y el lanzamiento y recuperación de cazas de fábrica. El caso incapacitado de Fénix agotó el límite en la primera tanda y pasó al aislarlo en el candidato. [Entregas](evidencia/campana-base.csv) · [Matriz](matriz-casos.csv)

La primera versión del fixture de captura de Argos usaba una variante de ensayo que se cargaba antes del casco base. La captura y el guardado preservaron el outfit, pero el casco de prueba carecía de toma. La repetición corregida verificó dos tomas de base y una libre tras capturar la Basestar. También verificó el casco y el Argos instalado después de cerrar y volver a cargar. [Captura](evidencia/captura-toma-argos-captura.log) · [Reinicio](evidencia/captura-toma-argos-captura-reinicio.log) Las ejecuciones gráficas concurrentes llegaron al límite de memoria de 16 GiB y el entorno registró 12 terminaciones por falta de memoria. Las repeticiones gráficas se pasaron a un proceso por vez.

Los ensayos de flota con semilla 42 incluyeron un portanaves, dos combatientes y un caza de cubierta por facción. En las cuatro variantes, el primer casco incapacitado fue colonial. El resultado no recoge las bajas posteriores ni demuestra una ventaja de un equipamiento. [Configuración Colonial](evidencia/flota-colonial.csv) · [Configuración Cylon](evidencia/flota-cylon.csv)

## Balance industrial y regresión cuantitativa

En el Accord Engineering Tender se verificaron las compras de 1, 2, un punto intermedio y el máximo previsto de cada acumulable. Al llegar al máximo, el taller rechazó una unidad adicional. Dársena deja la bodega en cero al montar la undécima unidad. Los 15 depósitos dejan 5 t libres. Las 12 unidades de Evacuación dejan 2 t libres, dan 144 literas brutas y requieren 12 plazas de servicio adicionales. Faltan las pruebas de carga y pasajeros reales, salvamento, escaneo móvil e irradiación con ese apilado. [Capacidades y cantidades](evidencia/industriales-capacidad.csv)

| Equipo industrial | Máximo de compra instalado en el Tender |
|---|---:|
| Dársena | 11 |
| Depósito intermodal | 15 |
| Caldera | 29 |
| Aduana | 48 |
| Helióstato | 19 |
| Evacuación | 12 |

En ambos portanaves, la interfaz nativa lanzó y recuperó dos cazas tres veces con una exposición ambiental acotada. Después de aterrizar y reiniciar el proceso se repitió un cuarto ciclo. El primer intento sobredosificó el peligro y se perdieron los dos cazas. Se acotó la dosis del fixture. La prueba de flota con daño de proyectiles, retorno y medición individual de reparación sigue pendiente. [Battlestar](evidencia/ciclos-acotados-argos-ciclos-colonial.log) · [Basestar](evidencia/ciclos-acotados-argos-ciclos-cylon.log)

El banco generó 2.703 filas en cada revisión, con el mismo SHA-256 en la base y en el candidato. El cambio de Nexo queda limitado a su descripción. [Base](evidencia/banco-base.csv) · [Candidato](evidencia/banco-candidata.csv) · [Manifiesto](manifest.json)

## Qué falta para cerrar

Completar la compra y el efecto operativo por ID, extender los traspasos y capturas de Argos a más rutas y cascos, ampliar la prueba FTL a varios saltos después de combates, y medir las combinaciones de energía, reparación y acumulación industrial. Completar maniobras, estados provocados por armas, flotas, abordaje con distintos inventarios y regresiones posteriores. El encargo focalizado excluye campañas enteras y dispositivos móviles.

[Comandos y fixtures](README.md) · [Valores antes y después](balance-antes-despues.csv) · [Matriz AR/AS/CO/RG](matriz-casos.csv)

La matriz contiene 193 PASS, 2 FAIL, 14 BLOCKED, 31 NOT RUN, 36 N/A. Los recuentos incluyen revisiones, semillas, rechazos de compatibilidad y ensayos iniciales repetidos.
