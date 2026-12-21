from __future__ import annotations

import hashlib
import importlib.metadata as metadata
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from abracatabra import __version__
from tools.qt_bundle import check_imports, inventory_qt_bundle
from tools.qt_sources import prepare_qt_materials

ROOT = Path(__file__).resolve().parents[1]
LICENSE_PREFIXES = ("license", "licence", "copying", "notice", "copyright")
TEXT_SUFFIXES = {"", ".txt", ".md", ".rst", ".html", ".htm", ".text", ".license", ".spdx", ".lesser"}


def safe_component(value):
    raw = str(value)
    clean = re.sub(r"[^A-Za-z0-9._-]+", "_", raw).strip(".") or "unknown"
    if len(clean) > 120:
        clean = clean[:100] + "_" + hashlib.sha256(raw.encode()).hexdigest()[:16]
    if clean.upper().split(".")[0] in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        clean = "_" + clean
    return clean


def is_license_file(item):
    parts = item.parts
    if not parts or ".." in parts or item.is_absolute():
        return False
    in_metadata = any(part.lower().endswith(".dist-info") for part in parts)
    in_license_folder = any(part.lower() in ("license", "licenses", "licences") for part in parts[:-1])
    if "__pycache__" in parts or item.suffix.lower() not in TEXT_SUFFIXES:
        return False
    return (in_metadata and item.name.lower().startswith(LICENSE_PREFIXES)) or in_license_folder


def copy_dependency_metadata(destination):
    license_root = destination / "third_party_licenses"
    license_root.mkdir(parents=True, exist_ok=True)
    index = []
    versions = []
    distributions = sorted(metadata.distributions(), key=lambda item: str(item.metadata.get("Name", "")).lower())
    for dist in distributions:
        name = str(dist.metadata.get("Name", "unknown"))
        version = str(dist.version)
        versions.append(f"{name}=={version}")
        folder = license_root / f"{safe_component(name)}-{safe_component(version)}"
        copied = []
        for item in dist.files or ():
            if not is_license_file(item):
                continue
            parts = item.parts
            source = Path(dist.locate_file(item))
            if not source.is_file() or source.is_symlink() or source.stat().st_size > 4 * 1024 * 1024:
                continue
            folder.mkdir(parents=True, exist_ok=True)
            relative = safe_component("__".join(parts))
            target = folder / relative
            shutil.copyfile(source, target)
            copied.append(target.relative_to(destination).as_posix())
        index.append(f"{name} {version}: {len(copied)} license/notice file(s) found")
        index.append(f"  License-Expression: {dist.metadata.get('License-Expression') or 'not declared'}")
        index.extend(f"  {path}" for path in copied)
    python_info = f"Python {sys.version.split()[0]}"
    index.append(python_info)
    python_license = next((Path(sys.base_prefix) / filename for filename in ("LICENSE.txt", "LICENSE")
                           if (Path(sys.base_prefix) / filename).is_file()), None)
    if python_license is not None:
        python_folder = license_root / f"Python-{sys.version.split()[0]}"
        python_folder.mkdir(exist_ok=True)
        target = python_folder / "LICENSE.txt"
        shutil.copyfile(python_license, target)
        index.append(f"  {target.relative_to(destination).as_posix()}")
    else:
        index.append("  Python runtime license not found in base installation; review required.")
    qt_license_root = license_root / "Qt-LGPLv3"
    qt_license_root.mkdir(exist_ok=True)
    for filename in ("GPL-3.0.txt", "LGPL-3.0.txt"):
        shutil.copyfile(ROOT / "licenses" / "qt" / filename, qt_license_root / filename)
        index.append(f"Qt LGPL license text: {(qt_license_root / filename).relative_to(destination).as_posix()}")
    for package in ("PySide6-Essentials", "shiboken6"):
        dist = metadata.distribution(package)
        wheel_metadata = qt_license_root / f"{safe_component(package)}-{safe_component(dist.version)}-metadata"
        wheel_metadata.mkdir(exist_ok=True)
        for filename in ("WHEEL", "METADATA", "RECORD"):
            content = dist.read_text(filename)
            if content is not None:
                target = wheel_metadata / f"{filename}.txt"
                target.write_text(content, encoding="utf-8")
                index.append(f"  Wheel metadata: {target.relative_to(destination).as_posix()}")
    (destination / "BUILD_DEPENDENCIES.txt").write_text("\n".join(versions) + "\n", encoding="utf-8")
    (license_root / "INDEX.txt").write_text(
        "License/notice files discovered in the local build environment. Review required before redistribution.\n\n"
        + "\n".join(index) + "\n", encoding="utf-8"
    )


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def archive_directory(source: Path, output: Path):
    source = source.resolve()
    if not source.is_dir():
        raise ValueError("Missing portable directory.")
    output = output.resolve()
    if output.is_relative_to(source):
        raise ValueError("Archive must be outside the portable directory.")
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, suffix=".zip", prefix=".abracatabra-", delete=False) as temp:
            temp_path = Path(temp.name)
        with ZipFile(temp_path, "w", ZIP_DEFLATED, compresslevel=6) as archive:
            for path in sorted(source.rglob("*")):
                if path.is_symlink() or path.is_junction():
                    raise ValueError(f"Unexpected link in portable build: {path.name}")
                if path.is_file():
                    if not path.resolve().is_relative_to(source):
                        raise ValueError("Unexpected path outside portable build.")
                    archive.write(path, path.relative_to(source.parent))
        with ZipFile(temp_path) as archive:
            if archive.testzip() is not None:
                raise ValueError("Archive integrity check failed.")
        os.replace(temp_path, output)
        return sha256_file(output)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def inspect_native_bundle(portable):
    entries = [
        (path.relative_to(portable).as_posix(), str(path), "BINARY")
        for path in sorted(portable.rglob("*"))
        if path.is_file() and path.suffix.lower() in {".exe", ".dll", ".pyd"}
    ]
    check_imports(entries)
    return [
        f"{sha256_file(Path(source))}  {name}"
        for name, source, _ in entries
    ]


