# Distribution checklist / Lista de publicación

## Source / Código fuente

- [ ] Confirm the copyright holder's public attribution (XYTSOURCE) and the PolyForm Noncommercial 1.0.0 terms.
- [ ] Keep LICENSE, NOTICE and THIRD_PARTY_NOTICES.md in the repository and in redistributed copies.
- [ ] Verify the repository has no credentials, private paths, machine-specific data, virtual environments, build output or unrelated files.
- [ ] Publish source and portable binaries separately. Do not describe the application as OSI-approved open-source software; the noncommercial restriction makes it source-available.
- [ ] Run CI, the dependency audit and the exact v1.0.1 build on Windows before tagging v1.0.1.

## Portable binary / Binario portable

- [ ] Build from a new directory and verify PySide6 Essentials and Shiboken6 metadata, exact dependency versions, and `QT_RUNTIME_FILES.txt`; reject unused or unreviewed modules/plugins (particularly Qt Virtual Keyboard).
- [ ] Review the installed license inventory; add missing notices and the applicable license texts for every distributed component. The packaged LGPL/GPL texts supplement, but do not replace, component-level license review.
- [ ] Review the LGPL obligations for Qt and PySide6/Shiboken6, including availability of exact corresponding library source (or a compliant source offer), ability to replace/relink applicable libraries and required notices. The application's noncommercial license does not limit rights in those components.
- [ ] Preserve separate runtime libraries; do not distribute modules under incompatible license terms without resolving the issue.
- [ ] Verify any required Python runtime notices and other bundled library terms.
- [ ] Test the final ZIP on a clean Windows x64 PC and verify its SHA-256.
- [ ] Scan the final binary and note that it is unsigned unless the owner signs it.

The package generator collects available license files and dependency versions, but it does not establish full compliance by itself. The owner is responsible for completing these checks before uploading a public binary.

## References / Referencias

- PolyForm Noncommercial 1.0.0: https://polyformproject.org/licenses/noncommercial/1.0.0
- Qt licensing: https://doc.qt.io/qt-6/licensing.html
- Qt LGPL obligations: https://www.qt.io/development/open-source-lgpl-obligations
- Qt for Python notices: https://doc.qt.io/qtforpython-6/licenses.html
- PyInstaller license: https://pyinstaller.org/en/stable/license.html
