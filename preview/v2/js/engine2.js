// Mahjong Match v2 engine: rules with special tiles, macro solver, solution-class counter, campaign generator.
// Pure ES module (browser + node). Every set is exactly 3 tiles of one face type ("f0".."fN"); wild tiles have type "wild".
export const BASE_CAP = 7;
export const SPECIALS = ["bomb", "wild", "frozen", "lock", "facedown", "slot"]; // lock comes with a key

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const rpick = (rng, a) => a[Math.floor(rng() * a.length)];
function shuffle(rng, a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
export const overlaps = (a, b) => Math.abs(a.x - b.x) < 2 && Math.abs(a.y - b.y) < 2;
export const adjacent = (a, b) => Math.abs(a.x - b.x) <= 2 && Math.abs(a.y - b.y) <= 2 && Math.abs(a.z - b.z) <= 1;

// ---------------- level prep ----------------
// level: { tiles:[{x,y,z,type,sp?,key?}], cap? }  (tile.key = id of the key tile for a lock)
export function prepare(level) {
  const tiles = level.tiles.map((t, i) => ({ ...t, id: i }));
  const n = tiles.length;
  const coveredBy = Array.from({ length: n }, () => []), covers = Array.from({ length: n }, () => []);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (tiles[j].z > tiles[i].z && overlaps(tiles[i], tiles[j])) { coveredBy[i].push(j); covers[j].push(i); }
  const types = []; const setTiles = {};
  for (const t of tiles) if (t.type !== "wild" || level.wildPlain) { if (!setTiles[t.type]) { setTiles[t.type] = []; types.push(t.type); } setTiles[t.type].push(t.id); }
  const setSpecial = {}; for (const ty of types) setSpecial[ty] = setTiles[ty].some(i => tiles[i].sp && tiles[i].sp !== "facedown");
  return { tiles, coveredBy, covers, types, setTiles, setSpecial, typeIndex: Object.fromEntries(types.map((t, i) => [t, i])), cap: level.cap || BASE_CAP, wildPlain: !!level.wildPlain };
}

export function newGame(level) {
  const P = (level.__prep && level.__prep.wildPlain === !!level.wildPlain) ? level.__prep : (level.__prep = prepare(level));
  return { P, alive: P.tiles.map(() => true), revealed: P.tiles.map(t => t.sp !== "facedown"), thawed: P.tiles.map(t => t.sp !== "frozen"),
    tray: [], cap: P.cap, cleared: {}, events: [], status: "playing", picks: 0 };
}
export function cloneGame(g) { return { P: g.P, alive: g.alive.slice(), revealed: g.revealed.slice(), thawed: g.thawed.slice(), tray: g.tray.slice(), cap: g.cap, cleared: { ...g.cleared }, events: g.events.slice(), status: g.status, picks: g.picks }; }
export function isFree(g, i) { if (!g.alive[i]) return false; for (const j of g.P.coveredBy[i]) if (g.alive[j]) return false; return true; }
export function blockedReason(g, i) {
  const t = g.P.tiles[i];
  if (!isFree(g, i)) return "covered";
  if (t.sp === "frozen" && !g.thawed[i]) return "frozen";
  if (t.sp === "lock" && !g.cleared[g.P.tiles[t.key].type]) return "locked";
  return null;
}
export const canTap = (g, i) => g.alive[i] && blockedReason(g, i) === null;
export function revealFree(g) { for (let i = 0; i < g.alive.length; i++) if (!g.revealed[i] && isFree(g, i)) g.revealed[i] = true; }
export function tappable(g) { const o = []; for (let i = 0; i < g.alive.length; i++) if (canTap(g, i)) o.push(i); return o; }

function trayInsert(g, id) {
  const ty = g.P.tiles[id].type; let at = g.tray.length;
  if (ty !== "wild" || g.P.wildPlain) for (let k = g.tray.length - 1; k >= 0; k--) if (g.P.tiles[g.tray[k]].type === ty) { at = k + 1; break; }
  g.tray.splice(at, 0, id);
}
function onCleared(g, ty, via, pickedIds) {
  const P = g.P;
  if (!P.setTiles[ty]) { g.events.push({ type: ty, via }); return; }
  g.cleared[ty] = true;
  // remove any remaining tiles of that set (wild sweep) from the board/tray
  for (const i of P.setTiles[ty]) { if (g.alive[i]) g.alive[i] = false; }
  g.tray = g.tray.filter(i => P.tiles[i].type !== ty);
  g.events.push({ type: ty, via });
  const set = P.setTiles[ty];
  if (set.some(i => P.tiles[i].sp === "slot")) g.cap = Math.max(g.cap, BASE_CAP + 1);
  // thaw frozen tiles next to the tiles that were matched
  for (let f = 0; f < P.tiles.length; f++) if (!g.thawed[f] && g.alive[f]) { if (pickedIds.some(p => adjacent(P.tiles[p], P.tiles[f]))) g.thawed[f] = true; }
  const bt = set.find(i => P.tiles[i].sp === "bomb"); if (bt != null && !P.wildPlain) bomb(g, P.tiles[bt].key); // counting mode: bonus effects off
}
// Bomb: also clears one plain set (no special tiles). Target = the set with most tiles already in the tray; ties -> most tiles
// already free on the board; then level order. Never targets a set with special tiles, so it can't break locks/keys.
export function bombTarget(g) {
  const P = g.P; let best = null, bs = -1;
  for (const ty of P.types) {
    if (g.cleared[ty] || P.setSpecial[ty]) continue;
    const inTray = g.tray.filter(i => P.tiles[i].type === ty).length;
    const free = P.setTiles[ty].filter(i => g.alive[i] && isFree(g, i)).length;
    const s = inTray * 10 + free;
    if (s > bs) { bs = s; best = ty; }
  }
  return best;
}
// A bomb carries a fixed target set chosen when the level is made (tile.key = face id); if that set is already gone it
// falls back to the tray-based choice. A fixed target keeps puzzles predictable.
function bomb(g, target) { const ty = (target && !g.cleared[target] && g.P.setTiles[target]) ? target : bombTarget(g); if (ty) onCleared(g, ty, "bomb", []); }

export function pick(g, i) {
  if (g.status !== "playing" || !canTap(g, i)) throw new Error("illegal pick " + i);
  const P = g.P, t = P.tiles[i];
  g.alive[i] = false; g.picks++;
  trayInsert(g, i);
  const wilds = () => g.tray.filter(k => P.tiles[k].type === "wild");
  if (t.type === "wild" && !P.wildPlain) {
    // fire with the leftmost pair in the tray
    const counts = {}; let pairTy = null;
    for (const k of g.tray) { const ty = P.tiles[k].type; if (ty === "wild") continue; counts[ty] = (counts[ty] || 0) + 1; if (counts[ty] === 2 && !pairTy) pairTy = ty; }
    if (pairTy) { const ids = g.tray.filter(k => P.tiles[k].type === pairTy); g.tray.splice(g.tray.indexOf(i), 1); onCleared(g, pairTy, "wild", ids); }
    else if (wilds().length >= 3) { const w = wilds().slice(0, 3); g.tray = g.tray.filter(k => !w.includes(k)); g.events.push({ type: "wild", via: "match" }); }
  } else {
    const same = g.tray.filter(k => P.tiles[k].type === t.type);
    if (same.length === 3) onCleared(g, t.type, "match", same);
    else if (same.length === 2 && wilds().length && !P.wildPlain) { g.tray.splice(g.tray.indexOf(wilds()[0]), 1); onCleared(g, t.type, "wild", same); }
  }
  revealFree(g);
  const boardLeft = g.alive.some(a => a);
  if (!boardLeft && g.tray.every(k => P.tiles[k].type === "wild")) { g.tray = []; g.status = "won"; }
  else if (g.tray.length >= g.cap) g.status = "lost";
  return g;
}

// ---------------- macro solver ----------------
// A macro move targets one set (or one wild tile): pick, as late as possible, exactly the tiles needed to free it,
// top layers first, then the set's own tiles. "Lazy" picking never hurts, so every class of winning orders has a lazy member.
function closure(g, roots) {
  const need = new Set(); const stack = roots.filter(i => g.alive[i]);
  while (stack.length) { const i = stack.pop(); if (need.has(i)) continue; need.add(i); for (const j of g.P.coveredBy[i]) if (g.alive[j]) stack.push(j); }
  return [...need].sort((a, b) => g.P.tiles[b].z - g.P.tiles[a].z || a - b);
}
export function macroMoves(g) {
  const P = g.P, moves = [];
  for (const ty of P.types) if (!g.cleared[ty] && P.setTiles[ty].some(i => g.alive[i])) moves.push({ target: ty });
  // Wild taps are only explored when the wild fires at once (a pair is waiting) or when only wilds are left; tapping a wild
  // earlier just parks it in the tray, which is never better than tapping it later (lazy picking).
  const counts = {}; let pair = false; for (const k of g.tray) { const ty = P.tiles[k].type; if (ty === "wild") continue; counts[ty] = (counts[ty] || 0) + 1; if (counts[ty] === 2) pair = true; }
  const onlyWild = !P.types.some(ty => !g.cleared[ty]);
  if (!P.wildPlain && (pair || onlyWild)) { const ws = []; for (let i = 0; i < P.tiles.length; i++) if (g.alive[i] && P.tiles[i].type === "wild") ws.push(i);
    // all wild tiles are interchangeable for counting: offer the cheapest one (fewest tiles on top)
    ws.sort((a, b) => closure(g, [a]).length - closure(g, [b]).length || a - b); if (ws.length) moves.push({ wild: ws[0] }); }
  return moves;
}
// returns {g, picks, events} or null if not possible / not the canonical way to reach this order
export function applyMacro(g0, m) {
  const g = cloneGame(g0); const P = g.P; const ev0 = g.events.length; const picks = [];
  const roots = m.wild != null ? [m.wild] : P.setTiles[m.target];
  let order = closure(g, roots);
  // keep the set's own tiles last so partial sets of other types are not completed early when avoidable
  if (m.target) order = order.filter(i => P.tiles[i].type !== m.target).concat(order.filter(i => P.tiles[i].type === m.target));
  for (const i of order) {
    if (!g.alive[i]) continue; // removed by a side effect (bomb/wild sweep)
    if (!canTap(g, i)) return null;
    pick(g, i); picks.push(i);
    if (g.status === "lost") return null;
    const newEv = g.events.slice(ev0);
    if (m.target) {
      if (g.cleared[m.target]) break;
      // another set completed by plain matching before the target: that order is explored by targeting it first
      if (newEv.some(e => e.via === "match" && e.type !== m.target)) return null;
    }
  }
  if (m.target && !g.cleared[m.target]) { if (g.status !== "won") return null; }
  return { g, picks, events: g.events.slice(ev0) };
}
function stateKey(g) {
  let k = ""; for (let i = 0; i < g.alive.length; i++) k += g.alive[i] ? (g.thawed[i] ? "1" : "2") : "0";
  return k + "|" + g.tray.join(",") + "|" + g.cap;
}
// Find one winning pick sequence (DFS over macro moves). Used for hints and tests.
export function solveOne(g0, budget = 50000) {
  const seen = new Set(); let nodes = 0;
  function rec(g) {
    if (g.status === "won") return [];
    if (++nodes > budget) return null;
    const k = stateKey(g); if (seen.has(k)) return null; seen.add(k);
    const ms = macroMoves(g).map(m => ({ m, r: applyMacro(g, m) })).filter(x => x.r);
    ms.sort((a, b) => a.r.g.tray.length - b.r.g.tray.length);
    for (const { r } of ms) { const rest = rec(r.g); if (rest) return r.picks.concat(rest); }
    return null;
  }
  const res = rec(cloneGame(g0));
  return { picks: res, nodes };
}

// Set dependency for collapsing orders: two sets are dependent if a tile of one overlaps (covers / is covered by) a tile
// of the other, or they are linked by a special rule (key->lock, frozen neighbours, bomb and extra-slot sets touch everything).
export function dependencies(P) {
  const dep = {}; for (const a of P.types) dep[a] = new Set();
  const link = (a, b) => { if (a !== b) { dep[a].add(b); dep[b].add(a); } };
  const T = P.tiles;
  for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
    const a = T[i].type, b = T[j].type; if (a === "wild" || b === "wild" || a === b) continue;
    if (T[i].z !== T[j].z && overlaps(T[i], T[j])) link(a, b);
    if (T[i].sp === "frozen" && adjacent(T[i], T[j])) link(a, b);
    if (T[j].sp === "frozen" && adjacent(T[i], T[j])) link(a, b);
  }
  for (const t of T) if (t.sp === "lock") link(t.type, T[t.key].type);
  for (const ty of P.types) if (P.setTiles[ty].some(i => T[i].sp === "bomb" || T[i].sp === "slot")) for (const o of P.types) link(ty, o);
  if (T.some(t => t.type === "wild")) for (const a of P.types) for (const b of P.types) link(a, b); // wilds can join any set
  return dep;
}
// (older pair-orientation counter, kept for reference; levels use countClasses below)
// Count distinct winning solutions up to "limit". A solution is the order in which sets get cleared; two orders are the same
// solution when one turns into the other by swapping neighbouring clears of independent sets (Mazurkiewicz trace equivalence).
// A trace is identified exactly by the relative order of every dependent pair, so we count distinct dependent-pair orientations.
export function countSolutions(level, opts = {}) {
  const limit = opts.limit ?? 4, budget = opts.budget ?? 200000;
  const g0 = newGame(level); const P = g0.P; const dep = dependencies(P);
  const memo = new Map(); let states = 0, aborted = false;
  function rec(g) {
    if (g.status === "won") return new Set([""]);
    const k = stateKey(g); const hit = memo.get(k); if (hit) return hit;
    if (++states > budget) { aborted = true; return new Set(); }
    const out = new Set();
    for (const m of macroMoves(g)) {
      const r = applyMacro(g, m); if (!r) continue;
      const sub = rec(r.g); if (!sub.size) continue;
      // orientation pairs created by this move's clears: each cleared set comes before every dependent set still uncleared
      const pairs = []; const clearedNow = { ...g.cleared };
      for (const e of r.events) { clearedNow[e.type] = true; for (const o of dep[e.type]) if (!clearedNow[o]) pairs.push(e.type + "<" + o); }
      for (const s of sub) { const all = s ? pairs.concat(s.split(" ")) : pairs; out.add(all.sort().join(" ")); if (out.size >= limit) break; }
      if (out.size >= limit || aborted) break;
    }
    memo.set(k, out); return out;
  }
  const res = rec(g0);
  return { count: aborted ? null : res.size, capped: res.size >= limit, states };
}

