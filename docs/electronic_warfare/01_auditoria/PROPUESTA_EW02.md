# Propuesta técnica para Electronic Warfare 02

Probar primero una computadora de reconocimiento, una de defensa electrónica y una de gestión energética. La unidad de diseño será una función medible por módulo. Los nombres provisionales a continuación son propuestas de Cyrannus. Las denominaciones históricas documentadas tienen su propio catálogo.

| Propuesta | Función | Atributos candidatos | Validación |
|---|---|---|---|
| Procesador de reconocimiento | Acortar la inspección de una nave o ampliar su alcance | `outfit scan power`, `outfit scan efficiency`; una variante de carga separada | Distancia de inspección con potencia 0, 4 y 25; medir tiempo, opacidad y facilidad de uso con contacto hostil |
| Procesador de contramedidas | Defender de una señal o un estado concreto | `radar jamming` para misiles o `ion protection` para ionización, en módulos separados | Comparar proyectiles con y sin radar y medir el tiempo de recuperación de energía |
| Regulador auxiliar | Sostener funciones de mando con un coste visible | `energy generation`, `energy capacity`, `energy consumption`, `heat generation` | Ciclos de maniobra y disparo, coste de oportunidad, refrigeración y reserva real |

## Especialización por casco

- **Raptor y Heavy Raider**. Probar una configuración de reconocimiento ligera que deje capacidad para motores y armamento básico. Comparar artillería y embarcadas como alternativas. Evitar que una computadora quepa por casualidad en la academia con la misma carga que una variante avanzada.
- **Glaive y Spectre**. Probar el mismo número de opciones de mando en cada facción, con posibilidades de reconocimiento o contramedidas distintas. Conservar su ventaja en volumen disponible y tamaño relativo. Evaluar el rendimiento por tarea contra Vanir y Hel a igual presupuesto, con y sin escáner, bajo misiles y en una escolta larga. Medir finalización de misión, daño recibido, calor y coste por salida. El objetivo es conservar una razón de uso de cada nave durante toda la campaña.
- **Vanir y Hel**. Probar especializaciones de línea con un compromiso claro entre escaneo, defensa y potencia sostenida. Tienen margen general menor que el Glaive/Spectre en el stock auditado, y las dos variantes base tienen 0 de capacidad libre de armamento. Evitar que una ampliación simultánea de capacidad de armas y computadoras borre ese compromiso.
- **Pathfinder, Wayfarer y escoltas NPC**. Probar una ruta de equipamiento por separado. El casco otorgado por misión, su identificación y el registro de custodia requieren persistencia. Las capacidades de una nave NPC deben resultar útiles para su IA y su rol asignado.
- **Inspiración Deadlock**. Usar funciones de mantenimiento de embarcadas, escaneo y protección pasiva para representar Tech Bay o Engineering. Dejar identificación compartida, auras, refuerzo remoto y hackeo selectivo para trabajos con soporte explícito del motor.

## Presupuesto y criterios de aceptación

Crear una capacidad de prueba positiva en cascos seleccionados y consumirla con un atributo negativo en cada módulo. Hacer una simulación con 0, 1 y 2 unidades de capacidad y comprobar compra, venta, sustitución, acumulación y persistencia. La regla de instalación está documentada en el motor. Cualquier distribución de fábrica debe quedar dentro de la capacidad y anotar qué sistemas ocupan el presupuesto. [Capacidades verificadas](capacidades_motor.md)

Registrar precio, masa, espacio y variación energética y térmica. Probar el escaneo con objetivos equivalentes, el jamming con misiles de distinto seguimiento y la defensa de ion con y sin protección. Usar un grupo control con los cascos actuales. Incluir una comprobación de que la versión avanzada cambia de forma útil una tarea además de aumentar estadísticas generales.

Probar primero en el motor de referencia y luego en el APK Android seleccionado. En Android comprobar la interfaz de tienda, el mensaje de capacidad insuficiente, el control táctil de escaneo, el rendimiento con flotas y la recarga de partidas en vuelo. Las ideas de Boss Loot se limitan a patrones de atributo y posibles recursos con procedencia verificada. [Catálogo de Boss Loot](catalogo_boss_loot.csv)
