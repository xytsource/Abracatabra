import sys
from pathlib import Path

sys.path.insert(0, SPECPATH)
from tools.build_environment import validate_build_environment
from tools.qt_bundle import UNUSED_MODULES, check_imports, filter_toc, validate_qt_environment

root = Path(SPECPATH)
validate_build_environment()
validate_qt_environment()
a = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    binaries=[],
    datas=[(str(root / "abracatabra" / "assets"), "abracatabra/assets")],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=list(UNUSED_MODULES),
    noarchive=False,
)
a.binaries = filter_toc(a.binaries)
a.datas = filter_toc(a.datas)
check_imports(a.binaries)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="Abracatabra",
    debug=False, bootloader_ignore_signals=False,
    strip=False, upx=False, console=False,
    icon=str(root / "abracatabra" / "assets" / "icon.ico"),
    version=str(root / "version_info.txt"),
)
coll = COLLECT(
    exe, a.binaries, a.datas,
    strip=False, upx=False, name="Abracatabra",
)
