#!/usr/bin/env python3
"""Build the Threadneedle mod from roomsdef.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ndgen  # noqa: E402
import roomsdef  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "out", "Threadneedle")
LEVELSET = "Threadneedle"
CHAPTER = "Threadneedle"
PACKAGE = LEVELSET + "/" + CHAPTER

EVEREST_YAML = """- Name: Threadneedle
  Version: 1.0.0
  Dependencies:
    - Name: Everest
      Version: 1.5577.0
"""

DIALOG_EN = """levelset_Threadneedle= Threadneedle
Threadneedle_Threadneedle= Threadneedle
Threadneedle_Threadneedle_A= Nine gaps, no floors to spare. Every one of them is one dash wide.
"""

DIALOG_ZH = """levelset_Threadneedle= 穿针
Threadneedle_Threadneedle= 穿针
Threadneedle_Threadneedle_A= 九道缝，一块多余的地都没有。每一道都只有一次冲刺那么宽。
"""


def main():
    ndgen.STRAWB_ORDER[0] = 0
    rooms = roomsdef.build_all()
    maps_dir = os.path.join(OUT, "Maps", LEVELSET)
    os.makedirs(maps_dir, exist_ok=True)
    binpath = os.path.join(maps_dir, CHAPTER + ".bin")
    data = ndgen.write_bin(binpath, PACKAGE, rooms)
    with open(os.path.join(OUT, "everest.yaml"), "w", encoding="utf-8") as f:
        f.write(EVEREST_YAML)
    dlg = os.path.join(OUT, "Dialog")
    os.makedirs(dlg, exist_ok=True)
    for fn, txt in (("English.txt", DIALOG_EN), ("Simplified Chinese.txt", DIALOG_ZH)):
        with open(os.path.join(dlg, fn), "w", encoding="utf-8-sig") as f:
            f.write(txt)
    print(f"wrote {binpath} ({len(data)} bytes), rooms={len(rooms)}, berries={ndgen.STRAWB_ORDER[0]}")
    if "--dump" in sys.argv:
        for r in rooms:
            print("=" * 16, r.name, f"{r.tw}x{r.th} @x={r.x}")
            for i, row in enumerate(r.rows):
                print(f"{i:2d} {row}")


if __name__ == "__main__":
    main()
