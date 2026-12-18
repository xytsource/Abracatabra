# QA — 1.0.1 portable packaging review candidate

## 1.0.1 status

The owner reported a successful 1.0.0 Windows build with PySide6 Essentials declaring LGPL/GPL and found Qt6VirtualKeyboard, Qt6Pdf and Qt QML/Quick among its bundled DLLs. The 1.0.1 source changes the build configuration and metadata collection only; it is not yet a verified Windows portable release.

- Local Python 3.12.16: 60 automated tests passed, 9 Qt GUI tests skipped (PySide6 not installed).
- New tests cover destination-path filtering on Windows and Unix paths, preservation of necessary plugins, rejection of unexpected Qt runtime files, missing plugins, invalid Qt environment metadata, simulated PE import validation, and exclusion of Python source/cache files from license collection.
- Actual PyInstaller compilation, PE dependency verification with real DLLs, GUI rendering, Windows dependency audit and clean-PC portable testing are pending.
- Review the actual `QT_RUNTIME_FILES.txt`, `BUILD_DEPENDENCIES.txt` and `third_party_licenses/INDEX.txt` after building, as well as third-party notices, corresponding library source and replacement rights before publication. The LGPL/GPL texts alone are not proof of compliance.

## Earlier 1.0.0 source preparation

## Status

The owner confirmed that the 0.5.0-beta build worked on Windows and confirmed completion of the dependency audit after updating pip. The final 1.0.0 source retains the same application runtime and assets. The exact 1.0.0 portable build and its dependency/license inventory still need verification; no final Windows binary has been built in this development environment.

## Executed in the development environment

- Python 3.12.16, Pillow 13.0.0.
- 53 automated tests passed, 9 Qt GUI tests skipped because PySide6 is not installed.
- Python source compilation succeeded.
- Compared outputs against the 0.4.1 engine: decoded pixels and complete/selected-size ICO bytes were identical for tested PNG, JPEG, WEBP and BMP images.
- Verified all six ICO resolutions, headers, offsets, PNG payloads, aspect ratio, alpha, actual cropped pixels, EXIF orientation and safe output replacement.
- Added restricted-decoder, regular-file, malformed-data, truncated PNG, oversized-header, palette-alpha, animated WEBP first-frame, unsupported format, no source image text metadata in ICO and missing-output-directory checks.
- Added static runtime-source regression checks for network/process execution imports and calls. This is a narrow regression check, not a security certification.
- Reviewed local language settings, UI state preservation logic, crop dialog isolation and output confirmation.
- Tested ZIP archive creation, integrity, SHA-256, inclusion of the application license and required notice, unsafe metadata filename handling, archive path restriction and failure cleanup using test fixtures. No Windows binary was created here.

## Performance sample

Synthetic RGBA images with a simple colored shape, one run per size. Times refer to this development environment, not Windows or a performance guarantee.

| Source | Load | Six previews | Crop at 2× | Six-size ICO export of crop |
|---|---:|---:|---:|---:|
| 1672 × 941 | 51.8 ms | 77.8 ms | 0.1 ms | 16.0 ms |
| 4000 × 3000 | 144.2 ms | 571.1 ms | 0.7 ms | 125.1 ms |
| 8000 × 4000 | 386.9 ms | 1474.9 ms | 1.2 ms | 189.2 ms |

The upper tested input is 32 megapixels, matching the configured limit. Initial conversion and output operations use a background worker in the GUI. Actual times and memory usage on the target machine remain to be measured.

## Final 1.0.1 release gate — Windows confirmation pending

1. Extract into a fresh directory (do not reuse a full PySide6 installation). Run SETUP.bat and RUN.bat, test EN/ES, fit and crop, invalid images, existing target confirmation, alpha, selected size combinations and Unicode paths.
2. Test native window movement, resizing at every edge, minimize and restore, Alt+Tab, high DPI at 100%, 125%, 150%, 200%, multiple screens, titlebar alignment, mascot and file dialogs. Native system controls may use the OS language.
3. Run AUDIT_DEPENDENCIES.bat (Internet required). Review all findings and unresolved packages. No dependency vulnerability audit was executed in the development environment. The owner reported the corrected beta check was complete; repeat on the final build environment.
4. Run BUILD_EXE.bat. Its steps include pip check, automated GUI suite, source smoke test, PyInstaller build, packaged EXE smoke test and verified ZIP with SHA-256.
5. Extract the portable ZIP to a different Windows x64 PC without Python; run the EXE and test conversion. If using Windows Explorer or shortcuts, verify icon sizes and taskbar icon.
6. Verify checksum, scan the compiled binary, and review exact dependency versions and license notices. The owner selected noncommercial licensing. Include LICENSE, NOTICE and DISTRIBUTION_CHECKLIST.md, and complete the third-party binary license review. Public GitHub release remains pending.

Do not publish the portable build until the final Windows, dependency and third-party license checks have been completed.
