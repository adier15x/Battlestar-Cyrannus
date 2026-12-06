# Auditoría inicial

La base estable fue `main` en `5d077404fea78a15398f2f9cdf9a3e5fe9d404ee`, con Combat Evolution integrado. GitHub mostraba el PR #11 de correcciones abierto. Beyond the Frontier parte directamente de la base publicada y sus archivos jugables no comparten rutas con ese PR. [Revisión base](https://github.com/adier15x/Battlestar-Cyrannus/tree/5d077404fea78a15398f2f9cdf9a3e5fe9d404ee) · [PR #11](https://github.com/adier15x/Battlestar-Cyrannus/pull/11)

Se cribaron **1.016 definiciones de misión**, **371 noticias**, **177 eventos** y **771 orígenes de oferta con planeta literal**. Los 51 sistemas con objetos identificados incluyen destinos de pruebas. Una oferta literal no equivale a una cadena jugable ni mide tráfico real. Las tablas de base registran todos los archivos de misiones y distinguen las señales de conversación, repetición, transporte, escolta, abordaje, asistencia y escaneo. [Censo de misiones por archivo](misiones_base_por_archivo.csv) · [Geografía de base](distribucion_base.csv)

| Bloque existente | Estado al inspeccionar sus definiciones |
|---|---|
| Lost Routes, Undertow y Meridian | Arcos extensos con cierres y cambios persistentes. Undertow ya lee las dos treguas de `nemesis.txt`. Meridian concentra gran parte de sus ofertas en Wayfarer Anchorage. |
| Living Spaceports 31 | Ocho series civiles de tres fases, contactos, retornos, secretos y reacciones. El prólogo del archivo y su entrega están escritos. Su cierre en Blackglass dependía de un servicio ausente en la base. El arreglo pertenece al PR #11. |
| Living Universe, Living War y logística | Comercio, convoyes, recuperación, rescates, rotación de flotas y cambios regionales. Muchos encargos son repetibles por diseño. Obsidian y Lantern ya tienen estados aprovechables. |
| Wayfarer, Free Berths y Blackglass | Facciones independientes con rutas optativas, acceso variable y objetivos de salvamento. Coldwell, Needle y los puestos sin servicios sirven de transición entre recorridos. |
| Resurrection y Campaign Evolution | Operaciones opcionales de prueba material, rescate y escolta. Hay un bloqueo anterior en el tablón del Nexo registrado en el PR #11. |
| Kestrel, Mara Venn y Tamsin Roe | Dos rivalidades existentes en `nemesis.txt`, con seis misiones y continuidad hacia Undertow. No había intervalo entre reencuentros. Aceptar de nuevo la primera etapa borraba la pérdida anterior del rival. |

## Distribución elegida

Caprica y Cylon Bastion concentraban 176 y 173 orígenes literales. Lantern Anchorage tenía cero, Demeter tres, Sable Mill tres, Cold Crucible tres, Broken Halo tres y Last Lantern tres. Las rutas nuevas pasan por esos lugares, por la franja industrial y por plataformas sin servicios. El mapa base se conserva. Las pruebas apuntan a capacidad mínima y acceso por aterrizaje, en vez de inferir visitas a partir de la cantidad de contenido.
