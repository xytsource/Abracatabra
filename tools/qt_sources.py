from __future__ import annotations

import hashlib
import json
import os
import posixpath
import tarfile
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from abracatabra import __version__

QT_VERSION = "6.12.1"
MAX_NOTICE_SIZE = 8 * 1024 * 1024
LICENSE_PREFIXES = ("license", "licence", "copying", "notice", "copyright", "patents", "authors")


@dataclass(frozen=True)
class SourceArchive:
    name: str
    url: str
    size: int
    sha256: str


SOURCES = (
    SourceArchive(
        "qtbase-everywhere-src-6.12.1.tar.xz",
        "https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtbase-everywhere-src-6.12.1.tar.xz",
        51507200,
        "cd837bb9fd631e20439a04eaa0c2f252f19ad92fdf5adf10229d0fbc2fab2d53",
    ),
    SourceArchive(
        "qtsvg-everywhere-src-6.12.1.tar.xz",
        "https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtsvg-everywhere-src-6.12.1.tar.xz",
        2342960,
        "6a7157a9a0556a129ae6582c7fbe57a0d6c0b83083cfcbd38d5d4a93b30c46e1",
    ),
    SourceArchive(
        "pyside-setup-everywhere-src-6.12.1.tar.xz",
        "https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.1-src/pyside-setup-everywhere-src-6.12.1.tar.xz",
        18260624,
        "0aa1cc6fccad1a3d326c01a793597d2c7cc9c81a9da2c2dd37e5d0bab04f2300",
    ),
)


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_source(path, archive):
    return path.is_file() and path.stat().st_size == archive.size and file_hash(path) == archive.sha256


