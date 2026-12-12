import { generateLevel, newState, isFree, applyPick, cloneState, shuffleBoard, magnet, solve, mulberry32, TRAY_SIZE, difficulty } from "./engine.js";
import { sfx, setMuted, isMuted } from "./sound.js";

const params0 = new URLSearchParams(location.search);
const ART_MODE = params0.get("art") === "squid" ? "squid" : "default";
const STORE = "mahjongMatch.v1" + (ART_MODE === "squid" ? ".squid" : "");
const SQ = "art/squid/";
const sq = (p) => SQ + p.replace(/.png$/, "@2x.png"); // Squid's PNGs at @2x density
// tile geometry in "units": default = CSS look (1 unit = pitch width); squid = Squid's pt grid (48x60 canvas, 46x56 pitch, lift -2,-4 per layer)
const GEO = ART_MODE === "squid" ? { px: 46, py: 56, ew: 48, eh: 60, lx: 2, ly: 4, edge: 0, maxPitch: 88 } : { px: 1, py: 1.25, ew: 1, eh: 1.25, lx: 0.07, ly: 0.07, edge: 10, maxPitch: 88 };
const BOOSTS = { shuffle: 2, magnet: 2, hint: 3, undo: 3 };
const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);

let ART = null, FACE_IDS = [];
let save = { level: 1, muted: false, game: null };
let gen = null, state = null, boosts = null, history = [], busy = false, hintId = null;

function load() { try { const s = JSON.parse(localStorage.getItem(STORE)); if (s && typeof s.level === "number") save = { ...save, ...s }; } catch (e) {} }
function persist() {
  if (state && state.status === "playing") {
    save.game = { level: state.level, seed: state.seed, alive: state.tiles.map(t => t.alive ? 1 : 0), types: state.tiles.map(t => t.type), tray: state.tray, boosts, cleared: state.cleared };
  } else save.game = null;
  try { localStorage.setItem(STORE, JSON.stringify(save)); } catch (e) {}
}
const newSeed = () => (crypto.getRandomValues(new Uint32Array(1))[0]) >>> 0;

function startLevel(level, seed, restore) {
  gen = generateLevel(level, seed, FACE_IDS);
  state = newState(gen);
  boosts = { ...BOOSTS };
  history = [];
  hintId = null;
  if (restore) {
    restore.alive.forEach((a, i) => { if (state.tiles[i]) state.tiles[i].alive = !!a; });
    restore.types.forEach((t, i) => { if (state.tiles[i]) state.tiles[i].type = t; });
    state.tray = restore.tray || []; state.cleared = restore.cleared || 0;
    boosts = { ...BOOSTS, ...(restore.boosts || {}) };
  }
  save.level = level; persist();
  layoutBoard(); render();
}

// ---------- layout ----------
let geo = null;
function layoutBoard() {
  const wrap = $("boardWrap");
  const W = wrap.clientWidth, H = wrap.clientHeight;
  const ts = state.tiles;
  const minX = Math.min(...ts.map(t => t.x)), maxX = Math.max(...ts.map(t => t.x)) + 2;
  const minY = Math.min(...ts.map(t => t.y)), maxY = Math.max(...ts.map(t => t.y)) + 2;
  const maxZ = Math.max(...ts.map(t => t.z));
  const colsT = (maxX - minX) / 2, rowsT = (maxY - minY) / 2;
  const g = GEO, pad = 8;
  const needW = colsT * g.px + (g.ew - g.px) + maxZ * g.lx, needH = rowsT * g.py + (g.eh - g.py) + maxZ * g.ly;
  let u = Math.min((W - 2 * pad - g.edge) / needW, (H - 2 * pad - g.edge) / needH);
  u = Math.min(u, g.maxPitch / g.px);
  const tw = g.px * u, th = g.py * u, dx = g.lx * u, dy = g.ly * u;
  const bw = needW * u, bh = needH * u;
  geo = { tw, th, dx, dy, minX, minY, maxZ, ox: Math.round((W - bw) / 2 + maxZ * dx), oy: Math.round((H - bh) / 2 + maxZ * dy) };
  document.documentElement.style.setProperty("--tile-w", (g.ew * u).toFixed(1) + "px");
  document.documentElement.style.setProperty("--tile-h", (g.eh * u).toFixed(1) + "px");
}
function faceImg(type) { const img = document.createElement("img"); img.src = ART.faces[type]; img.alt = type; img.draggable = false; return img; }
function tileEl(t) {
  const el = document.createElement("div");
  el.className = "tile"; el.dataset.id = t.id; el.dataset.type = t.type;
  el.appendChild(faceImg(t.type));
  return el;
}

