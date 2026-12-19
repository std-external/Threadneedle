using System;
using System.Collections.Generic;
using System.Reflection;
using Microsoft.Xna.Framework;
using Monocle;

namespace Celeste.Mod.ThreadProbe;

/// <summary>
/// Dev-only probe (never shipped with the mod): loads Threadneedle in a real Everest build,
/// then for each room parks the player on the room's spawn point and replays the exact
/// input sequence the simulator search found (solutions.json).  A room passes when the
/// real game carries the player through the right-hand door into the next room alive.
/// After the run it tours every room once more and parks on n01 for a screenshot.
/// </summary>
public sealed class ThreadProbeModule : EverestModule {
    private const string Tag = "ThreadProbe";
    private const string MapSid = "Threadneedle/Threadneedle";

    // Solutions from simulator search (src/solve.py -> source/solutions.json).  TAS lines: "frames,keys...".
    private static readonly (string room, string next, string input)[] Runs = {
        ("01-start", "02-turn", "22,R;1,R,D,X;1,R;1,R,J;12,R,J;136,R;1,R,X;3,R;12,R,J;150,R"),
        ("02-turn", "03-finish", "14,R;12,R,J;8,R;12,R,J;0,R;12,R,J;8,R;12,R,J;152,R;1,R,X;3,R;12,R,J;18,R;1,R,D,X;4,R;12,R,J;150,R"),
        ("03-finish", "DONE", "24,R;1,R,D,X;2,R;1,R,J;12,R,J;0,R;1,R,D,X;8,R;1,R,J;12,R,J;96,R;1,R,D,X;0,R;1,R,J;12,R,J;0,R;1,R,D,X;8,R;1,R,J;12,R,J;150,R"),
    };

    private enum Phase { Boot, WaitLevel, Park, WaitPark, Play, WaitPlay, Tour, TourWait, Done }

    private Phase phase = Phase.Boot;
    private int phaseFrames;
    private int runIndex;
    private int tourIndex;
    private bool installed;
    private bool rightHeld, leftHeld, upHeld, downHeld, jumpHeld, jumpPressed, dashPressed;
    private string lastSceneName = "";
    private readonly List<string> rooms = new();
    private readonly bool[] held = new bool[6];
    private int[] frames = Array.Empty<int>();
    private bool[][] keys = Array.Empty<bool[]>();
    private int inputFrame;
    private int playStartFrame;
    private string playRoom = "";
    private bool exhausted = false;
    private bool tourSeen = false;

    private readonly Dictionary<VirtualButton, List<VirtualButton.Node>> originalNodes = new();

    public override void Load() {
        On.Monocle.MInput.Update += MInputUpdate;
        Logger.Info(Tag, $"probe loaded; sid={MapSid}");
    }

    public override void Unload() {
        On.Monocle.MInput.Update -= MInputUpdate;
        RestoreNodes();
    }

    private void EnsureInstalled() {
        if (installed || Input.Jump == null) return;
        installed = true;
        ReplaceNodes(Input.Jump, () => jumpHeld || jumpPressed, () => jumpPressed, () => false);
        ReplaceNodes(Input.Dash, () => dashPressed, () => dashPressed, () => false);
        ReplaceNodes(Input.Grab, () => false, () => false, () => false);
    }

    private void ReplaceNodes(VirtualButton button, Func<bool> check, Func<bool> pressed, Func<bool> released) {
        originalNodes[button] = new List<VirtualButton.Node>(button.Nodes);
        button.Nodes.Clear();
        button.Nodes.Add(new ScriptedNode(check, pressed, released));
    }

    private void RestoreNodes() {
        foreach (KeyValuePair<VirtualButton, List<VirtualButton.Node>> kv in originalNodes) {
            kv.Key.Nodes.Clear();
            kv.Key.Nodes.AddRange(kv.Value);
        }
        originalNodes.Clear();
    }

    private static readonly PropertyInfo AimValueProperty =
        typeof(VirtualJoystick).GetProperty(nameof(VirtualJoystick.Value), BindingFlags.Instance | BindingFlags.Public)!;

    private void MInputUpdate(On.Monocle.MInput.orig_Update orig) {
        EnsureInstalled();
        Drive();
        orig();
        Input.MoveX.Value = rightHeld ? 1 : leftHeld ? -1 : 0;
        Input.MoveY.Value = upHeld ? -1 : downHeld ? 1 : 0;
        AimValueProperty.SetValue(Input.Aim, new Vector2(rightHeld ? 1 : leftHeld ? -1 : 0, upHeld ? -1 : downHeld ? 1 : 0));
    }

