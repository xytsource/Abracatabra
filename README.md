# Abracatabra

A local image-to-ICO converter with a pixel-art wizard cat.

**Version 1.0.1 · Source-available · Noncommercial · @xytsource**

## English

- Load PNG, JPG, WEBP and BMP images; browse or drag and drop one file.
- Select 16, 32, 48, 64, 128 and 256 px; export one multi-resolution icon.
- Fit the whole image onto a centered square canvas with transparent padding.
- Crop a 1:1 square manually: drag the image, zoom with the wheel or slider (up to 1600%), and apply to refresh all previews. The original file is untouched.
- Preview all generated sizes before exporting.
- Switch between English and Spanish from the title bar; the last language is saved locally.
- Process files locally, without telemetry or network requests.
- Animated wizard cat with eight original poses, contextual messages and a live count of sizes included in the ICO.

### Run on Windows

1. Install Python 3.12 x64, including the Python launcher.
2. Extract the entire source ZIP.
3. Double-click `SETUP.bat` once to create the virtual environment and download dependencies.
4. Double-click `RUN.bat`.

Internet access is needed to download dependencies during setup, not for conversion.

### Language

Use EN / ES in the title bar. The interface, crop editor, mascot messages, summaries and application errors update without restarting. Images and selected output sizes remain unchanged. Native file picker controls and system dialogs may follow the Windows language.

### Crop a non-square image

Load an image, click **Crop**, drag to position the subject, and zoom until it fills the square. Click **Apply crop** and then **Convert to ICO**. **Fit** switches back to the entire image; **Crop** reopens the last crop. **Reset** restores the centered crop. Escape or **Cancel** leaves the previous selection unchanged.

### Build a portable EXE

Run `AUDIT_DEPENDENCIES.bat` to check the installed build dependencies against known vulnerability records (Internet required). Then run `BUILD_EXE.bat` to validate dependencies, run tests, build and smoke-test the packaged application, and generate a portable ZIP and SHA-256 checksum. Open `dist/Abracatabra/Abracatabra.exe` and keep the complete directory together. The archive includes portable instructions and a dependency and license-file inventory. Review findings and licensing before any public release.

### Notes

Input is limited to 64 MB and 32 megapixels. Animated images use their first frame. Original dimensions are not altered on disk. The previews show the selected icon resolutions scaled for the interface. The source image is not overwritten.

The v1.0.1 source retains the tested beta application behavior and changes the Windows packaging. Extract into a new directory so the earlier full PySide6 environment is not reused. See `QA.md` for validation scope and `DISTRIBUTION_CHECKLIST.md` before publishing Windows portable assets.

## Español

Conversor local de imágenes a ICO, con un gato mago pixel art.

- Imágenes PNG, JPG, WEBP y BMP mediante selección o arrastre.
- Selección de 16, 32, 48, 64, 128 y 256 px para un ICO multirresolución.
- Modo Fit: conserva toda la imagen, sus proporciones y transparencia.
- Modo Crop: recorte cuadrado 1:1, desplazamiento con el mouse, zoom con rueda o deslizador (hasta 1600 %) y actualización de todas las vistas al aplicar.
- Vista previa por resolución, mascota animada con ocho poses, mensajes de humor contextual y contador de tamaños incluidos en el ICO.
- Selector EN/ES en la barra superior con cambio inmediato y preferencia guardada localmente.
- Sin conexión a Internet durante la conversión, sin telemetría.

### Ejecutar en Windows

1. Instala Python 3.12 x64, incluyendo el launcher de Python.
2. Descomprime el ZIP completo.
3. Ejecuta `SETUP.bat` una vez para instalar las dependencias en el entorno virtual.
4. Ejecuta `RUN.bat` para abrir la aplicación.

### Idioma

Usa EN / ES en la barra superior. Se traducen la interfaz, el editor de recorte, los mensajes del gato, el contador y los errores propios de la aplicación sin reiniciar. La imagen y las resoluciones seleccionadas permanecen intactas. Los controles nativos de selección de archivos y diálogos del sistema pueden seguir el idioma de Windows.

### Recortar una imagen

Carga una imagen y pulsa **Crop**. Arrastra la imagen para centrar el elemento deseado, amplíala con la rueda del mouse o el deslizador y pulsa **Apply crop**. Las seis previsualizaciones muestran el resultado; puedes convertirlo a ICO o volver al modo **Fit**. **Reset** centra el recorte nuevamente y **Cancel** conserva la selección anterior.

### Crear EXE

Ejecuta `AUDIT_DEPENDENCIES.bat` para revisar las dependencias instaladas frente a registros de vulnerabilidades conocidas (requiere Internet). Luego ejecuta `BUILD_EXE.bat`. Comprueba las dependencias, ejecuta pruebas, compila y prueba automáticamente el ejecutable y genera el ZIP portable junto con su SHA-256. Conserva completa la carpeta `dist/Abracatabra`. El ZIP incluye instrucciones y un inventario de versiones y avisos de licencias. Revisa los resultados y las licencias antes de publicar.

### Límites y estado

Imágenes de hasta 64 MB y 32 megapíxeles. Si están animadas, se utiliza el primer cuadro. La fuente no es modificada. La vista previa de los tamaños se adapta al espacio de la ventana.

La versión 1.0.1 conserva el comportamiento de la beta probada y cambia el empaquetado Windows. Descomprime en una carpeta nueva para no reutilizar el entorno completo anterior de PySide6. Consulta `QA.md` para conocer el alcance de las pruebas y `DISTRIBUTION_CHECKLIST.md` antes de publicar archivos portables de Windows.

## License / Licencia

The original application is source-available under [PolyForm Noncommercial 1.0.0](LICENSE). Use, changes and distribution are permitted under its terms; commercial licensing outside those terms requires separate authorization from the copyright holder. This is not an OSI-approved open-source license. See `NOTICE` and `THIRD_PARTY_NOTICES.md`.

La aplicación original se ofrece bajo [PolyForm Noncommercial 1.0.0](LICENSE). Se permiten el uso, las modificaciones y la distribución dentro de sus condiciones; los usos comerciales fuera de sus términos requieren autorización adicional del titular. No es una licencia de código abierto aprobada por la OSI. Consulta `NOTICE` y `THIRD_PARTY_NOTICES.md`. Las dependencias de terceros conservan sus propias licencias.
