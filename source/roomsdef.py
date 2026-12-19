#!/usr/bin/env python3
"""Threadneedle / 穿针 room layouts (task #404).

40 wide x 23 tall tiles (320 x 184 px; in-game bounds 320 x 180).
Rows: 0-1 ceiling, 20-21 floor, 22 air (pits are holes through rows 20-22 so the
player drops out of the level bounds and dies, exactly like vanilla bottomless pits).
Side doors: rows 17-19 on cols 0 and 39.

Markers:  # solid   . air   ^ v < > spikes   b strawberry   o refill   O two-dash refill
          u one-use refill   S spring   g green booster   r red booster   * spinner
          c crumble platform   J jump-thru   t torch
"""
from ndgen import Canvas, Room

ROOMS = []


def room(name, x, **kw):
    r = Room(name, x, 0, **kw)
    ROOMS.append(r)
    return r


def new():
    return Canvas()


def frame(c):
    """Solid ceiling rows 0..1 and solid left/right walls (rows 0..21)."""
    c.h(0, 0, 39)
    c.h(1, 0, 39)
    c.v(0, 0, 21)
    c.v(39, 0, 21)


def floor(c, c0=0, c1=39, r=20):
    c.h(r, c0, c1)
    c.h(r + 1, c0, c1)


def pit(c, c0, c1):
    """Bottomless hole: rows 20..22 air through the bottom border."""
    for r in (20, 21, 22):
        c.h(r, c0, c1, ".")


def doors(c):
    """Side doors: rows 17..19 air at both border columns (neighbours match)."""
    for r in (17, 18, 19):
        c.put(r, 0, ".")
        c.put(r, 1, ".")
        c.put(r, 39, ".")
        c.put(r, 38, ".")


# ---------------------------------------------------------------- helpers
def half(chunks):
    """Each chunk is (grid_rows, doors_flags).  Join them horizontally: drop the inner
    walls (rows 2..19 of the right 2 cols of each chunk and the left 2 cols of the next)."""
    rows = []
    th = len(chunks[0][0])
    for r in range(th):
        line = ""
        for i, (g, _) in enumerate(chunks):
            seg = g[r]
            if i > 0:
                seg = seg[:0] + seg[0:2] + seg[2:]      # keep, will clear below
            line += seg
        rows.append(list(line))
    tw = len(rows[0])
    for i in range(1, len(chunks)):
        x0 = i * 40
        for r in range(2, 20):
            for c in (x0 - 2, x0 - 1, x0, x0 + 1):
                rows[r][c] = "."
    return ["".join(r) for r in rows]


# ================================================================ 01-起针（n01 + n02 两屏）
def build_s1():
    # left screen: 7-tile pit, berry above it
    a = new(); frame(a); floor(a, 0, 14); floor(a, 22, 39); pit(a, 15, 21); doors(a); a.put(18, 18, "b"); a.put(5, 17, "*")
    # right screen: 11-tile pit, high berry
    b = new(); frame(b); floor(b, 0, 9); floor(b, 21, 39); pit(b, 10, 20); doors(b); b.put(16, 13, "b"); b.put(16, 33, "*")
    grid = half([(a.rows(), True), (b.rows(), True)])
    room("01-start", 0, grid=grid, terrain="g", bg="0", music="music_reflection_secretroom",
         ambience="env_amb_05_interior_dark", dark=False, spawns=[(4, 20), (44, 20)])


# ================================================================ 02-回针（n03 + n04 两屏）
def build_s2():
    a = new(); frame(a); floor(a, 0, 6); floor(a, 28, 39); pit(a, 7, 27); doors(a)
    a.h(17, 9, 11, "c"); a.h(15, 14, 16, "c"); a.h(13, 19, 21, "c"); a.h(15, 24, 26, "c")
    a.put(10, 19, "b"); a.put(15, 34, "*")
    b = new(); frame(b); floor(b, 0, 9); floor(b, 21, 23); floor(b, 31, 39); pit(b, 10, 20); pit(b, 24, 30); doors(b)
    b.put(15, 26, "b"); b.put(16, 5, "*")
    grid = half([(a.rows(), True), (b.rows(), True)])
    room("02-turn", 640, grid=grid, terrain="g", bg="0", music="music_reflection_secretroom",
         ambience="env_amb_05_interior_dark", dark=False, spawns=[(3, 20), (43, 20)])


# ================================================================ 03-收针（n05 + n06 两屏）
def build_s3():
    a = new(); frame(a); floor(a, 0, 14); floor(a, 22, 25); floor(a, 33, 39); pit(a, 15, 21); pit(a, 26, 32); doors(a)
    a.put(18, 18, "b"); a.put(17, 29, "b"); a.put(16, 5, "*"); a.put(14, 36, "*")
    b = new(); frame(b); floor(b, 0, 13); floor(b, 21, 22); floor(b, 32, 39); pit(b, 14, 20); pit(b, 23, 31); doors(b)
    b.put(17, 18, "b"); b.put(18, 27, "b"); b.put(15, 5, "*"); b.put(14, 36, "*")
    grid = half([(a.rows(), True), (b.rows(), True)])
    room("03-finish", 1280, grid=grid, terrain="g", bg="0", music="music_reflection_secretroom",
         ambience="env_amb_05_interior_dark", dark=False, spawns=[(3, 20), (43, 20)])


def build_all():
    build_s1()
    build_s2()
    build_s3()
    return ROOMS
