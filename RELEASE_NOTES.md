# Abracatabra v1.0.2 — Native runtime and distribution review

## English

Packaging review update of Abracatabra, an offline image-to-ICO converter by XYTSOURCE.

- PNG, JPG, WEBP and BMP support.
- Multi-resolution ICO output with 16, 32, 48, 64, 128 and 256 px frames.
- Fit mode, square crop editor, drag-to-position and zoom.
- English and Spanish interface, remembered locally.
- Original animated pixel-art wizard cat.
- Input validation, safe output replacement, automated tests and build audit scripts.
- Source-available under PolyForm Noncommercial 1.0.0.

Windows portable assets must be built, verified and reviewed for third-party license obligations before attachment to a release.

## Español

Actualización de empaquetado de Abracatabra, conversor local de imágenes a ICO de XYTSOURCE.

- Compatibilidad con PNG, JPG, WEBP y BMP.
- ICO multirresolución de 16, 32, 48, 64, 128 y 256 px.
- Modo ajustar, editor de recorte cuadrado, desplazamiento y zoom.
- Interfaz EN/ES con preferencia guardada localmente.
- Gato mago pixel art con animaciones originales.
- Validación de imágenes, escritura segura, pruebas automatizadas y scripts de auditoría.
- Código disponible bajo PolyForm Noncommercial 1.0.0.

Antes de adjuntar un ZIP portable a la publicación, compílalo, verifícalo y completa la revisión de licencias de terceros.

Build change / Cambio de compilación: PySide6 Essentials only, filtered Qt modules and plugins, cleaner license inventory, and LGPL/GPL texts. Extract into a fresh folder and rebuild. / Solo PySide6 Essentials, filtrado de módulos y plugins Qt, inventario de licencias limpio y textos LGPL/GPL. Extraer en una carpeta nueva y recompilar.

## Distribution changes / Cambios de distribución

Builds require Python 3.14.11 or newer 3.14.x x64 and exclude unused native TLS, software OpenGL and Microsoft runtime binaries. A target PC may need the official Microsoft Visual C++ Redistributable x64; Python is not required for the portable. Includes a separate verified upstream Qt source asset and an actual native-file hash inventory. / Las compilaciones requieren Python 3.14.11 o posterior de la serie 3.14 x64 y excluyen TLS nativo innecesario, OpenGL por software y las DLL independientes de Microsoft. El equipo de destino puede requerir Visual C++ Redistributable x64 oficial; no necesita Python. Incluye un archivo separado de fuentes Qt verificadas y un inventario de hashes de archivos nativos.