// ---------- render ----------
function render(matchedTray) {
  $("levelLabel").textContent = "Level " + state.level;
  const board = $("board"); board.textContent = "";
  for (const t of state.tiles) {
    if (!t.alive) continue;
    const el = tileEl(t);
    el.style.left = (geo.ox + (t.x - geo.minX) / 2 * geo.tw - t.z * geo.dx).toFixed(1) + "px";
    el.style.top = (geo.oy + (t.y - geo.minY) / 2 * geo.th - t.z * geo.dy).toFixed(1) + "px";
    el.style.zIndex = String(t.z * 100 + t.y);
    if (!isFree(state, t.id)) el.classList.add("covered");
    if (hintId === t.id) el.classList.add("hint");
    board.appendChild(el);
  }
  const tray = $("tray"); const prevIds = new Set([...tray.querySelectorAll(".tile")].map(e => e.dataset.id));
  tray.textContent = "";
  const items = matchedTray || state.tray;
  for (let k = 0; k < TRAY_SIZE; k++) {
    const slot = document.createElement("div"); slot.className = "slot";
    const it = items[k];
    if (it) { const el = tileEl({ id: it.id, type: it.type }); if (!prevIds.has(String(it.id))) el.classList.add("new"); if (it.matched) el.classList.add("matched"); slot.appendChild(el); }
    tray.appendChild(slot);
  }
  for (const b of document.querySelectorAll(".boost")) {
    const n = boosts[b.dataset.b]; b.querySelector(".badge").textContent = n; b.classList.toggle("empty", n <= 0);
    if (ART_MODE === "squid") { const img = b.querySelector(".ico img"); const want = sq("ui/boosters/booster_" + b.dataset.b + (n <= 0 ? "_disabled" : "") + ".png"); if (img && !img.src.endsWith(want)) img.src = want; }
  }
  renderSound();
}
function renderSound() {
  $("bSound").innerHTML = isMuted()
    ? '<svg viewBox="0 0 24 24"><path d="M4 9h4l5-4v14l-5-4H4z" fill="currentColor"/><path d="M16 9l5 6M21 9l-5 6" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>'
    : '<svg viewBox="0 0 24 24"><path d="M4 9h4l5-4v14l-5-4H4z" fill="currentColor"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>';
  $("mSound").textContent = "Sound: " + (isMuted() ? "Off" : "On");
}

// ---------- actions ----------
function snapshot() { history.push({ tiles: state.tiles.map(t => ({ alive: t.alive, type: t.type })), tray: state.tray.map(x => ({ ...x })), cleared: state.cleared }); if (history.length > 200) history.shift(); }
function restoreSnap(s) { s.tiles.forEach((x, i) => { state.tiles[i].alive = x.alive; state.tiles[i].type = x.type; }); state.tray = s.tray; state.cleared = s.cleared; state.status = "playing"; }

