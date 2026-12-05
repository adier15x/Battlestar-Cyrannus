# Implementación de Living Ports

| Módulo | Cambio jugable |
| --- | --- |
| 01 · Gráficos | Variantes proporcionales para paisajes de aterrizaje y puerto, escenas y retratos. Referencias separadas por uso. |
| 02 · Identidad | Nuevos textos sobre los oficios, la actividad de cada instalación y la respuesta local a la invasión. Dos academias con prácticas y procedimientos distintos. |
| 03 · Noticias | 33 boletines de proximidad sobre formación, industria, mercados, ciencia, transporte, cultura y actividad cívica. |
| 04 · Testimonios | 14 voces de puerto. Las perspectivas de pilotos, cooperativas, técnicos y personal de socorro comparten hechos locales y difieren en sus prioridades. |
| 05 · Actividad | Cuatro conversaciones al abrir el puerto y seis encargos de tablón, cuatro de carga y dos de pasajeros. |
| 06 · Estados | 13 boletines de estado y cuatro eventos fechados. Noticias ligadas a academias, abastecimiento, emergencia, recuperación y control regional. |
| 07 · Inmersión | Revisión de lunas, descripciones de superficie, avisos y nombres visibles. Limpieza de sufijos en prosa y de puntuaciones de navegación de plantilla. |
| 08 · Acceso y validación | Tablón en el mercado de grano de Sagittaron, noticias habilitadas en dos instalaciones industriales, carga inicial de paisajes y retratos, inventarios y pruebas del motor. |

## Actividad que se puede encontrar jugando

- Iria aparece en Forgewater Anchorage, Tarek en Picon Orbital Yards, Vigil-6 en Bastion Service Array y Oren en Port Mercy. Las conversaciones se pueden posponer. Tras escuchar el encuentro persiste una condición independiente por persona.
- Tylium Steps ofrece un envío de 2 toneladas a Forgewater, Pelagos un pasaje médico a Demeter Reach y el mercado de Sagittaron un relevo de 3 pasajeros a los astilleros de Picon. Ash ofrece un envío de 7 toneladas a Obsidian, Needle uno de 4 toneladas a Port Mercy y Vector Quarry uno de 3 toneladas a Ash. Los pagos van de 13.000 a 32.000 créditos. Los encargos se dejan de ofrecer cuando están activos o completados. La prensa recoge los resultados de las entregas de Tylium Steps y Needle.
- En Picon se abren al público los archivos de maniobra del 22 al 27 de noviembre de 3013. En Bastion hay una mesa de cotejo del 23 al 29. Cada inicio y cierre se registra mediante un evento nativo. Se reutilizan condiciones ya existentes para las graduaciones, la escasez de Forgewater, la recuperación de Obsidian, la situación de Wayfarer y la emergencia de Mercy. Cinder usa un estado de control verificado con valores excluyentes.

## Compatibilidad con los datos de Endless Sky 0.11.4

| Función | Uso en el complemento |
| --- | --- |
| Descripción general y espacioportuaria | `description` en el planeta o en el bloque `port`; `to display` para párrafos condicionales. |
| Imagen y escala | `landscape` por contexto, `scene` en conversación, `portrait` en noticia. La geometría está determinada por los recursos y la interfaz del motor. |
| Portavoces y filtros | `news`, `location`, `planet`, `to show`, `name`, `message` y `word`. `port news` habilita las noticias locales. |
| Contactos | `mission` con la ubicación predeterminada de puerto, `offers missions` en los servicios, `conversation`, elección y persistencia por condición. |
| Contratos | `job` en cada encargo, `job board` en los servicios, origen y destino explícitos, pasajeros o carga y pago al completar. |
| Fechas y estados | `event` con `date`, condiciones `event: …` y estados persistentes existentes. |
| Economía y mando | Los astilleros, tiendas, permisos, mercados y flotas existentes dan contexto al contenido. El motor admite cambios de planeta y sistema en eventos, y las noticias reflejan los cambios existentes donde corresponde. |

Los puertos de Free Worlds y otros destinos de referencia del juego original usan descripciones separadas, servicios nombrados y testimonios filtrados. Living Ports usa esos mismos mecanismos. [MapData](https://github.com/endless-sky/endless-sky/wiki/MapData) · [CreatingNews](https://github.com/endless-sky/endless-sky/wiki/CreatingNews) · [CreatingMissions](https://github.com/endless-sky/endless-sky/wiki/CreatingMissions) · [Datos oficiales 0.11.4](https://github.com/endless-sky/endless-sky/tree/v0.11.4/data)

## Referencias de ambientación

- **Battlestar Galactica, 1978** aporta la flota dispersa y la función social de los refugios. **La serie de 2004** aporta el conflicto entre logística civil, seguridad militar y supervivencia. En Mercy esto se traduce en registros de pasajeros y carga médica con los mismos criterios de atención para ambos bandos. [Paramount+](https://www.paramountplus.com/sneak-peak/how-to-watch-battlestar-galactica-on-paramount-plus/)
- **Blood & Chrome** inspira la iniciación de cadetes, los partes de vuelo y el mantenimiento bajo presión. **Razor** inspira los ritmos y prioridades de un dique militar. Los registros abiertos de Picon y las bancadas de Forgewater convierten esos temas en actividad local propia. [Blood & Chrome](https://www.universalpicturesathome.com/movies/battlestar-galactica-blood-chrome) · [Razor](https://www.universalpicturesathome.com/movies/battlestar-galactica-razor)
- **Caprica** inspira la vida civil de las colonias, las diferencias entre centros y periferia, y el desacuerdo sobre quién interpreta una decisión técnica. Aparece en los mercados, las cooperativas y los avisos de verificación cylon. [Paramount+](https://www.paramountplus.com/sneak-peak/how-to-watch-battlestar-galactica-on-paramount-plus/)
- **Battlestar Galactica Online** aporta la relación entre minería, transporte y fuerzas locales de los dos bandos. Sus funciones económicas inspiran los movimientos de material entre Vector, Ash y Obsidian. [Anuncio de Bigpoint](https://www.prnewswire.co.uk/news-releases/bigpoint-launches-battlestar-galactica-online-humans-and-cylons-battle-for-control-of-the-universe-156726285.html)
- **Battlestar Galactica Deadlock** aporta construcción naval, coordinación regional y logística. **Anabasis** y **Armistice** aportan el relevo de recursos bajo presión y el cambio de prioridades entre el frente y sus apoyos. Estos temas aparecen en Forgewater y en las noticias de tránsito y reconstrucción. [Black Lab Games](https://blacklab.games/games/battlestar-galactica-deadlock) · [Expansiones](https://www6.slitherine.com/news/season-2-of-battlestar-galactica-deadlock-ends-today-with-the-last-two-dlcs)
