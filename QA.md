# QA — 1.0.4 MIT licensing update

## Current version

- Based on the 1.0.3 adoption source, consistent with the public repository license and version observed on 21 December 2026.
- Changes the original application license to standard MIT, updates bilingual documents, version metadata and license-packaging tests. The Spanish translation is informational.
- Python 3.12.16 and Pillow 13.0.0: 81 automated tests collected, 72 passed, 9 Qt GUI tests skipped because PySide6 is unavailable locally.
- Python source and PyInstaller spec syntax parsed successfully. The original conversion logic, user interface and artwork, dependency pins, build configuration and independent Qt license files are unchanged.
- The packaging fixture verifies that LICENSE, the Spanish translation and notices are included and that the ZIP checksum is correct.
- The v1.0.4 Windows executable has not been built here. Complete the Windows build, audit, smoke test, clean-PC and DPI checks, source/notice and dependency review, and asset checksum verification before publication.
- Prior Windows builds and CI runs are historical results, not proof that 1.0.4 passes on Windows.

## Historical QA — 1.0.3

## Scope and checks executed

- Candidate based on the exact 1.0.2 publication source archive; the four current repository documents supplied by the owner match that archive.
- Python 3.12.16 and Pillow 13.0.0: 81 tests collected, 72 passed, 9 Qt GUI tests skipped because PySide6 is unavailable in this development environment.
- Source and PyInstaller spec syntax parsed successfully.
- The packaging fixture verifies that both license languages and notices are included, and that the ZIP integrity and SHA-256 match. The version and current license references were checked by the regression test.
- Compared all application files and artwork, dependency requirements, CI, preview screenshot and third-party LGPL/GPL license texts byte for byte with the prior source archive. Only the runtime version constant changed inside the application package.
- The owner reported successful Windows compilation of the licensing review candidate, functional testing and a clean Python dependency audit on 18 December 2026. No Windows build logs or candidate archive were independently inspected in this step.
- The adoption package removes draft status and synchronizes release documentation; no substantive license permissions or program code changed relative to the review candidate.
- The portable containing the final documents must be regenerated, the resulting archives and hashes verified, and Windows CI and final distribution checks completed.
- Final legal review and express adoption of the license, validation of the repackaged portable, desktop/DPI and clean-PC checks not already demonstrated, and corresponding source and third-party compliance review remain release-gate items.
- Preserve the previous release and do not publish until the owner expressly adopts the license and completes the release gates.

## Historical context — 1.0.2

## Background

The owner built and tested 1.0.1 on Windows, reported a clean Python package vulnerability audit, and GitHub Windows CI completed successfully. The released-as-source version was kept separate from the unpublished portable candidate.

The owner-built 1.0.1 portable was examined independently. ZIP integrity and SHA-256 matched. Actual PE inventory and embedded version strings identified OpenSSL 3.0.16 and 3.5.5, Qt Network, Mesa software OpenGL and standalone Microsoft runtime DLLs. The OpenSSL 3.0 series reached public end of support in September 2026; pip-audit did not cover those native versions. Static PE imports showed that the old CPython SSL and OpenSSL hash extensions required the older crypto DLL.

## 1.0.2 scope

The new version changes packaging, documentation and self-tests only. The app's GUI, icon assets, localization, crop geometry and conversion engine are unchanged.

- Standard Windows x64 CPython 3.14.11 or later 3.14.x is required for builds.
- The spec excludes Qt Network, Mesa software fallback, OpenSSL DLLs, Python SSL/OpenSSL hash extensions, standalone Microsoft runtime DLLs and the previously excluded Qt modules.
- The bundler checks actual retained PE import names and final native-file paths and produces a SHA-256 inventory. Microsoft VC++ runtime imports remain system prerequisites rather than bundled standalone DLLs.
- The frozen smoke test checks PNG, JPEG, WEBP and BMP decoding, ICO pixel equality, localized text, rendering and the non-OpenSSL hash fallback. Source tests do not attempt to reject SSL in the development interpreter.
- The build prepares separate SHA-256-verified official upstream source archives and a notice/attribution ZIP. Notice scan results and exact corresponding source obligations must be reviewed; the upstream archive version alone is not a compliance determination.

