# Expansión visual de Cyrannus

El trabajo parte de `main` español, commit `98f9e7a79ac792e37971dc1d9b940e122b3e700b`, con las correcciones de campañas de la PR #17 y las miniaturas de EW02 de la PR #18. El objetivo de compatibilidad es **Endless Sky 0.11.4**. El motor utilizado fue **0.11.4.0 Linux**.

## Diagnóstico

Se inventariaron los 115 archivos de `data/` y los 1.245 archivos de imagen rastreados al inicio. Las 16 misiones de la sublevación de Janus, las 14 de la investigación política de Jano y los contactos de Lantern en Frontier tenían conversaciones aptas para una escena, pero carecían de ella. Las noticias de Janus y los 13 boletines de estados de Living Ports carecían de retrato. Las conversaciones de Némesis repetían el arte de mando genérico. Forgewater y Sable compartían la refinería genérica. Los dos puestos industriales de `puertos_de_cyrannus.txt` estaban colocados en sistemas y usaban `land/space5` y `land/space2`.

El rastreo detectó 94 grupos de archivos visuales con hash idéntico y 303 nombres de sprite sin referencia textual directa en los campos examinados. Estos recuentos incluyen usos indirectos por interfaces, patrones, fotogramas o datos del juego base. Se conservaron todos esos archivos. Los recursos de `portart/` se activan por referencia en los datos. La carpeta por sí sola carece de efecto en el motor.

## Cambios y cobertura

| Medición | Antes | Después |
| --- | ---: | ---: |
| Misiones totales | 1.079 | 1.079 |
| Misiones con al menos una escena | 473 | 513 |
| Conversaciones de misión con escena | 557 de 732 | 600 de 732 |
| Noticias con retrato | 52 de 429 | 112 de 429 |
| Archivos de imagen | 1.245 | 1.277 |
| Bytes de imagen | 102.953.142 | 104.686.607 |

Se incorporaron **24 sprites originales** en 32 archivos. Son seis escenas, diez paisajes y ocho retratos con sus variantes @2x. Los archivos nuevos de juego suman **1.733.465 bytes** (1,65 MiB, un 1,68 % sobre las imágenes de base). Las cuatro capturas de documentación añaden 631.165 bytes. Se reutilizaron siete sprites existentes. El inventario enlaza **188 referencias** en **23 archivos de datos**. Incluye todos los IDs intervenidos, la superficie, el entorno de facción, el recurso anterior cuando se reemplazó una referencia y la procedencia. [Referencias](referencias.csv) · [Archivos nuevos](imagenes.csv)

- **Conversaciones.** Se insertaron o sustituyeron 65 escenas en 60 misiones y dos inicios. Las cubiertas y salas de mando distinguen las academias y las dos flotas. La sala civil, los archivos y las salas de trabajo dan contexto al arbitraje, la evacuación, la custodia, la recuperación y los intercambios de Jano, Janus, Frontier, Némesis, Zha’kor, Linterna y Meridian. El arte de instalaciones evita convertir en canónica la presencia de un personaje o el resultado de una rama.
- **Puertos.** Se cambiaron nueve paisajes de aterrizaje, en las dos academias, Forgewater Anchorage, su dique, la planta de Obsidiana, Lantern, Port Mercy, Cold Crucible y Sable Mill. Port Mercy conserva su otra elección de paisaje local. Las academias reutilizan la misma cubierta de su introducción para mantener continuidad visual con su puerto.
- **Noticias.** Se ilustraron 60 boletines en cinco archivos. Los grupos de mandos, operadores, personal civil y cuadrillas emplean retratos de su entorno. Las noticias institucionales pueden elegir entre dos retratos de la misma familia. Para Leda Quill y Orison se usaron los retratos que el complemento ya asocia con ellos. El resto de las fuentes con nombre propio quedó como estaba donde no había una referencia adecuada.
- **Eventos.** En Sable Mill, los paisajes de ocupación, recuperación y reconstrucción heredan la composición del puerto operativo. Los tres cambios se colocan en los bloques de planeta de los eventos existentes `BSG JU Public Uprising`, `BSG JU Sable Recovery` y `BSG JU Sable Reconstruction`. El colapso global conserva el estado local alcanzado. Los cortes de suministros conservan el paisaje de la fase en la que suceden. Los eventos con nombre se reproducen por su identificador al cargar guardados existentes en 0.11.4, por lo que obtienen su paisaje del evento actual si ya lo habían registrado.

## Motor y procedencia

