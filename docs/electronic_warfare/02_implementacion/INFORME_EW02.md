# Electronic Warfare 02

Implementación jugable para Battlestar Cyrannus 1.2.15, basada en `eeb27d3`. Esta revisión de `main` incluye la auditoría EW01 y las correcciones de la auditoría anterior. El motor de prueba fue Endless Sky 0.11.4 para Linux. [EW01](../01_auditoria/INFORME_EW01.md) · [PR #6](https://github.com/adier15x/Battlestar-Cyrannus/pull/6) · [PR #1](https://github.com/adier15x/Battlestar-Cyrannus/pull/1)

## A. Capacidad informática

Cada casco compatible declara `bsg computer capacity`. Cada módulo consume una o dos unidades y ocupa un canal de sensor, defensa, control, potencia o emisor. Cada canal disponible admite un solo módulo, incluso al mezclar equipos coloniales y cylon. El espacio de outfit, la masa y las monturas se consumen además de la capacidad informática. El outfitter nativo aplica los mínimos mediante `Outfit::CanAdd`. Los emisores requieren un montaje frontal y espacio de arma. [Regla del motor](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Outfit.cpp#L659-L683) · [Catálogo jugable](../../../data/electronic_warfare02.txt)

| Familia | Capacidad estándar | Capacidad Advanced | Decisión |
|---|---:|---:|---|
| Raptor / Heavy Raider | 2 | 3 | Sensores ligeros, con opción defensiva en la avanzada. Las embarcadas conservan un presupuesto de 1 |
| Glaive / Spectre | 4 | 5 | Mayor presupuesto y acceso a los cinco canales. Las avanzadas llevan sensor y protección o recuperación |
| Vanir / Hel | 3 | 4 | Mando de línea con el coste de oportunidad del espacio y menor capacidad informática que la escolta de mando |
| Wayfarer Command Glaive / Spectre | 5 | — | Reconocimiento de fábrica más dirección de tiro colonial o mantenimiento automatizado cylon |
| Vanir / Hel Pathfinder | 3 | — | Sensor de fábrica y opción de defensa. Conserva su casco de reconocimiento y su armamento |

Con 5 unidades, un emisor de 2, una defensa de 2 y un sensor de 1 ya agotan el presupuesto. Cambiar una computadora exige retirar el módulo del canal correspondiente o liberar capacidad. Glaive y Spectre conservan margen propio para configurar una escolta aun después de desbloquear Vanir y Hel.

## B. Catálogo funcional

| Colonial | Cylon | Efecto y coste de oportunidad |
|---|---|---|
| DRADIS Pasivo | DRADIS Integrado | El colonial alcanza más distancia de inspección de equipo. El cylon añade carga y mayor lectura táctica |
| Defensa Hermes | Recuperación de Red | Hermes atenúa efectos recibidos y altera el seguimiento por radar. Recuperación elimina estados existentes con coste térmico |
| Auxiliary Power Module | Reserva de Nodo | Producción continua con calor adicional frente a reserva de batería con consumo constante |
| Navegación Inercial | Vector Harpy | Giro frente a aceleración. Ambos compiten por el canal de control |
| Mineral Analysis Module | Analizador Mineral de Red | Mayor potencia mineral colonial frente a una lectura táctica adicional cylon |
| Control de Cubierta | Mantenimiento Grav | Reparación continua frente a reparación automatizada con demora. Usan mecanismos propios y de bahía del motor |
| Dirección de Tiro Artemis | Gestor Térmico | Mejor seguimiento de torretas con consumo frente a refrigeración activa con coste de energía |
| Proyector de Impulsos | Emisor de Fase | Ionización e interferencia de disparo frente a disrupción, ralentización y descarga de escudos |

`Auxiliary Power Module` y `Mineral Analysis Module` conservan sus denominaciones históricas por la correspondencia funcional. Hermes, Artemis y Harpy identifican inspiraciones de BSGO. Sus efectos están adaptados a atributos nativos de Endless Sky, como seguimiento de torretas, interferencia radar o aceleración. DRADIS representa inspección local, y el apoyo se materializa en funciones de la propia nave o de embarcadas. [Catálogo histórico de referencia](../01_auditoria/catalogo_computadoras_bsgo.csv)

## C. Gráficos

Las 16 miniaturas son distintas. Trece proceden del Boss Loot ya identificado en EW01 y se incluyen en 180 × 180 y 360 × 360, con transparencia y contenido binario originales. Tres apuntan a recursos ya distribuidos por Endless Sky. [Créditos](CREDITOS_GRAFICOS.md)

## D–E. Especialización naval

Se revisaron configuraciones estándar, Advanced, de artillería, embarcadas, Pathfinder, de Wayfarer y escoltas herederas. Los cascos de intercepción reciben acceso a navegación. Los de asalto pueden priorizar control, energía o un emisor. Los de uso múltiple pueden elegir sensores, navegación o gestión energética. Los mineros reciben acceso y, donde cabe, un analizador mineral. Los transportes y cargueros seleccionados usan energía, refrigeración o navegación según su margen. Celestra, Hydra y portanaves seleccionados usan mantenimiento de casco y bahías. En Manticore, Orion, Nemesis y Phobos el reconocimiento de fábrica corrige una carencia del stock original de Cyrannus. [Comparación por configuración](comparacion_antes_despues.csv)

## F. Estados electrónicos

Se añadieron dos emisores opcionales con baja potencia de daño directo, alcance corto, intervalo de disparo, consumo y calor. El proyectil colonial aplica ionización e interferencia de disparo. El cylon aplica disrupción de escudos, ralentización y descarga. El canal de emisor limita la nave a uno de ellos. Hermes atenúa ionización, disrupción y ralentización. Recuperación de Red consume calor para eliminar ionización, interferencia y descarga. Ambos usan el mismo canal defensivo, así que no se acumulan entre sí. Se preservó el armamento previo. [Aplicación nativa de estados](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/DamageProfile.cpp#L130-L152) · [Protección y resistencia](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Entity.cpp#L520-L575)

## G–H. Comercio, progresión y NPC

Picon Orbital Yards vende el catálogo colonial y Bastion Service Array el cylon. Los bancos de pruebas contienen los dos. Los precios van de 41.000 a 198.000 créditos. Los emisores y equipos militares seleccionados usan las certificaciones de escolta ya existentes. Las cuatro naves de academia equipadas siguen por debajo del presupuesto inicial de 3.100.000. Los nuevos emisores se compran por separado y ninguna carga de fábrica los incluye. Los escuadrones de mando, las patrullas derivadas y otros modelos que usan los NPC conservan sus identificadores y heredan el grupo de atributos según las reglas de stock. Las frecuencias, las órdenes y las condiciones de misión permanecen iguales.

## I. Balance y partidas guardadas

La comparación antes/después resolvió 222 configuraciones, con 221 cotejadas por el motor y una instancia en línea inventariada. **111** tienen capacidad informática y **64** montan equipo EW02 de fábrica, incluidas las configuraciones que lo heredan. Se controlaron espacio, masa, coste, generación, reserva, consumo, calor y movilidad. La revisión detectó que el Colonial Freighter agotaba su margen térmico con el regulador auxiliar. Su paquete de fábrica usa asistencia de navegación. EW01 no demostró ninguna pieza redundante y se conservaron las cargas anteriores.

Las partidas anteriores abren con sus cascos y cargas guardados. Endless Sky 0.11.4 serializa los atributos base de cada nave adquirida. Por esta razón, la capacidad nueva se aplica de inmediato a cascos fabricados después de la actualización. Para cascos guardados elegibles hay una herramienta opcional que crea una **copia nueva de la partida** con la capacidad del modelo base. Conserva los UUID, las cargas, los créditos y el estado de misión. Un casco antiguo serializado como modelo base recibe el presupuesto de ese modelo. El programa omite cascos que ya tengan claves EW y no instala módulos de oficio. [Herramienta de copia](actualizar_partida.py)

## Validación y límites

[Resultados de pruebas](RESULTADOS.md) · [Reproducción e instalación](README.md)

Quedan pendientes las pruebas de Android, la duración y acumulación por flotas completas en combate y un recorrido integral de ambas campañas. Los estados se verificaron en datos y contra consumidores nativos. Las pruebas de tienda comprobaron lecturas de escaneo y defensa tras instalar. Todavía falta medir cómo cambia el resultado de combates entre flotas grandes. Las auras a distancia, la reparación remota y las armas que hackean subsistemas de Deadlock quedan fuera de esta implementación porque el motor no ofrece esas interfaces para outfits.
