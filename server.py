import functools
import http.server
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def make_icon_png(path: str, size: int) -> None:
    w, h = size, size
    scale = size / 128.0
    rows = []
    for y in range(h):
        row = bytearray([0])
        sy = y / scale
        for x in range(w):
            sx = x / scale
            r, g, b, a = 12, 8, 18, 255
            if 34 <= sx <= 94 and 24 <= sy <= 112:
                r, g, b = 34, 24, 48
                if 38 <= sx <= 90 and 28 <= sy <= 108:
                    r, g, b = 22, 16, 32
            if 58 <= sx <= 70 and 58 <= sy <= 106:
                r, g, b = 226, 208, 168
            if (sx - 64) ** 2 + (sy - 46) ** 2 <= 11 ** 2:
                r, g, b = 250, 204, 21
                if (sx - 64) ** 2 + (sy - 44) ** 2 <= 5 ** 2:
                    r, g, b = 254, 249, 195
            if (sx - 44) ** 2 + (sy - 40) ** 2 <= 4 ** 2 or (sx - 84) ** 2 + (sy - 40) ** 2 <= 4 ** 2:
                r, g, b = 239, 68, 68
            row.extend((r, g, b, a))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw, 9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def ensure_icons() -> None:
    make_icon_png(os.path.join(ROOT, "icon.png"), 128)
    make_icon_png(os.path.join(ROOT, "icon-192.png"), 192)
    make_icon_png(os.path.join(ROOT, "icon-512.png"), 512)


def main() -> None:
    ensure_icons()
    handler = functools.partial(NoCacheHandler, directory=ROOT)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8794), handler)
    print("Endless Mansion 3D server listening on http://0.0.0.0:8794/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
