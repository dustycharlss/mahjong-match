// Offline campaign + daily generator for v2 (also imported by the app for the daily puzzle).
import { STATS, mulberry32, prepare, newGame, pick, countClasses, solveOne, greedyVisibleWins, overlaps, isFree, BASE_CAP } from "./engine2.js";
const rpick = (rng, a) => a[Math.floor(rng() * a.length)];
function shuffle(rng, a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
export const COLS = 6, ROWS = 7; // in tiles: keeps tiles big on a portrait phone
const MASKS = {
  block: (c, r) => true,
  pyramid: (c, r) => r >= 1 && r <= 6,
  diamond: (c, r) => Math.abs(c - 2.5) / 3.4 + Math.abs(r - 3) / 3.9 <= 1,
  cross: (c, r) => (c >= 1 && c <= 4) || (r >= 2 && r <= 4),
  turtle: (c, r) => (r >= 1 && r <= 5) || (c >= 2 && c <= 3),
  arch: (c, r) => !(r >= 4 && c >= 2 && c <= 3),
};
export const SHAPES = Object.keys(MASKS);
export function buildPositions(shape, layers, target, rng, fill = 0.85) {
  const mask = MASKS[shape];
  let pos = [];
  for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) if (mask(c, r)) pos.push({ x: c * 2, y: r * 2, z: 0 });
  let below = pos;
  for (let z = 1; z < layers; z++) {
    const off = z % 2; const occ = new Set();
    for (const t of below) for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) occ.add((t.x + i) + "," + (t.y + j));
    const layer = [];
    for (let x = off; x <= COLS * 2 - 2; x += 2) for (let y = off; y <= ROWS * 2 - 2; y += 2) {
      let ok = true; for (let i = 0; i < 2 && ok; i++) for (let j = 0; j < 2 && ok; j++) if (!occ.has((x + i) + "," + (y + j))) ok = false;
      if (ok && rng() < fill) layer.push({ x, y, z });
    }
    if (!layer.length) break; pos.push(...layer); below = layer;
  }
  // trim uncovered base-edge tiles until count fits
  const cnt = () => pos.length;
  while (cnt() > target || cnt() % 3) {
    const cov = pos.map((p, i) => pos.some(q => q.z > p.z && overlaps(p, q)));
    const minZ = Math.min(...pos.filter((p, i) => !cov[i]).map(p => p.z));
    const cand = pos.map((p, i) => i).filter(i => !cov[i] && pos[i].z === minZ);
    const d = (p) => Math.abs(p.x + 1 - COLS) + Math.abs(p.y + 1 - ROWS);
    cand.sort((a, b) => d(pos[b]) - d(pos[a]));
    pos.splice(rpick(rng, cand.slice(0, Math.max(1, Math.ceil(cand.length / 3)))), 1);
  }
  pos.sort((a, b) => a.z - b.z || a.y - b.y || a.x - b.x);
  return pos;
}
// backward witness: random removal order, then deal faces in groups of 3 along it with the tray load capped
export function assignFaces(pos, rng, cap, startP = 0.5) {
  const n = pos.length; const PP = prepare({ tiles: pos.map(p => ({ ...p, type: "x" })) }); const coveredBy = PP.coveredBy;
  // free = nothing on top AND the left or right side is open (classic rule)
  const isFreeIn = (i, rem) => coveredBy[i].every(j => !rem.has(j)) && (PP.leftN[i].every(j => !rem.has(j)) || PP.rightN[i].every(j => !rem.has(j)));
  for (let attempt = 0; attempt < 60; attempt++) {
    const rem = new Set(pos.map((_, i) => i)); const order = [];
    while (rem.size) { const free = [...rem].filter(i => isFreeIn(i, rem)); const k = rpick(rng, free); order.push(k); rem.delete(k); }
    const types = new Array(n); const open = new Map(); let load = 0, next = 0, ok = true;
    for (let idx = 0; idx < n && ok; idx++) {
      const remaining = n - idx; let need = 0; for (const v of open.values()) need += 3 - v;
      const safe = (c) => { if (c === 2) return true; const nl = load + 1; if (nl > cap) return false; if (nl < cap) return true; if (c === 1) return true; for (const v of open.values()) if (v === 2) return true; return false; };
      const conts = [...open.entries()].filter(([t, c]) => safe(c)).map(([t]) => t);
      const canStart = safe(0) && remaining >= need + 3;
      let ty;
      if (canStart && (!conts.length || rng() < startP)) ty = "f" + (next++);
      else if (conts.length) ty = rpick(rng, conts); else { ok = false; break; }
      types[order[idx]] = ty; const c = (open.get(ty) || 0) + 1;
      if (c === 3) { open.delete(ty); load -= 2; } else { open.set(ty, c); load += 1; }
    }
    if (ok && !open.size) return { types, order };
  }
  return null;
}

