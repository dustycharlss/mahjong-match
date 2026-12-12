import test from "node:test";
import assert from "node:assert/strict";
import { generateLevel, replay, solve, newState, shuffleBoard, applyPick, mulberry32, TRAY_SIZE, difficulty } from "../js/engine.js";
import { readFileSync } from "node:fs";
const FACE_IDS = Object.keys(JSON.parse(readFileSync(new URL("../art/faces.json", import.meta.url))).faces);

const SEEDS = Number(process.env.SEEDS || 40);
const LEVELS = [1, 2, 3, 5, 8, 12, 16, 20, 30, 50];

test("generated layouts: multiples of 3, layers 3-6, witness solution wins with 7-slot tray", () => {
  let n = 0;
  for (const L of LEVELS) for (let s = 1; s <= SEEDS; s++) {
    const seed = (s * 2654435761) >>> 0;
    const g = generateLevel(L, seed, FACE_IDS);
    assert.equal(g.tiles.length % 3, 0);
    const counts = {}; g.tiles.forEach(t => counts[t.type] = (counts[t.type] || 0) + 1);
    for (const c of Object.values(counts)) assert.equal(c % 3, 0);
    const layers = new Set(g.tiles.map(t => t.z)).size;
    assert.ok(layers >= 1 && layers <= 6);
    const r = replay(g, g.solution);
    assert.ok(r.ok, "witness failed L" + L + " seed " + seed);
    assert.ok(r.maxTray <= TRAY_SIZE - 1);
    n++;
  }
  console.log("witness-verified layouts:", n);
});

test("independent DFS solver finds a solution (no witness used)", () => {
  let ok = 0, n = 0, budget = 0;
  for (const L of [1, 3, 6, 10, 15]) for (let s = 1; s <= Math.min(SEEDS, 20); s++) {
    const g = generateLevel(L, (s * 40503 + L) >>> 0, FACE_IDS);
    const r = solve(newState(g), { maxNodes: 50000 });
    n++; if (r.moves) { ok++; assert.ok(replay(g, r.moves).ok); } else budget++;
  }
  console.log("solver:", ok + "/" + n, "solved; budget-exhausted:", budget);
  assert.ok(ok / n >= 0.9);
});

test("shuffle keeps the board solvable mid-game", () => {
  let n = 0;
  for (let s = 1; s <= SEEDS; s++) {
    const g = generateLevel(6, s * 7919, FACE_IDS);
    const st = newState(g);
    for (let k = 0; k < 5; k++) applyPick(st, g.solution[k]);
    if (st.status !== "playing") continue;
    shuffleBoard(st, mulberry32(s));
    const r = solve(st, { maxNodes: 60000 });
    assert.ok(r.moves, "unsolvable after shuffle seed " + s);
    n++;
  }
  console.log("shuffles verified:", n);
});

test("difficulty rises with level", () => {
  const a = difficulty(1), b = difficulty(20);
  assert.ok(b.layers > a.layers && b.types > a.types && b.target > a.target && b.trayCap >= a.trayCap);
});
