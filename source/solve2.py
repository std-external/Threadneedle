#!/usr/bin/env python3
"""Search verified input solutions for the three wide Threadneedle rooms."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tools  # noqa: E402

MAP = os.path.join(os.path.dirname(HERE), "out", "Threadneedle", "Maps", "Threadneedle", "Threadneedle.bin")
ROOMS = {"01-start": 0, "02-turn": 640, "03-finish": 1280}
OUT = os.path.join(os.path.dirname(HERE), "out", "Threadneedle", "source", "solutions.json")


def slim(r):
    if r is None:
        return None
    return {"label": r["label"], "input": r["input"], "straw": r.get("straw"), "maxx": r.get("maxx"),
            "frames": r.get("frames"), "final": r.get("final")}


def run(room, cands, target):
    t0 = time.time()
    res = tools.run(MAP, room, cands, target=target)
    return res, time.time() - t0


def main():
    out = {}
    which = sys.argv[1:] or list(ROOMS)
    if "01-start" in which:
        cands = []
        for t in range(18, 66, 2):
            for jd in range(0, 10):
                for m in range(0, 46, 2):
                    cands.append({"label": f"{t}-{jd}-{m}",
                                  "input": f"{t},R;1,R,D,X;{jd},R;1,R,J;12,R,J;{m},R;1,R,X;3,R;12,R,J;150,R"})
        res, dt = run("01-start", cands, {"x": 642})
        berry = [r for r in res if r["straw"] >= 2] or [r for r in res if r["straw"] >= 1]
        print(f"01-start: {len(res)}/{len(cands)} in {dt:.0f}s; best berry {berry[0]['straw'] if berry else 0}")
        out["01-start"] = {"mechanic": "hyper (7-tile gap) then super (11-tile gap)",
                           "solution": slim((berry or res or [None])[0]),
                           "berry_solution": slim(berry[0] if berry else None),
                           "count": len(res), "berry_count": sum(1 for r in res if r["straw"] >= 2)}
    if "02-turn" in which:
        cands = []
        for j1 in (14, 16):
            for g2 in (8, 10):
                for g3 in (0, 2):
                    for g4 in (8, 10, 12):
                        for m in range(0, 31, 2):
                            for k in range(14, 31, 2):
                                for jd in range(0, 9):
                                    cands.append({"label": f"{j1}-{g2}-{g3}-{g4}-{m}-{k}-{jd}",
                                                  "input": f"{j1},R;12,R,J;{g2},R;12,R,J;{g3},R;12,R,J;{g4},R;12,R,J;{m},R;1,R,X;3,R;12,R,J;{k},R;1,R,D,X;{jd},R;12,R,J;150,R"})
        res, dt = run("02-turn", cands, {"x": 640 + 642})
        berry = [r for r in res if r["straw"] >= 2] or [r for r in res if r["straw"] >= 1]
        print(f"02-turn: {len(res)}/{len(cands)} in {dt:.0f}s; best berry {berry[0]['straw'] if berry else 0}")
        out["02-turn"] = {"mechanic": "four crumbling pads across a pit, then super + hyper over two more gaps",
                          "solution": slim((berry or res or [None])[0]),
                          "berry_solution": slim(berry[0] if berry else None),
                          "count": len(res), "berry_count": sum(1 for r in res if r["straw"] >= 2)}
    if "03-finish" in which:
        cands = []
        for t in range(20, 52, 2):
            for m1 in range(0, 22, 2):
                for m2 in range(0, 22, 2):
                    inp = (f"{t},R;1,R,D,X;2,R;1,R,J;12,R,J;{m1},R;1,R,D,X;8,R;1,R,J;12,R,J;"
                           f"{m2},R;1,R,D,X;0,R;1,R,J;12,R,J;0,R;1,R,D,X;8,R;1,R,J;12,R,J;150,R")
                    cands.append({"label": f"{t}-{m1}-{m2}", "input": inp})
        res, dt = run("03-finish", cands, {"x": 1280 + 624})
        berry = [r for r in res if r["straw"] >= 3] or [r for r in res if r["straw"] >= 1]
        print(f"03-finish: {len(res)}/{len(cands)} in {dt:.0f}s; best berry {berry[0]['straw'] if berry else 0}")
        out["03-finish"] = {"mechanic": "four hypers in a row over three gaps",
                            "solution": slim((berry or res or [None])[0]),
                            "berry_solution": slim(berry[0] if berry else None),
                            "count": len(res), "berry_count": sum(1 for r in res if r["straw"] >= 3)}
    old = {}
    if os.path.exists(OUT):
        old = json.load(open(OUT))
    if not which:
        old = {}
    old.update(out)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(old, open(OUT, "w"), ensure_ascii=False, indent=2)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
