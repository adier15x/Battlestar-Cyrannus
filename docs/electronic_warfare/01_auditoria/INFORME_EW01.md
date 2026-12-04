# Battlestar Cyrannus — Electronic Warfare 01

Auditoría de Battlestar Cyrannus **1.2.15**, fijada en el commit `86a45ab1634f7ad80a9fe175be69287be6573bda` de la rama principal. Las pruebas se ejecutaron con Endless Sky **0.11.4** para Linux. Esta revisión incorpora la auditoría anterior y los cambios posteriores de contratos, insignias, logo y precios de reactores. Todas las cifras de este informe se recalcularon sobre esa revisión. [Historial fijado](https://github.com/adier15x/Battlestar-Cyrannus/commits/86a45ab1634f7ad80a9fe175be69287be6573bda) · [Manifiesto](../../../plugin.txt)

## Resumen ejecutivo

El censo contiene **222 configuraciones navales**. El motor de referencia corrobora la reconstrucción de los **221 identificadores globales**. El restante es una declaración de nave en línea en el escenario de pruebas y el listado global del motor no la exporta. Los **20 modelos con base** se resolvieron. Las ocho declaraciones de stock acumulativas conservan identidad de modelo, con procedencia rastreable por bloque.

La diferencia más importante para EW02 está en las **seis familias de mando**. Sus configuraciones estándar carecen de escáner de equipos, escáner táctico y protección electrónica positiva en el stock. Las seis avanzadas sí instalan los dos escáneres originales de Endless Sky. El salto avanzado ya recupera algo de especialización, pero las naves Pathfinder y las de mando de Wayfarer incorporan todavía la faceta electrónica de forma limitada. El presupuesto de capacidad informática separado es viable en **0.11.4** y se comprobó con una compra controlada en el outfitter. [Configuraciones](configuraciones_efectivas.csv) · [Prueba del límite](herramientas/prueba_capacidad.txt)

| Indicador | Resultado |
|---|---:|
| Archivos de datos `.txt` | 90 |
| Declaraciones de nave raíz | 229 |
| Identificadores globales | 221 |
| Declaraciones navales en línea | 1 |
| Modelos con relación de herencia | 20 |
| Grupos locales de familia nominal u operativa | 156 |
| Familias históricas de BSGO y Deadlock consultadas | 66 |
| Fichas históricas por juego, familia y variante | 95 |
| Coincidencias BSGO estándar con Cyrannus | 24 |
| Coincidencias nominales Deadlock con Cyrannus | 19 |
| Comparaciones de pares con datos | 77 |
| Hallazgos en la matriz | 32 |
| Combinaciones nave/outfit evaluadas | 1.714 |
| Redundancias confirmadas con los criterios de EW01 | 0 |

La matriz registra **16 brechas funcionales de mando BSGO**, **5 adaptaciones de rol Deadlock** y **11 observaciones informativas de simetría**. Las observaciones de simetría no implican un defecto de balance. Los modelos usan además armas distintas, aunque sus métricas agregadas coincidan. Se identificaron **218 candidatos** a revisión de redundancia por el contrafactual estático. Ninguno se propone para retirada aquí. [Matriz de contradicciones](contradicciones_navales.csv) · [Contrafactuales por componente](equipamientos_redundantes.csv)

## Base comprobada y organización del repositorio

- `data/` contiene los 229 bloques de naves, 220 bloques de outfits, 116 flotas, 24 gobiernos, 50 bloques de astilleros, 16 de tiendas de outfits, 169 eventos y 1.001 misiones. Los recuentos son declaraciones raíz y pueden incluir extensiones de una definición. El censo de raíz lista 89 archivos con declaraciones. El archivo restante no aporta declaraciones raíz.
- Las definiciones navales están distribuidas entre datos coloniales y cylon, expansiones civiles, reaprovisionamiento, academias, artillería, misiones, flotas de patrulla y variantes de prueba. Se conservaron los modelos de NPC, de embarque, de industria y de facciones secundarias aunque no aparezcan en un astillero inicial.
- Las armas se definen dentro de outfits. Las licencias del casco se declaran bajo `attributes / licenses` y pueden aparecer en cambios posteriores. El inventario conserva 108 configuraciones con licencias de casco, disponibilidad inicial por astillero, flotas y referencias de misión. Las ofertas dinámicas registran cambios explícitos de las tiendas y el evento de origen. Para determinar si una oferta es accesible en una partida concreta hay que resolver sus condiciones y la ubicación visitada.
- El análisis encontró **140 outfits distintos** con **3.997 unidades** en las configuraciones iniciales auditadas. Hay **1.226 relaciones nave/outfit original**. El censo visual clasificó 1.568 referencias a imágenes locales, 554 a sonidos locales, 319 a imágenes originales y 11 a sonidos originales entre las claves inventariadas. Se comprobó la resolución de recursos con el validador nativo, además de la coincidencia por nombre. [Censo](censo_archivos.csv) · [Dependencias](dependencias_y_redefiniciones.csv) · [Recursos](referencias_recursos.csv)

El motor carga primero recursos base y después plugins con el orden descrito en la matriz técnica. En una redefinición local se conservan las claves acumulativas y se sustituyen los grupos para los que está definida esa regla, como la lista inicial de outfits. El orden por ruta se usa dentro del complemento. Los identificadores y todas las declaraciones se conservan en el inventario. Las configuraciones globales concordaron en las columnas cotejadas de coste, masa, casco, escudos, energía, calor, movilidad, capacidad, combustible y monturas. Los atributos efectivos y el equipo se reconstruyeron por código. El exportador oficial no enumera todos los equipos instalados ni la colocación individual de cada arma. La instancia en línea incluye los grupos declarados con su referencia, aparte de la tabla global. [Reglas de carga](capacidades_motor.md#orden-de-carga-y-herencia) · [Inventario](inventario_naval.csv)

## Contraste histórico

**BSGO.** Las 33 familias estándar consultadas incluyen Strike, Escort, Line y Capital. Glaive y Spectre aparecen como escoltas de mando con cinco plazas informáticas de acuerdo con sus fichas. Vanir y Hel figuran con cuatro en estándar y cinco en avanzado según las fichas consultadas. Raptor y Heavy Raider estándar aparecen con cuatro, mientras Heavy Raider FR tiene una ficha distinta de reconocimiento. La ausencia de una variante nominal FR en Cyrannus no se resolvió renombrando una unidad de enlace. Las variantes Force Recon de Raven y Malefactor ilustran por qué el rol de talla Strike no equivale siempre a intercepción. Los datos avanzados de algunas familias no pudieron recuperarse. [Clasificación individual](clasificacion_historica.csv) · [Fuentes y límites](fuentes_historicas.md)

**Contrapartes.** Se compararon las 12 parejas solicitadas y se añadieron Viper Mk VII/War Raider y Raven/Malefactor. Doce parejas tienen dos configuraciones locales evaluables. Once coinciden en las métricas agregadas medidas. En Scythe/Banshee cambian masa, giro, aceleración, precio y consumo, entre otros valores. Raven/Malefactor y Brimir/Surtur permanecen sin un par local identificado. El Viper de academia `Colonial Viper` se contrasta con Raider. `Viper Mk II` es otro identificador y figura en el inventario y en la comparación de variantes, no se suma como duplicado del de academia. [Comparaciones](comparacion_variantes.csv)

**Deadlock.** Se examinaron las 32 clases solicitadas más Vespid. Las 19 coincidencias nominales locales se enumeran por definición. Dieciséis tienen nombres o procedencia atribuible a esa línea de diseños, y tres —Defender, Valkyrie y Basestar— requieren cautela por sus nombres compartidos y antecedentes visuales. Nemesis se presenta como `Cylon Nemesis Corvette`. Las filas Jupiter Mk I, Jupiter Mk II, Mercury, Guardian Basestar y Modern Basestar conservan sus identidades separadas. Una nave llamada Battlestar o Basestar no prueba qué versión histórica está presente. [Clasificación por clase](clasificacion_historica.csv) · [Créditos de la ampliación](../../../DEADLOCK-second-wave-credits.txt)

| Función de Deadlock | Efecto original | Lectura para Cyrannus |
|---|---|---|
| Tech Bay y DRADIS | Determinan vigilancia, alcance de identificación y rendimiento electrónico | Escaneo de equipos y táctico pueden representar parte del rol. El radar compartido y los subsistemas tienen otra semántica |
| Firewall | Regenera defensa contra hackeo y constituye un umbral para el daño de subsistemas | Protecciones contra estados e interferencia de radar sirven como aproximación, con pruebas separadas |
| Navigation | Controla alcance y arco de movimiento. Los daños y postura afectan la movilidad | Reportar empuje, velocidad y giro por separado. Un modificador de outfit fluye al casco completo |
| Engineering | Gestión de reparación de subsistemas y casco | Reparación propia, recargas en puerto y mantenimiento de embarcadas representan tareas concretas |
| Apoyo y escuadrones | Celestra añade blindaje, Hydra repara y Gorgon da soporte a escuadrones | Verificar quién recibe el efecto. Bahías y reparación propia no demuestran apoyo remoto |

[Manual oficial](https://cdn.akamai.steamstatic.com/steam/apps/544610/manuals/BSG_Deadlock_manual_EBOOK_Final.pdf#page=24) · [Capacidades del motor](capacidades_motor.md)

## Comparación de mando y reconocimiento

Las métricas se muestran agrupadas por variantes que coinciden en la configuración agregada. A la izquierda aparecen las cifras estándar y a la derecha las avanzadas. El alcance indicado es el teórico de `outfit scan power`; el escaneo táctico es una función separada.

| Familia Colonial / Cylon | Espacio general libre | Espacio de arma libre | Espacio de motor libre | Reserva energética | Escaneo de equipos | Lectura |
|---|---:|---:|---:|---:|---:|---|
| Raptor / Heavy Raider | 31 → 37 | 11 → 3 | 25 → 25 | 1.100 → 1.283,33 | 0 → 25 | Aparecen escáner de equipos y táctico. La variante añade un autocañón y deja menos capacidad de arma |
| Glaive / Spectre | 490 → 619 | 236 → 236 | 291 → 291 | 8.800 → 9.333,33 | 0 → 25 | Conserva seis baterías principales. La configuración avanzada permite invertir en funciones de mando |
| Vanir / Hel | 71 → 63 | 0 → 0 | 60 → 60 | 18.000 → 24.923,08 | 0 → 25 | La variante suma reconocimiento y dos baterías pesadas, con menos espacio general libre |

La potencia 25 se corresponde con unos **500 píxeles de alcance teórico** de escaneo de equipos antes de otros factores. Los dos escáneres instalados en las avanzadas ocupan en conjunto seis unidades de espacio y tienen seis de masa. El kit de reconocimiento de la academia entrega un `Outfit Scanner` por misión en condiciones específicas. La fotografía del stock y las recompensas posteriores deben mantenerse separadas. [Escáneres originales](https://github.com/endless-sky/endless-sky/blob/v0.11.4/data/human/outfits.txt#L259-L291) · [Kits de academia](../../../data/flight_campaign33.txt#L3902-L3936)

Los Pathfinder tienen **111** unidades generales libres, **31** de arma y **60** de motor en ambas facciones. La inspección de equipo y la táctica quedan en 0 en la configuración comprada, aunque el espacio es adecuado para un papel de reconocimiento futuro. Los dos cascos Wayfarer heredan la intención de mando en el contexto de misión y tienen **490** unidades generales libres y 0 de ambos escaneos en stock. Son modelos separados en datos. Las versiones de enlace de Raptor y Heavy Raider se resuelven desde sus cascos base y conservan espacio libre de **31**, con otra combinación de monturas y sin escáner instalado. Las embarcadas tienen **51** libres y siguen orientadas al uso en alas. [Pathfinder](../../../data/vault_nine.txt) · [Wayfarer](../../../data/meridian_world.txt) · [Patrullas](../../../data/patrullas_orbitales.txt)

**Viabilidad de escoltas.** Glaive/Spectre tienen coste equipado de **8.329.000**, velocidad nominal **918,8** y amplio margen de personalización. Vanir/Hel estándar cuestan **27.828.000**, tienen velocidad nominal **491,6** y más energía absoluta. La velocidad proviene del cálculo simplificado de exportación, sin efectos de un combate real. La combinación de velocidad y espacio disponible da a las escoltas una base para seguir siendo útiles. La viabilidad durante toda la campaña necesita medir tareas de reconocimiento y escolta, acceso por licencia, precio y rendimiento de los dos modelos en situaciones equivalentes. [Propuesta EW02](PROPUESTA_EW02.md)

## Retirada de equipamiento y Boss Loot

Se restó una copia de cada outfit instalado y se recalcularon espacio, masa, coste, potencia, consumo, calor, disipación, movilidad, regeneración, protección y escaneo. `delta_atributos` expresa todos los cambios aditivos. Las columnas de margen utilizan valores nominales sin simular disparos, recarga, calor de impactos, daño, uso simultáneo, variaciones solares o largos periodos de combate.

| Ejemplo de retirada | Antes | Después | Evaluación |
|---|---:|---:|---|
| Reactor Fission, Glaive | Margen energético +121,8 | −442,2 | La demanda nominal supera la generación |
| Liquid Nitrogen Cooler, Glaive | Margen térmico 7.572 | 5.718 | Candidato a prueba. Deja 20 unidades de espacio adicional |
| Un Small Heat Shunt, Raptor | Margen térmico 2.329,26 | 1.490,70 | Candidato a prueba. Deja 7 unidades de espacio |
| Un Fusion Reactor, Vanir | Margen energético +1.438 | +346 | Se pierde reserva de generación para situaciones exigentes. El margen positivo nominal no certifica redundancia |

Los **218 candidatos** son combinaciones nave/outfit, no 218 familias de objetos. El criterio requiere que un enfriador simple pueda retirarse sin agotar márgenes nominales, o que una munición no tenga consumidor en el stock. Ningún resultado justifica retirar defensas, refrigeración ni armamento sin una prueba de comportamiento y compatibilidad. [Evaluaciones](equipamientos_redundantes.csv)

El árbol público fijado de **Boss Loot** aportó **1.055 definiciones de outfits** y **586 archivos de imagen**, de los cuales **31** se nombran como `@2x`. El catálogo permite distinguir 54 archivos de imagen cuyo blob coincide con Cyrannus y 42 filas de outfit cuyas miniaturas tienen algún blob coincidente. Helix muestra multiplicadores de escudo y regeneración, Grav multiplicadores de casco y reparación, Voidstream movilidad y protección, Spa'ark generación y reserva, y Dimensional refrigeración y espacio. Conviene reaprovechar esos patrones con presupuestos explícitos. Revisar derechos por archivo antes de usar gráficos. Los outfits de progresión por niveles, llaves, nanites y moneda se consignan para rastreo histórico y quedan fuera del diseño. [Catálogo](catalogo_boss_loot.csv) · [Créditos y fuentes](fuentes_historicas.md#boss-loot-y-recursos-locales)

## Validación y estado de cumplimiento

| Criterio | Estado |
|---|---|
| Todas las declaraciones y bases locales analizadas | Verificado. 229 declaraciones raíz, 221 IDs y 1 instancia. Las 20 relaciones de base se resolvieron |
| Configuraciones efectivas y redefiniciones | 221 listas cotejadas en las métricas publicadas. La instancia en línea queda separada del oráculo nativo. Ocho redefiniciones acumulativas sin cambio de identidad |
| Familias y variantes históricas | 66 familias y 95 fichas por variante o juego. Cifras parciales y huecos identificados por fuente |
| Contrafactuales de retirada | 1.714 ensayos aritméticos. Comportamiento en combate y equivalencia de municiones quedan por verificar |
| Capacidades nativas y de datos | Matriz con anclas al código 0.11.4. Prueba de compra: primera unidad instalada, el escáner sube a 4 y la segunda compra queda bloqueada por la capacidad agotada |
| Android, campañas y NPC en vuelo | Pendiente de prueba en dispositivo y de recorridos completos. Las condiciones y referencias se analizaron desde datos |
| Contenido jugable | La revisión de cambios se limitó al directorio de documentación y herramientas de auditoría |

Ejecutados `--parse-assets`, las exportaciones del motor de naves, outfits y astilleros, los analizadores Python y la prueba de compra en el vendedor con renderizado fuera de pantalla. La validación de activos terminó sin errores. La reproducción y las comprobaciones de integridad están documentadas junto a las herramientas. [Instrucciones](herramientas/README.md)

La propuesta de EW02 es usar el presupuesto informático para especializar reconocimiento, defensa electrónica y energía en pruebas separadas. Comparar primero las seis familias de mando con sus cargas actuales, priorizar pasivos para Android y medir después si la elección sigue siendo útil en campaña. [Propuesta EW02](PROPUESTA_EW02.md)
