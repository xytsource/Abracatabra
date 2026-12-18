from __future__ import annotations

from importlib import metadata
from pathlib import Path, PurePosixPath

QT_DLLS = frozenset({
    "qt6core.dll", "qt6gui.dll", "qt6widgets.dll",
    "qt6svg.dll",
})
QT_REQUIRED = frozenset({"qt6core.dll", "qt6gui.dll", "qt6widgets.dll", "qt6svg.dll"})
QT_PLUGINS = frozenset({
    ("platforms", "qwindows.dll"), ("platforms", "qoffscreen.dll"),
    ("imageformats", "qico.dll"), ("imageformats", "qsvg.dll"),
    ("iconengines", "qsvgicon.dll"),
})
REQUIRED_PLUGINS = frozenset({
    ("platforms", "qwindows.dll"), ("platforms", "qoffscreen.dll"),
    ("imageformats", "qico.dll"), ("imageformats", "qsvg.dll"),
})
QT_PYTHON_MODULES = frozenset({"qtcore", "qtgui", "qtwidgets", "qtsvg"})
UNUSED_MODULES = (
    "PySide6.QtPdf", "PySide6.QtPdfWidgets", "PySide6.QtQml",
    "PySide6.QtQuick", "PySide6.QtQuickWidgets", "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
    "PySide6.QtVirtualKeyboard", "PySide6.QtNetwork", "PySide6.QtOpenGL",
    "PySide6.QtOpenGLWidgets", "ssl", "_ssl", "_hashlib",
)


def normalized_parts(name):
    return PurePosixPath(str(name).replace("\\", "/").lower()).parts


def plugin_path(parts):
    if "pyside6" not in parts or "plugins" not in parts:
        return None
    return tuple(parts[parts.index("plugins") + 1:])


def microsoft_runtime(filename):
    return filename.endswith(".dll") and filename.startswith((
        "msvcp140", "vcruntime140", "concrt140", "vccorlib140",
    ))


def forbidden_native(filename):
    return (
        filename == "opengl32sw.dll"
        or (filename.endswith(".dll") and filename.startswith(("libssl", "libcrypto", "ssleay", "libeay")))
        or (filename.endswith(".pyd") and filename.split(".")[0] in {"_ssl", "_hashlib"})
    )


def keep_qt_entry(name):
    parts = normalized_parts(name)
    if not parts:
        return True
    filename = parts[-1]
    if forbidden_native(filename) or microsoft_runtime(filename):
        return False
    if filename.startswith("qt6") and filename.endswith(".dll"):
        return filename in QT_DLLS
    if "pyside6" not in parts:
        return True
    plugins = plugin_path(parts)
    if plugins is not None:
        return plugins in QT_PLUGINS
    if "qml" in parts or "translations" in parts:
        return False
    if filename.startswith("qt") and filename.endswith(".pyd"):
        return filename.split(".")[0] in QT_PYTHON_MODULES
    return True


def filter_toc(entries):
    return [entry for entry in entries if keep_qt_entry(entry[0])]


def check_imports(binaries):
    import pefile

    retained = {normalized_parts(entry[0])[-1] for entry in binaries}
    for name, source, _ in binaries:
        if Path(source).suffix.lower() not in {".dll", ".pyd", ".exe"}:
            continue
        pe = pefile.PE(str(source), fast_load=True)
        try:
            pe.parse_data_directories(directories=[
                pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"],
                pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT"],
            ])
            imports = getattr(pe, "DIRECTORY_ENTRY_IMPORT", []) + getattr(pe, "DIRECTORY_ENTRY_DELAY_IMPORT", [])
            for item in imports:
                dll = item.dll.decode("ascii", errors="replace").lower()
                if forbidden_native(dll):
                    raise ValueError(f"{name} imports excluded native library {dll}")
                if dll.startswith("qt6") and dll.endswith(".dll") and dll not in retained:
                    raise ValueError(f"{name} requires missing Qt library {dll}")
        finally:
            pe.close()


def validate_qt_environment():
    allowed = {"pyside6-essentials", "shiboken6"}
    versions = {}
    for dist in metadata.distributions():
        name = dist.metadata.get("Name", "").lower().replace("_", "-")
        if name.startswith("pyside6") or name == "shiboken6":
            if name not in allowed:
                raise ValueError(f"Unexpected Qt package: {name}. Extract into a fresh directory and rebuild.")
            versions[name] = dist.version
            if "LGPL-3.0-only" not in (dist.metadata.get("License-Expression") or ""):
                raise ValueError(f"LGPL metadata missing for {name}; review the installed wheel.")
    if set(versions) != allowed or set(versions.values()) != {"6.12.1"}:
        raise ValueError("PySide6 Essentials and Shiboken6 must have matching versions (6.12.1).")
    return versions


def inventory_qt_bundle(portable):
    dlls = set()
    plugins = set()
    entries = []
    for path in sorted(portable.rglob("*")):
        if not path.is_file():
            continue
        name = path.relative_to(portable).as_posix()
        parts = normalized_parts(name)
        if not keep_qt_entry(name):
            raise ValueError(f"Unexpected Qt bundle file or excluded native binary: {name}")
        if parts[-1].startswith("qt6") and parts[-1].endswith(".dll"):
            dlls.add(parts[-1])
            entries.append(name)
        elif plugin_path(parts) is not None:
            plugins.add(plugin_path(parts))
            entries.append(name)
        elif "pyside6" in parts or "shiboken6" in parts:
            if path.suffix.lower() in {".pyd", ".dll"}:
                entries.append(name)
    if not QT_REQUIRED.issubset(dlls):
        raise ValueError(f"Missing required Qt libraries: {sorted(QT_REQUIRED - dlls)}")
    if not REQUIRED_PLUGINS.issubset(plugins):
        raise ValueError(f"Missing required Qt plugins: {sorted(REQUIRED_PLUGINS - plugins)}")
    return entries


if __name__ == "__main__":
    print(validate_qt_environment())
