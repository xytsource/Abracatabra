# Third-party components

The source archive does not bundle external Python libraries or compiled Qt binaries. The setup and build scripts install dependencies separately.

- Pillow: https://github.com/python-pillow/Pillow — HPND license.
- PySide6 Essentials / Shiboken6 / Qt for Python: https://www.qt.io/qt-for-python — LGPLv3, GPLv3 or commercial licensing, depending on the module and distribution arrangement.
- PyInstaller: https://pyinstaller.org/ — GPL with an exception for bundled applications.

The portable build script collects installed dependency versions and available license or notice files in the portable package. The generated inventory is not a complete licensing determination. Before distributing any compiled release, verify the exact installed versions and licenses, retain the required notices and license texts, review LGPL obligations for Qt, and complete `DISTRIBUTION_CHECKLIST.md`. The PolyForm Noncommercial license applies only to Abracatabra’s original components, not to independent third-party libraries or the rights those libraries grant. The portable onedir build keeps runtime libraries separate; this does not by itself establish legal compliance.

The intended Windows build uses PySide6 Essentials and Shiboken6 under LGPLv3, subject to verification of each actually bundled component. The spec excludes unused Qt modules and restricts plugins to the Windows and offscreen platforms and the ICO/SVG image handlers. `QT_RUNTIME_FILES.txt` lists the actual Qt runtime collected. The GNU GPLv3 and LGPLv3 texts are in `licenses/qt/` in the source package and `third_party_licenses/Qt-LGPLv3/` in the portable build; they apply to the relevant third-party components, not to the original Abracatabra application. A commercial-license filename in wheel metadata alone does not override an independently verified LGPL license grant, nor does an LGPL metadata declaration establish compliance for all bundled modules.

Do not publish the portable ZIP until the corresponding source code (including any patches and required build materials) and complete third-party notices for the actual bundled Qt/PySide6/Shiboken modules are made available under their applicable licenses, and recipients can replace the LGPL libraries and exercise their license rights, including reverse engineering for debugging their modifications. No restriction in the Abracatabra license is intended to limit these independent rights. Review Python and any bundled non-Qt dependencies separately.

- Qt licenses: https://doc.qt.io/qt-6/licensing.html
- Third-party code in Qt: https://doc.qt.io/qt-6/licenses-used-in-qt.html
- Qt LGPL obligations: https://www.qt.io/development/open-source-lgpl-obligations

No third-party artwork is included. The original wizard cat assets are part of the project.