// Fairness for face-down tiles: a player who only looks at revealed faces (greedy: finish a pair, else start the face with
// most free copies, else the tile that uncovers most) must be able to win.
export function greedyVisibleWins(level) {
  const g = newGame(level); const P = g.P;
  for (let guard = 0; guard < 400 && g.status === "playing"; guard++) {
    const opts = tappable(g); if (!opts.length) return false;
    const tc = {}; g.tray.forEach(k => { const ty = P.tiles[k].type; tc[ty] = (tc[ty] || 0) + 1; });
    const fc = {}; opts.forEach(i => { const ty = P.tiles[i].type; fc[ty] = (fc[ty] || 0) + 1; });
    const wildInTray = g.tray.some(k => P.tiles[k].type === "wild");
    const score = (i) => { const ty = P.tiles[i].type; if (ty === "wild") return Object.values(tc).some(v => v === 2) ? 1000 : -50;
      let s = (tc[ty] || 0) * 200 + Math.min(3, (fc[ty] || 0) + (tc[ty] || 0)) * 30 + P.covers[i].length * 3;
      if ((tc[ty] || 0) === 1 && wildInTray) s += 500; if (g.tray.length >= g.cap - 2 && !tc[ty]) s -= 300; return s; };
    opts.sort((a, b) => score(b) - score(a) || a - b);
    pick(g, opts[0]);
  }
  return g.status === "won";
}

