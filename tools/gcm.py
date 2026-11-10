# -*- coding: utf-8 -*-
"""gcm.py -- GameCube GCM/ISO 基础解析（FST、AFS）"""
import struct
import mmap


class Iso:
    def __init__(self, path):
        self.path = path
        self.f = open(path, "rb")
        self.m = mmap.mmap(self.f.fileno(), 0, access=mmap.ACCESS_READ)
        self.f.seek(0x420)
        _dol, fst_off, fst_size = struct.unpack(">III", self.f.read(12))
        self.fst_off = fst_off
        self.fst_size = fst_size
        self.files = self._walk()

    def _fst_entries(self):
        self.f.seek(self.fst_off)
        raw = self.f.read(self.fst_size)
        n = struct.unpack(">I", raw[:4])[0]
        ents = []
        for i in range(n):
            base = 12 + i * 12
            if base + 12 > len(raw):
                break
            is_dir, name_off, off, size = struct.unpack(">III", raw[base:base + 12])
            ents.append((is_dir, name_off, off, size))
        return ents, raw[12 + n * 12:]

    @staticmethod
    def _name(strtab, name_off):
        e = strtab.find(b"\x00", name_off)
        return strtab[name_off:e].decode("shift_jis", "replace")

    def _walk(self):
        ents, strtab = self._fst_entries()
        out, stack = [], []
        for is_dir, name_off, off, size in ents:
            name = self._name(strtab, name_off)
            if is_dir:
                if name:
                    stack.append(name)
                elif stack:
                    stack.pop()
            else:
                out.append(("/".join(stack + [name]), off, size))
        return out

    def read(self, off, size):
        return self.m[off:off + size]

    def find(self, needle, start=0):
        return self.m.find(needle, start)

    def close(self):
        try:
            self.m.close()
        finally:
            self.f.close()


def read_afs(iso, afs_name):
    """返回 (afs_file_offset, [(index, file_offset, size)])"""
    ent = [x for x in iso.files if x[0].endswith(afs_name)]
    if not ent:
        return None, None
    _n, base, _s = ent[0]
    iso.f.seek(base + 8)
    n = struct.unpack(">I", iso.f.read(4))[0]
    out = []
    for i in range(n):
        off, size = struct.unpack(">II", iso.f.read(8))
        out.append((i, base + off, size))
    return base, out


if __name__ == "__main__":
    import sys
    iso = Iso(sys.argv[1])
    print("文件数:", len(iso.files))
    for n, a, l in iso.files:
        print("  %-26s 0x%X  %d" % (n, a, l))
    iso.close()
