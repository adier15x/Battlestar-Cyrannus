# Pruebas de Wayfarer

Se utilizó la AppImage oficial de Endless Sky 0.11.4 para Linux, que informa `0.11.4.0`. El código de referencia del motor es el tag `v0.11.4`. Cada caso dirigido utiliza un perfil desechable y un piloto controlado. Los ensayos de atraque parten de condiciones de propiedad, instalación, reserva y fecha concretas. Los del tablón usan una copia aislada de los datos que mantiene el contrato ensayado y desactiva los trabajos competidores del complemento. Las condiciones que protegen el contrato de producción permanecen activas.

## Reproducción

Ejecutar desde la raíz del repositorio. `ES_APP` es la carpeta extraída de la AppImage, `ES_SRC` es el checkout del motor en `v0.11.4` y `ES_CONFIG` es un perfil aislado con este complemento como único plugin de juego.

```sh
SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null \
  "$ES_APP/AppRun" -r "$ES_APP" -c "$ES_CONFIG" --parse-assets
SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null \
  "$ES_APP/AppRun" -r "$ES_APP" -c "$ES_CONFIG" --ships --loaded --variants
python3 docs/campaign_evolution/auditar.py --repo . --vanilla "$ES_SRC" \
  --strict --out "$ES_LOG/auditoria"
python3 docs/wayfarer_expansion/probar.py --engine "$ES_APP/AppRun" \
  --resources "$ES_APP" --source "$ES_SRC" --out "$ES_LOG/wayfarer" \
  profit halt ceiling long-absence new-ledger pickup advance-pickup locked \
  damaged-pickup not-due unclaimed
python3 docs/wayfarer_expansion/probar.py --engine "$ES_APP/AppRun" \
  --resources "$ES_APP" --source "$ES_SRC" --out "$ES_LOG/wayfarer" \
  offer no-money occupied order abort industry deposit withdraw fund-supplies doctrine
bash docs/campaign_evolution/probar_motor.sh "$ES_APP/AppRun" "$ES_APP"
```

El ejecutor registra un `motor.log` por caso y facción. Se considera aprobado si la AppImage termina correctamente y escribe la marca `WF_PASS` correspondiente. Los casos de oferta comprueban además la presencia o ausencia del encargo en las ofertas que el motor guardó en una instantánea temporal.

## Evidencia

| Escenario | Resultado |
|---|---|
| Carga del complemento | `--parse-assets` terminó con `Parse completed with no error(s).` |
| Referencias y dependencias | Auditoría estricta con 1.098 misiones y 2.808 dependencias, 0 errores. Conserva observaciones informativas sobre licencias históricas, patrones, recompensas y caracteres. |
| Cascos, variantes y equipamiento instalado | La exportación nativa `--ships --loaded --variants` coincide byte a byte con la obtenida en `484c2a1`. |
| Economía Colonial | Aprobados liquidación de 30.000, pausa por avería, inicialización del libro, techo de 240.000 y una sola liquidación tras una ausencia larga. Un segundo aterrizaje en cada caso conserva el saldo. Los ensayos contabilizan los 100 créditos de sueldo del piloto de prueba por el día de salida. |
| Economía Cylon | Aprobada la liquidación de 30.000 y el segundo aterrizaje sin duplicación. |
| Entrega naval Colonial y Cylon | Aprobada la recogida de Raptor, Heavy Raider, Glaive (Advanced) y Spectre (Advanced) a partir de obras con fecha cumplida. Cada entrega borra el encargo y la fecha. Tras guardar, cargar y volver a atracar, la flota conserva un solo ejemplar. Ambas facciones conservan el encargo antes del vencimiento. La Glaive queda retenida si faltan licencias y el Raptor queda retenido con la estación dañada. |
| Partida anterior a adquirir la estación | En el perfil Colonial sin reclamar, el primer atraque mantiene cerrados el libro y el dique. Se conservaron las definiciones y requisitos de adquisición. Queda pendiente recorrer la adquisición, el aborto y la recuperación para ambas facciones. |
| Misiones anteriores, compañeros y Némesis | Los cambios se limitan a Wayfarer y respetan por inspección las condiciones originales de personajes y campañas. Queda pendiente el recorrido de campaña que cubre bajas definitivas, convalecencia, Meridian y Némesis con ambas facciones. |
| Tablón y saldo personal | Las instantáneas nativas registraron las ofertas de Raptor y Heavy Raider. El encargo inicial desaparece con crédito insuficiente o dique ocupado en ambas facciones. Los ensayos de teclado fallaron al afirmar la aceptación de los contratos iniciales de ambas facciones. Quedan pendientes el recorrido con materiales, el aborto desde el mapa y la cancelación en el despacho. |
| Depósitos y retiros | El ensayo gráfico Colonial agotó el tiempo. La repetición automatizada sin renderizado depositó y retiró 50.000 créditos desde el despacho Colonial, conservando el saldo personal y el de estación esperados. En el despacho Cylon el depósito financió una unidad de reservas y dejó la tesorería en cero. |
| Producción y operaciones regionales | Los contratos, destinos, precios, resultados, capacidades y equipos pasaron el analizador y la auditoría. Los ensayos de teclado del lote de munición fallaron al comprobar su aceptación en ambas facciones. Quedan pendientes la recogida de Aduana, el escaneo en vuelo y los resultados de evacuación y refinería. |
| Doctrinas, daños y paisaje | El despacho Colonial activó la doctrina de intercepción durante el ensayo. La auditoría verificó las condiciones de propietario, daño y reservas, las formaciones y el paisaje personalizado de las cuatro etapas civiles. Quedan pendientes la aparición observada de formaciones, la reparación en campaña y la sincronización de las noticias en partidas antiguas. |

Los primeros perfiles Cylon no completaron el atraque. En los perfiles actualizados se aísla el tráfico y se restaura la reputación de las facciones para poder medir las transacciones. La prueba de rendimiento y composición de tráfico requiere un perfil independiente con las flotas ambientales activas.

El ensayo gráfico de inicio de campaña del repositorio alcanzó su límite de 120 segundos en la partida Colonial durante la ejecución en paralelo. La compra inicial Cylon no se ejecutó en esa tanda.
