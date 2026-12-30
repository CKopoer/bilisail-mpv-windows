"""Check the released PE architecture, processor hook and source materials."""

import hashlib
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
MACHINES = {"x64": 0x8664, "arm64": 0xAA64}


def verify(arch):
    name = f"mpv-dev-windows-{arch}.zip"
    with ZipFile(name) as sdk:
        dll = sdk.read("libmpv-2.dll")
        pe = struct.unpack_from("<I", dll, 60)[0]
        signature, machine = struct.unpack_from("<4sH", dll, pe)
        if dll[:2] != b"MZ" or signature != b"PE\0\0" or machine != MACHINES[arch]:
            raise ValueError(f"Unexpected PE architecture in {name}")
        for symbol in (b"mpv_bilisail_set_processor_v1", b"mpv_render_context_create"):
            if symbol + b"\0" not in dll:
                raise ValueError(f"Missing {symbol!r} in {name}")
        for item in ("processor.h", "processor.patch"):
            if sdk.read("provenance/" + item) != (ROOT / item).read_bytes():
                raise ValueError(f"Unexpected {item} in {name}")
        for item in ("include/mpv/render_d3d11.h", "libmpv.dll.a", "provenance/LICENSE.LGPL",
                     "provenance/COPYING.LGPLv3", "provenance/bilisail-windows-sdk.sh",
                     "provenance/build-image", "provenance/build-recipe.commit",
                     "provenance/ffmpeg.commit", "provenance/mpv.commit"):
            if not sdk.read(item):
                raise ValueError(f"Missing {item} in {name}")
        print(f"{name} libmpv-2.dll SHA-256 {hashlib.sha256(dll).hexdigest()}")


if __name__ == "__main__":
    verify(sys.argv[1])
