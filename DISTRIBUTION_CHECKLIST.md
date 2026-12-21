# Distribution checklist / Lista de publicación

## Source / Código fuente

- [ ] Confirm XYTSOURCE's rights to license the original project materials and the unchanged standard MIT License text in LICENSE. LICENSE_ES.md is an informational translation.
- [ ] Keep LICENSE, LICENSE_ES.md, NOTICE and THIRD_PARTY_NOTICES.md in the repository and in redistributed copies.
- [ ] Verify the repository has no credentials, private paths, machine-specific data, virtual environments, build output or unrelated files.
- [ ] Publish source and portable binaries separately. Identify the original project materials as MIT-licensed and retain independent third-party licenses. Preserve previously granted rights and historical releases.
- [ ] Run CI, the dependency audit and the exact v1.0.4 build on Windows before tagging v1.0.4.

## Portable binary / Binario portable

- [ ] Build from a new directory and verify PySide6 Essentials and Shiboken6 metadata, exact dependency versions, and `QT_RUNTIME_FILES.txt`; reject unused or unreviewed modules/plugins (particularly Qt Virtual Keyboard).
- [ ] Review the installed license inventory; add missing notices and the applicable license texts for every distributed component. The packaged LGPL/GPL texts supplement, but do not replace, component-level license review.
- [ ] Review the LGPL obligations for Qt and PySide6/Shiboken6, including availability of exact corresponding library source (or a compliant source offer), ability to replace/relink applicable libraries and required notices. The application's own license does not limit rights in those components.
- [ ] Preserve separate runtime libraries; do not distribute modules under incompatible license terms without resolving the issue.
- [ ] Inspect `NATIVE_RUNTIME_SHA256.txt` for all shipped native files; ensure no OpenSSL, Mesa software fallback, unused Qt Network or standalone Microsoft runtime DLLs are present. Review any remaining native dependencies; pip-audit does not cover all embedded native code.
- [ ] Verify any required Python runtime notices and other bundled library terms, including embedded Microsoft Distributable Code terms. Install the official Microsoft VC++ x64 redistributable on the test PC if needed.
- [ ] Review `third_party_licenses/Qt-LGPLv3/NOTICE_SCAN.txt` and ensure missing referenced notices are resolved. Verify the separate Qt source ZIP and its SHA-256; attach both next to the portable ZIP and its SHA-256 in the same GitHub Release, with free access to the required corresponding source. Review the wheel build configuration and supplement the upstream archive with any missing corresponding source/build materials.
- [ ] Verify replacement of ABI-compatible LGPL libraries in an extracted copy and review `QT_SOURCE_AND_REPLACEMENT.md`.
- [ ] Test the final ZIP on a clean Windows x64 PC and verify its SHA-256.
- [ ] Scan the final binary and note that it is unsigned unless the owner signs it.

The package generator collects available license files and dependency versions, but it does not establish full compliance by itself. The owner is responsible for completing these checks before uploading a public binary.

## References / Referencias

- Application license: LICENSE (MIT); LICENSE_ES.md (informational translation)
- Historical terms: refer to the LICENSE file at the corresponding release tag (including the custom license at v1.0.3 and PolyForm Noncommercial at earlier releases).
- Qt licensing: https://doc.qt.io/qt-6/licensing.html
- Qt LGPL obligations: https://www.qt.io/development/open-source-lgpl-obligations
- Qt for Python notices: https://doc.qt.io/qtforpython-6/licenses.html
- PyInstaller license: https://pyinstaller.org/en/stable/license.html
