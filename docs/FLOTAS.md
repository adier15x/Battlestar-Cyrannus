# Refuerzos aliados y laboratorio de flotas

La UNSC vuela bajo el gobierno BSG Colonial y el Covenant bajo BSG Cylon. Las tripulaciones siguen la diplomacia y la reputación de sus aliados. Las patrullas coloniales de Caprica y Picon y las incursiones de Sector Cylon, Nexo Cylon y Cylon Foundry pueden incluir escoltas aliadas. La selección es aleatoria. Las patrullas Deadlock incorporan los refuerzos de línea, logísticos, de misiles y capitales cuando están disponibles en la campaña. Los grupos del acuerdo de defensa conjunta mantienen sus composiciones previas.

Las 17 variantes de peso 1 se añaden a diez flotas sin cambiar los intervalos entre apariciones. Cada variante contiene al menos una nave local. Los cazas y transportes viajan en hangares. Para ajustar una formación, busca su bloque al final de data/zz_flotas_halo.txt y actualiza el inventario tools/flotas.tsv y su identificador en tools/empaquetar.py.

## Pruebas

En el Laboratorio de Cyrannus compra los modelos en Test Haven. En Skirmish Control acepta «Observar - UNSC contra Covenant». Regresa sin disparar cuando una formación quede fuera de combate. Si tienes una versión anterior de este trabajo, cancélalo y vuelve a aceptarlo.

En Endless Sky 0.11.4 se generaron 120 grupos por flota con Fleet::Place, almacenamiento de cazas activado y semilla 42. Aparecieron los 30 modelos, todos bajo el gobierno esperado y con los ocho modelos embarcables en bahías. El banco también comprobó la aparición de grupos originales en cada flota.

|Flota|Grupos mixtos de 120|
|---|---:|
|BSG Patrulla Colonial|42|
|BSG Colonial Deadlock Patrol|42|
|BSG Colonial Deadlock Logistics Patrol|37|
|BSG Colonial Deadlock Missile Patrol|68|
|BSG Colonial Deadlock Capital Patrol|70|
|BSG Cylon Raid|37|
|BSG Cylon Deadlock Patrol|42|
|BSG Cylon Deadlock Logistics Patrol|73|
|BSG Cylon Deadlock Missile Patrol|53|
|BSG Cylon Deadlock Capital Patrol|63|

Antes de añadir las variantes se verificaron 17 duelos, dos ciclos de despliegue y recuperación por portanaves y seis saltos tras recargar los grupos. El Covenant ganó cinco de cinco ejercicios del laboratorio. Conviene evaluar el equilibrio de las patrullas durante una campaña larga. Las pruebas del motor no incluyen inspección gráfica.
