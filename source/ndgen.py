#!/usr/bin/env python3
"""Threadneedle map generator (task #404): vanilla-only Everest mod from ASCII rooms."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import celeste_bin as cb  # noqa: E402
from celeste_bin import Element, Value, S, I, B  # noqa: E402

TILE = 8


class Canvas:
    """Full absolute grid (rows 0..th-1, cols 0..tw-1)."""

    def __init__(self, tw=40, th=23):
        self.tw, self.th = tw, th
        self.g = [["."] * tw for _ in range(th)]

    def fill(self, r0, r1, c0, c1, ch="#"):
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if 0 <= r < self.th and 0 <= c < self.tw:
                    self.g[r][c] = ch

    def h(self, r, c0, c1, ch="#"):
        self.fill(r, r, c0, c1, ch)

    def v(self, c, r0, r1, ch="#"):
        self.fill(r0, r1, c, c, ch)

    def put(self, r, c, ch):
        self.g[r][c] = ch

    def rows(self):
        return ["".join(r) for r in self.g]


class Room:
    def __init__(self, name, x, y, grid, terrain="3", bg="b", music="", ambience="",
                 dark=False, wind=None, spawns=(), extras=(), border=True):
        self.name = name
        self.x, self.y = x, y
        self.rows = [list(r) for r in grid]
        self.th = len(self.rows)
        self.tw = len(self.rows[0])
        self.terrain = terrain
        self.bg = bg
        self.music = music
        self.ambience = ambience
        self.dark = dark
        self.wind = wind
        self.spawns = list(spawns)
        self.extras = list(extras)


STRAWB_ORDER = [0]


def make_entity(name, attrs, nodes=()):
    el = Element(name)
    for k, v in attrs.items():
        el.attrs[k] = v
    for (nx, ny) in nodes:
        n = Element("node")
        n.attrs["x"] = I(int(round(nx)))
        n.attrs["y"] = I(int(round(ny)))
        el.children.append(n)
    return el


class Sink:
    def __init__(self):
        self.items = []
        self.next_id = 1

    def nid(self):
        i = self.next_id
        self.next_id += 1
        return i

    def add(self, name, x, y, **attrs):
        a = {"id": I(self.nid()), "x": I(int(round(x))), "y": I(int(round(y)))}
        for k, v in attrs.items():
            if isinstance(v, Value):
                a[k] = v
            elif isinstance(v, bool):
                a[k] = Value("bool", v)
            elif isinstance(v, int):
                a[k] = I(v)
            elif isinstance(v, float):
                a[k] = Value("float32", v)
            else:
                a[k] = S(str(v))
        self.items.append((name, a, ()))
        return a

    def add_raw(self, name, attrs, nodes=()):
        self.items.append((name, attrs, nodes))


def build_entities(room):
    sink = Sink()
    g = room.rows
    th, tw = room.th, room.tw
    used = [[False] * tw for _ in range(th)]

    # spikes: horizontal runs of ^ / v, and vertical runs of < / >
    for ty in range(th):
        tx = 0
        while tx < tw:
            c = g[ty][tx]
            if c in "^v":
                n = 0
                while tx + n < tw and g[ty][tx + n] == c:
                    used[ty][tx + n] = True
                    n += 1
                if c == "^":
                    sink.add("spikesUp", tx * 8, (ty + 1) * 8, width=I(n * 8), originX=I(0), originY=I(4), type="default")
                else:
                    sink.add("spikesDown", tx * 8, ty * 8, width=I(n * 8), originX=I(0), originY=I(4), type="default")
                tx += n
                continue
            tx += 1
    for tx in range(tw):
        ty = 0
        while ty < th:
            c = g[ty][tx]
            if c in "<>":
                n = 0
                while ty + n < th and g[ty + n][tx] == c:
                    used[ty + n][tx] = True
                    n += 1
                if c == "<":
                    sink.add("spikesLeft", (tx + 1) * 8, ty * 8, height=I(n * 8), originX=I(4), originY=I(0), type="default")
                else:
                    sink.add("spikesRight", tx * 8, ty * 8, height=I(n * 8), originX=I(4), originY=I(0), type="default")
                ty += n
                continue
            ty += 1

    # horizontal runs: crumble, jumpThru
    for ty in range(th):
        tx = 0
        while tx < tw:
            c = g[ty][tx]
            if c in "cJ":
                n = 0
                while tx + n < tw and g[ty][tx + n] == c:
                    used[ty][tx + n] = True
                    n += 1
                if c == "c":
                    sink.add("crumbleBlock", tx * 8, ty * 8, width=I(n * 8), originX=I(0), originY=I(0))
                else:
                    sink.add("jumpThru", tx * 8, ty * 8, width=I(n * 8), originX=I(0), originY=I(0),
                             texture="default", surfaceIndex=I(-1))
                tx += n
                continue
            tx += 1

    for ty in range(th):
        for tx in range(tw):
            if used[ty][tx]:
                continue
            c = g[ty][tx]
            cx, cy = tx * 8 + 4, ty * 8 + 4
            if c == "o":
                sink.add("refill", cx, cy, originX=I(4), originY=I(4), twoDash=False, oneUse=False)
            elif c == "O":
                sink.add("refill", cx, cy, originX=I(4), originY=I(4), twoDash=True, oneUse=False)
            elif c == "u":
                sink.add("refill", cx, cy, originX=I(4), originY=I(4), twoDash=False, oneUse=True)
            elif c == "S":
                sink.add("spring", cx, (ty + 1) * 8, originX=I(4), originY=I(8), playerCanUse=True)
            elif c == "g":
                sink.add("booster", cx, cy, originX=I(4), originY=I(4), red=False)
            elif c == "r":
                sink.add("booster", cx, cy, originX=I(4), originY=I(4), red=True)
            elif c == "b":
                sink.add("strawberry", cx, cy, originX=I(4), originY=I(4),
                         checkpointID=I(0), order=I(STRAWB_ORDER[0]), moon=False, winged=False)
                STRAWB_ORDER[0] += 1
            elif c == "*":
                sink.add("spinner", cx, cy, originX=I(8), originY=I(8), attachToSolid=False)
            elif c == "t":
                sink.add("torch", tx * 8 - 3, ty * 8 - 3, originX=I(3), originY=I(3), startLit=True)

    for ex in room.extras:
        kind = ex[0]
        if kind == "dream":
            _, tx, ty, w, h = ex
            sink.add("dreamBlock", tx * 8, ty * 8, width=I(w * 8), height=I(h * 8),
                     originX=I(0), originY=I(0), fastMoving=False, oneUse=False, below=False)
        elif kind == "falling":
            _, tx, ty, w, h = ex
            sink.add("fallingBlock", tx * 8, ty * 8, width=I(w * 8), height=I(h * 8),
                     originX=I(0), originY=I(0), tiletype=str(room.terrain), behind=False, climbFall=True)
        elif kind == "bounce":
            _, tx, ty, w, h = ex
            sink.add("bounceBlock", tx * 8, ty * 8, width=I(w * 8), height=I(h * 8),
                     originX=I(0), originY=I(0))
        elif kind == "dashblock":
            _, tx, ty, w, h = ex
            sink.add("dashBlock", tx * 8, ty * 8, width=I(w * 8), height=I(h * 8),
                     originX=I(0), originY=I(0), blendIn=False)

    for ty in range(th):
        for tx in range(tw):
            if g[ty][tx] not in ("#", "."):
                g[ty][tx] = "."
    return sink.items


def level_element(room):
    ents = build_entities(room)
    el = Element("level")
    el.attrs["x"] = I(room.x)
    el.attrs["y"] = I(room.y)
    el.attrs["name"] = S("lvl_" + room.name)
    el.attrs["width"] = I(room.tw * 8)
    el.attrs["height"] = I(room.th * 8)
    el.attrs["c"] = B(0)
    el.attrs["music"] = S(room.music or "")
    el.attrs["alt_music"] = S("")
    el.attrs["ambience"] = S(room.ambience or "")
    el.attrs["ambienceProgress"] = S("")
    el.attrs["musicProgress"] = S("")
    for k in ("musicLayer1", "musicLayer2", "musicLayer3", "musicLayer4"):
        el.attrs[k] = Value("bool", True)
    el.attrs["windPattern"] = S(room.wind or "None")
    el.attrs["dark"] = Value("bool", bool(room.dark))
    el.attrs["underwater"] = Value("bool", False)
    el.attrs["space"] = Value("bool", False)
    el.attrs["whisper"] = Value("bool", False)
    el.attrs["disableDownTransition"] = Value("bool", False)

    def layer(name, children=None, extra=None):
        e = Element(name)
        e.attrs["offsetX"] = B(0)
        e.attrs["offsetY"] = B(0)
        if extra:
            e.attrs.update(extra)
        if children:
            e.children.extend(children)
        return e

    ent_children = []
    for i, (scol, srow) in enumerate(room.spawns):
        e = Element("player")
        e.attrs["id"] = I(i)
        e.attrs["x"] = I(scol * 8 + 4)
        e.attrs["y"] = I(srow * 8)
        e.attrs["width"] = I(8)
        e.attrs["originX"] = I(4)
        e.attrs["originY"] = I(8)
        ent_children.append(e)
    for nm, a, nodes in ents:
        ent_children.append(make_entity(nm, a, nodes))

    el.children.append(layer("triggers"))
    el.children.append(layer("fgtiles", extra={"tileset": S("Scenery"), "exportMode": B(0)}))
    el.children.append(layer("fgdecals"))
    solids = "\n".join("".join(room.terrain if ch == "#" else "0" for ch in r) for r in room.rows)
    sol = Element("solids")
    sol.attrs["offsetX"] = B(0)
    sol.attrs["offsetY"] = B(0)
    sol.attrs["innerText"] = S(solids)
    el.children.append(sol)
    el.children.append(layer("entities", ent_children))
    el.children.append(layer("bgtiles", extra={"tileset": S("Scenery"), "exportMode": B(0)}))
    el.children.append(layer("bgdecals"))
    bgrows = "\n".join(room.bg * room.tw for _ in range(room.th))
    bg = Element("bg")
    bg.attrs["offsetX"] = B(0)
    bg.attrs["offsetY"] = B(0)
    bg.attrs["innerText"] = S(bgrows)
    el.children.append(bg)
    el.children.append(layer("objtiles", extra={"tileset": S("Scenery"), "exportMode": B(0)}))
    return el


def _par(tex, x=0, y=0, scrollx=None, scrolly=None, speedx=None, speedy=None, loopx=None, loopy=None,
         color=None, alpha=None, blend=None, flipx=None, flipy=None):
    p = Element("parallax")
    p.attrs["texture"] = S(tex)
    p.attrs["x"] = I(x)
    p.attrs["y"] = I(y)
    if scrollx is not None:
        p.attrs["scrollx"] = Value("float32", scrollx)
    if scrolly is not None:
        p.attrs["scrolly"] = Value("float32", scrolly)
    if speedx is not None:
        p.attrs["speedx"] = B(speedx)
    if speedy is not None:
        p.attrs["speedy"] = B(speedy)
    if loopx is not None:
        p.attrs["loopx"] = Value("bool", loopx)
    if loopy is not None:
        p.attrs["loopy"] = Value("bool", loopy)
    if color is not None:
        p.attrs["color"] = S(color)
    if alpha is not None:
        p.attrs["alpha"] = Value("float32", alpha)
    if blend is not None:
        p.attrs["blendmode"] = S(blend)
    if flipx:
        p.attrs["flipx"] = Value("bool", True)
    if flipy:
        p.attrs["flipy"] = Value("bool", True)
    return p


def style_element(style="reflection"):
    """Layered night backdrop modelled on Reflection (6-Reflection) Style, applied to every room."""
    st = Element("Style")
    bgs = Element("Backgrounds")
    fgs = Element("Foregrounds")
    # deep sky + stars + drifting light
    bgs.children.append(Element("stars"))
    bgs.children.append(_par("bgs/06/bg0", 0, 0, scrollx=0.02, scrolly=0.02, speedx=0))
    bgs.children.append(_par("bgs/06/bg1", 0, 0, scrollx=0.10, scrolly=0.10, speedx=0, alpha=0.8))
    bgs.children.append(_par("bgs/06/fx0", 0, 0, scrollx=0.3, scrolly=0.3, speedx=3, alpha=0.1, blend="additive"))
    bgs.children.append(_par("bgs/06/bg2", 0, 0, scrollx=0.2, scrolly=0.2, speedx=0))
    bgs.children.append(_par("bgs/06/fx0", 0, 10, scrollx=0.3, scrolly=0.3, speedx=6, alpha=0.15, blend="additive"))
    bgs.children.append(Element("northernlights"))
    bgs.children.append(Element("snowbg"))
    # foreground: drifting dust, vignette, dark swamp glow
    fgs.children.append(Element("godrays"))
    fgs.children.append(Element("snowfg"))
    fgs.children.append(_par("vignette", 0, 0, scrollx=0.0, scrolly=0.0, alpha=0.6))
    fgs.children.append(_par("darkswamp", 0, 0, scrollx=0.5, scrolly=0.5, speedx=8, speedy=4, loopx=True, loopy=True,
                             color="ffffff", alpha=0.5, blend="additive"))
    st.children.append(bgs)
    st.children.append(fgs)
    return st


def write_bin(path, package, rooms, style="reflection"):
    root = Element("Map")
    root.children.append(Element("Filler"))
    levels = Element("levels")
    for r in rooms:
        levels.children.append(level_element(r))
    root.children.append(levels)
    root.children.append(style_element(style))
    data = cb.encode_map(package, root)
    with open(path, "wb") as f:
        f.write(data)
    return data
