# Registro de cambios

| Archivo | Cambio |
|---|---|
| `data/wayfarer_world.txt` | La propiedad y el estado de daños determinan cuándo aparecen las descripciones civiles. |
| `data/cyrannus_dispatch.txt` | El parte civil de Wayfarer sigue su nivel de desarrollo mientras el anillo está en servicio. El aviso de escasez se publica desde que se reclama la estación. |
| `data/war_logistics.txt` | Los cuatro eventos de desarrollo mantienen el arte de la PR #21. Los precios y sus condiciones de avance se conservan. |
| `data/living_universe.txt` | Se corrige la propiedad del tráfico y se enlazan las cuatro formaciones doctrinales. |
| `data/wayfarer_operations.txt` | Se amplían los dos despachos originales con tesorería, estado de proyectos, cancelación y defensa. |
| `data/wayfarer_expansion.txt` | Se definen las familias `BSG Wayfarer Ops`, formaciones de doctrina, bancos de electrónica, encargos, contratos civiles y aviso de recogida. El transporte a Ash concede autorización de atraque para evitar que la reputación Cylon bloquee el contrato aceptado. |
| `docs/wayfarer_expansion/probar.py` | Pruebas con pilotos desechables para la AppImage oficial. |

Las nuevas condiciones usan el prefijo `bsg wayfarer ops`. `next settlement` guarda la siguiente fecha. `treasury` guarda el balance de estación. `naval project` y `naval release` son el encargo y su fecha. `doctrine` selecciona la formación. `dradis calibrated` registra el éxito de campo y las condiciones `busy` y `cooldown` regulan trabajo simultáneo y repetición.

La inicialización ocurre una vez en un atraque con propietario. Un piloto de un guardado anterior empieza con el libro de tesorería vacío y conserva las condiciones de propiedad, construcción, daños y compañeros. El guardado conserva tanto las misiones pendientes como las condiciones de un lote ya entregado. Se utilizan cascos, imágenes y outfits existentes.
