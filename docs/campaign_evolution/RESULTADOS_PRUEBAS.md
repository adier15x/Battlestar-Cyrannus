# Resultados de pruebas

## Regresiones acumulativas

En la versión 1.2.16, `probar_motor.sh` comprueba también que el jugador pueda adquirir su primera nave y aceptar el informe de incorporación en el astillero de cualquiera de las dos facciones. La comparación acumulativa de `verificar.py` conserva las cinco altas concretas de Campaign Evolution y permite adiciones posteriores. Use `--historical` con el árbol de la entrega original para exigir el recuento y el inventario naval de esa entrega.

## Entrega original

Motor: Endless Sky AppImage oficial 0.11.4.0 en Linux. Datos y gráficos originales de una copia completa del repositorio en la revisión base. Las pruebas nativas se ejecutaron con perfiles limpios y sin tocar guardados reales.

| Prueba | Tipo | Resultado |
|---|---|---|
| `auditar.py --strict`, base y resultado | Estática automatizada con datos vanilla | Cero errores estructurales en ambas versiones; se retiraron el plazo hiperespacial insuficiente y las 130 líneas visibles detectadas fuera de ASCII. |
| `verificar.py` | Regresión estática | Identificadores originales, 5 altas, plazos, escáneres, rutas narrativas, limpieza al abortar o fallar, decisión de custodia, capacidad de insignia y valores de recuperación verificados. |
| `git diff --check` | Estática | Sin errores de espacios o marcadores de conflicto. |
| `--parse-assets`, base y resultado | Carga real del motor | Código 0 y mensaje de análisis sin errores en ambos. Incluye sprites y sonidos. |
| Inicio Colonial y Cylon | Prueba nativa automatizada de 0.11.4 | Se seleccionó cada escenario y se comprobó su condición de facción, el saldo de 3.100.000 y que se encoló el evento de Forgewater. |
| `--ships --loaded` | Consulta de datos del motor | Viper y Raider de 2.040.000 créditos. Raptor y Heavy Raider de artillería de 2.453.000 créditos. Ambas alternativas caben en el presupuesto. |
| Compra con entradas simuladas | Prueba exploratoria | La secuencia confirmó la creación del nombre. La aserción de compra quedó sin pasar tras probar entrada automática con y sin dibujo, por lo que la compra interactiva se mantiene pendiente. |
| Graduación, licencias, ascensos, finalizaciones y noticias | Verificación en el análisis estático | La revisión comprueba referencias y salvaguardas introducidas. Faltan las partidas completas, las derrotas simuladas y la comprobación visual de noticias. |
| Partidas anteriores y Android | Pendiente | Las rutas e identificadores persistentes se conservaron. No se ejecutaron guardados históricos ni se dispuso de Android. |

## Reproducir

En un clon completo, desde la raíz:

```sh
python3 docs/campaign_evolution/auditar.py --repo . --vanilla /ruta/recursos-endless-sky --out /tmp/cyrannus-audit --strict
git worktree add --detach /tmp/cyrannus-base 86a45ab1634f7ad80a9fe175be69287be6573bda
python3 docs/campaign_evolution/verificar.py --base /tmp/cyrannus-base
bash docs/campaign_evolution/probar_motor.sh /ruta/endless-sky /ruta/recursos-endless-sky
```

Con el AppImage extraído, en la última orden se puede usar `squashfs-root/AppRun` y `squashfs-root` como rutas. Las pruebas de inicio dependen del orden de los escenarios en un perfil limpio de 0.11.4 con Cyrannus. Para comparar los CSV se ejecuta el auditor también sobre el worktree base, manteniendo la misma copia de los datos del motor.

El auditor distingue `error` de `revision`. El segundo nivel incluye similitud, pagos atípicos, posibles problemas de texto y condiciones cuyo significado depende de la partida. La prueba del motor es la comprobación de sintaxis y referencias que prevalece sobre la tokenización aproximada del auditor.
