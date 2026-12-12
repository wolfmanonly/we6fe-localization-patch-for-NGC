#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
we6fe_zh.py -- WE6FE (GW6JEM) 简体中文界面汉化工具

用途
----
1. 把中文字形写进菜单字体（AFS #16233）已有字形槽
2. 把中文译文写进字符串表
3. 审计「捐赠字形」与「译文用字」的冲突

关键约束（踩坑记录）
--------------------
* 菜单字体解压后固定 122,592 字节，**不能扩容**，只能原位替换字形流
* 字形灰度必须使用原取值集合 {0, 61, 114, 173, 230, 255}，否则文字变黄
* 每次改动译文后都要重新审计，否则会把译文用字的字形槽征用掉

用法
----
    python we6fe_zh.py font  源.iso 输出.iso        # 注入字形
    python we6fe_zh.py text  源.iso 输出.iso        # 写入译文
    python we6fe_zh.py audit                        # 冲突审计

数据文件
--------
    donor_map.json    汉字 -> 字形槽（code/off/slot/reuse）
    zh_strings.json   字符串表条目（offset/cap/text/delta）
"""
import json
import os
import struct
import sys
import zlib

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None

AFS_BASE = 0x18E860          # filedata.afs 在镜像中的偏移
FONT_ENTRY = 16233           # 菜单字体在 AFS 中的序号
GLYPH_SIZE = 20              # 字形边长（20x20）
LEVELS = [0, 61, 114, 173, 230, 255]   # 原始灰度集合
FONT_HDR = 0xA0              # 字体头长度
ENTRY_LEN = 16               # 字形表项长度
FONT_NAME = "msyhbd.ttc"     # 渲染用字体

HERE = os.path.dirname(os.path.abspath(__file__))


# ----------------------------------------------------------------------------
# AFS / 字体读写
# ----------------------------------------------------------------------------
def read_afs_entry(path, index, base=AFS_BASE):
    """读取 filedata.afs 第 index 个成员（offset, size）。"""
    with open(path, "rb") as f:
        f.seek(base)
        head = f.read(8)
        count = struct.unpack("<I", head[4:8])[0]
        f.seek(base + 8 + index * 8)
        off, size = struct.unpack("<II", f.read(8))
    return base + off, size


def load_font(path):
    """返回 (解压后的字体, 条目头, (条目偏移, 条目大小, zlib 起点在条目内偏移))。"""
    off, size = read_afs_entry(path, FONT_ENTRY)
    with open(path, "rb") as f:
        f.seek(off)
        entry = f.read(size)
    z = entry.find(b"\x78\xda")
    if z < 0:
        raise SystemExit("找不到 zlib 流")
    font = bytearray(zlib.decompressobj().decompress(entry[z:]))
    return font, entry[:z], (off, size, z)


def parse_table(font):
    """解析字形表，返回 [(code, offset)] 和表结束位置。"""
    p = FONT_HDR
    out = []
    while p + ENTRY_LEN <= len(font):
        code = struct.unpack(">H", font[p:p + 2])[0]
        off = struct.unpack(">I", font[p + 0x0C:p + 0x10])[0]
        if off >= len(font) or off < p:
            break
        out.append((code, off))
        p += ENTRY_LEN
    return out, p


def slot_length(font, offsets, off):
    """字形实际 zlib 流长度（不含尾部填充）。"""
    nxt = next((x for x in offsets if x > off), len(font))
    d = zlib.decompressobj()
    d.decompress(font[off:nxt])
    return len(font[off:nxt]) - len(d.unused_data)


# ----------------------------------------------------------------------------
# 字形渲染
# ----------------------------------------------------------------------------
def render_glyph(ch, size=GLYPH_SIZE):
    if Image is None:
        raise SystemExit("需要 Pillow: pip install pillow")
    im = Image.new("L", (size, size), 0)
    dr = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONT_NAME, size - 2)
    bbox = dr.textbbox((0, 0), ch, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    dr.text(((size - w) // 2 - bbox[0], (size - h) // 2 - bbox[1]), ch,
            font=font, fill=255)
    # 量化到原始灰度集合
    return im.point(lambda v: min(LEVELS, key=lambda L: abs(L - v)))


# ----------------------------------------------------------------------------
# 命令
# ----------------------------------------------------------------------------
def cmd_font(src, dst):
    """按 donor_map.json 把中文字形写进字体槽位。"""
    mapping = json.load(open(os.path.join(HERE, "donor_map.json"), encoding="utf-8"))
    font, hdr, (off, size, z) = load_font(src)
    entries, _ = parse_table(font)
    offsets = [o for _, o in entries]

    if os.path.abspath(src) != os.path.abspath(dst):
        import shutil
        shutil.copyfile(src, dst)

    # 先写“捐赠槽”，再写“复用槽”，避免相互覆盖
    for reuse_pass in (False, True):
        for ch, v in mapping.items():
            if bool(v.get("reuse")) != reuse_pass:
                continue
            comp = zlib.compress(render_glyph(ch).tobytes(), 9)
            slot = v["slot"]
            if len(comp) > slot:
                print("  !! %s 压缩后 %d > 槽 %d，跳过" % (ch, len(comp), slot))
                continue
            font[v["off"]:v["off"] + slot] = comp + b"\x00" * (slot - len(comp))

    comp_font = zlib.compress(bytes(font), 9)
    avail = size - z
    if len(comp_font) > avail:
        raise SystemExit("字体压缩后超出条目大小: %d > %d" % (len(comp_font), avail))
    with open(dst, "r+b") as f:
        f.seek(off)
        f.write(hdr)
        f.seek(off + z)
        f.write(comp_font + b"\x00" * (avail - len(comp_font)))
    print("字体写入完成: %d / %d" % (len(comp_font), avail))


def encode_text(s, mapping):
    out = bytearray()
    for ch in s:
        if ch in mapping:
            code = mapping[ch]["code"]
            out += bytes([code >> 8, code & 0xFF])
        else:
            out += ch.encode("cp932")
    return bytes(out)


def cmd_text(src, dst):
    """把中文译文写进字符串表（每条带容量校验）。"""
    mapping = json.load(open(os.path.join(HERE, "donor_map.json"), encoding="utf-8"))
    entries = json.load(open(os.path.join(HERE, "zh_strings.json"), encoding="utf-8"))
    if os.path.abspath(src) != os.path.abspath(dst):
        import shutil
        shutil.copyfile(src, dst)

    ok = skip = 0
    with open(dst, "r+b") as f:
        for e in entries:
            data = encode_text(e["text"], mapping)
            cap = e["cap"]
            if len(data) > cap:
                print("  跳过 0x%X: %d > %d" % (e["offset"], len(data), cap))
                skip += 1
                continue
            pad = (data + b"\x00").ljust(cap, b" ")
            targets = [e["offset"]]
            if e.get("delta"):
                targets.append(e["offset"] + e["delta"])
            for t in targets:
                f.seek(t)
                f.write(pad)
            ok += 1
    print("文本写入: %d 条，跳过 %d 条" % (ok, skip))


def cmd_audit():
    """检查是否存在「译文用字被当成字形槽征用」的冲突。"""
    mapping = json.load(open(os.path.join(HERE, "donor_map.json"), encoding="utf-8"))
    entries = json.load(open(os.path.join(HERE, "zh_strings.json"), encoding="utf-8"))
    used = set("".join(e["text"] for e in entries))
    bad = [(k, v["donor"]) for k, v in mapping.items()
           if not v.get("reuse") and v["donor"] in used]
    if bad:
        print("发现 %d 处冲突：" % len(bad))
        for k, d in bad:
            print("   %s 的字形槽被「%s」占用" % (d, k))
        return 1
    print("无冲突 ✓（映射 %d 条，译文用字 %d 个）" % (len(mapping), len(used)))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd = sys.argv[1]
    if cmd == "audit":
        sys.exit(cmd_audit())
    if len(sys.argv) < 4:
        raise SystemExit("用法: we6fe_zh.py %s 源.iso 输出.iso" % cmd)
    if cmd == "font":
        cmd_font(sys.argv[2], sys.argv[3])
    elif cmd == "text":
        cmd_text(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit("未知命令: %s" % cmd)
