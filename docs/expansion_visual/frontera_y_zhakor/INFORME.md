# Expansión visual de la frontera y Zha’kor

Segunda entrega sobre `main` español, commit `d95251ecddd3fd1ae3f28c88bc6d9e261952b3cd`. La primera expansión y la ampliación de equipamiento ya estaban integradas. Esta entrega se concentra en diez lugares que conservaban paisajes compartidos y en las conversaciones que enlazan el Palimpsesto con el desenlace y la recuperación de Wayfarer.

| Zona | Presentación nueva |
| --- | --- |
| Capitales | Caprica tiene un puerto logístico urbano. Picon muestra sus talleres y elevadores de costa. Bastion tiene plataformas de atraque Cylon en penumbra. Se conservan los fondos independientes de los tres espaciopuertos. |
| Frontera | Needle Anchorage muestra sus remolcadores y boyas orbitales. El surtidor de Needle y el muelle cooperativo de Mercy se distinguen del paisaje genérico que compartían. |
| Exploración | Vault Nine, el Archivo del Palimpsesto y la Baliza de regreso tienen tres siluetas diferentes. La escena de los dos soportes de memoria acompaña las expediciones y la del espectrómetro acompaña los dos viajes de Other Shore. |
| Wayfarer y final | Wayfarer tiene un paisaje exterior y una sala de operaciones para la reapertura, las reparaciones y el epílogo de Meridian. Port Mercy tiene una sala de coordinación propia para las operaciones XXIV y XXV de ambos bandos. |

La entrega añade 12 paisajes y cuatro escenas. Diez paisajes sirven de vista inicial de aterrizaje y dos son variantes del mismo surtidor de Needle. Se actualizaron 22 conversaciones. Dos ganaron su primera escena y 20 sustituyeron una ilustración que compartían con otros lugares. Se enlazaron 34 referencias en 12 archivos de datos. Los 16 archivos JPEG de juego suman **986.365 bytes** (0,94 MiB), un incremento del 0,90 % sobre el arte de la base. Las escenas tienen 540 × 320 píxeles y los paisajes, 720 × 360. [Inventario de imágenes](imagenes.csv) · [Referencias y recursos anteriores](referencias.csv) · [Muestra del arte](muestra-recursos.jpg)

## El surtidor durante la campaña

El paisaje operativo se define en `Needle Fuel Exchange`. Los eventos ya existentes `BSG ZK Corridor Attack` y `BSG ZK Corridor Relief` reemplazan su paisaje con la misma vista en condiciones distintas. Durante la emergencia, quedan encendidas las balizas del tanque y la manguera de reserva. Tras el alivio, el surtidor principal vuelve a iluminarse y aparecen equipos de servicio. El orden de los eventos sigue determinando el estado. Los cambios utilizan el campo nativo `landscape` del planeta.

Las escenas se sitúan dentro de las conversaciones existentes, antes de las decisiones de personaje o de misión. La comparación de datos verificó los destinos, recompensas, requisitos, efectos y variables persistentes. [Conversaciones](https://github.com/endless-sky/endless-sky/wiki/WritingConversations) · [Eventos](https://github.com/endless-sky/endless-sky/wiki/CreatingEvents)

## Procedencia

Las imágenes se generaron con OpenAI ImageGen para esta entrega, a partir de descripciones del repositorio español. Se revisaron los recortes, las siluetas y el aspecto a tamaño de juego. Se volvieron a generar la Baliza y Needle Anchorage para que se vieran claramente como instalaciones orbitales. El inventario identifica la plancha o imagen de procedencia, el recorte y su hash. Los recursos previos conservan sus archivos y créditos.

## Validación reproducible

Con un checkout del commit base en `BASE`, un directorio de resultados en `RESULTADOS` y los recursos originales de Endless Sky 0.11.4.0 en `VANILLA`:

```sh
python -B docs/expansion_visual/verificar.py --base "$BASE" --vanilla "$VANILLA" --inventario docs/expansion_visual/frontera_y_zhakor
python -B docs/living_ports/auditar_puertos.py --repo . --vanilla "$VANILLA" --out "$RESULTADOS/puertos" --strict
python -B docs/campaign_evolution/auditar.py --repo . --vanilla "$VANILLA" --out "$RESULTADOS/campana" --strict
bash docs/campaign_evolution/probar_motor.sh "$MOTOR" "$VANILLA"
python -B docs/zhakor/probar_motor.py "$MOTOR" "$VANILLA" --out "$RESULTADOS/zhakor" --workers 1 --case occupation --case colonial_lift --case colonial_transit --case cylon_survey_offer --case cylon_transit --case contained
```

El verificador compara los datos con el commit base, permite únicamente cambios en los campos visuales correspondientes y exige que los archivos anteriores conserven sus hashes. También contrasta las rutas con los recursos del juego base, decodifica las imágenes nuevas y comprueba dimensiones, canales y colisiones. [Métricas](metricas.json)

Endless Sky 0.11.4.0 en Linux cargó los recursos sin errores. Pasaron los dos inicios y las seis regresiones dirigidas de Zha’kor, entre ellas la evacuación, los cruces de ambas facciones y el guardado y recarga del cierre. La auditoría estructural de campaña cubrió 1.079 misiones con cero errores. La auditoría de puertos registró cero incidencias funcionales y cero recursos nuevos fuera de tamaño.

Los cinco perfiles temporales de Needle, Palimpsesto y Wayfarer se generaron dentro del motor. En los tres casos de Needle se comprobó el atraque y el guardado de la secuencia de eventos prevista. La prueba de publicación se concentra en estas rutas y en la interfaz de escritorio. Android y el recorrido completo de las campañas quedan pendientes.

Las capturas se tomaron al recargar en la ventana de Endless Sky. La comparación de Needle usa el mismo piloto operativo con las dos revisiones. La secuencia muestra, de izquierda a derecha, el surtidor operativo, la emergencia y la reapertura. También se comprobaron en pantalla el Archivo del Palimpsesto y el Anclaje de Wayfarer. [Needle antes y después](capturas/antes.jpg) · [Tres estados tras recargar](capturas/needle.jpg) · [Palimpsesto y Wayfarer](capturas/archivos.jpg)