def download_source(cache, archive):
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / archive.name
    if verify_source(target, archive):
        print(f"Verified cached Qt source: {archive.name}", flush=True)
        return target
    print(f"Downloading verified upstream source: {archive.name}", flush=True)
    temp_path = None
    try:
        request = Request(archive.url, headers={"User-Agent": f"Abracatabra-build/{__version__}"})
        with urlopen(request, timeout=90) as response:
            if urlparse(response.geturl()).scheme != "https":
                raise ValueError("Source download redirected outside HTTPS.")
            with tempfile.NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as out:
                temp_path = Path(out.name)
                size = 0
                for block in iter(lambda: response.read(1024 * 1024), b""):
                    size += len(block)
                    if size > archive.size:
                        raise ValueError(f"Download exceeds declared length: {archive.name}")
                    out.write(block)
        if not verify_source(temp_path, archive):
            raise ValueError(f"Source SHA-256 or length mismatch: {archive.name}")
        os.replace(temp_path, target)
        return target
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def safe_member(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or not path.parts or "\\" in name or ":" in name:
        raise ValueError(f"Unsafe source archive member: {name}")
    return path.as_posix()


def is_notice(name):
    parts = PurePosixPath(name).parts
    base = parts[-1].lower()
    if PurePosixPath(base).suffix in {".py", ".pyc", ".cpp", ".c", ".h", ".hpp", ".cmake", ".pro", ".qml", ".js", ".dll", ".exe", ".pyd", ".png", ".jpg"}:
        return False
    return (
        any(p.lower() in {"licenses", "licences"} for p in parts[:-1])
        or base.startswith(LICENSE_PREFIXES)
        or (base.startswith("qt_attribution") and base.endswith(".json"))
    )


def attribution_references(name, data):
    entries = json.loads(data.decode("utf-8-sig"), strict=False)
    if not isinstance(entries, list):
        entries = [entries]
    references = set()
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        for key in ("LicenseFile", "LicenseFiles", "CopyrightFile"):
            paths = entry.get(key, [])
            if isinstance(paths, str):
                paths = [paths]
            if not isinstance(paths, list):
                continue
            for value in paths:
                if not isinstance(value, str) or not value.strip():
                    continue
                location = posixpath.normpath(posixpath.join(posixpath.dirname(name), value))
                location = safe_member(location)
                if PurePosixPath(location).parts[0] != PurePosixPath(name).parts[0]:
                    raise ValueError(f"Attribution points outside its source tree: {name}")
                references.add(location)
    return references


def collect_notices(source, output):
    written = set()
    references = set()
    warnings = []
    resolved_nonstandard = []
    count = 0
    prefix = source.name.removesuffix(".tar.xz")
    with tarfile.open(source, mode="r|xz") as archive:
        for member in archive:
            if not member.isfile():
                continue
            name = safe_member(member.name)
            if not is_notice(name):
                continue
            if member.size > MAX_NOTICE_SIZE:
                warnings.append(f"Large notice not copied: {name}")
                continue
            handle = archive.extractfile(member)
            if handle is None:
                raise ValueError(f"Unable to read {name}")
            data = handle.read()
            if name not in written:
                output.writestr(f"{prefix}/{name}", data)
                written.add(name)
                count += 1
            if PurePosixPath(name).name.lower().startswith("qt_attribution") and name.lower().endswith(".json"):
                try:
                    try:
                        json.loads(data.decode("utf-8-sig"))
                    except json.JSONDecodeError:
                        references.update(attribution_references(name, data))
                        resolved_nonstandard.append(f"Resolved literal control characters in attribution: {name}; original bytes preserved.")
                    else:
                        references.update(attribution_references(name, data))
                except (UnicodeError, ValueError) as exc:
                    warnings.append(f"Attribution review required: {name}: {exc}")
    pending = references - written
    if pending:
        with tarfile.open(source, mode="r|xz") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                name = safe_member(member.name)
                if name not in pending or member.size > MAX_NOTICE_SIZE:
                    continue
                handle = archive.extractfile(member)
                if handle is None:
                    raise ValueError(f"Unable to read {name}")
                output.writestr(f"{prefix}/{name}", handle.read())
                pending.remove(name)
                count += 1
    warnings.extend(f"Referenced notice not copied: {name}" for name in sorted(pending))
    if count == 0:
        raise ValueError(f"No upstream notices found: {source.name}")
    return count, resolved_nonstandard + warnings


def checked_zip(target, writer, compression):
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".zip", delete=False) as temp:
            temp_path = Path(temp.name)
        with ZipFile(temp_path, "w", compression) as archive:
            writer(archive)
        with ZipFile(temp_path) as archive:
            if archive.testzip() is not None:
                raise ValueError("Source or notice ZIP integrity check failed.")
        os.replace(temp_path, target)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def prepare_qt_materials(root, portable):
    cache = root / ".qt-sources"
    source_files = [download_source(cache, item) for item in SOURCES]
    materials = portable / "third_party_licenses" / "Qt-LGPLv3"
    materials.mkdir(parents=True, exist_ok=True)
    source_bundle = portable.parent / f"Abracatabra_v{__version__}_Qt_{QT_VERSION}_sources.zip"
    notice_zip = materials / f"Qt_{QT_VERSION}_UPSTREAM_NOTICES.zip"
    manifest = {
        "qt_version": QT_VERSION,
        "source_archives": [asdict(item) for item in SOURCES],
        "scope": "Official version-matched Qt Base, Qt SVG, PySide and Shiboken upstream sources. Review correspondence to actual wheel build and its configuration.",
        "published_with": f"Abracatabra_v{__version__}_Windows_x64.zip",
    }
    manifest_text = json.dumps(manifest, indent=2) + "\n"
    (materials / "SOURCE_MANIFEST.json").write_text(manifest_text, encoding="utf-8")
    report = [
        "Upstream notices and attribution records from the version-matched source archives.",
        "The archive includes notices for components not necessarily present in Abracatabra.",
        "Inspect attribution references and actual runtime inventory before distribution.",
        "",
    ]

    def write_notices(output):
        for file in source_files:
            count, warnings = collect_notices(file, output)
            report.append(f"{file.name}: {count} notice/attribution records")
            report.extend(f"  {warning}" for warning in warnings)
        output.writestr("NOTICE_SCAN.txt", "\n".join(report) + "\n")
        output.writestr("SOURCE_MANIFEST.json", manifest_text)

    print("Collecting upstream Qt license and attribution records...", flush=True)
    checked_zip(notice_zip, write_notices, ZIP_DEFLATED)
    (materials / "NOTICE_SCAN.txt").write_text("\n".join(report) + "\n", encoding="utf-8")

    def write_sources(output):
        for file in source_files:
            output.write(file, file.name)
        output.writestr("SOURCE_MANIFEST.json", manifest_text)
        output.write(root / "QT_SOURCE_AND_REPLACEMENT.md", "QT_SOURCE_AND_REPLACEMENT.md")

    checked_zip(source_bundle, write_sources, ZIP_STORED)
    digest = file_hash(source_bundle)
    source_bundle.with_suffix(".zip.sha256").write_text(f"{digest}  {source_bundle.name}\n", encoding="ascii")
    print(f"Qt source bundle: {source_bundle}", flush=True)
    return source_bundle


if __name__ == "__main__":
    for archive in SOURCES:
        print(archive.name, archive.sha256)