function pick(id) {
  if (busy || state.status !== "playing") return false;
  if (!isFree(state, id)) { sfx.nope(); return false; }
  snapshot(); hintId = null;
  const before = state.tray.map(x => ({ ...x }));
  const type = state.tiles[id].type;
  const res = applyPick(state, id);
  sfx.tap();
  if (res.cleared) {
    // show the three together for a moment, then clear
    const shown = before.slice(); let at = shown.length; for (let k = shown.length - 1; k >= 0; k--) if (shown[k].type === type) { at = k + 1; break; }
    shown.splice(at, 0, { id, type }); shown.forEach(x => { if (x.type === type) x.matched = true; });
    busy = true; render(shown);
    setTimeout(() => { busy = false; sfx.clear(); render(); after(); }, 260);
  } else { render(); after(); }
  persist();
  return true;
}
function after() {
  if (state.status === "won") { sfx.win(); $("winText").textContent = "You cleared level " + state.level + "."; setTimeout(() => show("ovWin"), 250); }
  else if (state.status === "lost") { sfx.lose(); setTimeout(() => show("ovLose"), 300); }
  persist();
}
function useBoost(name) {
  if (busy || state.status !== "playing") return;
  if (boosts[name] <= 0) { sfx.nope(); return; }
  if (name === "undo") { if (!history.length) { sfx.nope(); return; } restoreSnap(history.pop()); }
  else if (name === "shuffle") { snapshot(); shuffleBoard(state, mulberry32(newSeed())); }
  else if (name === "magnet") { snapshot(); if (!magnet(state)) { history.pop(); sfx.nope(); return; } }
  else if (name === "hint") { hintId = findHint(); if (hintId == null) { sfx.nope(); return; } }
  boosts[name]--; sfx.boost(); hintId = name === "hint" ? hintId : null;
  render(); after();
}
function findHint() {
  const r = solve(state, { maxNodes: 15000 });
  if (r.moves && r.moves.length) return r.moves[0];
  const free = state.tiles.filter(t => isFree(state, t.id));
  const inTray = new Set(state.tray.map(x => x.type));
  const m = free.find(t => inTray.has(t.type)); return (m || free[0] || {}).id ?? null;
}
function continueWithUndo() {
  // take back the last three tiles (or as many moves as there are)
  for (let k = 0; k < 3 && history.length; k++) restoreSnap(history.pop());
  state.status = "playing"; hide("ovLose"); render(); persist();
}

// ---------- overlays ----------
function show(id) { $(id).classList.add("show"); }
function hide(id) { $(id).classList.remove("show"); }
function hideAll() { document.querySelectorAll(".overlay").forEach(o => o.classList.remove("show")); }
function updateStart() { $("bPlay").textContent = save.game ? "Continue level " + save.game.level : "Play level " + save.level; }

function bind() {
  $("board").addEventListener("click", (e) => { const el = e.target.closest(".tile"); if (el) pick(+el.dataset.id); });
  document.querySelectorAll(".boost").forEach(b => b.addEventListener("click", () => useBoost(b.dataset.b)));
  const toggleSound = () => { setMuted(!isMuted()); save.muted = isMuted(); persist(); renderSound(); sfx.tap(); };
  $("bSound").onclick = toggleSound; $("mSound").onclick = toggleSound;
  $("bMenu").onclick = () => show("ovMenu");
  $("mClose").onclick = () => hide("ovMenu");
  $("mRestart").onclick = () => { hideAll(); startLevel(state.level, newSeed()); };
  $("mHow").onclick = () => show("ovHow");
  $("bHow").onclick = () => show("ovHow");
  $("bHowClose").onclick = () => hide("ovHow");
  $("bBack").onclick = () => { persist(); updateStart(); show("ovStart"); };
  $("bPlay").onclick = () => {
    hideAll();
    if (state && state.status === "playing" && save.game && save.game.seed === state.seed) { layoutBoard(); render(); return; }
    if (save.game) startLevel(save.game.level, save.game.seed, save.game); else startLevel(save.level, newSeed());
  };
  $("bNewGame").onclick = () => { hideAll(); startLevel(save.level, newSeed()); };
  $("bNext").onclick = () => { hideAll(); startLevel(state.level + 1, newSeed()); };
  $("bRetry").onclick = () => { hideAll(); startLevel(state.level, newSeed()); };
  $("bContinue").onclick = continueWithUndo;
  addEventListener("resize", () => { if (state) { layoutBoard(); render(); } });
}