## Executed in the development environment

- Python 3.12.16 and Pillow 13.0.0.
- 71 tests passed; 9 Qt GUI tests skipped because PySide6 is not installed.
- Python source and PyInstaller spec syntax validated.
- Added tests for forbidden runtime path filtering, mock PE imports, external VC runtime imports, official source manifest, verified cached sources, rejected wrong hashes, attribution references, safe tar paths and atomic ZIP failure cleanup.
- Compared the original application runtime and artwork against 1.0.1; only version and self-test code differ.
- Earlier tests verified ICO sizes, payloads, pixels, alpha, EXIF, crop geometry, malformed data, input size limits, format restrictions, translations and safe output replacement.

## Actual Windows v1.0.2 candidate verification

- The owner supplied the complete Windows build log: Python 3.14.11, Qt/PySide 6.12.1, 79 automated tests passed, executable build and packaged smoke test succeeded, and the three official Qt source downloads were verified by the build.
- Both owner-supplied 1.0.2 ZIP archives passed integrity and SHA-256 validation. The portable contained 33 EXE/DLL/PYD files; their individual SHA-256 hashes matched the generated inventory.
- Parsed the actual PE import tables with objdump: no OpenSSL imports, excluded OpenSSL files, Qt Network, Mesa software OpenGL or standalone VC++ runtime DLLs. The VC++ system runtime imports remain declared prerequisites.
- All 15 actual Qt/PySide/Shiboken binaries matched the SHA-256 records of the installed wheels. Qt6Core identified itself as 6.12.1.0. The three source archives matched the official pinned SHA-256 hashes; they contain the upstream license texts and build scripts/configuration entry points.
- The first notice scan flagged seven upstream JSON records with literal control characters. Accepted those characters during attribution parsing while retaining the original unmodified records. Five additional referenced notices were recovered. The revised archive contains 221 upstream notices and attribution records (181 Qt Base, 9 Qt SVG, 31 PySide/Shiboken), with no unresolved referenced notice paths reported.
- Updated only the two notice files in the portable; all other entries, including every binary and runtime hash, are unchanged. The portable ZIP checksum was therefore regenerated. The official Qt source ZIP and its checksum are unchanged.
- The extra attribution regression test passed locally; the refreshed source contains 80 tests (71 passed locally, 9 skipped without Qt). The earlier 79-test Windows run did not include the later parser-only regression test.

Final owner confirmation of the 1.0.2 Python dependency audit, actual desktop use, clean-PC test and review of licensing obligations (including corresponding source availability and the ability to replace compatible LGPL libraries) remain release-gate items. No native vulnerability-free or legal certification claim is made.

## Windows release gate

1. Install or update standard Python 3.14 x64 (3.14.11 or later). Extract into a fresh directory.
2. Run `BUILD_EXE.bat`; it creates a new virtual environment, checks dependencies, runs unit tests, the source smoke test, PyInstaller, the packaged smoke test, native-file inspection and official Qt source preparation. If needed, install the official Microsoft Visual C++ Redistributable x64 before testing.
3. Run `AUDIT_DEPENDENCIES.bat` and review reported vulnerabilities. The Python package audit does not verify every native library.
4. Open the portable on Windows, test EN/ES, Fit/Crop, all four formats, all six resolutions, transparent images, Unicode paths, overwrite confirmation, mascot, window movement, resize, minimize/restore, DPI and taskbar icon.
5. Test the extracted portable on a separate Windows x64 PC without Python, using the official Microsoft VC++ redistributable where necessary.
6. Validate both ZIPs and checksums; inspect `NATIVE_RUNTIME_SHA256.txt`, `QT_RUNTIME_FILES.txt`, build dependencies and `third_party_licenses/Qt-LGPLv3/NOTICE_SCAN.txt`. Review exact native/component licenses, corresponding library source materials, LGPL library replacement and Microsoft embedded-code terms, then complete `DISTRIBUTION_CHECKLIST.md`.
7. Scan the compiled binary, note unsigned status and publish the portable and Qt source bundle with checksums next to each other only after the release gates are satisfied.
