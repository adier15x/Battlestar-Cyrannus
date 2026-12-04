# Resultados de validación

Entorno probado. AppImage Linux x86_64 de Endless Sky 0.11.4 con una configuración temporal. Las pruebas de tienda usaron SDL con renderizado fuera de pantalla. El contraste antes/después se hizo contra el commit `eeb27d3bbf88a2880aff23102344d25a836c513e`.

## Motor y análisis

| Prueba | Resultado |
|---|---|
| Auditoría EW01 sobre la base | Ejecutada con exportación de naves, outfits, astilleros y validador nativo |
| Auditoría EW01 sobre el parche | Ejecutada con el mismo motor. 221 modelos concordantes y una instancia en línea identificada |
| `--parse-assets` | La base y el parche pasaron sin errores |
| Canales y cargas de fábrica | Ninguna configuración nueva excede los canales, el presupuesto informático ni el espacio disponible de su stock |
| Comparación de atributos | 111 configuraciones con capacidad informática. El validador comprueba que se mantienen los outfits anteriores, los valores de casco ajenos a EW02 y los identificadores |
| Energía y calor | Las configuraciones nuevas no introducen déficit nominal adicional. El cálculo compara la misma envolvente del motor, sin impactos ni combates prolongados |
| Recursos y certificaciones | 16 miniaturas únicas y 13 pares PNG originales de Boss Loot con tamaño normal y @2x. Dos tiendas de facción y catálogo de pruebas cargados en datos |
| Progresión inicial | Las cuatro opciones de academia siguen siendo asequibles con los 3.100.000 créditos existentes |

## Integración dentro del juego

| Escenario | Resultado comprobado |
|---|---|
| EW02 Buy Swap Sell | Compra un DRADIS cylon. El atributo de escaneo cambia. Aunque sobra capacidad general, el canal ocupado bloquea un DRADIS colonial. Tras vender el primero, se recupera el canal, se compra el segundo y cambia la lectura de escaneo |
| EW02 License | El vendedor bloquea Hermes sin certificación. Después de que el escenario otorga la licencia existente, permite instalarlo. La nave adquiere 0,8 de interferencia radar y 0,28 de protección ion |
| EW02 Legacy Save | Abre una partida con un Raptor guardado. Su casco antiguo conserva capacidad cero y la tienda rechaza instalar un módulo |
| EW02 Migrated Save | La copia migrada abre con el mismo modelo y admite dos unidades de capacidad y un canal sensor. La copia se genera sin instalar módulos, conservar el original se verifica por escritura exclusiva y repetir la conversión deja un archivo idéntico |
| Audit Registry Colonial Return y Cylon Return | Continúa disponible la devolución voluntaria de los dos cascos de mando con el ID de custodia |
| Audit Supply Colonial Retry y Cylon Retry | Ambas facciones vuelven a recibir una entrega después de abortarla |
| Audit Press Archive | Se preserva la recuperación de boletines sin sobrescribir los registros fechados |

La prueba de tienda se encuentra en `pruebas/tienda.txt`. Las cinco regresiones de campaña reutilizan partidas preparadas de la corrección anterior. Sus resultados son verificaciones dirigidas. La auditoría estática examinó los modelos de NPC y sus herencias, pero falta medir su efectividad electrónica en combate y recorrer todas las ramas narrativas. Quedan pendientes Android, el rendimiento de flotas extendidas y el ajuste de la duración de estados por impacto durante pruebas de combate.
