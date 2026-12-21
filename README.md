# Abracatabra

**A little magic for your icons.**  
**Un poco de magia para tus iconos.**

An offline image-to-ICO converter powered by a grumpy pixel-art wizard cat.

Conversor de imágenes a ICO sin conexión, acompañado de un gato mago gruñón en pixel art.

**v1.0.3 · Windows · Source-available · Free to use**

![Abracatabra — image loaded and six ICO resolutions previewed (interface unchanged in v1.0.3)](docs/preview.webp)

[English](#english) · [Español](#español)

---

## English

Abracatabra converts your images into a single ICO file containing multiple icon sizes. Choose what to include, adjust the framing, preview the result, and let the wizard do the rest.

### Features

- PNG, JPG, WEBP and BMP input with drag and drop.
- Six selectable icon sizes: 16, 32, 48, 64, 128 and 256 px.
- One multi-resolution ICO file per conversion.
- Fit mode preserves the whole image and aspect ratio, with transparent padding where needed.
- Square crop editor with drag-to-position, wheel and slider zoom up to 1600%, and live previews after applying.
- English and Spanish interface with a remembered language preference.
- Original animated wizard cat with eight poses and contextual humor.
- Offline conversion, without telemetry or network requests.

### Requirements

- Windows x64.
- Python 3.14.11 or newer 3.14.x x64 with the Python launcher (for running or building from source).
- Internet access for initial dependency installation only.

The application uses Pillow and PySide6 Essentials.

### Run from source

Clone or download this repository and open the project folder:

1. Run `SETUP.bat` to install dependencies in the virtual environment.
2. Run `RUN.bat`.

### Convert an image

1. Drop an image into the application or select **Browse**.
2. Select **Fit** to keep the entire image, or **Crop** to adjust a square composition.
3. Use the mouse and zoom controls in the crop editor, then apply the crop.
4. Select the icon resolutions you want to include.
5. Click **Convert to ICO** and choose where to save the file.

Switch between EN and ES at any time without losing the current image or selected sizes.

### Build and test

- Run `AUDIT_DEPENDENCIES.bat` to check for known dependency vulnerabilities.
- Run `BUILD_EXE.bat` to test and compile the application.
- The executable is generated at `dist/Abracatabra/Abracatabra.exe`. Keep its accompanying files together.
- The build also creates a portable ZIP and its SHA-256 checksum.

The Windows portable does not require Python on the target machine. If the Microsoft Visual C++ Redistributable x64 is missing, install it from [Microsoft](https://aka.ms/vc14/vc_redist.x64.exe). The release build excludes standalone OpenSSL, Qt Network, software OpenGL and Microsoft runtime DLLs; Windows testing must verify compatibility. `BUILD_EXE.bat` also downloads and verifies the official Qt source archives and builds a separate Qt source ZIP. Public binary distribution remains subject to the final third-party licensing review. See [distribution checklist](DISTRIBUTION_CHECKLIST.md), [QA](QA.md) and [third-party notices](THIRD_PARTY_NOTICES.md) and [Qt source and library replacement](QT_SOURCE_AND_REPLACEMENT.md).

### Limits

Images are limited to 64 MB and 32 megapixels. Animated images use their first frame. The original image is not modified. Native system dialogs may follow the Windows language.

---

## Español

Abracatabra convierte tus imágenes en un único archivo ICO con múltiples resoluciones. Tú eliges los tamaños, ajustas el encuadre y revisas el resultado; el gato se encarga de la magia.

### Características

- Compatibilidad con PNG, JPG, WEBP y BMP mediante selección o arrastre.
- Seis resoluciones seleccionables: 16, 32, 48, 64, 128 y 256 px.
- Un único archivo ICO multirresolución por conversión.
- El modo Ajustar conserva la imagen completa, sus proporciones y transparencia.
- Editor de recorte cuadrado con desplazamiento, zoom con rueda o deslizador de hasta 1600 % y actualización de vistas previas al aplicar.
- Interfaz en inglés y español con preferencia de idioma guardada.
- Gato mago animado original con ocho poses y humor contextual.
- Conversión local, sin conexión a Internet ni telemetría.

### Requisitos

- Windows x64.
- Python 3.14.11 o una versión 3.14.x posterior x64 con el launcher de Python (para ejecutar o compilar desde el código fuente).
- Conexión a Internet únicamente para la instalación inicial de dependencias.

La aplicación utiliza Pillow y PySide6 Essentials.

### Ejecutar desde el código fuente

Clona o descarga este repositorio y abre la carpeta del proyecto:

1. Ejecuta `SETUP.bat` para instalar las dependencias en el entorno virtual.
2. Ejecuta `RUN.bat`.

### Convertir una imagen

1. Arrastra una imagen a la aplicación o pulsa **Explorar**.
2. Selecciona **Ajustar** para conservarla completa o **Recortar** para definir un encuadre cuadrado.
3. Ajusta la posición y el zoom en el editor y aplica el recorte.
4. Selecciona las resoluciones que quieres incluir.
5. Pulsa **Convertir a ICO** y elige dónde guardar el archivo.

Cambia entre EN y ES en cualquier momento sin perder la imagen ni los tamaños seleccionados.

### Compilar y probar

- Ejecuta `AUDIT_DEPENDENCIES.bat` para revisar vulnerabilidades conocidas en las dependencias.
- Ejecuta `BUILD_EXE.bat` para probar y compilar la aplicación.
- El ejecutable se genera en `dist/Abracatabra/Abracatabra.exe`. Conserva todos sus archivos juntos.
- La compilación también genera un ZIP portable y su suma de comprobación SHA-256.

El portable de Windows no requiere Python en el equipo de destino. Si falta Microsoft Visual C++ Redistributable x64, instálalo desde [Microsoft](https://aka.ms/vc14/vc_redist.x64.exe). La compilación excluye OpenSSL independiente, Qt Network, OpenGL por software y las DLL del runtime de Microsoft; las pruebas en Windows deben verificar la compatibilidad. `BUILD_EXE.bat` también descarga y verifica los archivos fuente oficiales de Qt y genera un ZIP de fuentes separado. La distribución pública del binario queda sujeta a la revisión definitiva de licencias de terceros. Consulta la [lista de distribución](DISTRIBUTION_CHECKLIST.md), las [pruebas QA](QA.md) y los [avisos de terceros](THIRD_PARTY_NOTICES.md) y [código de Qt y reemplazo de bibliotecas](QT_SOURCE_AND_REPLACEMENT.md).

### Límites

Imágenes de hasta 64 MB y 32 megapíxeles. Si están animadas, se utiliza el primer cuadro. La imagen original no se modifica. Los diálogos nativos del sistema pueden seguir el idioma de Windows.

---

## License / Licencia

The [XYTSOURCE Free Use License 1.0](LICENSE) permits free personal, educational and professional use (including business use), private or internal modification, and free redistribution of official unmodified versions with their notices. External distribution of modified versions or selling the software requires prior written permission, subject to independent rights. See the full terms and [Spanish translation](LICENSE_ES.md). Existing permissions for previous versions remain unaffected. The application is source-available, not OSI-approved open source.

La [XYTSOURCE Free Use License 1.0](LICENSE) permite uso gratuito personal, educativo y profesional (incluidas empresas), modificaciones privadas o internas y redistribución gratuita de versiones oficiales intactas con sus avisos. La distribución externa de versiones modificadas o la venta del software requiere autorización previa por escrito, sin perjuicio de derechos independientes. Consulta los términos completos y su [traducción al español](LICENSE_ES.md). Se conservan los permisos válidos de versiones anteriores. La aplicación ofrece acceso al código fuente, pero no es código abierto aprobado por la OSI.

Third-party components retain their own licenses and rights. / Los componentes de terceros mantienen sus propias licencias y derechos.

See / Consulta [NOTICE](NOTICE) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Changelog](CHANGELOG.md).

---

**@xytsource**
