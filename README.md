# WE6FE 英化补丁（NGC）

《World Soccer Winning Eleven 6 Final Evolution》（GameCube，科乐美，2003）的英化补丁，
外加**球员能力面板简体中文**。

**中文** | [English](README.en.md)

> 民间汉化项目。仓库内**不含游戏本体**，请自备正版镜像。

---

## 内容

游戏原版只有日文，本补丁把界面英化：

| 区域 | 内容 |
|---|---|
| 主菜单 / Setup Menu | KICK OFF、FORMATION、SOUND SET、CAMERA、MODE SELECT … |
| 暂停菜单 | RESUME、TACTICS、FORMATION COPY … |
| 战术名 | LINK OFF、LINK(%) … |
| 球队名 | 全部国家队与俱乐部队名 |
| 编辑模式 | EDIT NAME、POSITION SET、ABILITY、DONE / DEFAULT … |
| 手柄设置 | MASH SHOOT BUTTON FOR LOOP SHOT 2、USE AS STICK INPUT |
| 编队界面 | USER 1/2/3、DEFAULT、Position and defence type settings |
| 存档说明 | "This game saves 7 types of files…"（整页） |
| 记忆卡提示 | Do not remove the memory card or turn off the power. |

**球员能力面板不是文本**，而是打包在 UI 资源里的 `256×512` 贴图，无法通过改 ISO 翻译，
因此以 **Dolphin 自定义纹理**形式提供，中英各一份：

- `textures/` — 简体中文
- `textures_en/` — 英文

---

## 安装

### 1. 英化补丁（两步）

因为纯日版镜像不在仓库内，已验证的基底是社区作者 ADONF 的英文补丁：

```
原始日版 ISO
  └─ ADONF v03 英文补丁（第三方，不随仓库分发，请自行获取）
       └─ patches/we6fe_from_ADONF.ppf        → 本项目成品
```

用 [ppf-o-matic](https://www.romhacking.net/utilities/336/) 或 Flips 应用。

> **为什么没有附带 ADONF 的补丁？** 那是别人的作品，本仓库不重新分发。
> 请自行搜索 `WinningEleven6FE_GCN_english_ADONF_v03.ppf`（约 21 KB）。
> 打完它之后的镜像 MD5 应为 `68C8E010E09C4961C6C8122DC8132EDC`；
> 本项目的补丁正是针对这个基镜生成的，MD5 不一致会导致补丁错位。

如果你有**纯日版镜像**（MD5 `DB339F4D36B698E0C18DE99A91C0C165`），也可以直接打
`patches/we6fe_en_FINAL.ppf`，但那个旧版**不含**后来追加的 20 处文本修复
（见 `tools/apply_fixes.py`）。

### 2. 能力面板贴图（Dolphin）

1. 把 `textures/Load/` 合并到 Dolphin 用户目录：
   ```
   %APPDATA%\Dolphin Emulator\
   ```
   合并后应为 `...\Dolphin Emulator\Load\Textures\GW6JEM\tex1_256x512_....png`
2. Dolphin → **图形 → 高级 → 勾选「加载自定义纹理」**
3. **完全退出并重启 Dolphin**

想用英文面板，把 `textures_en/...` 覆盖过去即可。

### 3. 可选：中文球员名存档

`save/EM-GW6J-WE6F_GC_00000000OPT.gci` 是选项文件，球员名用日文汉字拼成中文音译
（如 克洛斯 = Klose）。

Dolphin → 工具 → 存储卡管理器 → 导入。它与 ISO 补丁**互不冲突**：
补丁改文本，存档改玩家数据。

---

## 从源码重建

```bash
pip install pillow

# 从 ADONF 基底重建成品 ISO
python tools/ppf_apply.py patches/we6fe_from_ADONF.ppf base.iso out.iso

# 重新生成面板（与仓库内 PNG 字节一致）
python tools/build_texture.py zh tools/panel_src.png tools
python tools/build_texture.py en tools/panel_src.png tools
```

`tools/apply_fixes.py` 里是 20 处按内容定位的文本修复，可在任意构建上重放：

```bash
python tools/apply_fixes.py out.iso
```

---

## 工具

| 文件 | 作用 |
|---|---|
| `tools/gcm.py` | GameCube 镜像的 FST/AFS 解析 |
| `tools/ppf_apply.py` | PPF3 应用 / 差分 / 生成 |
| `tools/apply_fixes.py` | 按内容搜索替换 20 处文本 |
| `tools/build_texture.py` | 生成能力面板（zh / en） |
| `tools/panel_src.png` | 底板贴图（256×512 RGBA） |

### 贴图布局（已标定）

- 左列：行距 `12.0`；`POSITION` 在 `y=0`，其余从 `y=35.4` 起（位置占 3 行）
- 右列：行距 `11.8`，起点 `y=24`，**x 必须为 130**——早于 130 会越界进入第 1 页采样区，顶部出现竖线
- 左下竖排：`x=1 + 13*i`，`y=421 + 13*k`
- 字体：微软雅黑 Bold 12px

---

## 已知未翻译

| 项目 | 原因 |
|---|---|
| 球员名铭牌 | 运行时生成的贴图 |
| 手柄设置页两个列标题 | ISO 内不存在，判定为贴图 |
| 长段帮助正文 | 数百条，未逐条翻译 |

---

## 致谢

- **ADONF** —— 本补丁所基于的原始英文 PPF（v03）
- PS2 汉化组 —— 指出能力名是图片而非文本
- Dolphin Emulator —— 纹理导出/替换功能

授权信息见 [NOTICE.md](NOTICE.md)。