def main():
    dist = ROOT / "dist"
    portable = dist / "Abracatabra"
    executable = portable / "Abracatabra.exe"
    if not executable.is_file():
        raise SystemExit("Missing Abracatabra.exe. Build the application first.")
    qt_entries = inventory_qt_bundle(portable)
    native_entries = inspect_native_bundle(portable)
    (portable / "NATIVE_RUNTIME_SHA256.txt").write_text("\n".join(native_entries) + "\n", encoding="utf-8")
    (portable / "QT_RUNTIME_FILES.txt").write_text("\n".join(qt_entries) + "\n", encoding="utf-8")
    for filename in ("PORTABLE_README.md", "LICENSE", "LICENSE_ES.md", "NOTICE", "THIRD_PARTY_NOTICES.md", "DISTRIBUTION_CHECKLIST.md", "CHANGELOG.md", "QT_SOURCE_AND_REPLACEMENT.md"):
        shutil.copyfile(ROOT / filename, portable / filename)
    copy_dependency_metadata(portable)
    source_bundle = prepare_qt_materials(ROOT, portable)
    if source_bundle is not None:
        with (portable / "third_party_licenses" / "INDEX.txt").open("a", encoding="utf-8") as handle:
            handle.write("\nQt upstream source/notice materials: third_party_licenses/Qt-LGPLv3/\n")
            handle.write(f"Adjacent release source asset: {source_bundle.name}\n")
    output = dist / f"Abracatabra_v{__version__}_Windows_x64.zip"
    digest = archive_directory(portable, output)
    output.with_suffix(output.suffix + ".sha256").write_text(f"{digest}  {output.name}\n", encoding="ascii")
    print(f"Portable ZIP: {output}")
    print(f"SHA-256: {digest}")


if __name__ == "__main__":
    main()
