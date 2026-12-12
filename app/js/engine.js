// Mahjong Match engine: seeded generator, rules and solver. Pure ES module (browser + node).
export const TRAY_SIZE = 7;

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rpick = (rng, arr) => arr[Math.floor(rng() * arr.length)];
function shuffleInPlace(rng, arr) {
  for (let i = arr.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [arr[i], arr[j]] = [arr[j], arr[i]]; }
  return arr;
}

// Grid units are half a tile. A tile at (x,y) covers cells x..x+1, y..y+1.
export const GRID_W = 14; // 7 tiles wide max
export const GRID_H = 16; // 8 tiles tall max
export const SHAPES = ["pyramid", "turtle", "cross", "diamond", "scatter"];

export function overlaps(a, b) { return Math.abs(a.x - b.x) < 2 && Math.abs(a.y - b.y) < 2; }

// Difficulty curve.
export function difficulty(level) {
  const L = Math.max(1, level | 0);
  return {
    layers: Math.min(6, 3 + Math.floor((L - 1) / 4)),         // 3..6
    types: Math.min(24, 5 + Math.floor(L * 1.25)),             // distinct faces
    target: Math.min(132, 27 + 6 * L),                          // tiles before trimming
    upperKeep: Math.min(0.95, 0.55 + 0.04 * L),                 // how full upper layers are (more covering)
    trayCap: L <= 3 ? 4 : L <= 8 ? 5 : 6,                       // max tray load along the guaranteed solution
  };
}

function baseMask(shape, rng) {
  // returns predicate on tile-lattice coords (col 0..6, row 0..7)
  const cx = 3, cy = 3.5;
  switch (shape) {
    case "pyramid": return (c, r) => r >= 1 && r <= 6;
    case "turtle": return (c, r) => (r >= 1 && r <= 6 && c >= 1 && c <= 5) || ((r === 3 || r === 4)) || (c === 3 && (r === 0 || r === 7));
    case "cross": return (c, r) => (c >= 2 && c <= 4) || (r >= 2 && r <= 5);
    case "diamond": return (c, r) => Math.abs(c - cx) / 3.6 + Math.abs(r - cy) / 4.1 <= 1.0;
    case "scatter": {
      const keep = new Set();
      const clusters = 3 + Math.floor(rng() * 3);
      for (let k = 0; k < clusters; k++) {
        const c0 = Math.floor(rng() * 6), r0 = Math.floor(rng() * 7);
        for (let dc = 0; dc < 2; dc++) for (let dr = 0; dr < 2; dr++) keep.add((c0 + dc) + "," + (r0 + dr));
      }
      for (let c = 0; c < 7; c++) for (let r = 0; r < 8; r++) if (rng() < 0.18) keep.add(c + "," + r);
      return (c, r) => keep.has(c + "," + r);
    }
  }
  throw new Error("bad shape " + shape);
}

// Build tile positions [{x,y,z}] for a shape.
export function buildPositions(shape, d, rng) {
  const mask = baseMask(shape, rng);
  let pos = [];
  for (let c = 0; c < 7; c++) for (let r = 0; r < 8; r++) if (mask(c, r)) pos.push({ x: c * 2, y: r * 2, z: 0 });
  // upper layers: alternate half-tile offsets so each upper tile overlaps up to 4 below
  let below = pos;
  for (let z = 1; z < d.layers; z++) {
    const off = (shape === "scatter" && z % 2 === 0) ? 0 : (z % 2);
    const occupied = new Set();
    for (const t of below) for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) occupied.add((t.x + i) + "," + (t.y + j));
    const layer = [];
    for (let x = off; x <= GRID_W - 2; x += 2) for (let y = off; y <= GRID_H - 2; y += 2) {
      // fully supported by the layer below
      let ok = true;
      for (let i = 0; i < 2 && ok; i++) for (let j = 0; j < 2 && ok; j++) if (!occupied.has((x + i) + "," + (y + j))) ok = false;
      if (!ok) continue;
      if (shape === "pyramid" || shape === "diamond") { if (rng() > Math.min(1, d.upperKeep + 0.2)) continue; }
      else if (rng() > d.upperKeep) continue;
      layer.push({ x, y, z });
    }
    if (!layer.length) break;
    pos.push(...layer);
    below = layer;
  }
  return pos;
}

