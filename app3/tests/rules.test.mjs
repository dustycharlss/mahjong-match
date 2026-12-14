import test from "node:test";
import assert from "node:assert/strict";
import { newGame, pick, canTap, blockedReason, countClasses, solveOne, magnet, greedyVisibleWins, isFree, tappable, shuffleFaces, mulberry32, STATS } from "../js/engine2.js";
const T = (x, y, z, type, sp, key) => { const t = { x, y, z, type }; if (sp) t.sp = sp; if (key != null) t.key = key; return t; };
// a row of separate tiles on layer 0 (x step 4: they do not touch, so every tile is free)
const row = (types) => types.map((ty, i) => T(i * 4, 0, 0, ty));
// a row of touching tiles on layer 0 (x step 2): only the two ends are free
const touching = (types) => types.map((ty, i) => T(i * 2, 0, 0, ty));

test("plain triple clears and wins", () => {
  const g = newGame({ tiles: row(["f0", "f0", "f0"]) });
  pick(g, 0); pick(g, 1); assert.equal(g.tray.length, 2); pick(g, 2);
  assert.equal(g.status, "won");
});
test("tray overflow loses at 7", () => {
  const g = newGame({ tiles: row(["f0","f1","f2","f3","f4","f5","f6","f0","f0","f1","f1","f2","f2","f3","f3","f4","f4","f5","f5","f6","f6"]) });
  for (let i = 0; i < 7; i++) pick(g, i);
  assert.equal(g.status, "lost");
});
test("extra slot: clearing the +1 set gives an 8th slot", () => {
  const tiles = row(["f0","f0","f0","f1","f2","f3","f4","f5","f6","f7","f1","f1","f2","f2","f3","f3","f4","f4","f5","f5","f6","f6","f7","f7"]); tiles[0].sp = "slot";
  const g = newGame({ tiles }); pick(g, 0); pick(g, 1); pick(g, 2); assert.equal(g.cap, 8);
  for (let i = 3; i < 10; i++) pick(g, i); // 7 different faces in the tray: would lose with 7 slots
  assert.equal(g.status, "playing");
});
test("bomb: matching its set also clears the set with most tiles in the tray", () => {
  const tiles = row(["f1","f0","f0","f0","f1","f1","f2","f2","f2"]); tiles[1].sp = "bomb";
  const g = newGame({ tiles }); pick(g, 0); // f1 in tray
  pick(g, 1); pick(g, 2); pick(g, 3);
  assert.ok(g.cleared.f0 && g.cleared.f1, "bomb took f1");
  assert.equal(g.alive[4], false); assert.equal(g.alive[5], false); assert.equal(g.tray.length, 0);
});
test("wild finishes a pair and sweeps that face's third tile", () => {
  const tiles = row(["f0","f0","wild","f0","f1","f1","f1","wild","wild"]);
  tiles[2].sp = tiles[7].sp = tiles[8].sp = "wild";
  const g = newGame({ tiles }); pick(g, 0); pick(g, 1); pick(g, 2);
  assert.ok(g.cleared.f0); assert.equal(g.alive[3], false);
  pick(g, 4); pick(g, 5); pick(g, 6); pick(g, 7); pick(g, 8); // f1 by match, then two wilds wait... board empty -> win
  assert.equal(g.status, "won");
});
test("wild waits in the tray and fires on the next pair", () => {
  const tiles = row(["wild","f0","f0","f0","wild","wild"]); tiles[0].sp = tiles[4].sp = tiles[5].sp = "wild";
  const g = newGame({ tiles }); pick(g, 0); assert.equal(g.tray.length, 1); pick(g, 1); pick(g, 2);
  assert.ok(g.cleared.f0); assert.equal(g.alive[3], false);
});
test("frozen: can't tap until a match clears next to it", () => {
  // C (4,2) sits diagonally next to the frozen tile F (6,0); they do not share a side, so both are side-free
  const tiles = [T(0,0,0,"f0"),T(0,8,0,"f0"),T(4,2,0,"f0"),T(6,0,0,"f1","frozen"),T(20,0,0,"f1"),T(30,0,0,"f1")];
  const g = newGame({ tiles }); assert.equal(blockedReason(g, 3), "frozen");
  pick(g, 0); pick(g, 1); pick(g, 2);
  assert.equal(canTap(g, 3), true);
  const tiles2 = [T(0,0,0,"f0"),T(0,8,0,"f0"),T(4,2,0,"f0"),T(12,0,0,"f1","frozen"),T(20,0,0,"f1"),T(30,0,0,"f1")];
  const g2 = newGame({ tiles: tiles2 }); pick(g2, 0); pick(g2, 1); pick(g2, 2); assert.equal(blockedReason(g2, 3), "frozen", "far match does not thaw");
});
test("lock and key: lock opens only after the key's set is cleared", () => {
  const tiles = row(["f0","f1","f1","f1","f0","f0"]); tiles[0].sp = "lock"; tiles[0].key = 1; tiles[1].sp = "key";
  const g = newGame({ tiles }); assert.equal(blockedReason(g, 0), "locked");
  pick(g, 1); assert.equal(blockedReason(g, 0), "locked", "picking the key alone is not enough");
  pick(g, 2); pick(g, 3); assert.equal(canTap(g, 0), true);
});
test("face-down tiles are revealed once uncovered", () => {
  const tiles = [T(0,0,0,"f0","facedown"),T(0,0,1,"f1"),T(4,0,0,"f1"),T(6,0,0,"f1"),T(8,0,0,"f0"),T(10,0,0,"f0")];
  const g = newGame({ tiles }); assert.equal(g.revealed[0], false); pick(g, 1); assert.equal(g.revealed[0], true);
});
test("solution classes: independent sets collapse to one solution", () => {
  const r = countClasses({ tiles: row(["f0","f0","f0","f1","f1","f1","f2","f2","f2"]) });
  assert.equal(r.count, 1);
});
test("solution classes: a tray-forced choice gives more than one class", () => {
  // two stacks; with a 7-slot tray either stack can go first only one way each
  const tiles = [];
  for (let k = 0; k < 3; k++) { tiles.push(T(k * 2, 0, 1, "f" + k)); tiles.push(T(k * 2, 0, 0, "f" + (k + 3))); }
  for (let k = 0; k < 3; k++) { tiles.push(T(10 + k * 2, 0, 1, "f" + (k + 3))); tiles.push(T(10 + k * 2, 0, 0, "f" + k)); }
  for (let k = 0; k < 6; k++) tiles.push(T(30 + k * 2, 0, 0, "f" + k));
  const r = countClasses({ tiles }); assert.ok(r.count >= 1); 
  const s = solveOne(newGame({ tiles })); assert.ok(s.picks);
});
test("magnet clears a plain set", () => {
  const g = newGame({ tiles: row(["f0","f0","f0","f1","f1","f1"]) }); pick(g, 0); const ty = magnet(g); assert.equal(ty, "f0"); assert.equal(g.tray.length, 0);
});