// ---------------- solution classes (the definition used for levels.json solutionCount) ----------------
// A winning solution is a sequence of set clears (macro moves; each clears one set, lazily picking only what is needed).
// Two solutions are the SAME if one can be turned into the other by repeatedly swapping two neighbouring clears X,Y that
// commute at that point: from the state before them, "X then Y" and "Y then X" are both legal and end in the identical state
// (same tiles left, same tray, same tray size, same frozen/locked status). Independent sets therefore collapse to one order;
// orders that the 7-slot tray forces apart stay distinct. solutionCount = number of such equivalence classes, computed
// exactly by dynamic programming over the state graph with a union-find per state.
export function countClasses(level, opts = {}) {
  const budget = opts.budget ?? 150000, maxClasses = opts.maxClasses ?? 64;
  const g0 = newGame(level);
  const memo = new Map(); let states = 0, aborted = false;
  const mkey = (m) => m.target != null ? m.target : "w" + m.wild;
  function visit(g) {
    const k = stateKey(g); const hit = memo.get(k); if (hit) return hit;
    if (g.status === "won") { const node = { k, n: 1, succ: new Map(), map: new Map() }; memo.set(k, node); return node; }
    if (++states > budget) { aborted = true; return { k, n: 0, succ: new Map(), map: new Map(), aborted: true }; }
    const node = { k, n: 0, succ: new Map(), map: new Map() }; memo.set(k, node);
    const kids = [];
    for (const m of macroMoves(g)) {
      const r = applyMacro(g, m); if (!r) continue;
      const child = visit(r.g); if (aborted) return node;
      if (child.many) { node.many = true; }
      node.succ.set(mkey(m), child.k);
      if (child.n > 0) kids.push({ mk: mkey(m), child });
    }
    if (node.many) return node;
    // union-find over (move, childClass)
    const id = new Map(); const parent = [];
    for (const { mk, child } of kids) for (let c = 0; c < child.n; c++) { id.set(mk + "#" + c, parent.length); parent.push(parent.length); }
    const find = (x) => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; };
    const union = (a, b) => { a = find(a); b = find(b); if (a !== b) parent[b] = a; };
    for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) {
      const A = kids[i], B = kids[j];
      const tA = A.child.succ.get(B.mk), tB = B.child.succ.get(A.mk);
      if (!tA || tA !== tB) continue;
      const T = memo.get(tA); if (!T || !T.n) continue;
      for (let c = 0; c < T.n; c++) {
        const ca = A.child.map.get(B.mk + "#" + c), cb = B.child.map.get(A.mk + "#" + c);
        if (ca == null || cb == null) continue;
        union(id.get(A.mk + "#" + ca), id.get(B.mk + "#" + cb));
      }
    }
    const rootId = new Map(); let n = 0;
    for (const [key, x] of id) { const r = find(x); if (!rootId.has(r)) rootId.set(r, n++); node.map.set(key, rootId.get(r)); }
    node.n = n; if (n > maxClasses) node.many = true;
    return node;
  }
  // the win node maps "nothing" -> class 0
  const root = visit(cloneGame(g0));
  for (const v of memo.values()) if (v.n === 1 && v.succ.size === 0) v.map.set("", 0);
  return { count: aborted || root.many ? null : root.n, states, aborted };
}

