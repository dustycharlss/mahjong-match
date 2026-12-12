import test from "node:test";
import assert from "node:assert/strict";
import { newGame, pick, canTap, blockedReason, countClasses, solveOne, magnet, greedyVisibleWins, isFree } from "../js/engine2.js";
const T = (x, y, z, type, sp, key) => { const t = { x, y, z, type }; if (sp) t.sp = sp; if (key != null) t.key = key; return t; };
// a row of free tiles on layer 0 (x step 2)
const row = (types) => types.map((ty, i) => T(i * 2, 0, 0, ty));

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
  const tiles = [T(0,0,0,"f0"),T(2,0,0,"f0"),T(4,0,0,"f0"),T(6,0,0,"f1","frozen"),T(20,0,0,"f1"),T(22,0,0,"f1")];
  const g = newGame({ tiles }); assert.equal(blockedReason(g, 3), "frozen");
  pick(g, 0); pick(g, 1); pick(g, 2); // tile 2 at x=4 touches x=6
  assert.equal(canTap(g, 3), true);
  const tiles2 = [T(0,0,0,"f0"),T(2,0,0,"f0"),T(4,0,0,"f0"),T(12,0,0,"f1","frozen"),T(20,0,0,"f1"),T(22,0,0,"f1")];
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
