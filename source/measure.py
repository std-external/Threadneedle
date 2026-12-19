#!/usr/bin/env python3
"""Measure each timing window of the verified solutions (writes ../tightness.json).

For every parameter listed in PLANS: keep the rest of the solution fixed, sweep the
frame count of that one segment over [lo, hi], and record the contiguous ranges that
still pass the room (world target x = the next door / the right wall for 03-finish).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tools

MAP = os.path.join(os.path.dirname(HERE), "..", "Maps", "Threadneedle", "Threadneedle.bin")
SOL = json.load(open(os.path.join(HERE, "solutions.json")))
TARGET = {"01-start": 642, "02-turn": 1282, "03-finish": 1904}
PLANS = {
    "01-start": [(0, 10, 70), (5, 100, 200)],
    "02-turn": [(0, 8, 30), (2, 2, 16), (4, 0, 8), (6, 2, 16), (8, 100, 200), (12, 8, 34), (14, 0, 10)],
    "03-finish": [(0, 12, 40), (2, 0, 10), (5, 0, 8), (7, 2, 16), (10, 60, 130), (12, 0, 10), (15, 0, 8), (17, 2, 16)],
}


def parse(inp):
    out = []
    for c in inp.split(';'):
        p = c.split(',')
        out.append((int(p[0]), ''.join(p[1:])))
    return out


def fmt(segs):
    return ';'.join(f"{n},{k}" if k else str(n) for n, k in segs)


def main():
    out = {}
    for room, pl in PLANS.items():
        segs = parse(SOL[room]["solution"]["input"])
        out[room] = {}
        for idx, lo, hi in pl:
            cands = []
            for v in range(lo, hi + 1):
                s2 = list(segs)
                n, k = s2[idx]
                s2[idx] = (v, k)
                cands.append({"label": str(v), "input": fmt(s2)})
            res = tools.run(MAP, room, cands, target={"x": TARGET[room]})
            ok = sorted(int(r["label"]) for r in res)
            runs = []
            for v in ok:
                if runs and v == runs[-1][1] + 1:
                    runs[-1][1] = v
                else:
                    runs.append([v, v])
            out[room][f"seg{idx}({segs[idx][1]})"] = {"range": [lo, hi], "windows": runs}
            print(room, f"seg{idx}", segs[idx], runs)
    json.dump(out, open(os.path.join(os.path.dirname(HERE), "source", "tightness.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