// ---------------- boosters ----------------
// Magnet: clears one plain set (same choice rule as the bomb).
export function magnet(g) { const ty = bombTarget(g); if (!ty) return null; onCleared(g, ty, "magnet", []); revealFree(g); if (!g.alive.some(a => a) && g.tray.every(k => g.P.tiles[k].type === "wild")) { g.tray = []; g.status = "won"; } return ty; }
// Shuffle: permute the faces of plain tiles still on the board, keeping the board winnable (checked with the solver).
export function shuffleFaces(g, rng, tries = 20) {
  const P = g.P; const ids = []; for (let i = 0; i < P.tiles.length; i++) if (g.alive[i] && !P.tiles[i].sp && P.tiles[i].type !== "wild") ids.push(i);
  const orig = ids.map(i => P.tiles[i].type);
  // faces live in the shared level prep, so a shuffle writes a per-game override map instead
  for (let t = 0; t < tries; t++) {
    const perm = orig.slice(); for (let i = perm.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [perm[i], perm[j]] = [perm[j], perm[i]]; }
    const g2 = withFaces(g, ids, perm); if (solveOne(g2, 8000).picks) return g2;
  }
  return null;
}
// Rebuild a game on a copy of the level where some tiles have new faces (used by shuffle).
export function withFaces(g, ids, faces) {
  const tiles = g.P.tiles.map(t => ({ ...t })); ids.forEach((i, k) => tiles[i].type = faces[k]);
  const lvl = { tiles, cap: g.P.cap }; const P = prepare(lvl);
  const g2 = cloneGame(g); g2.P = P; return g2;
}
