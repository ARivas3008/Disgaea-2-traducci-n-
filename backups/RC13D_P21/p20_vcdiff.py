"""Strict decoder for the P20 generator's VCDIFF subset (not general VCDIFF)."""
from pathlib import Path

def decode(source, patch, output, expected_size):
    def require(ok, msg):
        if not ok:
            raise ValueError(msg)
    def vint(f):
        v = 0
        for _ in range(10):
            b = f.read(1)
            require(len(b) == 1, "truncated varint")
            v = (v << 7) | (b[0] & 127)
            if not b[0] & 128:
                return v
        raise ValueError("oversize varint")
    def read(f, n):
        b = f.read(n)
        require(len(b) == n, "truncated section")
        return b
    import io
    source = Path(source)
    size = source.stat().st_size
    output = Path(output)
    written = 0
    created = False
    try:
        with source.open("rb") as s, Path(patch).open("rb") as p:
            require(read(p, 5) == b"\xd6\xc3\xc4\x00\x00", "unsupported header")
            with output.open("xb") as out:
                created = True
                while flag := p.read(1):
                    require(flag in (b"\x00", b"\x01"), "unsupported window")
                    sl = sp = 0
                    if flag == b"\x01":
                        sl, sp = vint(p), vint(p)
                        require(0 < sl <= 4194304 and sp + sl <= size, "invalid source window")
                    length = vint(p)
                    require(0 < length <= 16777216, "invalid delta length")
                    w = io.BytesIO(read(p, length))
                    tl = vint(w)
                    require(0 < tl <= 4194304 and written + tl <= expected_size, "invalid target size")
                    require(read(w, 1) == b"\x00", "compressed sections unsupported")
                    dl, il, al = vint(w), vint(w), vint(w)
                    require(dl + il + al == length - w.tell(), "invalid section lengths")
                    d, i, a = (io.BytesIO(read(w, n)) for n in (dl, il, al))
                    block = bytearray()
                    while op := i.read(1):
                        n = vint(i)
                        require(0 < n <= tl - len(block), "invalid operation size")
                        if op == b"\x01":
                            block.extend(read(d, n))
                        elif op == b"\x13":
                            off = vint(a)
                            require(off + n <= sl, "invalid COPY/SELF address")
                            s.seek(sp + off)
                            block.extend(read(s, n))
                        else:
                            raise ValueError("unsupported instruction")
                    require(len(block) == tl and not d.read(1) and not a.read(1), "unused or missing data")
                    out.write(block)
                    written += tl
                require(written == expected_size, "incorrect final size")
    except BaseException:
        if created:
            output.unlink()
        raise
