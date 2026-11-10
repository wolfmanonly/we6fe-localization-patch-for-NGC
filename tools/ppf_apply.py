# -*- coding: utf-8 -*-
"""
ppf_apply.py -- 应用 PPF3 补丁

用法:
    python ppf_apply.py 补丁.ppf 源ISO 输出ISO
"""
import os
import struct
import sys


def parse(ppf_path):
    with open(ppf_path, "rb") as f:
        data = f.read()
    if data[:5] != b"PPF30":
        raise SystemExit("不是 PPF3 补丁: %r" % data[:5])
    pos = 5 + 50 + 1
    blocks = []
    while pos + 9 <= len(data):
        if data[pos:pos + 9] == b"\x00" * 9:
            break
        off = struct.unpack("<Q", data[pos:pos + 8])[0]
        ln = data[pos + 8]
        body = data[pos + 9:pos + 9 + ln]
        if len(body) != ln:
            break
        blocks.append((off, body))
        pos += 9 + ln
    return blocks


def apply(ppf_path, src_iso, dst_iso):
    blocks = parse(ppf_path)
    print("补丁块数: %d" % len(blocks))
    if os.path.abspath(src_iso) != os.path.abspath(dst_iso):
        with open(src_iso, "rb") as f:
            data = bytearray(f.read())
    else:
        with open(src_iso, "rb") as f:
            data = bytearray(f.read())
    for off, body in blocks:
        data[off:off + len(body)] = body
    with open(dst_iso, "wb") as f:
        f.write(data)
    print("写入 %d 字节 -> %s" % (sum(len(b) for _, b in blocks), dst_iso))


def make(blocks, out_path, desc=b"WE6FE"):
    with open(out_path, "wb") as f:
        f.write(b"PPF30")
        f.write(desc.ljust(50, b" "))
        f.write(b"\x00")
        for off, body in blocks:
            f.write(struct.pack("<Q", off))
            f.write(bytes([len(body)]))
            f.write(body)
        f.write(b"\x00" * 9)
    print("生成 %s（%d 块）" % (out_path, len(blocks)))


def diff(a_path, b_path, chunk=1 << 22):
    """返回 (offset, bytes) 差异块列表（每块 <=255 字节）"""
    blocks = []
    with open(a_path, "rb") as fa, open(b_path, "rb") as fb:
        base = 0
        while True:
            ca = fa.read(chunk)
            cb = fb.read(chunk)
            if not ca:
                break
            n = min(len(ca), len(cb))
            i = 0
            while i < n:
                if ca[i] != cb[i]:
                    j = i
                    while j < n and ca[j] != cb[j] and j - i < 255:
                        j += 1
                    blocks.append((base + i, cb[i:j]))
                    i = j
                else:
                    i += 1
            base += n
            if n < chunk:
                break
    return blocks


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] != "--diff":
        apply(sys.argv[1], sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 5 and sys.argv[1] == "--diff":
        blocks = diff(sys.argv[2], sys.argv[3])
        make(blocks, sys.argv[4])
    else:
        raise SystemExit(__doc__)