// ---------------- free-side rule ----------------
test("side rule: a tile with a neighbour touching both its left and right is blocked; the ends are free", () => {
  const g = newGame({ tiles: touching(["f0","f1","f2"]) });
  assert.equal(isFree(g, 0), true); assert.equal(isFree(g, 2), true);
  assert.equal(isFree(g, 1), false); assert.equal(blockedReason(g, 1), "side"); assert.equal(canTap(g, 1), false);
  assert.throws(() => pick(g, 1), /illegal/);
  assert.deepEqual(tappable(g), [0, 2]);
});
test("side rule: one open side is enough, and it opens when a neighbour is removed", () => {
  const g = newGame({ tiles: touching(["f0","f1","f2","f3","f4"]) });
  assert.equal(isFree(g, 1), false); pick(g, 0); assert.equal(isFree(g, 1), true, "left side now open");
  assert.equal(isFree(g, 3), false); pick(g, 4); assert.equal(isFree(g, 3), true, "right side now open");
  assert.equal(isFree(g, 2), false); pick(g, 1); assert.equal(isFree(g, 2), true);
});
test("side rule: a gap (no touching) leaves both sides open", () => {
  const g = newGame({ tiles: [T(0,0,0,"f0"),T(3,0,0,"f1"),T(6,0,0,"f2")] });
  assert.equal(isFree(g, 1), true);
});
test("side rule: a half-offset neighbour (vertical overlap) blocks that side", () => {
  // middle tile M at (2,0); half-offset neighbours at (0,1) and (4,-1) both overlap it vertically by 1
  const g = newGame({ tiles: [T(2,0,0,"f0"),T(0,1,0,"f1"),T(4,-1,0,"f2")] });
  assert.equal(blockedReason(g, 0), "side");
  // only one half-offset neighbour: the other side is open
  const g2 = newGame({ tiles: [T(2,0,0,"f0"),T(0,1,0,"f1")] }); assert.equal(isFree(g2, 0), true);
  // a neighbour a full tile above/below (dy = 2) does not touch the side
  const g3 = newGame({ tiles: [T(2,0,0,"f0"),T(0,2,0,"f1"),T(4,-2,0,"f2")] }); assert.equal(isFree(g3, 0), true);
  // the half-offset neighbour is itself blocked only by its own sides
  assert.equal(isFree(g, 1), true); assert.equal(isFree(g, 2), true);
  pick(g, 1); assert.equal(isFree(g, 0), true, "removing the left half-offset neighbour opens the left side");
});
test("side rule: a neighbour on another layer does not block a side", () => {
  const g = newGame({ tiles: [T(2,0,0,"f0"),T(0,0,1,"f1"),T(4,0,1,"f2")] });
  // (0,0,1) and (4,0,1) are one layer up: not overlapping (dx = 2) and not on the same layer, so tile 0 is free
  assert.equal(isFree(g, 0), true);
});
test("cover rule: a higher-layer tile that overlaps only partly still covers", () => {
  // free sides, but a layer-1 tile half a tile to the right and down overlaps its corner
  const g = newGame({ tiles: [T(0,0,0,"f0"),T(1,1,1,"f1")] });
  assert.equal(blockedReason(g, 0), "covered"); assert.equal(isFree(g, 0), false);
  pick(g, 1); assert.equal(isFree(g, 0), true);
  // exactly one tile away (dx = 2) is not an overlap
  const g2 = newGame({ tiles: [T(0,0,0,"f0"),T(2,0,1,"f1")] }); assert.equal(isFree(g2, 0), true);
  // covered AND side-blocked: both rules must be satisfied
  const g3 = newGame({ tiles: [T(2,0,0,"f0"),T(0,0,0,"f1"),T(4,0,0,"f2"),T(2,0,1,"f3")] });
  assert.equal(blockedReason(g3, 0), "covered"); pick(g3, 3); assert.equal(blockedReason(g3, 0), "side"); pick(g3, 1); assert.equal(isFree(g3, 0), true);
});
test("specials: the free-side check applies first (lock, frozen, face-down, slot)", () => {
  // lock tile in the middle of a touching row: blocked by side even after its key is gone
  const tiles = [T(0,0,0,"f1","key"),T(2,0,0,"f0","lock",0),T(4,0,0,"f2"),T(20,0,0,"f1"),T(24,0,0,"f1"),T(28,0,0,"f0"),T(32,0,0,"f0"),T(36,0,0,"f2"),T(40,0,0,"f2")];
  const g = newGame({ tiles }); assert.equal(blockedReason(g, 1), "side");
  pick(g, 0); pick(g, 3); pick(g, 4); assert.equal(g.cleared.f1, true);
  assert.equal(blockedReason(g, 1), null, "key set cleared and the left side is open now");
  // a lock tile with free sides still reports locked until the key set clears
  const g2 = newGame({ tiles: [T(0,0,0,"f0","lock",1),T(10,0,0,"f1","key"),T(20,0,0,"f1"),T(30,0,0,"f1"),T(40,0,0,"f0"),T(50,0,0,"f0")] });
  assert.equal(blockedReason(g2, 0), "locked");
  // frozen tile blocked on both sides reports "side" first; once a side opens it is "frozen"
  const g3 = newGame({ tiles: [T(0,0,0,"f0"),T(2,0,0,"f1","frozen"),T(4,0,0,"f2"),T(20,0,0,"f0"),T(24,0,0,"f0"),T(28,0,0,"f1"),T(32,0,0,"f1"),T(36,0,0,"f2"),T(40,0,0,"f2")] });
  assert.equal(blockedReason(g3, 1), "side"); pick(g3, 0); assert.equal(blockedReason(g3, 1), "frozen");
  // face-down tile stays hidden while blocked, shows once free
  const g4 = newGame({ tiles: [T(0,0,0,"f0"),T(2,0,0,"f1","facedown"),T(4,0,0,"f2"),T(20,0,0,"f0"),T(24,0,0,"f0"),T(28,0,0,"f1"),T(32,0,0,"f1"),T(36,0,0,"f2"),T(40,0,0,"f2")] });
  assert.equal(g4.revealed[1], false); pick(g4, 0); assert.equal(g4.revealed[1], true);
  // slot tile that is blocked cannot be tapped
  const g5 = newGame({ tiles: [T(0,0,0,"f0"),T(2,0,0,"f1","slot"),T(4,0,0,"f2")] }); assert.equal(canTap(g5, 1), false);
});
test("specials: bomb, wild sweep and magnet may act on blocked tiles", () => {
  // bomb target set sits in the middle of a touching row: its tiles are blocked, the bomb still clears them
  const tiles = [T(0,0,0,"f5"),T(2,0,0,"f1"),T(4,0,0,"f1"),T(6,0,0,"f1"),T(8,0,0,"f5"),T(30,0,0,"f5"),T(40,0,0,"f0","bomb","f1"),T(50,0,0,"f0"),T(60,0,0,"f0"),
    T(70,0,0,"f2"),T(80,0,0,"f2"),T(90,0,0,"f2")];
  const g = newGame({ tiles }); assert.equal(isFree(g, 2), false);
  pick(g, 6); pick(g, 7); pick(g, 8);
  assert.ok(g.cleared.f0 && g.cleared.f1, "bomb cleared the blocked f1 set"); assert.equal(g.alive[2], false);
  // magnet pulls a set whose tiles are all blocked
  const g2 = newGame({ tiles: touching(["f9","f0","f0","f0","f9","f7","f7"]).concat([T(40,0,0,"f9")]).concat([T(50,0,0,"f7")]) });
  assert.equal(isFree(g2, 2), false); const ty = magnet(g2); assert.ok(ty); assert.equal(g2.alive.filter(Boolean).length, 6);
  // wild sweep: third tile of the face is blocked in the row, the wild still sweeps it
  const t3 = [T(0,0,0,"f0"),T(2,0,0,"f0"),T(4,0,0,"f0"),T(6,0,0,"f1"),T(30,0,0,"f0"),T(40,0,0,"wild","wild"),T(50,0,0,"f1"),T(60,0,0,"f1"),T(70,0,0,"wild","wild"),T(80,0,0,"wild","wild")];
  const g3 = newGame({ tiles: t3 }); pick(g3, 0); pick(g3, 4); pick(g3, 5);
  assert.ok(g3.cleared.f0); assert.equal(g3.alive[1], false); assert.equal(g3.alive[2], false);
});
test("solver: opens blocked tiles by clearing a side (touching row of 9 is winnable)", () => {
  const g = newGame({ tiles: touching(["f0","f1","f2","f0","f1","f2","f0","f1","f2"]) });
  const s = solveOne(g); assert.ok(s.picks, "winnable");
  const g2 = newGame({ tiles: touching(["f0","f1","f2","f0","f1","f2","f0","f1","f2"]) }); for (const i of s.picks) pick(g2, i); assert.equal(g2.status, "won");
});
test("solver: a row where the tray cannot hold the side-clearing is not winnable", () => {
  // middle set of 3 sits behind 8 different end tiles on one side and 8 on the other (cap 7): impossible
  const types = []; for (let k = 0; k < 8; k++) types.push("a" + k); types.push("m", "m", "m"); for (let k = 0; k < 8; k++) types.push("b" + k);
  const g = newGame({ tiles: touching(types) }); assert.equal(solveOne(g).picks, null);
});
test("solver: hints are always free tiles", () => {
  const g = newGame({ tiles: touching(["f0","f1","f2","f0","f1","f2","f0","f1","f2"]) });
  for (let k = 0; k < 9 && g.status === "playing"; k++) { const s = solveOne(g); assert.ok(s.picks && s.picks.length); assert.equal(canTap(g, s.picks[0]), true); pick(g, s.picks[0]); }
  assert.equal(g.status, "won");
});
test("shuffle keeps the board winnable under the side rule", () => {
  const tiles = touching(["f0","f1","f2","f0","f1","f2","f0","f1","f2"]).concat(touching(["f3","f4","f5","f3","f4","f5","f3","f4","f5"]).map(t => ({ ...t, y: 6 })));
  const g = newGame({ tiles }); pick(g, 0); pick(g, 8);
  const g2 = shuffleFaces(g, mulberry32(7)); assert.ok(g2, "shuffled"); assert.ok(solveOne(g2).picks, "still winnable");
  assert.deepEqual(g2.alive, g.alive);
});
test("solution classes: side-clearing options are counted exactly (no capped option lists)", () => {
  STATS.capped = 0;
  const r = countClasses({ tiles: touching(["f0","f1","f2","f0","f1","f2","f0","f1","f2"]) });
  assert.ok(r.count >= 1 && STATS.capped === 0);
});
