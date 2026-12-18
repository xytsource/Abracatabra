# Qt source and library replacement / Código de Qt y sustitución de bibliotecas

Abracatabra uses Qt Base, Qt SVG and Qt for Python (PySide6 Essentials and Shiboken6) version 6.12.1 under the LGPLv3 option for the relevant libraries. Copyright and license rights of the third-party authors remain separate from the original application's PolyForm Noncommercial license.

Abracatabra utiliza Qt Base, Qt SVG y Qt for Python (PySide6 Essentials y Shiboken6) 6.12.1 bajo la opción LGPLv3 para las bibliotecas correspondientes. Los derechos de los autores de terceros son independientes de la licencia PolyForm Noncommercial de la aplicación original.

## Source access / Acceso al código

The Windows release must provide the following asset alongside the portable ZIP, without an additional charge: `Abracatabra_v1.0.2_Qt_6.12.1_sources.zip`. It contains the verified official upstream release source archives. Keep the asset and its SHA-256 available for as long as the corresponding binary is distributed. Review the wheel's exact build configuration and any additional source or build materials required for complete corresponding source. No modifications to upstream Qt/PySide6 libraries are made by this project.

La Release de Windows debe ofrecer el archivo indicado junto al ZIP portable, sin cargo adicional. Contiene los archivos oficiales de código fuente verificados. Mantén las fuentes y su SHA-256 disponibles mientras se distribuya el binario correspondiente. Revisa la configuración exacta de compilación de los wheels y los materiales adicionales requeridos para el código fuente correspondiente completo. Este proyecto no modifica las bibliotecas Qt/PySide6 upstream.

- [Qt Base 6.12.1](https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtbase-everywhere-src-6.12.1.tar.xz)
- [Qt SVG 6.12.1](https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtsvg-everywhere-src-6.12.1.tar.xz)
- [PySide6 and Shiboken6 6.12.1](https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.1-src/pyside-setup-everywhere-src-6.12.1.tar.xz)
- [Qt for Python build instructions](https://doc.qt.io/qtforpython-6/building_from_source/windows.html)
- [Qt licensing and third-party code](https://doc.qt.io/qt-6/licensing.html)
- [Qt third-party attributions](https://doc.qt.io/qt-6/licenses-used-in-qt.html)

If an automatic download is interrupted, use the official source links above to save the three unmodified archives into `.qt-sources/` in the project folder and rerun the build. The script verifies the expected lengths and SHA-256 before using them.

The portable includes GNU LGPLv3 and GPLv3 license texts plus the extracted upstream notices, attribution records and source manifest in `third_party_licenses/Qt-LGPLv3/`. `NOTICE_SCAN.txt` identifies references needing review; the complete upstream source archives preserve the original notices.

Si se interrumpe una descarga automática, guarda los tres archivos intactos de los enlaces oficiales anteriores en `.qt-sources/` dentro de la carpeta del proyecto y repite la compilación. El script verifica los tamaños y SHA-256 esperados antes de utilizarlos.

El portable contiene los textos LGPLv3 y GPLv3, avisos de los proyectos originales, registros de atribución y el manifiesto de fuentes. `NOTICE_SCAN.txt` identifica referencias que requieren revisión; los archivos fuente completos conservan los avisos originales.

## Replacing the libraries / Sustituir las bibliotecas

The onedir portable loads the Qt libraries and bindings from separate files in `_internal/PySide6/` and `_internal/shiboken6/`. To test compatible modifications, extract a separate copy of the portable, close the app, replace the relevant DLL/PYD files and accompanying plugins with ABI-compatible builds, and start the application again. The versions, architecture and dependencies of the replacement must be compatible with the remaining runtime. The GPL/LGPL rights include the ability to modify and replace the LGPL libraries and to reverse-engineer the combined application as necessary to debug modifications to those libraries. Nothing in the application's own noncommercial license limits those rights over the third-party parts. The runtime does not enforce official library hashes or signatures; the release hashes are provided for download integrity checks only.

El portable carga las bibliotecas y bindings de Qt desde archivos independientes en las carpetas indicadas. Para probar modificaciones compatibles, extrae una copia separada del portable, cierra el programa, reemplaza los DLL/PYD y plugins pertinentes por compilaciones compatibles con la ABI y abre nuevamente la aplicación. Las versiones, arquitectura y dependencias deben ser compatibles con el resto del entorno. Los derechos GPL/LGPL comprenden modificar y reemplazar las bibliotecas LGPL y efectuar ingeniería inversa de la aplicación combinada cuando sea necesaria para depurar esas modificaciones. La licencia no comercial propia de la aplicación no limita esos derechos. El programa no exige las sumas de comprobación ni las firmas de las bibliotecas originales; los hashes de la Release solo permiten verificar la integridad de las descargas.

See / Consulta:
- https://www.qt.io/development/open-source-lgpl-obligations
- `third_party_licenses/Qt-LGPLv3/LGPL-3.0.txt`
- `third_party_licenses/Qt-LGPLv3/GPL-3.0.txt`