// Campaign plan: one new mechanic at a time. tut = tutorial card id shown before the level.
export const TUTORIALS = { 1: "basics", 3: "boosters", 5: "slot", 8: "facedown", 11: "wild", 14: "frozen", 17: "lock", 20: "bomb" };
export function planFor(n) {
  // tiles 45 -> 72 (multiples of 3), layers 2 -> 4, witness tray cap 4 -> 6 (higher = more digging needed)
  // v3 (free-side rule): fewer free tiles but many more ways to dig, so boards top out at 60 tiles on 3 layers
  const tiles = Math.min(60, 45 + 3 * Math.floor((n - 1) / 4));
  const layers = n <= 6 ? 2 : 3;
  const cap = n <= 4 ? 4 : n <= 15 ? 5 : 6;
  const learned = Object.entries(TUTORIALS).filter(([lv, t]) => +lv <= n && !["basics", "boosters"].includes(t)).map(([lv, t]) => t);
  let specials = [];
  const tut = TUTORIALS[n];
  if (tut && !["basics", "boosters"].includes(tut)) specials = [tut];
  else if (n > 20) { const pool = learned; specials = [pool[n % pool.length]]; if (n > 32) specials.push(pool[(n * 7 + 3) % pool.length]); if (n > 48) specials.push(pool[(n * 5 + 1) % pool.length]); specials = [...new Set(specials)]; }
  else if (n > 5 && learned.length) specials = [learned[(n + 1) % learned.length]];
  // tutorial levels stay small and gentle: at most 51 tiles, witness tray load at most 5
  const easy = !!tut;
  return { tiles: easy ? Math.min(tiles, 51) : tiles, layers, cap: easy ? Math.min(cap, 5) : cap, specials, tut: tut || null };
}
// place special tiles on a dealt level (mutates tiles). Returns false if it can't.
export function placeSpecials(tiles, specials, rng) {
  const n = tiles.length; const lvl = { tiles }; const P = prepare(lvl);
  const g00 = newGame({ tiles }); const free0 = new Set(tiles.map((t, i) => i).filter(i => isFree(g00, i)));
  const plain = () => tiles.map((t, i) => i).filter(i => !tiles[i].sp && tiles[i].type !== "wild");
  for (const sp of specials) {
    if (sp === "wild") {
      // turn one whole set into 3 wild tiles (keeps the tile count a multiple of 3)
      // use the most buried set, so the wilds arrive late (keeps the number of distinct solutions small)
      const depth = (i) => { const seen = new Set(), st = [i]; while (st.length) { const k = st.pop(); for (const j of P.coveredBy[k]) if (!seen.has(j)) { seen.add(j); st.push(j); } } return seen.size; };
      const types = [...new Set(plain().map(i => tiles[i].type))]; const sc = (ty) => tiles.reduce((a, t, i) => a + (t.type === ty ? depth(i) : 0), 0);
      types.sort((a, b) => sc(b) - sc(a)); const ty = types[Math.floor(rng() * Math.min(2, types.length))];
      tiles.forEach(t => { if (t.type === ty) { t.type = "wild"; t.sp = "wild"; } });
    } else if (sp === "facedown") {
      const cand = shuffle(rng, plain().filter(i => !free0.has(i))); const k = Math.min(cand.length, 3 + Math.floor(rng() * 3));
      cand.slice(0, k).forEach(i => tiles[i].sp = "facedown");
    } else if (sp === "frozen") {
      const cand = shuffle(rng, plain().filter(i => free0.has(i))); cand.slice(0, 2 + Math.floor(rng() * 2)).forEach(i => tiles[i].sp = "frozen");
    } else if (sp === "lock") {
      const locks = shuffle(rng, plain().filter(i => free0.has(i))); if (!locks.length) return false; const L = locks[0];
      const keys = shuffle(rng, plain().filter(i => tiles[i].type !== tiles[L].type)); if (!keys.length) return false;
      tiles[L].sp = "lock"; tiles[L].key = keys[0]; tiles[keys[0]].sp = "key";
    } else if (sp === "bomb") {
      // bomb on a fairly free tile; its target is the most buried other plain set
      const cand = shuffle(rng, plain()); if (cand.length < 4) return false; const b = cand[0]; tiles[b].sp = "bomb";
      const depth = (i) => { const seen = new Set(), st = [i]; while (st.length) { const k = st.pop(); for (const j of P.coveredBy[k]) if (!seen.has(j)) { seen.add(j); st.push(j); } } return seen.size; };
      const types = [...new Set(plain().map(i => tiles[i].type))].filter(t => t !== tiles[b].type && !tiles.some(u => u.type === t && u.sp));
      if (!types.length) return false; const sc = (ty) => tiles.reduce((a, t, i) => a + (t.type === ty ? depth(i) : 0), 0);
      types.sort((p1, p2) => sc(p2) - sc(p1)); tiles[b].key = types[Math.floor(rng() * Math.min(3, types.length))];
    } else if (sp === "slot") {
      const cand = shuffle(rng, plain()); if (!cand.length) return false; tiles[cand[0]].sp = sp;
    }
  }
  return true;
}
// Build one candidate level. Returns level object or null.
export function makeLevel(plan, rng, opts = {}) {
  const big = plan.tiles >= 60 ? ["block", "pyramid", "arch", "turtle"] : SHAPES;
  const shape = rpick(rng, big);
  const pos = buildPositions(shape, plan.layers, plan.tiles, rng);
  if (pos.length < Math.max(45, plan.tiles - 6) || new Set(pos.map(p => p.z)).size < Math.min(2, plan.layers)) return null;
  const a = assignFaces(pos, rng, plan.cap, plan.start ?? 0.5); if (!a) return null;
  const tiles = pos.map((p, i) => ({ x: p.x, y: p.y, z: p.z, type: a.types[i] }));
  if (!placeSpecials(tiles, plan.specials, rng)) return null;
  const level = { shape, tiles };
  return level;
}
export function evaluate(level, budget = 150000, maxClasses = 64) {
  // wilds are counted as a plain set of three (their pair-finishing power is a bonus on top; see notes.md)
  // "bonus" specials (wild's pair-finishing, bomb's extra clear) only ever help, so solutions are counted with them switched off
  const cap0 = STATS.capped;
  const c = countClasses(level.tiles.some(t => t.type === "wild" || t.sp === "bomb") ? { tiles: level.tiles, wildPlain: true } : level, { budget, maxClasses });
  if (!c.count || STATS.capped > cap0) return { ok: false, count: c.count, states: c.states }; // a capped option list would make the count unreliable
  const fair = level.tiles.some(t => t.sp === "facedown") ? greedyVisibleWins(level) : true;
  const sol = solveOne(newGame(level));
  return { ok: c.count >= 1 && c.count <= 3 && fair && !!sol.picks, count: c.count, states: c.states, fair, solution: sol.picks };
}
// Daily puzzle, seeded by the local date (YYYYMMDD). The count rule (1-3 solutions) needs minutes of solver time per board, so the
// puzzles are pre-built into daily.json (a pool, each record verified like a campaign level). The date picks a record: a fixed shuffled
// order per cycle of pool.length days, mirrored left-right on odd cycles (mirroring and relabelling faces keep the solution count exact).
// Without a pool it falls back to live generation (solvable, count not verified).
export const decodeRec = (rec) => rec.tiles.map(a => { const t = { x: a[0], y: a[1], z: a[2], type: a[3] }; if (a[4]) t.sp = a[4]; if (a[5] != null) t.key = a[5]; return t; });
export const dateToDays = (dateNum) => Math.floor(Date.UTC(Math.floor(dateNum / 10000), Math.floor(dateNum / 100) % 100 - 1, dateNum % 100) / 86400000);
export function dailyPick(dateNum, N) {
  const days = dateToDays(dateNum), cycle = Math.floor(days / N), r = mulberry32(cycle * 7919 + 17);
  const order = shuffle(r, Array.from({ length: N }, (_, k) => k));
  return { index: order[days - cycle * N], mirror: cycle % 2 === 1 };
}
export function dailyLevel(dateNum, pool) {
  if (pool && pool.length) {
    const { index, mirror } = dailyPick(dateNum, pool.length); const rec = pool[index];
    let tiles = decodeRec(rec);
    if (mirror) { const mn = Math.min(...tiles.map(t => t.x)), mx = Math.max(...tiles.map(t => t.x)); tiles = tiles.map(t => ({ ...t, x: mn + mx - t.x })); }
    return { tiles, daily: dateNum, solution: rec.solution, solutionCount: rec.solutionCount, poolIndex: index, mirror };
  }
  const rng = mulberry32(dateNum * 2654435761 >>> 0);
  const plan = { tiles: 60, layers: 3, cap: 5, specials: [rpick(rng, ["facedown", "wild", "frozen", "lock", "bomb", "slot"])] };
  for (let k = 0; k < 40; k++) { const lv = makeLevel(plan, rng); if (!lv) continue; const s = solveOne(newGame(lv), 20000); if (s.picks) return { ...lv, daily: dateNum, solution: s.picks }; }
  const lv = makeLevel({ ...plan, specials: [] }, rng); return { ...lv, daily: dateNum };
}
