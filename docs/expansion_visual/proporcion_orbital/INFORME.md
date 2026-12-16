# Tamaño y separación orbital de las lunas

En Demeter Reach, la luna tenía el 93,6 % del diámetro del planeta y lo tapaba parcialmente. Ahora tiene el 23,4 % y las siluetas quedan separadas durante toda la órbita. A la izquierda se ve la escena anterior y a la derecha la corregida. Las dos capturas se tomaron en Endless Sky 0.11.4.0 al despegar del puerto, con el mismo nivel de zoom.

![Comparación de Demeter Reach. A la izquierda la luna cubre parte del planeta. A la derecha se ve como un cuerpo más pequeño y separado.](capturas/demeter-antes-despues.jpg)

Se midieron 66 lunas y cuerpos de ambientación en 46 sistemas. Las 24 lunas sin escala explícita medían entre el 62,5 % y el 93,6 % del diámetro del planeta principal. Con la escala `0.25`, ahora miden entre el 15,6 % y el 23,4 %. La mayor luna del conjunto revisado mide el 30 % del diámetro de su cuerpo principal.

Se ajustó el radio orbital de 46 lunas en 36 sistemas. El espacio mínimo entre el borde de una luna y el de su cuerpo principal es de 17 unidades del juego. Entre una luna y otro satélite del mismo cuerpo es de 18 unidades. Los tamaños de los planetas, los periodos orbitales y las rutas de salto conservan sus valores originales. El [detalle por sistema](cambios.csv) recoge las escalas, las distancias y la separación respecto al cuerpo principal.

El cálculo sigue el criterio de Endless Sky para el radio de un cuerpo estelar. Se toma la menor dimensión del sprite una vez aplicada la escala y se divide entre dos. La distancia al centro del cuerpo principal y la diferencia entre los radios de dos órbitas concéntricas permiten comprobar la separación durante todo el recorrido. [Radio estelar](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/StellarObject.cpp#L43-L72) · [Dimensiones del sprite](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Drawable.cpp#L56-L80)

## Verificación

El verificador compara las definiciones con la revisión `484c2a1664b6d1c37ce60475cdf93a2cd47e86c6` y comprueba que los cambios se limitan a la escala y el radio orbital de las lunas. La edición Linux de Endless Sky 0.11.4.0 cargó los 36 sistemas corregidos y la prueba de partida nueva pasó para la Flota Colonial y el Imperio Cylon.

```bash
python -B docs/expansion_visual/proporcion_orbital/verificar.py \
  --vanilla /ruta/a/recursos-de-endless-sky --base /ruta/a/la-revision-base
bash docs/campaign_evolution/probar_motor.sh \
  /ruta/a/AppRun /ruta/a/recursos-de-endless-sky
```
