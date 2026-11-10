# -*- coding: utf-8 -*-
"""
build_texture.py -- 生成《Winning Eleven 6 FE》球员能力面板贴图（中/英）

用法:
    python build_texture.py zh
    python build_texture.py en
    python build_texture.py zh 底板.png 输出目录

底板默认使用同目录的 panel_src.png（256x512 RGBA 的原始贴图）。
生成结果保存为 panel_zh.png / panel_en.png。
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

ZH = dict(
    left=["位置", "身高", "惯用脚", "进攻", "防守", "身体平衡", "体力", "速度", "加速", "反应",
          "盘带精度", "盘带速度", "短传精度", "短传速度", "长传精度", "长传速度",
          "射门精度", "射门力量", "射门技术", "头球精度", "弹跳", "技术", "弧线",
          "攻击意识", "心理素质", "稳定度", "定位球精度", "配合度"],
    right=["盘带者", "支点", "位置感", "出击", "射手", "指挥官", "传球手", "双足假动作", "PK主罚",
           "一对一射门", "长距离掷球", "一脚出球", "外脚背", "盯人", "防线统率", "长传调度",
           "PK扑救", "一对一扑救", "抗伤"],
    vert=["身高", "年龄", "利足", "定位", "国籍"],
    font="msyhbd.ttc", fsize=12, vsize=10,
)

EN = dict(
    left=["POSITION", "HEIGHT", "FOOT", "ATTACK", "DEFENCE", "BALANCE", "STAMINA", "SPEED",
          "ACCEL", "RESPONSE", "DRIBBLE", "DRIB SPD", "SHORT PASS", "S.PASS SPD", "L.PASS",
          "L.PASS SPD", "SHOT ACC", "SHOT PWR", "SHOT TEC", "HEADING", "JUMP", "TECHNIQUE",
          "CURVE", "AGGRESS", "MENTAL", "STABILITY", "FK ACC", "TEAMWORK"],
    right=["DRIBBLER", "POST PLAYER", "POSITIONING", "RUSH OUT", "STRIKER", "PLAYMAKER", "PASSER",
           "2-FOOT FEINT", "PK KICKER", "1v1 SHOT", "LONG THROW", "DIRECT PLAY", "OUTSIDE",
           "MAN MARK", "DF LINE LEAD", "FEED KICK", "PK KEEPER", "1v1 KEEPER", "INJURY RES"],
    vert=["HT", "AGE", "FOOT", "F.K.", "NAT"],
    font="msyhbd.ttc", fsize=12, vsize=10,
)

# 布局参数（标定值，勿随意改动）
LEFT_PITCH = 12.0
LEFT_Y0 = 35.4          # 首项「位置」在 y=0，其余从 35.4 起（位置占 3 行）
RIGHT_PITCH = 11.8
RIGHT_Y0 = 24
RIGHT_X = 130           # 必须 130：早于 130 会越界进入第 1 页采样区
VERT_X0 = 1
VERT_Y0 = 421
VERT_DX = 13
VERT_DY = 13


def clear(im, x0, y0, x1, y1):
    px = im.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            px[x, y] = (0, 0, 0, 0)


def build(lang, src=None, outdir=None):
    cfg = ZH if lang == "zh" else EN
    here = os.path.dirname(os.path.abspath(__file__))
    src = src or os.path.join(here, "panel_src.png")
    outdir = outdir or here

    im = Image.open(src).convert("RGBA")
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(cfg["font"], cfg["fsize"])
    fv = ImageFont.truetype(cfg["font"], cfg["vsize"])

    num = im.crop((86, 0, 102, 40)).copy()
    clear(im, 0, 0, 160, 400)
    im.paste(num, (86, 0))
    for i, t in enumerate(cfg["left"]):
        y = 0 if i == 0 else int(round(LEFT_Y0 + (i - 1) * LEFT_PITCH))
        d.text((1, y - 2), t, font=f, fill=(255, 255, 255, 255))

    clear(im, 126, 0, 256, 400)
    for i, t in enumerate(cfg["right"]):
        d.text((RIGHT_X, int(round(RIGHT_Y0 + i * RIGHT_PITCH))), t, font=f,
               fill=(255, 255, 255, 255))

    clear(im, 0, 414, 70, 492)
    for i, t in enumerate(cfg["vert"]):
        for k, ch in enumerate(t):
            d.text((VERT_X0 + i * VERT_DX, VERT_Y0 + k * VERT_DY), ch, font=fv,
                   fill=(255, 255, 255, 255))

    out = os.path.join(outdir, "panel_%s.png" % lang)
    im.save(out)
    print("saved", out)
    return out


if __name__ == "__main__":
    lang = sys.argv[1] if len(sys.argv) > 1 else "zh"
    src = sys.argv[2] if len(sys.argv) > 2 else None
    outdir = sys.argv[3] if len(sys.argv) > 3 else None
    build(lang, src, outdir)
