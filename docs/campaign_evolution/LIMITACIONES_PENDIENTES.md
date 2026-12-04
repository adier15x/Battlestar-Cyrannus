# Limitaciones y trabajo pendiente

- Las pruebas de Linux ejecutaron el motor oficial y verificaron la carga. No cubren una partida completa, captura o pérdida de cada NPC, todos los ascensos ni los resultados de combate en todas las ramas.
- Los eventos con fecha se encolan en `PlayerInfo::New`. Una partida comenzada antes de instalar el parche no recibe retroactivamente ese calendario. Las misiones nuevas sí pueden aparecer si se cumplen los hitos guardados. Las misiones que ya estaban aceptadas conservan sus plazos y objetivos persistidos.
- La recuperación anticipada de los dos mercados se despacha cuando el jugador vuelve a aterrizar en el puerto de entrega y se evalúa el coordinador local. Si se marcha, la fecha automática sigue siendo el límite.
- La especialización de escolta y línea se ha mejorado en los informes y en las decisiones existentes. Queda pendiente medir patrones de combate y equilibrar cada casco con pruebas completas. El complemento no incorpora el proyecto Electronic Warfare.
- El auditor marca 22 grupos similares y 12 recompensas atípicas para revisión editorial. No distingue todos los efectos de una conversación ni simula reputación, todas las ramas o la economía.
- Las cuatro referencias a `BSG Internal Yard Service` corresponden a equipos de servicio interno. No se les concede una licencia nueva sin verificar el flujo de refit y la visibilidad en las tiendas.
- Quedan sin medir el tiempo real de juego, la aparición estadística de flotas, el rendimiento en Android y la compatibilidad con partidas históricas representativas. Los cambios usan datos nativos, pero la compatibilidad móvil empírica sigue pendiente.
