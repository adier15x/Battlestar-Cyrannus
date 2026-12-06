# Resultados de pruebas

Las pruebas nativas usaron el AppImage oficial de Endless Sky 0.11.4.0 en Linux y pilotos temporales. Los perfiles preparados contienen los hitos de etapas anteriores. Para validar los efectos de una secuencia, el motor ejecutó los eventos originales de la expansión en orden. Los perfiles y las partidas de usuario quedaron separados.

| Comprobación | Resultado |
|---|---|
| Carga del complemento | `--parse-assets` completó el análisis sin errores. |
| Inicio de ambas campañas | Los dos inicios conservaron facción, saldo y programación del mercado original. |
| Exposición colonial | Se abordó Libro de Garantías en Sable y se entregó a Alecto. La misión concluida aplicó el evento público. |
| Exposición cylon | Se auxilió a Cuarto Testigo en Cold Crucible y se entregó la certificación en Foundry Road. La otra perspectiva aplicó el mismo cambio territorial. |
| Cold Crucible | Se aterrizó bajo administración rebelde con permiso de misión. La entrega en Murmur cortó el suministro. Otro perfil abordó el registro y recuperó el sistema. |
| Caída colonial | Una Glaive partió de Sable recuperado. Hizo escala y reabasteció en Lantern, abordó el registro de Cold Crucible y entregó el acta en Foundry Road. Se verificaron ambas marcas territoriales, el cierre del Directorio, la decisión pública y la persistencia de la hostilidad hacia Cylon. |
| Reconstrucción | Se entregaron las juntas en Sable y se activó el evento de reapertura parcial. |
| Gobierno y guardado | Un perfil verificó el gobierno rebelde del sistema y del planeta. Otro confirmó su restitución y la persistencia de ambos hitos tras guardar y cargar. El guardado conserva la secuencia de eventos aplicada. |
| Secuencia posterior | El puente de Changing Front permaneció bloqueado antes de la caída. Con la caída registrada, programó el aviso posterior sin activar la invasión en ese momento. |
| Configuración naval | La exportación `--ships --loaded --variants` confirmó que la Spectre de custodia hereda categoría, casco, escudos, masa y lista de monturas. La revisión de datos verificó el intercambio de procesador, su capacidad y el canal de sensores. |

La auditoría estática verificó 1.032 misiones sin errores estructurales, los IDs antiguos, los destinos, las dependencias y los caracteres de los cinco archivos jugables nuevos. Los dos avisos de fotogramas de ion, cuatro licencias internas, 22 parecidos y 12 pagos atípicos son de la base. Los dos bandos conservan sus actitudes hostiles. Las diez variantes de flota se revisaron en los datos y la nave mixta se cargó en el motor. Sigue pendiente el ensayo prolongado de sus apariciones en combate, la misión final cylon y las dos inspecciones opcionales de principio a fin. No se hicieron pruebas en Android.

Durante la prueba del final colonial, una patrulla destruyó un registro asignado al mismo gobierno que los combatientes. El registro pasó a utilizar la custodia nativa de un dispositivo sellado. Sigue siendo abordable y deja de ser un objetivo prioritario de las patrullas de los dos bandos. Se repitieron el cierre colonial y la recuperación cylon con el ajuste aplicado.

## Reproducir

```sh
git worktree add --detach /tmp/cyrannus-janus-base 5d077404fea78a15398f2f9cdf9a3e5fe9d404ee
python3 docs/janus_uprising/verificar.py --base /tmp/cyrannus-janus-base
PYTHONDONTWRITEBYTECODE=1 python3 docs/campaign_evolution/auditar.py --repo . --vanilla /ruta/squashfs-root --out /tmp/cyrannus-janus-static --strict
bash docs/campaign_evolution/probar_motor.sh /ruta/squashfs-root/AppRun /ruta/squashfs-root
python3 docs/janus_uprising/probar_motor.py /ruta/squashfs-root/AppRun /ruta/squashfs-root --out /tmp/cyrannus-janus-motor
```

El ejecutor admite `--case` para seleccionar escenarios concretos. El resultado de cada escenario pone un marcador independiente en su registro.
