"""TWIN-SPEED: gzip the twin's large static binaries once, not on every request.

Measured 12-17 (run2/specs/TWIN-SPEED.md): the server's GZipMiddleware (level 9, no exclusions) re-compressed px2.glb
(8.4 MB) on every request, 18-47 s gzipped against 2.8 s raw on loopback, and a 10.6 MB FE texture 73 s against 4.7 s.
Here a binary is compressed once into a disk cache keyed on its path, size and mtime (``.cache/twin_gz/``, ignored by
git) and the stored bytes are sent with ``Content-Encoding: gzip``; a client that does not accept gzip, or asks for a
byte range, gets the raw file. The bytes the client ends up with are the file's bytes, unchanged.
"""

from __future__ import annotations

import hashlib
import mimetypes
import os
import threading
import zlib
from pathlib import Path

from starlette.middleware.gzip import DEFAULT_EXCLUDED_CONTENT_TYPES
from starlette.responses import FileResponse

from px2_twin.core.paths import PROJECT_DIR

# .glb is unknown to Python's mimetypes on Windows (FileResponse fell back to text/plain, which the middleware gzipped)
mimetypes.add_type("model/gltf-binary", ".glb")

# Never gzipped on the fly: the middleware's own list, plus the twin's binaries (meshes, FE textures, raw arrays).
GZIP_EXCLUDED_TYPES = (*DEFAULT_EXCLUDED_CONTENT_TYPES, "application/octet-stream", "model/gltf-binary",
                       "model/*", "image/*", "application/wasm")
# JSON and text on the fly: level 5 (the timeline's 4.5 MB is already kept gzipped by TwinService).
JSON_GZIP_LEVEL = 5

PRECOMPRESS_SUFFIXES = {".glb", ".bin", ".f16", ".f32", ".u16", ".u32", ".rgba16f"}
PRECOMPRESS_MIN_BYTES = 64 * 1024   # below this the raw file goes as it is (FE .f16 fields are 2-200 kB)
PRECOMPRESS_LEVEL = 6               # px2.glb: 0.462 of raw at 6 and 9; FE texture 0.640 at 6 vs 0.636 at 9, 3x faster
WORTH_RATIO = 0.95                  # a file that gzips to more than this is sent raw (the marker remembers it)

_LOCKS: dict[str, threading.Lock] = {}
_LOCKS_GUARD = threading.Lock()


def cache_dir() -> Path:
    return Path(os.environ.get("PX2_TWIN_GZ_CACHE") or (PROJECT_DIR / ".cache" / "twin_gz"))


def eligible(path: str | os.PathLike, size: int) -> bool:
    return Path(path).suffix.lower() in PRECOMPRESS_SUFFIXES and size >= PRECOMPRESS_MIN_BYTES


def accepts_gzip(headers) -> bool:
    return "gzip" in (headers.get("accept-encoding") or "").lower() and not headers.get("range")


def _key(path: Path, st: os.stat_result) -> str:
    raw = f"{path.resolve()}|{st.st_size}|{st.st_mtime_ns}".encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:24]


def gz_path(path: str | os.PathLike, st: os.stat_result | None = None) -> Path | None:
    """The stored gzip of ``path`` for its current size and mtime, compressed now if absent; None when gzip does not
    pay (or the file cannot be read). Thread-safe: one compression per file at a time."""
    src = Path(path)
    st = st or src.stat()
    key = _key(src, st)
    d = cache_dir()
    out, marker = d / f"{key}.gz", d / f"{key}.raw"
    if out.is_file():
        return out
    if marker.is_file():
        return None
    with _LOCKS_GUARD:
        lock = _LOCKS.setdefault(key, threading.Lock())
    with lock:
        if out.is_file():
            return out
        if marker.is_file():
            return None
        d.mkdir(parents=True, exist_ok=True)
        tmp = d / f"{key}.{os.getpid()}.{threading.get_ident()}.tmp"
        comp = zlib.compressobj(PRECOMPRESS_LEVEL, zlib.DEFLATED, 16 + zlib.MAX_WBITS)
        n_out = 0
        try:
            with open(src, "rb") as fi, open(tmp, "wb") as fo:
                while chunk := fi.read(1 << 20):
                    z = comp.compress(chunk)
                    n_out += len(z)
                    fo.write(z)
                z = comp.flush()
                n_out += len(z)
                fo.write(z)
            if src.stat().st_mtime_ns != st.st_mtime_ns:   # changed while compressing: serve raw this time
                tmp.unlink()
                return None
            if n_out > WORTH_RATIO * st.st_size:
                marker.write_bytes(b"")
                tmp.unlink()
                return None
            os.replace(tmp, out)
        except OSError:
            if tmp.is_file():
                tmp.unlink()
            return None
    return out


def media_type_of(path: str | os.PathLike) -> str:
    return mimetypes.guess_type(str(path))[0] or "application/octet-stream"


def binary_response(path: str | os.PathLike, request_headers, *, media_type: str | None = None,
                    headers: dict[str, str] | None = None, stat_result: os.stat_result | None = None) -> FileResponse:
    """A FileResponse of ``path``: its stored gzip when the client accepts gzip and the file is eligible, else raw.
    Either way an eligible file carries ``Vary: Accept-Encoding``. The ETag differs between the two (gz file stat)."""
    src = Path(path)
    st = stat_result or src.stat()
    mt = media_type or media_type_of(src)
    hdrs = dict(headers or {})
    if not eligible(src, st.st_size):
        return FileResponse(str(src), media_type=mt, headers=hdrs or None, stat_result=st)
    hdrs["Vary"] = "Accept-Encoding"
    if accepts_gzip(request_headers):
        gz = gz_path(src, st)
        if gz is not None:
            hdrs["Content-Encoding"] = "gzip"
            return FileResponse(str(gz), media_type=mt, headers=hdrs, stat_result=gz.stat())
    return FileResponse(str(src), media_type=mt, headers=hdrs, stat_result=st)
