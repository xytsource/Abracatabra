from __future__ import annotations

import platform
import struct
import sys
import sysconfig

MINIMUM = (3, 14, 11)


def validate_build_environment():
    version = tuple(sys.version_info[:3])
    if version[:2] != MINIMUM[:2] or version < MINIMUM:
        raise ValueError("Python 3.14.11 or newer 3.14.x is required. Install/update it and use a new folder.")
    if sys.platform != "win32" or struct.calcsize("P") != 8 or platform.machine().upper() not in {"AMD64", "X86_64"}:
        raise ValueError("Windows x64 and standard CPython x64 are required.")
    if sysconfig.get_config_var("Py_GIL_DISABLED") or getattr(sys, "_is_gil_enabled", lambda: True)() is False:
        raise ValueError("Use the standard CPython build, not the free-threaded build.")
    return ".".join(str(value) for value in version)


if __name__ == "__main__":
    print("Build Python:", validate_build_environment())
