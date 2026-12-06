# Investigación de rivalidades en Endless Sky

El complemento señalado es **Lost in Midnight**, de MidnightPlugins. El catálogo, la entrada del proyecto y el archivo de datos coinciden. Se leyó `Missions Grudge Family.txt` en la revisión `b7aa743`. El archivo atribuye el trabajo a Michael Arsollon y está distribuido con GPL-3.0. Cyrannus usa una trama y datos propios. [Catálogo](https://endless-sky.github.io/plugins.html) · [Repositorio](https://github.com/MidnightPlugins/Lost-in-Midnight) · [Archivo analizado](https://github.com/MidnightPlugins/Lost-in-Midnight/blob/b7aa743d5588255ca837e893d4f89cdafc1c90e8/data/human%20midnight/Missions%20Grudge%20Family.txt)

| Aspecto | Implementación observada |
|---|---|
| Origen y memoria | La rama de Carrie abre seguimiento por `: done`. Los estados de captura, daños y derrota, y las misiones rechazadas, cambian quién aparece. |
| Sistemas | Las ofertas filtran por proximidad y gobierno. Las emboscadas importantes usan sistemas concretos y acciones `on enter`. Los cazadores repetibles filtran por el atributo regional `dirt belt`. |
| Frecuencia | Los encuentros frecuentes usan probabilidades. Algunas ofertas disminuyen su probabilidad tras diferirse. Las oleadas de cazadores escalan por disuasión y pueden reiniciar su contador al completar el encuentro. |
| Salida | La misión de Papa Grudge corta la persecución repetible mediante su estado de finalización y la condición de fracaso del perseguidor. El evento legado cambia ciertas flotas y deja contenido posterior. |
| Otros modelos | `Ghosts of Authors Past` y `Angri Byrds` figuran en el mismo árbol. La campaña original de Free Worlds contiene emboscadas con `npc evade` y escoltas nativas. |

En Cyrannus, un encargo voluntario precede a las dos persecuciones nuevas. Las reapariciones usan fechas mínimas de 3 y 5 días y puertos de informe fuera de los sistemas de emboscada. Un sucesor sustituye al rival si su nave fue capturada o destruida. Cada persecución termina al firmar un acuerdo, retirar la participación o resolver el encargo antes de que empiece la cacería. [Misiones nativas](https://github.com/endless-sky/endless-sky/wiki/CreatingMissions) · [Filtros nativos](https://github.com/endless-sky/endless-sky/wiki/LocationFilters) · [Condiciones nativas](https://github.com/endless-sky/endless-sky/wiki/Player-Conditions)
