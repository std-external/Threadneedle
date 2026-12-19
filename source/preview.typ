#set page(width: 900pt, height: auto, margin: 0pt, fill: rgb("#0a0c11"))
#set text(font: ("PingFang SC", "Hiragino Sans GB"), fill: rgb("#eceff4"), size: 10pt, lang: "zh")
#set par(leading: 0.75em, spacing: 0.8em)

#let orange = rgb("#ff8a4c")
#let muted = rgb("#98a2b3")
#let card = rgb("#141821")
#let border = rgb("#272e3b")
#let green = rgb("#5bd18b")

#let shot(name, title) = block(width: 100%, breakable: false)[
  #block(width: 100%, inset: 0pt, radius: 8pt, clip: true, stroke: 0.6pt + border,
    image(name, width: 100%))
  #v(-2pt)
  #text(size: 8.5pt, fill: muted, title)
]

#let head(t) = block(inset: (left: 2pt), text(size: 10.5pt, weight: 700, fill: orange, t))

#block(width: 100%, inset: 26pt)[
  #text(size: 24pt, weight: 700)[穿针 · Threadneedle]
  #v(2pt)
  #text(size: 11pt, fill: muted)[Celeste 纯原版实体精度图 · 3 间宽房（每间 2 屏）· 9 道无底坑 · 8 颗草莓 · 零 helper 依赖]

  #v(14pt)
  #head[01-start · hyper + super（左屏 7 格坑 / 右屏 11 格坑）]
  #shot("room01.png",
    "左屏贴地斜下冲刺→起跳（hyper）越过 7 格坑；右屏贴地水平冲刺→起跳（super）越过 11 格坑。两颗草莓都在弧线高处。")

  #v(8pt)
  #head[02-turn · 碎砖四连跳 + super + hyper]
  #shot("room02.png",
    "左屏 21 格坑上悬 4 块 3 格宽的碎砖：每块踩一下就碎，第 1 跳窗口只有 4 帧；右屏 11 格 + 7 格两道坑用 super、hyper 过。")

  #v(8pt)
  #head[03-finish · hyper 连发 ×4（7 + 7 + 7 + 9 格坑）]
  #shot("room03.png",
    "中途只剩 2~4 格宽的落脚台，四次 hyper 一次不能断；走到最右墙即通关。")

  #v(10pt)
  #block(width: 100%, fill: card, stroke: 0.6pt + border, radius: 10pt, inset: 14pt)[
    #text(size: 10.5pt, weight: 700)[真实游戏验证]
    #v(4pt)
    #text(size: 9.5pt)[Everest 1.6722 真机跑 dev 探针：把玩家放在每间房出生点，逐帧注入模拟器搜出的输入，三间房全部穿门成功：]
    #v(4pt)
    #text(size: 8.8pt, font: "Menlo", fill: green)[
      RUN 01-start: PLAY OK -> 02-turn (310 frames)\
      RUN 02-turn:  PLAY OK -> 03-finish (377 frames)\
      RUN 03-finish: PLAY OK (finale) right wall alive (344 frames)\
    ]
    #v(6pt)
    #text(size: 9.5pt)[容错窗口（只扫单一参数，单位帧）：碎砖 4 / 7 / 7 / 7；hyper 21、super 21；hyper 连段 16 / 6 / 9 / 18 / 6。]
    #v(6pt)
    #text(size: 9.5pt, fill: muted)[安装：`Threadneedle` 文件夹放进 `Celeste/Mods/`，主菜单选章节「穿针」。源码 `roomsdef.py` 改完 `python3 build.py` 重建。]
  ]
]
