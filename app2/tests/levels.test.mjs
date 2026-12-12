import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { newGame, pick, countClasses, greedyVisibleWins } from "../js/engine2.js";
import { dailyLevel, TUTORIALS } from "../js/levelgen.js";
const data = JSON.parse(readFileSync(new URL("../levels.json", import.meta.url)));
const decode = (rec) => rec.tiles.map(a => { const t = { x: a[0], y: a[1], z: a[2], type: a[3] }; if (a[4]) t.sp = a[4]; if (a[5] != null) t.key = a[5]; return t; });
const RECOUNT = process.env.RECOUNT !== "0";

test("60 levels, 45-75 tiles in multiples of 3 on 2-4 layers, every face exactly 3 times", () => {
  assert.equal(data.levels.length, 60);
  for (const rec of data.levels) {
    const tiles = decode(rec);
    assert.ok(tiles.length >= 45 && tiles.length <= 75 && tiles.length % 3 === 0, "tiles L" + rec.n);
    const layers = new Set(tiles.map(t => t.z)).size; assert.ok(layers >= 2 && layers <= 4, "layers L" + rec.n);
    const c = {}; tiles.forEach(t => c[t.type] = (c[t.type] || 0) + 1); for (const v of Object.values(c)) assert.equal(v, 3);
  }
});
test("stored solution wins every level", () => {
  for (const rec of data.levels) { const g = newGame({ tiles: decode(rec) }); for (const i of rec.solution) pick(g, i); assert.equal(g.status, "won", "L" + rec.n); }
});
test("solutionCount is 1-3 and matches a fresh count", { timeout: 3600000 }, () => {
  const hist = {};
  for (const rec of data.levels) {
    assert.ok(rec.solutionCount >= 1 && rec.solutionCount <= 3, "L" + rec.n);
    hist[rec.solutionCount] = (hist[rec.solutionCount] || 0) + 1;
    if (RECOUNT) { const tiles = decode(rec); const lvl = tiles.some(t => t.type === "wild" || t.sp === "bomb") ? { tiles, wildPlain: true } : { tiles };
      const r = countClasses(lvl, { budget: 400000 }); assert.equal(r.count, rec.solutionCount, "recount L" + rec.n); }
  }
  console.log("solutionCount distribution", JSON.stringify(hist), RECOUNT ? "(all recounted)" : "(stored)");
});
test("each special first appears in its own tutorial level", () => {
  const first = {};
  for (const rec of data.levels) for (const a of rec.tiles) { const sp = a[4] === "key" ? "lock" : a[4]; if (sp && !(sp in first)) first[sp] = rec.n; }
  for (const [lv, t] of Object.entries(TUTORIALS)) if (!["basics", "boosters"].includes(t)) assert.equal(first[t], +lv, t);
  const tutLevels = data.levels.filter(r => r.tut && !["basics", "boosters"].includes(r.tut));
  for (const r of tutLevels) { const sps = new Set(r.tiles.map(a => a[4] === "key" ? "lock" : a[4]).filter(Boolean)); assert.deepEqual([...sps], [r.tut], "tutorial L" + r.n + " teaches only " + r.tut); }
});
test("face-down levels are fair: a player who only sees revealed faces can win", () => {
  for (const rec of data.levels) { const tiles = decode(rec); if (tiles.some(t => t.sp === "facedown")) assert.ok(greedyVisibleWins({ tiles }), "L" + rec.n); }
});
test("daily puzzle: same date gives the same puzzle, and it is winnable", () => {
  for (let d = 0; d < 20; d++) { const date = 20261201 + d; const a = dailyLevel(date), b = dailyLevel(date);
    assert.deepEqual(a.tiles, b.tiles); assert.ok(a.solution, "solution " + date);
    const g = newGame({ tiles: a.tiles }); for (const i of a.solution) pick(g, i); assert.equal(g.status, "won", "daily " + date); }
});
