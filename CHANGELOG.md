# Changelog

## 1.0.4 — MIT licensing update

- Adopts the standard MIT License for original project code, artwork and documentation, consistent with Test-NetCatnection and IPurr.
- Updates bilingual documentation, copyright notices and packaging tests.
- Keeps historic releases and independent third-party licenses, including Qt LGPL rights.
- No functional, visual or dependency changes.

## 1.0.3 — Licensing update

- Introduces XYTSOURCE Free Use License 1.0 for original application materials: free personal and professional use, private/internal modification and free sharing of official intact versions. External distribution of modified versions and resale require written authorization, subject to independent rights.
- Adds the Spanish license translation to source and portable packaging; synchronizes notices, bilingual README, release documents and package smoke tests.
- Preserves third-party licenses, LGPL replacement rights and the terms already granted to previous versions.
- No functional, visual or dependency changes. The owner must complete the final license adoption and exact Windows release checks before publication.

## 1.0.2 — Native runtime and distribution review

- Requires maintained standard CPython 3.14.11 or later 3.14.x for Windows builds and tests.
- Excludes unused Qt networking, software OpenGL, OpenSSL DLLs and Python SSL/OpenSSL-hash extensions from the intended frozen runtime. Verifies actual PE imports and native-file inventory.
- Does not bundle standalone Microsoft VC++ runtime DLLs; the official x64 Visual C++ Redistributable may be required on the destination PC.
- Downloads and verifies official Qt Base, Qt SVG and PySide/Shiboken 6.12.1 upstream source archives; packages sources separately and extracts upstream license/attribution records.
- Expands the packaged execution smoke test to all four supported image formats and the Python hash fallback.
- Restores the bilingual README with the actual application screenshot. No changes to conversion behavior, user interface, crop logic, localization or artwork.
- The Windows build and native inventory were verified from the owner’s candidate; resolved seven nonstandard upstream attribution records and recovered five additional notices without changing any executable or library. Final audit and distribution review remain required.

## 1.0.1 — Portable packaging review candidate

- Restricted Qt installation to PySide6 Essentials and Shiboken6; pinned the versions observed in the owner’s 1.0.0 build.
- Added a Windows PyInstaller spec with a Qt module and plugin allowlist, PE import validation and an actual packaged runtime inventory.
- Excluded unused Qt Virtual Keyboard, PDF and QML/Quick files from the intended bundle; a clean Windows build must verify the result.
- Filtered non-document files from the license inventory; recorded license expressions and included LGPLv3/GPLv3 license texts.
- No application functionality or artwork changes. The source and licensing of the final bundled runtime still require review before redistribution.

## 1.0.0 — First intended public source release

- Added PolyForm Noncommercial 1.0.0, required attribution notice and distribution checklist.
- Prevented setup from retaining the pip versions identified in the beta audit by requiring pip 26.2 or later.
- Included license and release notices in generated portable archives.
- No changes to the tested application runtime, image processing, crop, localization or artwork.

## 0.5.0-beta — Release candidate audit preview

- Restricted image decoding to supported formats and validated regular files through the opened handle.
- Confirmed output replacement after normalization and isolated the crop dialog from main-window resizing.
- Added regression tests for malformed input, oversized image headers, image metadata, palette transparency, animated WEBP and ZIP integrity.
- Added Windows source and packaged executable smoke tests, dependency audit script and CI job.
- Portable package includes dependency versions, discovered third-party license files, instructions and a SHA-256 checksum.
- ICO output matched the previous version byte for byte across the four tested image formats.

## 0.4.1 — Titlebar alignment

- Fixed compact EN/ES selector dimensions and vertical alignment with the window controls.
- Added a GUI layout regression test at three window widths.
- Conversion engine, crop geometry, translations and assets unchanged.

## 0.4.0 — Bilingual preview

- Compact EN/ES selector in the title bar, with local language persistence.
- Instant localization of the app and crop editor, output size count, own error messages and wizard humor.
- Switching languages preserves the loaded image, crop and selected output sizes.
- Native Windows file picker controls may follow the system language.
- ICO conversion, crop geometry and mascot assets unchanged.

## 0.3.0 — Crop editor preview

- Fit and Crop modes for square, portrait and landscape images.
- Interactive 1:1 crop editor with bounded drag, wheel and slider zoom, arrow keys, reset and cancel.
- Applied crop updates all six exact ICO previews; Fit restores the whole original.
- Source images are never modified; conversion engine and mascot assets unchanged.
- Added crop geometry and pixel-level export tests.

## 0.2.0 — Visual preview

- Eight original pixel-art wizard poses, with expressive reactions and contextual humor.
- Updated application icon and high-DPI mascot rendering with cached frames.
- Refined typography, violet conversion button, preview alignment and filename elision.
- Dynamic resolution count clarifies that the export creates one ICO.
- Conversion engine byte-for-byte unchanged from 0.1.0.

## 0.1.0 — Development preview

- Original black-and-violet desktop interface.
- PNG, JPG, WEBP and BMP loading.
- Multi-resolution ICO export, transparent previews and individual size selection.
- Original animated pixel-art wizard cat and application icon.
- Input validation, safe output and automated engine tests.
- Windows setup, launch, portable build and GitHub CI configuration.
