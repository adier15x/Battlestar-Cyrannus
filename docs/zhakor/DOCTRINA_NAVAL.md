# Doctrina naval

| Modelo interno | Función observada |
| --- | --- |
| Undertow Leech | Interceptor de sondeo y persecución. Dos Sifones de corto alcance. |
| Undertow Echo | Reconocimiento armado. Lanza de Archivo y torreta. |
| Undertow Husk | Escolta que presiona escudos con la torreta de extracción. |
| Undertow Maw | Nave de línea para bloqueo y defensa de acceso. |
| Undertow Eclipse | Asedio excepcional con seis torretas. |
| Undertow Anchor | Infraestructura armada y objetivo principal de la contraofensiva. |

Se conservan el equipo de fábrica, los sprites, los puntos de disparo y los sonidos. Los seis modelos impiden captura directa. Las dos armas propias no se pueden saquear. El resto del equipo de archivo y de serie conserva sus reglas. El Sifón mantiene alcance nominal de 600 y daño de escudo superior al de casco. La torreta de extracción conserva alcance nominal de 750. Sus alcances se calculan como velocidad por vida útil. Ninguno de los seis modelos Zha’kor tiene hangares. Las ocho variantes nuevas de combate diferencian sondeo, bloqueo y guardia, con un máximo de dos naves por aparición. Los capitales Zha’kor permanecen en encuentros de campaña.

DRADIS Pasivo aporta inspección de equipos 28/13 y DRADIS Integrado 19/16 más inspección de carga 9/9. Cada uno utiliza tres unidades de espacio, una de capacidad informática y un canal sensor. La nueva inspección usa la capacidad nativa de la nave y un objetivo de escaneo. El preludio de carga admite cualquier equipo que aporte el atributo. Se preservan los otros catorce ordenadores, así como Glaive, Spectre y sus versiones Advanced. [Catálogo naval](naves.csv) · [Flotas](flotas.csv)

## Reserva de energía

En Endless Sky 0.11.4 una nave sin reserva pierde la energía sobrante al comenzar el siguiente ciclo. La Eco y la Coraza generan 18,2 unidades por ciclo y la Fauce genera 44. La Lanza de Archivo necesita 85 por disparo, la torreta extractora 88 y el Sifón 38. Las reservas integradas permiten acumular una salva completa sin añadir equipo ni botín.

| Modelo | Consumo de una salva | Reserva |
| --- | ---: | ---: |
| Eco | 85 + 2,66 = 87,66 | 100 |
| Coraza | 38 + 2 × 88 = 214 | 250 |
| Fauce | 2 × 38 + 4 × 88 = 428 | 500 |

Los [perfiles del motor](perfiles_motor.csv) se obtienen con `--ships --loaded --variants`. Para probar el combate desde la raíz del repositorio, usa el ejecutable, los recursos y el código fuente de Endless Sky 0.11.4.

```sh
for nave in Echo Husk Maw; do
    python3 docs/combat_evolution/comprobar_motor.py --repo . --engine "$MOTOR" \
        --resources "$RECURSOS" --source "$FUENTES" --out dist/combate "$nave" || exit 1
done
```

El blanco recupera 12 unidades de escudo por ciclo hasta un máximo de 165. La prueba exige que cada nave lo inutilice en 1.500 iteraciones o menos con la semilla 42. Sirve para detectar armas inoperantes. El equilibrio de las misiones requiere una prueba de campaña aparte.
