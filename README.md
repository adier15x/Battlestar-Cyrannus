# Battlestar Cyrannus · Español

Complemento de aficionados de Battlestar Galactica para Endless Sky 0.11.4. Esta es la edición original en español.

## Instalar

1. Descarga **Battlestar-Cyrannus-1.2.16-ES.zip** y su archivo `.sha256` en el artefacto **jugadores-ES** de la [ejecución correcta de Paquete ES](https://github.com/adier15x/Battlestar-Cyrannus/actions/workflows/paquete.yml) de la revisión que quieras probar. GitHub requiere iniciar sesión para descargar artefactos. Extrae primero el contenedor del artefacto.
2. Comprueba la huella con `sha256sum -c Battlestar-Cyrannus-1.2.16-ES.zip.sha256` o compara el resultado de `Get-FileHash .\Battlestar-Cyrannus-1.2.16-ES.zip` en PowerShell.
3. Cierra el juego y mueve fuera de `plugins` las instalaciones anteriores, incluidos otros ZIP del complemento. Conserva tus partidas. Extrae el ZIP verificado en la carpeta de complementos del usuario. Debe quedar **plugins/Battlestar-Cyrannus/plugin.txt** sin otra carpeta intermedia.
4. Activa Battlestar Cyrannus en Preferencias y reinicia el juego. Puedes elegir Piloto Colonial o Piloto Cylon. Para probar una partida anterior usa una copia.

Para reconocer la actualización del arsenal en la tienda, busca **G2Dual Laser Turret**. Tiene dos emisores con anillos verdes. Si todavía ves un cañón gris, confirma que el ZIP procede de la revisión con las ocho series. Las ediciones anteriores también indican 1.2.16. Comprueba que solo haya una copia activa del complemento.

Para comprobar los propulsores en vuelo, acelera con una **Colonial Gungnir** nueva o una **Cylon Hel** nueva. La primera emite dos chorros azules y la segunda dos rojos. Al girar se iluminan dos salidas laterales opuestas. Una nave adquirida antes de actualizar puede conservar los puntos de motor de la partida guardada.

La carpeta de complementos suele estar en `~/.local/share/endless-sky/plugins` en Linux, `%APPDATA%\endless-sky\plugins` en Windows o `~/Library/Application Support/endless-sky/plugins` en macOS. Si tu instalación cambia la ubicación, ábrela desde el juego.

**Code → Download ZIP** descarga el árbol de la rama con un sufijo en la carpeta. Usa preferentemente el instalador identificado por versión y huella. La descarga de código puede tener otra estructura o compresión. Para trabajar con las fuentes y herramientas usa un clon Git.

Los créditos y licencias se distribuyen en la raíz y en `docs`. Consulta también los [avisos de EW02](docs/electronic_warfare/02_implementacion/CREDITOS_GRAFICOS.md), incluida la autorización de distribución pendiente de confirmación.

Para generar, auditar o adjuntar el paquete a una futura release, consulta `docs/DISTRIBUCION.md` en el clon Git.