    private static string RoomOf(Level lv) => lv.Session.Level ?? "?";

    private static void ParseInput(string s, out int[] frames, out bool[][] keys) {
        var fl = new List<int>();
        var kl = new List<bool[]>();
        foreach (string chunk in s.Split(';')) {
            string[] parts = chunk.Split(',');
            int n = int.Parse(parts[0]);
            // bit order: 0 R, 1 L, 2 U, 3 D, 4 J, 5 X
            bool[] k = new bool[6];
            for (int i = 1; i < parts.Length; i++) {
                switch (parts[i]) {
                    case "R": k[0] = true; break;
                    case "L": k[1] = true; break;
                    case "U": k[2] = true; break;
                    case "D": k[3] = true; break;
                    case "J": case "K": k[4] = true; break;
                    case "X": case "C": k[5] = true; break;
                }
            }
            for (int i = 0; i < n; i++) { fl.Add(i + 1); kl.Add(k); }
        }
        frames = fl.ToArray();
        keys = kl.ToArray();
    }

    private void ClearInputs() {
        rightHeld = leftHeld = upHeld = downHeld = jumpHeld = jumpPressed = dashPressed = false;
        for (int i = 0; i < held.Length; i++) held[i] = false;
    }

    private void Drive() {
        phaseFrames++;
        switch (phase) {
            case Phase.Boot: {
                string sceneName = Engine.Scene?.GetType().Name ?? "null";
                if (sceneName != lastSceneName) {
                    Logger.Info(Tag, $"boot: scene -> {sceneName} (frame {Engine.FrameCounter})");
                    lastSceneName = sceneName;
                    phaseFrames = 0;
                }
                if (Engine.Scene is Overworld && phaseFrames > 60) {
                    if (SaveData.Instance == null) SaveData.InitializeDebugMode(loadExisting: false);
                    SaveData.Instance.Assists.Invincible = true;
                    AreaData? area = AreaData.Get(MapSid);
                    if (area == null) {
                        Logger.Error(Tag, $"area not found: {MapSid}");
                        phase = Phase.Done;
                        break;
                    }
                    Logger.Info(Tag, $"area found: id={area.ID} sid={area.SID} title={Dialog.Clean(area.Name)} levelset={Dialog.CleanLevelSet(area.LevelSet)}");
                    Session session = new(new AreaKey(area.ID));
                    Engine.Scene = new LevelLoader(session) { PlayerIntroTypeOverride = Player.IntroTypes.None };
                    phase = Phase.WaitLevel;
                    phaseFrames = 0;
                } else if (phaseFrames > 7200) {
                    Logger.Error(Tag, $"timeout waiting for overworld; scene={sceneName}");
                    phase = Phase.Done;
                }
                break;
            }
            case Phase.WaitLevel:
                if (Engine.Scene is Level lv && lv.Tracker.GetEntity<Player>() is Player p && !lv.Transitioning && phaseFrames > 20) {
                    Logger.Info(Tag, $"level ready after {phaseFrames}f; room={RoomOf(lv)} player=({p.Position.X:0.#},{p.Position.Y:0.#}) entities={lv.Entities.Count}");
                    foreach (LevelData ld in lv.Session.MapData.Levels) rooms.Add(ld.Name);
                    Logger.Info(Tag, $"map has {rooms.Count} rooms: {string.Join(",", rooms)}");
                    runIndex = 0;
                    phase = Environment.GetEnvironmentVariable("THREADPROBE_QUICK") == "1" ? Phase.Tour : Phase.Park;
                    phaseFrames = 0;
                } else if (phaseFrames > 1800) {
                    Logger.Error(Tag, $"timeout waiting for level; scene={Engine.Scene?.GetType().Name} frames={phaseFrames}");
                    phase = Phase.Done;
                }
                break;
            case Phase.Park: {
                if (runIndex >= Runs.Length) {
                    ClearInputs();
                    if (!tourSeen) { tourSeen = true; Logger.Info(Tag, "RUNS FINISHED"); }
                    tourIndex = 0;
                    if (Engine.Scene is Level lt) { lt.Session.Strawberries.Clear(); lt.Session.DoNotLoad.Clear(); }
                    phase = Phase.Tour;
                    phaseFrames = 0;
                    break;
                }
                if (Engine.Scene is Level l1 && l1.Tracker.GetEntity<Player>() is Player p1) {
                    (string room, string _, string input) = Runs[runIndex];
                    LevelData? ld = l1.Session.MapData.Get(room);
                    if (ld == null || ld.Spawns.Count == 0) {
                        Logger.Error(Tag, $"RUN {room}: missing LevelData/spawn");
                        runIndex++;
                        break;
                    }
                    Vector2 sp = ld.Spawns[0];
                    Logger.Info(Tag, $"RUN {room}: parking at spawn ({sp.X:0.#},{sp.Y:0.#}), map data says {ld.Spawns.Count} spawn(s)");
                    l1.Session.Level = room;
                    l1.Session.RespawnPoint = sp;
                    l1.UnloadLevel();
                    l1.LoadLevel(Player.IntroTypes.Respawn);
                    ParseInput(input, out frames, out keys);
                    playRoom = room;
                    inputFrame = 0;
                    phase = Phase.WaitPark;
                    phaseFrames = 0;
                }
                break;
            }
            case Phase.WaitPark: {
                Level? l2 = Engine.Scene as Level;
                Player? p2 = l2?.Tracker.GetEntity<Player>();
                if (l2 != null && p2 != null && !l2.Transitioning && RoomOf(l2) == playRoom
                    && p2.StateMachine.State == 0 && p2.OnGround() && phaseFrames > 30) {
                    for (int i = 0; i < held.Length; i++) held[i] = false;
                    Logger.Info(Tag, $"RUN {playRoom}: settled, player=({p2.Position.X:0.##},{p2.Position.Y:0.##}) facing={p2.Facing} dashes={p2.Dashes} stamina={p2.Stamina:0.#}");
                    phase = Phase.Play;
                    phaseFrames = 0;
                    playStartFrame = 0;
                } else if (phaseFrames > 600) {
                    Logger.Error(Tag, $"RUN {playRoom}: never settled (scene={Engine.Scene?.GetType().Name} state={p2?.StateMachine.State} onGround={p2?.OnGround()})");
                    runIndex++;
                    phase = Phase.Park;
                    phaseFrames = 0;
                }
                break;
            }
            case Phase.Play: {
                Level? l3 = Engine.Scene as Level;
                Player? p3 = l3?.Tracker.GetEntity<Player>();
                if (l3 == null || p3 == null) break;
                if (RoomOf(l3) != playRoom) {
                    string nxt = Runs[runIndex].next;
                    bool ok = (nxt == "DONE" && RoomOf(l3) == "n06") || RoomOf(l3) == nxt;
                    Logger.Info(Tag, $"RUN {playRoom}: {(ok ? "PLAY OK" : "PLAY WRONG ROOM")} room {playRoom} -> {RoomOf(l3)} after {playStartFrame} input frames, player=({p3.Position.X:0.##},{p3.Position.Y:0.##})");
                    ClearInputs();
                    runIndex++;
                    phase = Phase.WaitPlay;
                    phaseFrames = 0;
                    break;
                }
                if (p3.Dead) {
                    Logger.Error(Tag, $"RUN {playRoom}: DIED at input frame {playStartFrame}, player=({p3.Position.X:0.##},{p3.Position.Y:0.##})");
                    ClearInputs();
                    runIndex++;
                    phase = Phase.WaitPlay;
                    phaseFrames = 0;
                    break;
                }
                if (inputFrame >= frames.Length) {
                    if (Runs[runIndex].next == "DONE" && p3.Position.X > l3.Bounds.Right - 16f) {
                        Logger.Info(Tag, $"RUN {playRoom}: PLAY OK (finale) reached the right wall alive at frame {playStartFrame}, player=({p3.Position.X:0.##},{p3.Position.Y:0.##})");
                        ClearInputs();
                        runIndex++;
                        phase = Phase.WaitPlay;
                        phaseFrames = 0;
                        break;
                    }
                    if (!exhausted) {
                        exhausted = true;
                        foreach (Follower f in p3.Leader.Followers)
                            if (f.Entity is Strawberry sb) Logger.Info(Tag, $"RUN {playRoom}: berry carried to ({sb.Position.X:0.#},{sb.Position.Y:0.#})");
                        Logger.Info(Tag, $"RUN {playRoom}: total berries followed = {p3.Leader.Followers.Count}");
                        bool can = l3.Session.MapData.CanTransitionTo(l3, p3.Center + Vector2.UnitX * 8f);
                        Logger.Info(Tag, $"RUN {playRoom}: input exhausted at frame {playStartFrame}, holding monitor: room={RoomOf(l3)} player=({p3.Position.X:0.##},{p3.Position.Y:0.##}) bounds={l3.Bounds} state={p3.StateMachine.State} transitioning={l3.Transitioning} canRight={can}");
                        ClearInputs();
                    }
                    if (phaseFrames > 90) {
                        Logger.Error(Tag, $"RUN {playRoom}: FAILED no room change after exhaust, player=({p3.Position.X:0.##},{p3.Position.Y:0.##}) room={RoomOf(l3)}");
                        ClearInputs();
                        runIndex++;
                        phase = Phase.WaitPlay;
                        phaseFrames = 0;
                    }
                    break;
                }
                bool[] k = keys[inputFrame];
                // edge detection so J/X only fire on the first frame of a run
                jumpPressed = k[4] && !held[4];
                dashPressed = k[5] && !held[5];
                jumpHeld = k[4];
                rightHeld = k[0];
                leftHeld = k[1];
                upHeld = k[2];
                downHeld = k[3];
                for (int i = 0; i < 6; i++) held[i] = k[i];
                inputFrame++;
                playStartFrame = inputFrame;
                if (inputFrame == 1) {
                    Logger.Info(Tag, $"RUN {playRoom}: input replay starts ({frames.Length} frames)");
                    exhausted = false;
                }
                break;
            }
            case Phase.WaitPlay:
                ClearInputs();
                if (phaseFrames > 110) {
                    phase = Phase.Park;
                    phaseFrames = 0;
                }
                break;
            case Phase.Tour: {
                if (Engine.Scene is Level lv5 && lv5.Tracker.GetEntity<Player>() is Player p5) {
                    if (tourIndex >= rooms.Count) {
                        Logger.Info(Tag, "THREAD PROBE DONE all rooms loaded");
                        // leave n01 on screen for the screenshot
                        if (lv5.Session.Level != "01-start") {
                            LevelData? ld0 = lv5.Session.MapData.Get("01-start");
                            if (ld0 != null) {
                                lv5.Session.Level = "n01";
                                lv5.Session.RespawnPoint = ld0.Spawns[0];
                                lv5.UnloadLevel();
                                lv5.LoadLevel(Player.IntroTypes.Respawn);
                            }
                        }
                        phase = Phase.Done;
                        break;
                    }
                    string rn = rooms[tourIndex];
                    LevelData? ld = lv5.Session.MapData.Get(rn);
                    if (ld == null) {
                        Logger.Error(Tag, $"TOUR {rn}: no LevelData");
                        tourIndex++;
                        break;
                    }
                    Vector2 sp = ld.Spawns.Count > 0 ? ld.Spawns[0] : new Vector2(ld.Bounds.Center.X, ld.Bounds.Bottom - 40f);
                    lv5.Session.Level = rn;
                    lv5.Session.RespawnPoint = sp;
                    lv5.Session.Strawberries.Clear();
                    lv5.Session.DoNotLoad.Clear();
                    lv5.UnloadLevel();
                    lv5.LoadLevel(Player.IntroTypes.Respawn);
                    var names = new List<string>();
                    int nsb = 0;
                    foreach (Entity e in lv5.Entities) {
                        string tn = e.GetType().Name;
                        if (tn == "Strawberry") { nsb++; names.Add($"{tn}@({e.Position.X:0.#},{e.Position.Y:0.#})"); }
                    }
                    Logger.Info(Tag, $"TOUR SHOW room={rn} berries_in_room={nsb} {string.Join(" ", names)}");
                    phase = Phase.TourWait;
                    phaseFrames = 0;
                }
                break;
            }
            case Phase.TourWait:
                if (phaseFrames >= 260) {
                    if (Engine.Scene is Level lv6) {
                        Logger.Info(Tag, $"TOUR room={RoomOf(lv6)} loaded ok: entities={lv6.Entities.Count} bounds={lv6.Bounds.X},{lv6.Bounds.Y},{lv6.Bounds.Width},{lv6.Bounds.Height} player={lv6.Tracker.GetEntity<Player>()?.Position}");
                    } else {
                        Logger.Error(Tag, $"TOUR: scene became {Engine.Scene?.GetType().Name}");
                    }
                    tourIndex++;
                    phase = Phase.Tour;
                    phaseFrames = 0;
                }
                break;
            case Phase.Done:
                break;
        }
    }

    private sealed class ScriptedNode(Func<bool> check, Func<bool> pressed, Func<bool> released) : VirtualButton.Node {
        public override bool Bufferable { get; set; } = true;
        public override bool Check => check();
        public override bool Pressed => pressed();
        public override bool Released => released();
    }
}
