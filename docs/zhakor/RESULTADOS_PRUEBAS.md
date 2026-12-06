# Resultados de pruebas

Se usó la AppImage oficial de Endless Sky 0.11.4.0 en Linux, con vídeo SDL offscreen, audio nulo y perfiles aislados. El analizador nativo de recursos cargó los datos. La línea de base y la expansión superaron los inicios originales colonial y cylon. El auditor general examinó 1.031 misiones y 2.560 dependencias con cero errores estructurales. Los avisos generales de licencias, sprites y patrones proceden de configuraciones fuera del arco y no se contaron como correcciones.

## Pruebas de motor

| Escenario | Comprobación realizada |
| --- | --- |
| quiet y late_notice | Una partida colonial sin indicios mantiene la invasión apagada. El aviso tardío habilita la oferta sin invadir ni abrir el umbral. |
| colonial_breach | Vuelo desde Caprica, parada de combustible en Silent Meridian, contacto y entrega de observadores en Coldwell. La ruptura queda registrada sin activar invasión. |
| cylon_breach_offer | Bastion ofrece y acepta el traslado de relojes. La invasión sigue apagada. |
| occupation | El evento cambia el gobierno del puerto de mineral y bloquea su acceso. Coldwell Exchange sigue accesible y el estado de ataque se guarda. |
| colonial_lift | Aceptación en el Intercambio, vuelo y entrega de los seis evacuados en el Muelle Cooperativo. |
| colonial_transit | Viaje de ida y vuelta a través del umbral, escala efectiva en la Baliza y entrega en Port Mercy. |
| cylon_survey_offer y cylon_transit | Oferta de la expedición cylon, cruce, asistencia a su cápsula neutra, regreso y entrega real del registro. La primera iteración usó abordaje hostil y no reconoció la asistencia. La segunda registró el evento correcto. |
| public_record | Entrega del registro de posguerra en Mercy. La decisión de divulgar sin coordenadas queda activa y su alternativa permanece desactivada. |
| contained y reload | El cierre apaga el acceso, Coldwell recupera gobierno y atraque, las consecuencias se conservan al guardar y recargar, y la reputación cylon sigue siendo negativa en el piloto colonial de prueba. |
| janus_before y janus_after | Sobre la combinación local con el PR #13, la espera del aviso se activa solo tras la caída de Jano. El aviso mantiene la invasión apagada. |

Los estados intermedios de los pilotos se prepararon en los perfiles de prueba. Los escenarios de tránsito, rescate colonial y expedición cylon ejecutaron controles, vuelos y entregas reales. El cierre reproduce eventos de la resolución tras establecer el hito de derrota. Queda pendiente jugar la última batalla de cada facción, recorrer las dos campañas completas sin preparación y revisar las noticias en la interfaz móvil.

La extracción nativa de estadísticas cargó los seis modelos Zha’kor y los cuatro perfiles de escolta y mando relevantes. [Perfiles cargados](perfiles_motor.csv)

## Reproducción

Desde la raíz del complemento, usa las rutas de una instalación del motor y de los dos árboles de datos de referencia.

```sh
python docs/zhakor/auditar.py --base /ruta/a/base-estable --vanilla /ruta/a/endless-sky-v0.11.4 --out /tmp/zhakor-estatico
python docs/campaign_evolution/auditar.py --repo . --vanilla /ruta/a/endless-sky-v0.11.4 --out /tmp/zhakor-general --strict
bash docs/campaign_evolution/probar_motor.sh /ruta/a/AppRun /ruta/a/recursos
python docs/zhakor/probar_motor.py /ruta/a/AppRun /ruta/a/recursos --out /tmp/zhakor-motor --workers 2
python docs/zhakor/probar_motor.py /ruta/a/AppRun /ruta/a/recursos --repo /ruta/a/version-combinada --out /tmp/zhakor-janus --case janus_before --case janus_after
```

El volcado de modelos usa las opciones --ships --loaded --variants con el complemento instalado en un perfil temporal. Las pruebas de PC no verifican el rendimiento del combate, el tamaño de interfaz ni el comportamiento de otros ports en Android.
