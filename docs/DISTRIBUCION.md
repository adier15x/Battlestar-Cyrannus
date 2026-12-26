# Distribución en español

## Generar el instalador

Usa el clon completo, Git y Python 3.12 con zlib. El ZIP de código omite las herramientas. Desde la raíz, elige el SHA exacto que quieres compilar. El ejemplo usa el commit actual y deja fuera las modificaciones locales.

```sh
rev=$(git rev-parse HEAD)
python3 tools/empaquetar.py "$rev" --salida dist
python3 tools/empaquetar.py "$rev" --salida dist/segunda
cmp dist/*.zip dist/segunda/*.zip
(cd dist && sha256sum -c *.sha256)
git archive --format=zip --prefix=Battlestar-Cyrannus/ "$rev" -o dist/codigo.zip
python3 tools/pruebas.py dist/*-ES.zip dist/codigo.zip
```

Ejecuta la última prueba desde el checkout del mismo commit. El instalador lee los blobs ordenados con Git, aplica DEFLATE 9, fechas de 1980 y permisos 0644. Dos compilaciones en el mismo entorno deben coincidir. Otra versión de zlib puede producir una secuencia comprimida distinta. El script abre y extrae el resultado en un directorio temporal y compara el SHA-256 de cada archivo con el blob original. El tamaño de cada categoría cuenta solo los datos comprimidos. El total del ZIP incluye también cabeceras, rutas y directorio central.

La tarea **Paquete ES** toma la punta de la PR y guarda el ZIP y la huella en **jugadores-ES**. Descarga el artefacto cuando termine correctamente. Para una futura release aprobada, vuelve a construir desde el SHA etiquetado, comprueba las huellas y el perfil limpio y adjunta el ZIP interior y su archivo de suma a la release. El ZIP de código depende del tratamiento de `export-ignore` por GitHub y puede cambiar de nombre y tamaño.

## Criterio de conservación

La referencia histórica de la depuración es [dde6bbc](https://github.com/adier15x/Battlestar-Cyrannus/commit/dde6bbcd40f51d06a17e74864ae20a95c3ed72e7), versión 1.2.16. El empaquetador coteja el contenido con [4fc5e59](https://github.com/adier15x/Battlestar-Cyrannus/commit/4fc5e5934e7ffc3a0c573cb53dbde15c3d81720c), que reúne las ocho series del arsenal antes de aplicar las bajas de la distribución ligera. Se conserva la misma lista de 220 familias retiradas y su huella. Las fuentes y pruebas de las torretas quedan en Git. La lista de admisión es cerrada. Para esta revisión se bloquean también los cambios de bytes de imágenes, audio, datos, iconos y ficheros originales de la raíz salvo el README. La comparación protege las variantes que realmente existían, incluso si coincidían entre sí. No se infieren variantes obligatorias de dimensiones 2×. Por ejemplo, Hydrargyrum ya medía 92 × 126 y 182 × 250. Las máscaras de 2 × 2 son válidas.

Para incorporar contenido nuevo, revisa primero los consumidores, las sustituciones, los créditos y las familias. Actualiza la referencia de control en `tools/empaquetar.py` a un commit de contenido ya verificado, ajusta el listado de bajas y su huella, clasifica las nuevas rutas y revisa los umbrales en `tools/pruebas.py`. Si cambia la selección, sincroniza `.gitattributes`. Una ruta nueva, un enlace simbólico o una dependencia de la referencia alterada bloquean el empaquetado hasta su revisión.

Los originales de las torretas, registros de generación, auditorías y evidencias se conservan en Git. Los mapas históricos de la raíz documentan procedencia y los lee `preparar.py`. Para regenerar el arsenal sigue la [guía original](arsenal_propio/README.md) con el checkout de d80e31a como entrada. Los nombres antiguos en `montajes.py` son claves de tamaños. Las rutas de salida se obtienen del plan y `recursos.json`. El validador coteja ese plan y sus 783 PNG.

### Montajes en vuelo

El índice cerrado [vuelo3d.tsv](../tools/vuelo3d.tsv) sustituye exactamente los 42 montajes de la referencia y añade sus 42 pares de alta resolución. El empaquetador fija el identificador del índice en Git y comprueba el blob de cada PNG. Verifica también que los maestros se encuentran en el repositorio y los excluye del ZIP junto con el taller y el banco de pruebas. El archivo independiente bc_compact_battery.png conserva su protección original.

El instalador contiene 1938 archivos. Las 84 texturas ocupan 329 780 bytes DEFLATE y la batería independiente añade 972. Si se modifica un modelo, repetir la [auditoría de vuelo](arsenal_propio/torretas/vuelo3d/README.md), actualizar sus identificadores en el índice y comprobar el nuevo identificador con `git hash-object tools/vuelo3d.tsv` antes de ajustar FLIGHT_BLOB y la medición de tamaño. Las demás categorías conservan sus controles.

## Evidencia de las retiradas

[Lista de familias y destinos efectivos](../tools/retiradas.tsv). El código del motor se examinó en [406661e](https://github.com/endless-sky/endless-sky/tree/406661ebc4920816d02ac66e7e89e18554cfe0c8). Se cruzaron los nombres normalizados por ImageFileData, los fotogramas de ImageSet, las rutas de las dos fuentes de datos y los usos en código. En Outfit y Drawable la miniatura procede del argumento de `thumbnail`. El cargador diferido de `outfit/` no construye una ruta a partir del ID. No hay colisión con familias originales de Endless Sky para las bajas. Los consumidores ya usaban los destinos indicados antes de esta PR.

- Los 154 nombres de los dos mapas históricos apuntan a diseños propuestos. Los objetos usan `cyrannus_arsenal`. Los ocho diseños especiales afines a Archive, Meridian y Wayfarer tampoco se enlazaron desde los datos. Archive Aegis ya usaba `outfit/huge shield`.
- Las 13 parejas dun1 de EW02 se sustituyeron en 5acb5ea. La primera pertenecía a Artemis. Coincide con las dos escalas históricas de Archive Aegis, pero su baja se justifica por separado.
- Otras 45 familias se rastrean por `ruta_anterior` en el [inventario del arsenal](arsenal_propio/inventario.csv). Se conservaron todos los destinos en uso. Las referencias de los proyectiles y montajes aparecen en las armas y efectos del nuevo arsenal.
- Los ZIP incrementales se reproducen desde 43dbcd1 y ee27db2. Sus 61 y 33 entradas respectivamente coinciden con los blobs de esos commits. En la referencia actual 43 y 25 se mantenían idénticas y las demás se habían actualizado. Los asistentes de migración trabajan con archivos extraídos y partidas.
- Los 34 archivos de `_menu` sustituyen imágenes del motor. Se mantienen también los fondos referenciados en `living_universe.txt`, Test Haven, las máscaras y las rutas sin prueba suficiente de desuso. Ship guarda sprites y miniaturas, por lo que una partida antigua puede tener referencias ausentes de las definiciones actuales.

Para probar una instalación extrae el paquete en un perfil vacío y ejecuta `endless-sky -c "$PERFIL" --parse-assets`. Compara con un perfil independiente de la referencia. Las [pruebas de vuelo y tienda](arsenal_propio/auditoria/README.md) se ejecutan desde el clon usando como raíz del complemento el directorio extraído.