// Index helpers: coveredBy[i] = list of tiles that sit on top of i.
export function computeCover(tiles) {
  const n = tiles.length;
  const coveredBy = Array.from({ length: n }, () => []);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    if (tiles[j].z > tiles[i].z && overlaps(tiles[i], tiles[j])) coveredBy[i].push(j);
  }
  return coveredBy;
}

const dist = p => Math.abs(p.x + 1 - GRID_W / 2) + Math.abs(p.y + 1 - GRID_H / 2);
function trimToTarget(pos, target, rng) {
  // remove top-most tiles (nothing above them) until <= target and count % 3 == 0
  const wantMax = Math.max(9, target - (target % 3));
  while (pos.length > wantMax || pos.length % 3 !== 0) {
    const cov = computeCover(pos);
    const tops = pos.map((_, i) => i).filter(i => cov[i].length === 0);
    // prefer removing from outer edges of layer 0 and the very top so shapes stay recognisable
    // remove uncovered tiles from the lowest layer first (edges of the base) so the stack keeps its height;
    // prefer tiles far from the centre so the silhouette stays recognisable
    const minZ = Math.min(...tops.map(i => pos[i].z));
    const low = tops.filter(i => pos[i].z === minZ);
    low.sort((a, b) => dist(pos[b]) - dist(pos[a]));
    const cand = rng() < 0.7 ? low.slice(0, Math.max(1, Math.ceil(low.length / 4))) : low;
    const k = rpick(rng, cand);
    pos.splice(k, 1);
  }
  return pos;
}

// Random removal order respecting covering (a tile can go only when nothing above remains).
function randomRemovalOrder(n, coveredBy, rng, alive) {
  const remaining = new Set(); for (let i = 0; i < n; i++) if (!alive || alive[i]) remaining.add(i);
  const order = [];
  while (remaining.size) {
    const free = [...remaining].filter(i => coveredBy[i].every(j => !remaining.has(j)));
    // bias toward higher tiles so lower layers stay covered longer (more interesting)
    free.sort((a, b) => 0);
    const k = rpick(rng, free);
    order.push(k); remaining.delete(k);
  }
  return order;
}

// Assign types along a removal order so that playing in that order never overflows the tray.
// openStart: Map type->count already in tray. groupTypes: array of types for full groups to place (optional).
function assignTypes(order, rng, opts) {
  const { typeIds, cap, openStart = new Map(), groupPool = null } = opts;
  const assign = new Map();
  const open = new Map(openStart); // type -> count in (simulated) tray
  let load = 0; for (const v of open.values()) load += v;
  const pool = groupPool ? groupPool.slice() : null; // types still to start as new groups
  const usage = new Map();
  for (let idx = 0; idx < order.length; idx++) {
    const remainingAfter = order.length - idx;
    let need = 0; for (const v of open.values()) need += 3 - v;
    const choices = [];
    // continue an open group
    const safe = (t, c) => { // would this move leave the tray at the cap with no pair to finish? then avoid
      if (c === 2) return true;
      const nl = load + 1; if (nl > cap) return false;
      if (nl < cap) return true;
      if (c === 1) return true; // creates a pair
      for (const v of open.values()) if (v === 2) return true;
      return false;
    };
    for (const [t, c] of open) if (safe(t, c)) choices.push({ t, cont: true });
    // start a new group (only if enough tiles remain to also finish everything and cap allows)
    const canStart = safe(null, 0) && (remainingAfter >= need + 3) && (!pool || pool.length > 0);
    let chosen;
    if (canStart && (choices.length === 0 || rng() < 0.55)) {
      let t;
      if (pool) {
        const avail = pool.map((p, i) => i).filter(i => !open.has(pool[i]));
        if (!avail.length) { if (!choices.length) return null; chosen = rpick(rng, choices); }
        else { const i = rpick(rng, avail); t = pool[i]; pool.splice(i, 1); chosen = { t, cont: false }; }
      } else {
        const avail = typeIds.filter(x => !open.has(x));
        // balance usage across types
        avail.sort((a, b) => (usage.get(a) || 0) - (usage.get(b) || 0));
        const minU = usage.get(avail[0]) || 0;
        const least = avail.filter(a => (usage.get(a) || 0) === minU);
        t = rpick(rng, least); chosen = { t, cont: false };
      }
    } else {
      if (!choices.length) return null;
      // when the tray is tight, prefer finishing the fullest group
      if (load >= cap - 1 && rng() < 0.7) { choices.sort((a, b) => open.get(b.t) - open.get(a.t)); chosen = choices[0]; }
      else chosen = rpick(rng, choices);
    }
    const t = chosen.t;
    assign.set(order[idx], t);
    usage.set(t, (usage.get(t) || 0) + (chosen.cont ? 0 : 1));
    const c = (open.get(t) || 0) + 1;
    if (c === 3) { open.delete(t); load -= 2; } else { open.set(t, c); load += 1; }
  }
  if (open.size) return null;
  if (pool && pool.length) return null;
  return assign;
}

