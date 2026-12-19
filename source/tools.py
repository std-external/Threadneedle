#!/usr/bin/env python3
"""Helper: run candidate input strings through the TS harness (batch)."""
import json
import os
import subprocess

HARNESS = "/var/cache/orange-tmp/t404-exp/harness.mts"
CG = "/var/cache/orange-tmp/cng-master/tools/gym-cli/bin/celeste-gym.mjs"
CWD = "/var/cache/orange-tmp/cng-master"


def run(mapbin, room, candidates, target=None, start=None, verbose=False):
    job = {"map": mapbin, "room": room, "candidates": candidates, "verbose": verbose}
    if target:
        job["target"] = target
    if start:
        job["start"] = start
    path = "/var/cache/orange-tmp/t404-exp/job.json"
    with open(path, "w") as f:
        json.dump(job, f)
    r = subprocess.run(["node", CG, "run", HARNESS, path], capture_output=True, text=True, cwd=CWD)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:] + "\n" + r.stderr[-2000:])
    d = json.loads(r.stdout)
    return d["results"]


def sim(mapbin, room, inputs, start=None):
    """Run one input, return per-frame states list (dict simplified)."""
    job = {"map": mapbin, "room": room, "candidates": [{"label": "one", "input": inputs}], "verbose": True}
    if start:
        job["start"] = start
    path = "/var/cache/orange-tmp/t404-exp/job1.json"
    with open(path, "w") as f:
        json.dump(job, f)
    r = subprocess.run(["node", CG, "run", HARNESS, path], capture_output=True, text=True, cwd=CWD)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:] + "\n" + r.stderr[-2000:])
    return json.loads(r.stdout)


if __name__ == "__main__":
    print(run("/Users/microblock/orange/workspace/task404/out/Threadneedle/Maps/Threadneedle/Threadneedle.bin", "n01",
              [{"label": "x", "input": "1,R"}], verbose=True))