`scene` es un hijo de la conversación. Las nuevas escenas son JPEG de 540 × 320. `landscape` es un campo del planeta y modifica su vista de aterrizaje. Los paisajes panorámicos son JPEG de 720 × 360. El plano de la academia se comparte con su conversación para evitar otro archivo. La pantalla espacial conserva los sprites orbitales existentes. [Conversaciones](https://github.com/endless-sky/endless-sky/wiki/WritingConversations) · [Planetas](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Planet.cpp) · [Eventos](https://github.com/endless-sky/endless-sky/wiki/CreatingEvents)

Los retratos PNG tienen transparencia y 120 × 120 píxeles lógicos, con variante de 240 × 240. La guía antigua de noticias sugiere fuentes de 480 × 480. La interfaz nativa de 0.11.4 utiliza el tamaño lógico del sprite en ese hueco, por lo que los 480 píxeles directos invadirían la caja de texto. El selector toma una variante aleatoria dentro de la noticia elegida. La expansión conserva sus condiciones, textos, probabilidades y servicios. [Noticias](https://github.com/endless-sky/endless-sky/wiki/CreatingNews) · [Interfaz 0.11.4](https://github.com/endless-sky/endless-sky/blob/v0.11.4/data/_ui/interfaces.txt) · [Renderizado](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/SpaceportPanel.cpp)

OpenAI ImageGen generó seis planchas a partir de descripciones originales basadas en los datos españoles del complemento. Se recortaron cuadrantes y se exportaron a las dimensiones anteriores. Los retratos conservan transparencia y margen alrededor de la silueta. No se importaron imágenes de terceros ni material de otra edición. El inventario registra la plancha, el cuadrante, su hash y el destino de cada derivado. Los siete recursos reutilizados se mantienen en sus ubicaciones originales y conservan su procedencia y las condiciones que ya les correspondan en el repositorio. Esta ampliación no cambia su licencia ni afirma derechos adicionales.

## Reproducción de las comprobaciones

Desde el checkout de la rama, con `BASE` apuntando a una copia del commit base y `VANILLA` a los recursos originales de Endless Sky 0.11.4.0:

```sh
python -B docs/expansion_visual/verificar.py --base "$BASE" --vanilla "$VANILLA"
python -B docs/living_ports/auditar_puertos.py --repo . --vanilla "$VANILLA" --out "$RESULTADOS/puertos" --strict
python -B docs/campaign_evolution/auditar.py --repo . --vanilla "$VANILLA" --out "$RESULTADOS/campana" --strict
bash docs/campaign_evolution/probar_motor.sh "$MOTOR" "$VANILLA"
bash docs/living_ports/probar_puertos.sh "$MOTOR" "$VANILLA"
python -B docs/janus_uprising/probar_motor.py "$MOTOR" "$VANILLA" --out "$RESULTADOS/janus" --workers 1
git diff --check
```

La comparación estructural elimina solo los tres campos visuales en sus contextos válidos y exige igualdad del resto de los datos. Comprueba también que los archivos anteriores conservan su hash, que vienen referenciadas todas las altas, que no colisionan con el juego base y que cada imagen nueva decodifica, tiene la geometría esperada y conserva los canales correctos. Las auditorías estrictas de campaña y puertos terminaron con cero errores. La carga nativa `--parse-assets`, ambos inicios, la visita a Forgewater y la carga de piloto guardado de Living Ports pasaron. [Inventario de métricas](metricas.json)

### Evidencia del motor

| Caso | Resultado |
| --- | --- |
| Janus Colonial y Cylon | Las dos aperturas se completaron en perfiles de prueba. En la primera ejecución de 11 escenarios, el cierre Colonial y la recuperación Cylon agotaron su tiempo. Ambos pasaron al repetirse individualmente. |
| Encargo civil de Lantern | Se completó «Custodia del emisor» con la decisión conjunta y con la local, y se comprobó la condición persistida de cada rama. |
| Sable Mill, antes y después | Se cargó la misma partida temporal con el complemento base y con la rama para comparar el puerto operativo. En partidas independientes se guardó y recargó tras los eventos de ocupación, recuperación y reconstrucción. Se vieron los tres paisajes y los archivos de guardado registraron los nombres de los eventos en orden. [Comparación](capturas/sable-antes-despues.jpg) · [Estados tras recargar](capturas/sable-estados.jpg) |
| Forgewater | Se capturó la conversación Colonial en la partida y las dos variantes de retrato de la noticia de escasez en el dique. En la copia con la escasez desactivada se mostró un boletín local distinto. [Conversación](capturas/forgewater-conversacion.jpg) · [Noticia y filtro](capturas/forgewater-boletines.jpg) |

Las capturas se tomaron dentro de Endless Sky con ventanas X11 de prueba de aproximadamente 920 × 664 y 1.180 × 700 píxeles. El encuadre de la documentación recorta el escritorio o reúne capturas originales. Las variantes @2x se verificaron en archivos y referencias. La comprobación visual se concentró en las pantallas capturadas.

### Casos visuales para jugadores

1. **Colonial.** Tras resolver Jano, aterriza en Forgewater. Comprueba que «Las dos facturas» muestra el taller y que las opciones permiten aceptar o volver más tarde. Levanta el vuelo, vuelve al puerto y comprueba la otra opción en un guardado separado.
2. **Cylon.** Tras resolver Jano, aterriza en Murmur Shelf. «La firma que llego primero» muestra la sala de enlace. Comprueba que puedes aplazar y volver antes de aceptar el encargo.
3. **Civil.** Tras verificar las firmas en Lantern en la rama Cylon, acepta «Custodia del emisor». Entrega la llave en Ferrum Relay y toma cada decisión en una copia separada del guardado. El arte de la sala civil se mantiene antes de la decisión y respeta ambos desenlaces.
4. **Aterrizaje y noticias.** Abre el planeta en el dique de Forgewater y después el espacioportuario durante la escasez. Vuelve a abrir el espacioportuario para observar las variantes del boletín. Tras la recuperación, el boletín de escasez deja de ser elegible. Comprueba que el retrato queda dentro del espacio de la fuente y que el mensaje sigue legible.
5. **Sable Mill.** Compara cuatro copias en el puerto operativo, ocupado, recuperado y reconstruido. Guarda, cierra el juego y recarga en cada fase. El plano del puerto se conserva y la ventilación, luces y acceso acompañan al estado. Repite en una ventana corta para comprobar el recorte y el desplazamiento.

Los cambios de paisaje se limitan a Sable Mill, donde hay cuatro estados diferenciados por datos persistentes. Los otros puertos conservan un paisaje base sin nuevas transiciones. Se mantienen fuera los cambios de interfaz, los sprites orbitales y de combate y las ilustraciones para diálogos que carecen de conversación. No se probaron Android, todas las resoluciones ni una partida completa desde el inicio de ambas facciones.
