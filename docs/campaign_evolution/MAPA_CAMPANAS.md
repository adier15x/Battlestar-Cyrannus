# Mapa de campañas

`inventario_misiones.csv` enumera cada definición final, su procedencia, facción inferida, modalidad, punto de oferta, destino, escalas, objetivos y pago fijo. `dependencias_misiones.csv` contiene el grafo de estados de misión con la fase y si pertenece a una rama `or`. Un `not ...: active` representa exclusión temporal, y no un capítulo previo. Los desbloqueos basados en otros indicadores se leen en las líneas de los archivos enlazados por el inventario.

## Tronco y ramas principales

| Etapa | Colonial | Cylon | Cruces y efectos |
|---|---|---|---|
| Academia | Caprica, Peregrine y vuelos 1–6 | Cylon Bastion, Mnemosyne y vuelos 1–6 | Elección de interceptor o explorador; inicia su primera orden en el mando local. |
| Nave ligera | Operaciones Cyrannus I–III; seguimiento de la demora sanitaria y las familias de Tauron | Reconocimiento, sabotaje y asalto I–III; credibilidad de una solicitud y registro duplicado | El servicio introduce rescate, correo, defensa, información y progresión de escuadrón. La evacuación de Vigil y el registro de Broken Halo se abren tras su respectivo primer capítulo. |
| Escolta | Desarrollo IV–VII, pruebas, carrera veterana, certificaciones de escolta | Desarrollo IV–VII, pruebas, carrera veterana y certificaciones equivalentes | Los resultados de carrera abren el hangar, licencias y líneas posteriores. Jano emerge de la cadena veterana y desemboca en sus ramas políticas. |
| Línea y mando regional | Convoy Fantasma VIII–XI → Sitio de Ragnar XII–XVI → Rutas Perdidas y Némesis XVII–XXI → Vault Nine y Palimpsesto | Variante Cylon de esos arcos, con su propia cadena de oficiales y escuadrón | Se reutilizan sistemas y retaguardia. Comisiones y méritos habilitan adquisiciones de línea y capital. |
| Guerra abierta | Preludio I–III → Frente I–IV → Changing Front I–V | Preludio I–III → Frente I–IV → Changing Front I–V | El preludio depende del archivo recuperado; las elecciones afectan información, flotas y control. La caída de posiciones abre la crisis de Undertow. |
| Crisis y mando capital | Undertow XXII–XXV y salidas de Vault | Undertow XXII–XXV y salidas de Vault | Tras firmar la defensa conjunta, una licencia capital y una insignia con resistencia y bahías adecuadas abren la evacuación opcional a Port Mercy. |
| Operaciones destacadas | Wayfarer, Linterna y Meridiano, con mando Colonial | Wayfarer, Linterna y Meridiano, con mando Cylon | Instalaciones, control, decisiones de reserva, defensa y repliegue. Meridiano usa el resultado y el control de Wayfarer. La comisión Glaive/Spectre mantiene sus reglas originales. |
| Cadenas paralelas | Tylium, Deadlock, depósitos regionales, compañía de escuadrón, recuperación y comercio | Intercepción Tylium, Deadlock, depósitos regionales, compañía de escuadrón, recuperación y comercio | Abren apoyos, licencias técnicas, producción y noticias. Las distintas ramas de Jano y las pérdidas del escuadrón pueden cambiar el relato posterior. |

## Geografía de las operaciones añadidas

- **Vigil Narrows** enlaza Tylium Steps y Forgewater. La lanzadera aparece allí y el convoy termina en Forgewater. El atajo directo sigue abierto al comercio.
- **Broken Halo** está junto a Ash Refinery y Obsidian Works. Recuperar el registro requiere abordaje; se delibera sobre su custodia al entregarlo.
- **Needle Crossing y Mercy Reach** articulan la salida conjunta desde Wayfarer. El destino es el puerto neutral Port Mercy. La nave sanitaria debe llegar con vida.
- Dos incidentes previstos para diciembre de 3013 afectan precio y tráfico en esos corredores. Se cierran según el calendario o tras entregar el resultado correspondiente y volver a aterrizar en el puerto afectado. El resto de la galaxia mantiene sus condiciones existentes.

Los archivos del mapa y los CSV permiten rastrear rutas alternativas. El grafo de estados no pretende reproducir la totalidad del estado arbitrario de partidas avanzadas.
