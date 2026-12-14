import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { newGame, pick, countClasses, greedyVisibleWins, canTap, isFree, solveOne, shuffleFaces, mulberry32, STATS, tappable } from "../js/engine2.js";
import { dailyLevel, decodeRec, dateToDays, TUTORIALS } from "../js/levelgen.js";
const data = JSON.parse(readFileSync(new URL("../levels.json", import.meta.url)));
const daily = JSON.parse(readFileSync(new URL("../daily.json", import.meta.url)));
const decode = decodeRec;
const RECOUNT = process.env.RECOUNT !== "0";
const lvlOf = (tiles) => tiles.some(t => t.type === "wild" || t.sp === "bomb") ? { tiles, wildPlain: true } : { tiles };

test("60 levels, 45-75 tiles in multiples of 3 on 2-4 layers, every face exactly 3 times", () => {
  assert.equal(data.levels.length, 60);
  for (const rec of data.levels) {
    const tiles = decode(rec);
    assert.ok(tiles.length >= 45 && tiles.length <= 75 && tiles.length % 3 === 0, "tiles L" + rec.n);
    const layers = new Set(tiles.map(t => t.z)).size; assert.ok(layers >= 2 && layers <= 4, "layers L" + rec.n);
    const c = {}; tiles.forEach(t => c[t.type] = (c[t.type] || 0) + 1); for (const v of Object.values(c)) assert.equal(v, 3);
  }
});
test("stored solution wins every level, and every pick of it is a free tile (cover + side rule)", () => {
  for (const rec of data.levels) { const g = newGame({ tiles: decode(rec) }); for (const i of rec.solution) { assert.ok(canTap(g, i), "L" + rec.n + " pick " + i + " is blocked"); pick(g, i); } assert.equal(g.status, "won", "L" + rec.n); }
});
test("every level starts with free tiles on the board and fewer free tiles than tiles (the rule really bites)", () => {
  for (const rec of data.levels) { const g = newGame({ tiles: decode(rec) }); const f = tappable(g).length; assert.ok(f >= 2 && f < g.alive.length / 2, "L" + rec.n + " free " + f); }
});
test("solutionCount is 1-3 and matches a fresh count under the free-side rule", { timeout: 3600000 }, () => {
  const hist = {};
  for (const rec of data.levels) {
    assert.ok(rec.solutionCount >= 1 && rec.solutionCount <= 3, "L" + rec.n);
    hist[rec.solutionCount] = (hist[rec.solutionCount] || 0) + 1;
    if (RECOUNT) { STATS.capped = 0; const r = countClasses(lvlOf(decode(rec)), { budget: 400000 }); assert.equal(r.count, rec.solutionCount, "recount L" + rec.n); assert.equal(STATS.capped, 0, "option cap L" + rec.n); }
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
test("tutorial levels stay easy: at most 2 solutions, at most 60 tiles", () => {
  for (const n of [1, 3, 5, 8, 11, 14, 17, 20]) { const rec = data.levels[n - 1]; assert.ok(rec.solutionCount <= 2, "L" + n + " count"); assert.ok(rec.tiles.length <= 60, "L" + n + " tiles " + rec.tiles.length); }
});
test("face-down levels are fair: a player who only sees revealed faces can win", () => {
  for (const rec of data.levels) { const tiles = decode(rec); if (tiles.some(t => t.sp === "facedown")) assert.ok(greedyVisibleWins({ tiles }), "L" + rec.n); }
});
test("hint: the suggested first pick is always a free tile, at the start and mid-level", () => {
  for (const rec of data.levels) {
    const g = newGame({ tiles: decode(rec) });
    for (let k = 0; k <= 6 && g.status === "playing"; k++) { const s = solveOne(g, 15000); assert.ok(s.picks && s.picks.length, "L" + rec.n + " step " + k); assert.equal(canTap(g, s.picks[0]), true, "L" + rec.n + " hint blocked"); assert.equal(isFree(g, s.picks[0]), true); pick(g, rec.solution[k]); }
  }
});
test("shuffle mid-level keeps the board winnable (sampled levels)", { timeout: 600000 }, () => {
  for (const rec of data.levels.filter(r => r.n % 6 === 2)) {
    const g = newGame({ tiles: decode(rec) }); for (let k = 0; k < 6 && g.status === "playing"; k++) pick(g, rec.solution[k]);
    const g2 = shuffleFaces(g, mulberry32(rec.n), 40); assert.ok(g2, "shuffle L" + rec.n); const s = solveOne(g2, 60000); assert.ok(s.picks, "winnable after shuffle L" + rec.n);
    const g3 = JSON.parse(JSON.stringify({ a: g2.alive })).a; assert.deepEqual(g3, g.alive);
  }
});
test("daily pool: every record wins, has 1-3 solutions and matches a fresh count", { timeout: 3600000 }, () => {
  assert.ok(daily.pool.length >= 40, "pool size " + daily.pool.length);
  for (const rec of daily.pool) {
    assert.ok(rec.solutionCount >= 1 && rec.solutionCount <= 3, "pool " + rec.k);
    const tiles = decode(rec); const g = newGame({ tiles }); for (const i of rec.solution) { assert.ok(canTap(g, i)); pick(g, i); } assert.equal(g.status, "won", "pool " + rec.k);
    if (RECOUNT) { STATS.capped = 0; const r = countClasses(lvlOf(tiles), { budget: 400000 }); assert.equal(r.count, rec.solutionCount, "daily recount " + rec.k); }
    if (tiles.some(t => t.sp === "facedown")) assert.ok(greedyVisibleWins({ tiles }), "daily fair " + rec.k);
  }
});
test("daily puzzle: same date gives the same puzzle, it is winnable, and mirrored cycles keep the same solution count", { timeout: 3600000 }, () => {
  const seen = {}; let mirrored = 0; const N = daily.pool.length;
  for (let d = 0; d < 260; d++) { const dt = new Date(Date.UTC(2026, 11, 13 + d)); const dn = dt.getUTCFullYear() * 10000 + (dt.getUTCMonth() + 1) * 100 + dt.getUTCDate();
    const a = dailyLevel(dn, daily.pool), b = dailyLevel(dn, daily.pool);
    assert.deepEqual(a.tiles, b.tiles); assert.ok(a.solution, "solution " + dn); assert.ok(a.solutionCount >= 1 && a.solutionCount <= 3);
    const g = newGame({ tiles: a.tiles }); for (const i of a.solution) { assert.ok(canTap(g, i), "daily " + dn + " blocked pick"); pick(g, i); } assert.equal(g.status, "won", "daily " + dn);
    if (a.mirror) { mirrored++; if (mirrored <= 6 && RECOUNT) { const r = countClasses(lvlOf(a.tiles), { budget: 400000 }); assert.equal(r.count, a.solutionCount, "mirrored recount " + dn); } }
    const cyc = Math.floor(dateToDays(dn) / N); (seen[cyc] ||= []).push(a.poolIndex);
  }
  const full = Object.values(seen).filter(a => a.length === N); assert.ok(full.length >= 1);
  for (const a of full) assert.equal(new Set(a).size, N, "a full cycle shows every pool puzzle exactly once"); assert.ok(mirrored > 0);
});