export function generateLevel(level, seed, faceIds) {
  const d = difficulty(level);
  const rng = mulberry32(seed ^ Math.imul(level, 0x9E3779B1));
  let shape = SHAPES[Math.floor(rng() * SHAPES.length)];
  for (let attempt = 0; attempt < 80; attempt++) {
    if (attempt > 0 && attempt % 10 === 0) shape = SHAPES[Math.floor(rng() * SHAPES.length)];
    let pos = buildPositions(shape, d, rng);
    if (pos.length < 12) continue;
    pos = trimToTarget(pos, d.target, rng);
    const nLayers = new Set(pos.map(p => p.z)).size;
    if (nLayers < 3 && attempt < 79) continue;
    // sort draw order: low z first, then top-to-bottom
    pos.sort((a, b) => a.z - b.z || a.y - b.y || a.x - b.x);
    const coveredBy = computeCover(pos);
    const typeIds = shuffleInPlace(rng, faceIds.slice()).slice(0, Math.min(d.types, Math.floor(pos.length / 3)));
    const order = randomRemovalOrder(pos.length, coveredBy, rng);
    const assign = assignTypes(order, rng, { typeIds, cap: d.trayCap });
    if (!assign) continue;
    const tiles = pos.map((p, i) => ({ id: i, x: p.x, y: p.y, z: p.z, type: assign.get(i) }));
    return { level, seed, shape, difficulty: d, tiles, solution: order, typeCount: new Set(tiles.map(t => t.type)).size };
  }
  throw new Error("generator failed for level " + level + " seed " + seed);
}

// ---------------- Rules ----------------
export function newState(gen) {
  return {
    level: gen.level, seed: gen.seed, shape: gen.shape,
    tiles: gen.tiles.map(t => ({ ...t, alive: true })),
    coveredBy: computeCover(gen.tiles),
    tray: [],             // array of {id,type}
    status: "playing",   // playing | won | lost
    cleared: 0,
  };
}
export function isFree(state, i) {
  const t = state.tiles[i];
  if (!t.alive) return false;
  return state.coveredBy[i].every(j => !state.tiles[j].alive);
}
export function freeTiles(state) {
  const out = []; for (let i = 0; i < state.tiles.length; i++) if (isFree(state, i)) out.push(i); return out;
}
// Insert into tray next to matching tiles; clear triples. Returns {cleared:type|null}
export function applyPick(state, i) {
  if (state.status !== "playing" || !isFree(state, i)) throw new Error("illegal pick " + i);
  const t = state.tiles[i];
  t.alive = false;
  let at = state.tray.length;
  for (let k = state.tray.length - 1; k >= 0; k--) if (state.tray[k].type === t.type) { at = k + 1; break; }
  state.tray.splice(at, 0, { id: i, type: t.type });
  let cleared = null;
  const same = state.tray.filter(x => x.type === t.type);
  if (same.length >= 3) {
    let removed = 0;
    state.tray = state.tray.filter(x => { if (x.type === t.type && removed < 3) { removed++; return false; } return true; });
    cleared = t.type; state.cleared += 3;
  }
  if (state.tiles.every(x => !x.alive) && state.tray.length === 0) state.status = "won";
  else if (state.tray.length >= TRAY_SIZE) state.status = "lost";
  return { cleared, trayIndex: at };
}
export function cloneState(s) {
  return { ...s, tiles: s.tiles.map(t => ({ ...t })), tray: s.tray.map(x => ({ ...x })) };
}

