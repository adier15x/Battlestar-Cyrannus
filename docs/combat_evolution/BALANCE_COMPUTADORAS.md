# Balance de computadoras

Se conservan los ocho identificadores coloniales y ocho cylon, con las tiendas de Picon Orbital Yards y Bastion Service Array, la tienda de pruebas y sus licencias existentes. El CSV enumera masa, coste, espacio, canal, consumo, estado, presencia de fábrica y cascos con hueco directo. Los dos emisores forman parte de las 16 unidades auditadas y ocupan también un montaje frontal.

| Colonial | Cylon | Diferencia práctica |
| --- | --- | --- |
| DRADIS Pasivo | DRADIS Integrado | Potencia de equipo 28 frente a 19. Cylon añade potencia 9 de carga y mayor lectura táctica. El coste informático y el canal son compartidos. |
| Defensa Hermes | Recuperacion de Red | Hermes reduce pulsos entrantes y añade interferencia al seguimiento radar. Red extrae estados de ion, interferencia y descarga ya aplicados y produce calor al hacerlo. |
| Auxiliary Power Module | Reserva de Nodo | 57 de generación por segundo y 204 de calor/s frente a 520 de reserva y 14,4 de consumo/s. La reserva se vuelve más útil cuando el disparo y la maniobra coinciden. |
| Navegacion Inercial | Vector Harpy | Multiplicador de giro 0,11 frente a aceleración 0,10. Cada controlador usa su canal de control. |
| Mineral Analysis Module | Analizador Mineral de Red | Potencia minera 32 frente a 24. El segundo conserva lectura táctica 8. |
| Control de Cubierta | Mantenimiento Grav | Reparación continua adicional de 12 por segundo frente a 18 por segundo tras 90 ticks sin impacto. La reparación de alas deriva de la capacidad sobrante del portanaves. |
| Direccion de Tiro Artemis | Gestor Termico | Seguimiento de torreta 22 % frente a refrigeración activa máxima de 300 por segundo con el casco caliente. Ambos tienen consumo en la actividad correspondiente. |
| Proyector de Impulsos | Emisor de Fase | Alcance nominal 520 y recarga de 84 ticks. El colonial aplica ion e interferencia. El cylon aplica disrupción, frenado y descarga. Conservan poco daño directo. |

Los atributos personalizados se contabilizan como mínimos de instalación con `Outfit::CanAdd`. Para instalar hacen falta unidades de cómputo, canal, espacio y montaje si aplica. No se añadieron canales de capacidad múltiple. Las licencias controlan venta y quedan fuera del cálculo de compatibilidad puramente física. La venta devuelve la capacidad que ocupó el módulo.

La disrupción actúa sobre escudos presentes. La ralentización reduce giro y aceleración. La interferencia aumenta la probabilidad de que un disparo no se produzca durante su ciclo. Las resistencias retiran parte de los estados, mientras que la protección recorta el impacto inicial. Antes de la resistencia, el motor conserva un 99 % del estado por tick. Con un solo emisor y un impacto cada 84 ticks, el techo teórico de interferencia es aproximadamente 7 unidades tras impactos repetidos sin protección. El motor calcula para ese valor cerca de un 7 % de probabilidad de interrupción. Varias naves pueden acumular sus estados. [Outfit.cpp](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Outfit.cpp) · [DamageProfile.cpp](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/DamageProfile.cpp) · [Entity.cpp](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Entity.cpp) · [Ship.cpp](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Ship.cpp)
