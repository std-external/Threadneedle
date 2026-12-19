# 穿针 · Threadneedle

一张纯原版实体的 Celeste（Everest）极限精度图。三间横向宽房（每间两屏，640 px），
中间没有地面——九道无底深坑把每一段路切成一次冲刺那么宽，全程只能靠 **hyper / super / 碎砖** 过去。
不用任何 helper mod，只依赖 Everest 本体。

- 难度定位：Expert 档的纯精度图（每一道坑都需要正确的 dash 时机 + 按住方向键；最紧的碎砖第一跳只有 4 帧窗口）。
- 编排学的是 Strawberry Jam Collab（`StrawberryJam2021`）里 Beginner/Intermediate 图的做法：
  一房多屏、每屏一个技巧、每屏起点放一个玩家出生点当检查点（每间房 2 个 player spawn，死后从最近那个重生）。
  背景直接搬原版 Reflection 的 Style，不新增任何美术资源。

## 安装

把 `Threadneedle` 整个文件夹（或 `Threadneedle.zip`）丢进 `Celeste/Mods/`，
启动游戏 → 主菜单「章节选择 / Mod 列表」里选章节 **穿针（Threadneedle）**。

依赖：Everest ≥ 1.5577（任何能跑 Strawberry Jam 的现代 Everest 都行）。

## 房间与技巧

| 房间 | 大小 | 内容 | 需要的技巧 |
|---|---|---|---|
| `01-start`（两屏） | 640×180 | 7 格坑 + 11 格坑，各放 1 颗草莓和 1 个减速旋转刺 | 第一屏 **hyper**（贴地斜下冲刺→跳），第二屏 **super**（贴地水平冲刺→跳） |
| `02-turn`（两屏） | 640×180 | 第一屏 21 格坑上悬着 4 块 3 格宽的 **crumble 碎砖**，第二屏 11 格 + 7 格坑 | 第一屏 **碎砖四连跳**（每块砖踩一下就碎，不能停），第二屏 **super + hyper** |
| `03-finish`（两屏） | 640×180 | 四道坑（7 + 7 + 7 + 9 格），中间只有 2~4 格宽的落脚台 | **hyper 连发 ×4**，节奏不能断 |

草莓 8 颗，都在坑的上方，全部可以顺路拿到（`source/solutions.json` 里每条解都记了是否吃到）。

### 判定标准（怎么算"过"）

每间房右侧是通往下一间房的普通侧门（3 格高）。
`03-finish` 是最后一间，走到最右侧墙壁即为终点。

## 已验证可通（不是"我觉得能过"）

真机验证用的是本机装的 Everest 1.6722 + 一个 dev-only 探针 mod（不随包发布）：
把玩家放到每间房的出生点，**逐帧注入 `source/solutions.json` 里模拟器搜出来的输入**，
结果三间房都在真实游戏里穿门成功：

```
RUN 01-start: PLAY OK room 01-start -> 02-turn after 310 input frames, player=(638,160)
RUN 02-turn:  PLAY OK room 02-turn  -> 03-finish after 377 input frames, player=(1278,160)
RUN 03-finish: PLAY OK (finale) reached the right wall alive at frame 344, player=(1916,160)
```

（日志见 `evidence/real-game-probe.log`。）

模拟器（celeste-next-gym 的 celeste-physics Rust 核心）的可解性搜索与容错窗口
（固定其余时机、只扫一个参数，下面是能通关的连续取值，单位=帧；完整数据见 `source/solutions.json` 旁 `source/tightness.json`）：

| 房间 | 参数 | 能过的窗口（帧） | 窗口宽 |
|---|---|---|---|
| 01-start | hyper 起跳前跑动 (22) | 20–40 | 21 |
| 01-start | super 前跑动 (136) | 134–154 | 21 |
| 02-turn | 碎砖 1 起跳前跑动 (14) | 13–16 | 4 |
| 02-turn | 碎砖 2 间隔 (8) | 8–14 | 7 |
| 02-turn | 碎砖 3 间隔 (0) | 0–6 | 7 |
| 02-turn | 碎砖 4 间隔 (8) | 8–14 | 7 |
| 02-turn | super 前跑动 (152) | 152–172 | 21 |
| 02-turn | hyper 前跑动 (18) | 18–32 | 15 |
| 03-finish | hyper 1 起跳前跑动 (24) | 23–38 | 16 |
| 03-finish | hyper 1→2 间隔 (2 / 0) | 2–7 / 0–8 | 6 / 9 |
| 03-finish | hyper 2→3 间隔 (8) | 8–16 | 9 |
| 03-finish | hyper 3→4 间隔 (96) | 93–110 | 18 |
| 03-finish | 第 4 次 hyper 前 (0 / 0) | 0–5 / 0–8 | 6 / 9 |

碎砖那一段（02-turn 第一屏）是整张图最紧的地方：四块砖每块都要踩一下就走，第 1 跳的窗口只有 4 帧。
所有窗口都是"按住方向键一直往右"的前提下测的，实际手感上更接近 Expert 图里的连段屏。

## 文件

```
Threadneedle/
  everest.yaml
  Dialog/English.txt, Simplified Chinese.txt
  Maps/Threadneedle/Threadneedle.bin    地图本体（3 间宽房）
  source/
    ndgen.py       .bin 生成器（房间网格 → 实体/地形/背景）
    roomsdef.py    三间房的 ASCII 布局
    build.py       一键重建 Threadneedle.bin
    solve2.py      用模拟器搜通解（写出 solutions.json）
    solutions.json 每间房验证过的输入 + 是否吃草莓
    probe/          真实游戏验证用的 ThreadProbe（dev-only，不装进 Mods 也能玩）
      ThreadProbe.csproj / ThreadProbeModule.cs / everest.yaml
  evidence/
    real-game-probe.log 真实 Everest 里的逐间房通关日志
    room01.png ~ room03.png  真机截图
  preview.png      预览图
```

想改图：改 `roomsdef.py` → `python3 build.py` → 再 `python3 solve2.py` 重搜解。
背景是直接复用原版 Reflection 的 Style 段（`bgs/06/*` 极光 + 飘雪 + vignette），
地形用原版 Reflection 砖（tileset `g`），不新增任何美术资源。