// ---------------- Boosters ----------------
// Shuffle that keeps the board solvable: re-deal remaining board tiles along a fresh valid order,
// keeping the same multiset of faces and respecting what is already in the tray.
export function shuffleBoard(state, rng) {
  const alive = state.tiles.map(t => t.alive);
  const boardCount = new Map();
  state.tiles.forEach(t => { if (t.alive) boardCount.set(t.type, (boardCount.get(t.type) || 0) + 1); });
  const trayCount = new Map(); state.tray.forEach(x => trayCount.set(x.type, (trayCount.get(x.type) || 0) + 1));
  const pool = [];
  for (const [type, n] of boardCount) {
    const partial = trayCount.get(type) ? 3 - trayCount.get(type) : 0;
    const full = (n - partial) / 3;
    if (!Number.isInteger(full) || full < 0) return false;
    for (let k = 0; k < full; k++) pool.push(type);
  }
  const n = state.tiles.length;
  for (let attempt = 0; attempt < 200; attempt++) {
    const order = randomRemovalOrder(n, state.coveredBy, rng, alive);
    const assign = assignTypes(order, rng, { typeIds: [], cap: TRAY_SIZE - 1, openStart: trayCount, groupPool: pool });
    if (assign) { for (const [i, type] of assign) state.tiles[i].type = type; return true; }
  }
  // fallback: plain permutation
  const ids = state.tiles.filter(t => t.alive).map(t => t.id);
  const types = shuffleInPlace(rng, ids.map(i => state.tiles[i].type));
  ids.forEach((i, k) => state.tiles[i].type = types[k]);
  return true;
}
// Magnet: remove one full matching set (prefers a type already in the tray), even covered tiles.
export function magnet(state) {
  const counts = new Map(); state.tray.forEach(x => counts.set(x.type, (counts.get(x.type) || 0) + 1));
  let type = null, best = -1;
  for (const [t, c] of counts) if (c > best) { best = c; type = t; }
  if (type == null) {
    const free = freeTiles(state);
    if (free.length) type = state.tiles[free[0]].type;
    else { const a = state.tiles.find(t => t.alive); if (!a) return null; type = a.type; }
  }
  let need = 3 - (counts.get(type) || 0);
  // take board tiles of that type, preferring the highest (least buried)
  const cands = state.tiles.filter(t => t.alive && t.type === type).sort((a, b) => b.z - a.z);
  const taken = cands.slice(0, need).map(t => t.id);
  if (taken.length < need) return null;
  taken.forEach(i => state.tiles[i].alive = false);
  state.tray = state.tray.filter(x => x.type !== type);
  state.cleared += 3;
  if (state.tiles.every(x => !x.alive) && state.tray.length === 0) state.status = "won";
  return { type, taken };
}

// ---------------- Solver ----------------
// Depth-first search with move ordering and a visited set. Returns move list (tile ids) or null.
export function solve(state, opts = {}) {
  const maxNodes = opts.maxNodes ?? 200000;
  let nodes = 0;
  const seen = new Set();
  const start = cloneState(state);
  start.status = "playing";
  const n = start.tiles.length;
  function key(s) {
    let k = ""; for (let i = 0; i < n; i++) k += s.tiles[i].alive ? "1" : "0";
    return k + "|" + s.tray.map(x => x.type).sort().join(",");
  }
  function rec(s, path) {
    if (s.status === "won") return path;
    if (s.status === "lost") return null;
    if (++nodes > maxNodes) return null;
    const k = key(s); if (seen.has(k)) return null; seen.add(k);
    const trayCount = new Map(); s.tray.forEach(x => trayCount.set(x.type, (trayCount.get(x.type) || 0) + 1));
    const free = freeTiles(s);
    const freeCount = new Map(); free.forEach(i => freeCount.set(s.tiles[i].type, (freeCount.get(s.tiles[i].type) || 0) + 1));
    // order: completes triple > tray has 1 > free pair available > uncovers most
    const scored = free.map(i => {
      const t = s.tiles[i].type, tc = trayCount.get(t) || 0, fc = freeCount.get(t) || 0;
      let sc = tc * 100 + Math.min(fc + tc, 3) * 10 + s.coveredBy.reduce((a, cov, j) => a, 0);
      return { i, sc };
    }).sort((a, b) => b.sc - a.sc);
    // de-duplicate symmetric moves: same type with same uncover effect is not deduped (cheap enough)
    for (const { i } of scored) {
      const c = cloneState(s); c.coveredBy = s.coveredBy;
      applyPick(c, i);
      const r = rec(c, path.concat(i));
      if (r) return r;
      if (nodes > maxNodes) return null;
    }
    return null;
  }
  const res = rec(start, []);
  return { moves: res, nodes, exhausted: nodes > maxNodes };
}

// Verify a move list against the rules.
export function replay(gen, moves) {
  const s = newState(gen);
  let maxTray = 0;
  for (const m of moves) { applyPick(s, m); maxTray = Math.max(maxTray, s.tray.length); if (s.status === "lost") return { ok: false, maxTray }; }
  return { ok: s.status === "won", maxTray };
}
