# -*- coding: utf-8 -*-
"""
apply_fixes.py -- 按内容搜索，把文本修复写入 WE6FE 的 ISO

不依赖固定偏移：先按日文原文搜索，再替换掉整个 NUL 结尾的槽位。
用法: python apply_fixes.py <iso>
"""
import sys

SAVE_PAGE_EN = (
    "This game saves 7 types of files to the memory card.\n"
    "Each file requires the following number of blocks:\n"
    "  Option File             56 blocks\n"
    "  Master League Data      42 blocks\n"
    "  Cup Data                13 blocks\n"
    "  League Data             12 blocks\n"
    "  Challenge Data           6 blocks\n"
    "  Formation Data           3 blocks\n"
    "  Replay Data             31 blocks\n"
    "To save every file type you need at least\n"
    "7 files and 163 free blocks.\n"
    "To tidy up the memory card, use the Game Options\n"
    "or the console memory card screen."
)

FIXES = [
    ("シュートボタン連打でループシュート2", "MASH SHOOT BUTTON FOR LOOP SHOT 2", "手柄选项"),
    ("方向入力として使用", "USE AS STICK INPUT", "手柄选项值"),
    ("ポジションエディットで", "FORMATION CHANGED BY\nPOSITION EDIT MODE", "编队说明"),
    ("ポジション･", "Position and\ndefence type\nsettings", "编队设置说明"),
    ("ユーザー1のフォーメーシ", "Save to USER 1 formation", "保存到用户编队1"),
    ("ユーザー2のフォーメーシ", "Save to USER 2 formation", "保存到用户编队2"),
    ("ユーザー3のフォーメーシ", "Save to USER 3 formation", "保存到用户编队3"),
    ("KICKER SELECT etc", "KICKER SELECT", "主罚者菜单项"),
    ("設定したフォーメーショ", "Save your formation\nand tactics here", "编队复制说明"),
    ("ﾒﾓﾘｰｶｰﾄﾞを抜き差ししないでください", "Do not remove the memory\ncard or turn off the\npower.", "记忆卡警告"),
    ("このゲームは７種類", SAVE_PAGE_EN, "存档说明页"),
]


def spans_of(data, prefix):
    p = prefix.encode("cp932")
    out, i = [], 0
    while True:
        i = data.find(p, i)
        if i < 0:
            break
        e = data.find(b"\x00", i)
        if e < 0:
            break
        s = i
        while s > 0 and data[s - 1] != 0:
            s -= 1
        out.append((s, e))
        i += 1
    return sorted(set(out))


def main():
    iso = sys.argv[1] if len(sys.argv) > 1 else "we6fe_v35.iso"
    data = bytearray(open(iso, "rb").read())
    changed = 0
    for prefix, en, note in FIXES:
        eb = en.encode("cp932")
        spans = spans_of(data, prefix)
        if not spans:
            print("  [跳过] %-14s 未找到" % note)
            continue
        for s, e in spans:
            cap = e - s
            if len(eb) > cap:
                print("  [超长] %-14s 0x%X 需要 %d 容量 %d" % (note, s, len(eb), cap))
                continue
            data[s:e] = eb + b"\x00" * (cap - len(eb))
            changed += 1
            print("  [OK]   %-14s 0x%X (%dB)" % (note, s, cap))

    # 编队名「デフォルト」：紧跟 "DEFAULT\0DEF\0" 之后
    key = b"DEFAULT\x00DEF\x00"
    i = data.find(key)
    if i >= 0:
        s = i + len(key)
        e = data.find(b"\x00", s)
        cur = data[s:e].decode("cp932", "replace")
        if cur == "デフォルト" and (e - s) >= 7:
            data[s:e] = b"DEFAULT" + b"\x00" * (e - s - 7)
            changed += 1
            print("  [OK]   默认编队名      0x%X (%dB)" % (s, e - s))
        else:
            print("  [跳过] 默认编队名      上下文不符: %r" % cur)

    open(iso, "wb").write(data)
    print("共修改 %d 处" % changed)


if __name__ == "__main__":
    main()
