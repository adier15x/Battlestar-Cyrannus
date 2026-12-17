# Estado de la auditoría

**Borrador con cobertura parcial.** La [matriz](matriz-casos.csv) distingue resultados ejecutados de subcasos obligatorios pendientes. El [balance de los 30](balance-antes-despues.csv) incluye cada ID, precio, masa, espacio, atributos y su configuración representativa. Los máximos de ese archivo son estimaciones, incluso cuando se verificó una compra individual.

## Hallazgos

- **Nexo.** El texto original afirmaba que el sistema disipaba calor. El outfit declara `heat generation 0.8` y el motor suma esa cifra al calor durante la generación operativa. Se corrigió la descripción en el juego y en el catálogo. Los costes de reparación y regeneración y la generación de 0,8 calor por paso, equivalente a 48/s nominales, conservan sus valores. [Reproducción roja](evidencia/nexo-antes.log) · [Reproducción verde](evidencia/nexo-despues.log)
- **Argos en un Battlestar de partida preexpansión.** Un perfil guardado con el casco de producción en la revisión histórica cargó con 16 bahías y cero tomas. El taller rechazó la instalación aun con licencia. El motor serializa los atributos base del casco y reutiliza esa copia al cargar. En un casco de adquisición posterior, la compra, el rechazo de la segunda unidad, el reinicio y la venta restauraron la capacidad esperada. El otro portanaves y los ciclos adicionales se registran por separado en la matriz. [Código de carga y guardado del tag](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Ship.cpp#L922-L1065)
- **Disponibilidad posterior a #20.** Wayfarer añade stock de Banco Atlas y Nexo de forma condicional. Requiere control del bando, laboratorio listo, calibración DRADIS y estación operativa. El catálogo histórico describe los talleres de origen y el validador actual informa estas vías adicionales. [Stock y condiciones](../../../data/wayfarer_expansion.txt)

## Balance y efectos

La compra mide tanto el saldo como un atributo aplicado al casco, y la venta vuelve a comprobar que se libera el recurso consumido. La prueba de presión histórica y las muestras de recursos son ensayos del motor con carga controlada. Los duelos, los saltos y las recargas son ejecuciones separadas del juego. No hay un ajuste numérico de balance en esta PR.

| Grupo | Evidencia y límite |
|---|---|
| Argos | Comprar en un casco posterior a la expansión consume la única toma. Al vender se resta 0,42 de reparación por paso y vuelve la toma. El defecto de compatibilidad queda reproducido para el casco guardado en la base histórica. Faltan transferencia, captura y ciclos completos de flota con daño de combate. |
| Ascua | La medición histórica de empuje continuo consumió unas 215 unidades en 30 s. La prueba integrada actual agotó la reserva útil para un salto en el perfil de Ascua. Un valor de batería final por sí solo no mide energía útil. Faltan la retirada bajo fuego y combinaciones con Fénix y equipos industriales. |
| Combate | El duelo usa trayectoria, IA y colisión del motor. La pareja inicial, semilla 42, terminó con la Glaive incapacitada tanto de fábrica como con Cerbero. Ese resultado no estima el daño por impacto ni demuestra un cambio en probabilidad. |
| Regresión | Pasaron la primera entrega Colonial y la Cylon con y sin depósito, la prueba de portanaves de fábrica y la carga del perfil EW02. Los casos pendientes de abordaje y salvamento móvil siguen indicados en la matriz. |

## Qué falta para cerrar

Completar la compra y efecto operativo por ID, transferir y capturar Argos por las vías del motor, ampliar el salto FTL a rutas y reservas emparejadas, y medir las combinaciones de energía, reparación y acumulación industrial. Completar maniobras, estados provocados por armas, flotas, abordaje con distintos inventarios y regresiones posteriores. El encargo focalizado excluye campañas enteras y dispositivos móviles.

[Comandos y fixtures](README.md) · [Valores antes y después](balance-antes-despues.csv) · [Matriz AR/AS/CO/RG](matriz-casos.csv)