// Squid's UI chrome (only with ?art=squid): swap icons for Squid's PNGs; CSS under body.art-squid does the rest.
function applySquidChrome() {
  document.body.classList.add("art-squid");
  const st = document.documentElement.style;
  const vars = { "--sq-tray": "ui/tray/tray_frame.png", "--sq-slot": "ui/tray/tray_slot.png", "--sq-plate": "ui/header/level_plate.png",
    "--sq-badge": "ui/boosters/badge_blank.png", "--sq-blocked": "tiles/base/overlay_blocked.png", "--sq-hint": "tiles/base/overlay_hint.png", "--sq-select": "tiles/base/overlay_select.png",
    "--sq-win": "ui/panels/panel_win_9slice.png", "--sq-lose": "ui/panels/panel_lose_9slice.png", "--sq-stars": "ui/panels/panel_overlay_stars.png", "--sq-traypic": "ui/panels/panel_overlay_tray.png",
    "--sq-btn-green": "ui/panels/btn_green_blank.png", "--sq-btn-orange": "ui/panels/btn_orange_blank.png", "--sq-btn-blue": "ui/panels/btn_blue_blank.png" };
  for (const k in vars) st.setProperty(k, 'url("' + sq(vars[k]) + '")');
  st.setProperty("--sq-bg", 'url("' + SQ + 'ui/background/bg_full_portrait@3x.png")');
  $("bBack").innerHTML = '<img alt="" src="' + sq("ui/header/btn_back.png") + '">';
  $("bMenu").innerHTML = '<img alt="" src="' + sq("ui/header/btn_menu.png") + '">';
  document.querySelectorAll(".boost").forEach(b => b.querySelector(".ico").innerHTML = '<img alt="" src="' + sq("ui/boosters/booster_" + b.dataset.b + ".png") + '">');
  const logo = ["tiles/full/tile_dot_1.png", "tiles/full/tile_animal_panda.png", "tiles/full/tile_flower_lotus.png"];
  document.querySelectorAll(".ltile").forEach((el, i) => { el.innerHTML = '<img alt="" src="' + sq(logo[i]) + '">'; });
  $("ovWin").querySelector(".panel").classList.add("sq-win");
  $("ovLose").querySelector(".panel").classList.add("sq-lose");
  const ff = new FontFace("Fredoka", 'url("' + SQ + 'fonts/Fredoka-VariableFont_wdth,wght.ttf")', { weight: "300 700" });
  ff.load().then(f => document.fonts.add(f)).catch(() => {});
}
async function main() {
  load(); setMuted(save.muted);
  if (ART_MODE === "squid") {
    const sj = await (await fetch(SQ + "faces.json")).json();
    ART = { faces: Object.fromEntries(sj.faces.map(f => [f.id, sq(f.full)])) };
    applySquidChrome();
  } else {
    ART = await (await fetch("art/faces.json")).json();
    if (ART.ui && ART.ui.felt) document.body.style.background = "url(" + ART.ui.felt + ") center/cover";
  }
  FACE_IDS = Object.keys(ART.faces);
  bind(); renderSound();
  // test/debug hooks: ?level=N&seed=S starts that exact layout
  if (params.has("seed")) { hideAll(); startLevel(+(params.get("level") || 1), +params.get("seed") >>> 0); }
  else { updateStart(); if (save.game) startLevel(save.game.level, save.game.seed, save.game); else startLevel(save.level, newSeed()); show("ovStart"); }
  window.__mm = { artMode: ART_MODE, get state() { return state; }, get gen() { return gen; }, pick, useBoost, solve: () => solve(state, { maxNodes: 200000 }), difficulty };
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("./sw.js", { scope: "./" }).catch(() => {});
}
main();
