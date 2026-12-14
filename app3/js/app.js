import { newGame, pick, canTap, blockedReason, isFree, cloneGame, solveOne, magnet, shuffleFaces, mulberry32, revealFree, tappable } from "./engine2.js";
import { dailyLevel } from "./levelgen.js";
import { sfx, setMuted, isMuted } from "./sound.js";

const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
// Squid's art is the default (approved by Dustin for the preview). ?art=placeholder shows the old placeholder art (debug).
const ART_MODE = params.get("art") === "placeholder" ? "default" : "squid";
const STORE = "mahjongMatch.v3" + (ART_MODE === "squid" ? "" : ".placeholder");
const SQ = "art/squid/";
const sq = (p) => SQ + p.replace(/\.png$/, "@2x.png");
const GEO = ART_MODE === "squid" ? { px: 46, py: 56, ew: 48, eh: 60, lx: 2, ly: 4, edge: 0 } : { px: 1, py: 1.25, ew: 1, eh: 1.25, lx: 0.07, ly: 0.07, edge: 10 };
const FREE = { shuffle: 1, magnet: 1, hint: 2, undo: 3 };
const PRICES = { shuffle: 40, magnet: 60, hint: 30, undo: 30 };
const SKINS = [{ id: "classic", name: "Classic", stars: 0, sw: "#fbf6e6" }, { id: "jade", name: "Jade", stars: 20, sw: "#d9eedc" }, { id: "ivorynavy", name: "Ivory navy", stars: 45, sw: "#1e2f5c" }];
const BGS = [{ id: "teal", name: "Teal", stars: 0, sw: "#1a7a70" }, { id: "coral", name: "Coral", stars: 10, sw: "#c9634f" }, { id: "indigo", name: "Indigo", stars: 30, sw: "#2b2f6b" }];
const CARDS = {
  basics: ["How to play", "Tap bright tiles to move them up to the tray. Three alike disappear. A tile is bright only when nothing is on top of it and its left or right side is open. Dimmed tiles are blocked. Don't let the tray fill up.", null],
  boosters: ["Helpers", "Shuffle, Magnet, Hint and Undo are at the bottom, free every level. Use fewer for more stars.", null],
  slot: ["Extra slot", "Match the set with the +1 tile to get an 8th tray space for the rest of the level.", "slot"],
  facedown: ["Hidden tiles", "A tile with a ? shows its face as soon as nothing covers it.", "facedown"],
  wild: ["Wild tiles", "A wild tile finishes any pair in the tray. If no pair is there, it waits for one.", "wild"],
  frozen: ["Frozen tiles", "Frozen tiles can't be tapped. Match a set right next to one to thaw it.", "frozen"],
  lock: ["Lock and key", "A locked tile opens after you clear the set that has the key tile.", "lock"],
  bomb: ["Bomb", "Match the bomb's set and it clears one more set for free.", "bomb"],
};

let LEVELS = [], DAILY = [], FACE_LIST = [], SQFACES = null;
let save = { v: 2, unlocked: 1, stars: {}, coins: 0, inv: { shuffle: 0, magnet: 0, hint: 0, undo: 0 }, settings: { sound: true, large: false, motion: false }, skin: "classic", bg: "teal", seen: {}, daily: {} };
let cur = null, g = null, history = [], free = null, used = 0, undos = 0, taps = 0, streak = 0, lastClearTap = -99, earned = 0, hintId = null, busy = false, geo = null, bounds = null;

function load() { try { const s = JSON.parse(localStorage.getItem(STORE)); if (s && s.v === 2) save = { ...save, ...s, inv: { ...save.inv, ...(s.inv || {}) }, settings: { ...save.settings, ...(s.settings || {}) } }; } catch (e) {} }
function persist() { try { localStorage.setItem(STORE, JSON.stringify(save)); } catch (e) {} }
const totalStars = () => Object.values(save.stars).reduce((a, b) => a + b, 0);
const todayNum = () => { const d = new Date(); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); };

function decode(rec) { return { n: rec.n, tut: rec.tut, solutionCount: rec.solutionCount, tiles: rec.tiles.map(a => { const t = { x: a[0], y: a[1], z: a[2], type: a[3] }; if (a[4]) t.sp = a[4]; if (a[5] != null) t.key = a[5]; return t; }) }; }

// ---------- art ----------
function facePerm(seed) { const r = mulberry32(seed * 977 + 13); const a = FACE_LIST.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
let PERM = [];
function faceSrc(type) {
  if (type === "wild") return ART_MODE === "squid" ? sq("tiles/special/face_special_wild.png") : "art/special/wild.svg";
  const id = PERM[parseInt(type.slice(1)) % PERM.length];
  return ART_MODE === "squid" ? sq(SQFACES[id]) : "art/faces/" + id + ".svg";
}
const SP = ART_MODE === "squid" ? {
  bomb: sq("ui/special/icon_bomb.png"), key: sq("ui/special/icon_key.png"), slot: sq("ui/special/icon_slot_plus.png"), iceIcon: sq("ui/special/icon_ice.png"),
  lock: sq("tiles/special/overlay_lock.png"), lockOpen: sq("tiles/special/overlay_lock_open.png"), ice: sq("tiles/special/overlay_ice.png"), back: sq("tiles/special/tile_back_hidden.png"), lockIcon: sq("ui/special/icon_lock.png"), wildIcon: sq("ui/special/icon_wild.png") } : {
  bomb: "art/special/badge-bomb.svg", key: "art/special/badge-key.svg", slot: "art/special/badge-slot.svg", iceIcon: "art/special/badge-ice.svg",
  lock: "art/special/badge-lock.svg", lockOpen: "art/special/badge-lock-open.svg", ice: "art/special/ice.svg", back: "art/special/back.svg", lockIcon: "art/special/badge-lock.svg", wildIcon: "art/special/wild.svg" };
function skinBase() { return ART_MODE !== "squid" ? null : save.skin === "classic" ? sq("tiles/base/tile_base.png") : sq("tiles/skins/" + save.skin + "/" + save.skin + "_tile_base.png"); }
function img(src, cls) { const i = document.createElement("img"); i.src = src; i.alt = ""; i.draggable = false; if (cls) i.className = cls; return i; }
function tileEl(t, state) {
  const el = document.createElement("div"); el.className = "tile"; el.dataset.id = t.id;
  const hidden = state && !state.revealed;
  if (ART_MODE === "squid") { if (hidden) el.appendChild(img(SP.back, "face")); else { el.appendChild(img(skinBase(), "ovl base")); el.appendChild(img(faceSrc(t.type), "ovl face")); } }
  else if (hidden) { el.classList.add("fd"); el.appendChild(img(SP.back, "face")); }
  else el.appendChild(img(faceSrc(t.type), "face"));
  if (!hidden) {
    if (t.sp === "bomb") el.appendChild(img(SP.bomb, "bdg"));
    if (t.sp === "key") el.appendChild(img(SP.key, "bdg"));
    if (t.sp === "slot") el.appendChild(img(SP.slot, "bdg"));
  }
  if (t.sp === "lock" && state) { const open = state.open; if (ART_MODE === "squid") el.appendChild(img(open ? SP.lockOpen : SP.lock, "ovl")); else el.appendChild(img(open ? SP.lockOpen : SP.lock, "bdg")); if (!open) el.classList.add("locked"); }
  if (t.sp === "frozen" && state && !state.thawed) { el.appendChild(img(SP.ice, "ovl")); if (ART_MODE !== "squid") el.appendChild(img(SP.iceIcon, "bdg")); }
  return el;
}

// ---------- screens ----------
function showScreen(id) { document.querySelectorAll(".screen").forEach(s => s.classList.toggle("show", s.id === id)); }
function show(id) { $(id).classList.add("show"); }
function hide(id) { $(id).classList.remove("show"); }
function hideAll() { document.querySelectorAll(".overlay").forEach(o => o.classList.remove("show")); }
let toastT = 0; function toast(msg) { const t = $("toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove("show"), 2200); }

function renderMap() {
  $("coinNum").textContent = save.coins; $("starsTotal").textContent = "★ " + totalStars();
  const dn = todayNum(); $("bDaily").classList.toggle("done", !!save.daily[dn]); $("dailyLbl").textContent = save.daily[dn] ? "Daily done ✓" : "Daily puzzle";
  const box = $("mapPath"); box.textContent = "";
  const W = $("mapScroll").clientWidth || 390, STEP = 92, N = LEVELS.length, H = N * STEP + 160;
  box.style.height = H + "px";
  const xOf = (y) => W / 2 + Math.min(70, W * 0.2) * Math.sin(2 * Math.PI * y / 640);
  const pts = [];
  for (let n = 1; n <= N; n++) {
    const y = H - 80 - (n - 1) * STEP, x = xOf(y); pts.push([x, y]);
    const node = document.createElement("button"); node.className = "node"; node.style.left = x + "px"; node.style.top = y + "px"; node.dataset.n = n;
    const st = save.stars[n] || 0, locked = n > save.unlocked, current = n === save.unlocked;
    if (locked) node.classList.add("locked"); else if (current) node.classList.add("current");
    node.innerHTML = "<span>" + (locked ? "" : n) + "</span>";
    if (locked) node.setAttribute("aria-label", "Level " + n + " locked"); else node.setAttribute("aria-label", "Level " + n + (st ? ", " + st + " stars" : ""));
    if (!locked && !current) { const s = document.createElement("div"); s.className = "nst"; s.innerHTML = "★".repeat(st) + '<span class="e">' + "★".repeat(3 - st) + "</span>"; node.appendChild(s); }
    if (ART_MODE === "squid") node.style.backgroundImage = 'url("' + sq("ui/map/" + (locked ? "node_locked" : current ? "node_current" : "node_completed_s" + st) + ".png") + '")';
    const lv = LEVELS[n - 1]; const tut = lv.tut && CARDS[lv.tut] && CARDS[lv.tut][2];
    if (tut) { const tg = document.createElement("span"); tg.className = "tag"; const k = tut === "lock" ? "lockIcon" : tut === "frozen" ? "iceIcon" : tut === "facedown" ? "back" : tut === "wild" ? "wildIcon" : tut; tg.appendChild(img(SP[k])); node.appendChild(tg); }
    if (locked) node.disabled = true; else node.onclick = () => startLevel(n);
    box.appendChild(node);
  }
  if (ART_MODE !== "squid") {
    const ns = "http://www.w3.org/2000/svg"; const svg = document.createElementNS(ns, "svg"); svg.setAttribute("class", "route"); svg.setAttribute("width", W); svg.setAttribute("height", H);
    const pl = document.createElementNS(ns, "polyline"); pl.setAttribute("points", pts.map(p => p.join(",")).join(" ")); pl.setAttribute("fill", "none"); pl.setAttribute("stroke", "rgba(255,243,208,.55)"); pl.setAttribute("stroke-width", "10"); pl.setAttribute("stroke-dasharray", "2 16"); pl.setAttribute("stroke-linecap", "round");
    svg.appendChild(pl); box.prepend(svg);
  } else box.style.backgroundImage = 'url("' + SQ + 'ui/map/map_path_tile@2x.png")';
  const cy = H - 80 - (save.unlocked - 1) * STEP; $("mapScroll").scrollTop = Math.max(0, cy - $("mapScroll").clientHeight / 2);
}
function openMap() { hideAll(); renderMap(); showScreen("scrMap"); }

function renderDaily() {
  const d = new Date(); const dn = todayNum();
  $("bigMon").textContent = d.toLocaleString("en-US", { month: "short" }).toUpperCase(); $("bigNum").textContent = d.getDate();
  $("dailyTitle").textContent = "Daily puzzle";
  $("dailyText").textContent = save.daily[dn] ? "You finished today's puzzle. Come back tomorrow for a new one!" : "A new puzzle every day. Same puzzle for everyone today.";
  $("bDailyPlay").textContent = save.daily[dn] ? "Play it again" : "Play today's puzzle";
  const wk = $("week"); wk.textContent = "";
  for (let k = 6; k >= 0; k--) { const x = new Date(d); x.setDate(d.getDate() - k); const n = x.getFullYear() * 10000 + (x.getMonth() + 1) * 100 + x.getDate();
    const e = document.createElement("div"); e.className = "wd" + (k === 0 ? " today" : "") + (save.daily[n] ? " done" : ""); e.innerHTML = "<small>" + x.toLocaleString("en-US", { weekday: "short" }) + "</small>" + (save.daily[n] ? "✓" : x.getDate()); wk.appendChild(e); }
}

// ---------- game ----------
function startLevel(n) {
  const lv = LEVELS[n - 1]; cur = { kind: "level", n, level: { tiles: lv.tiles }, seed: n, tut: lv.tut };
  beginGame();
  if (lv.tut && !save.seen[lv.tut]) showCard(lv.tut);
}
function startDaily() {
  const dn = todayNum(); const lv = dailyLevel(dn, DAILY); cur = { kind: "daily", n: dn, level: { tiles: lv.tiles }, seed: dn % 100000 };
  beginGame();
}
function beginGame() {
  hideAll(); PERM = facePerm(cur.seed);
  g = newGame(cur.level); revealFree(g);
  history = []; free = { ...FREE }; used = 0; undos = 0; taps = 0; streak = 0; lastClearTap = -99; earned = 0; hintId = null;
  showScreen("scrGame"); layoutBoard(); render();
}
function layoutBoard() {
  const wrap = $("boardWrap"); const W = wrap.clientWidth, H = wrap.clientHeight; const ts = cur.level.tiles;
  const minX = Math.min(...ts.map(t => t.x)), maxX = Math.max(...ts.map(t => t.x)) + 2, minY = Math.min(...ts.map(t => t.y)), maxY = Math.max(...ts.map(t => t.y)) + 2, maxZ = Math.max(...ts.map(t => t.z));
  const colsT = (maxX - minX) / 2, rowsT = (maxY - minY) / 2, G = GEO, pad = save.settings.large ? 3 : 8;
  const needW = colsT * G.px + (G.ew - G.px) + maxZ * G.lx, needH = rowsT * G.py + (G.eh - G.py) + maxZ * G.ly;
  let u = Math.min((W - 2 * pad - G.edge) / needW, (H - 2 * pad - G.edge) / needH); u = Math.min(u, (save.settings.large ? 110 : 90) / G.px);
  geo = { tw: G.px * u, th: G.py * u, dx: G.lx * u, dy: G.ly * u, minX, minY, ox: Math.round((W - needW * u) / 2 + maxZ * G.lx * u), oy: Math.round((H - needH * u) / 2 + maxZ * G.ly * u) };
  document.documentElement.style.setProperty("--tile-w", (G.ew * u).toFixed(1) + "px"); document.documentElement.style.setProperty("--tile-h", (G.eh * u).toFixed(1) + "px");
}
function render(shownTray) {
  $("levelLabel").textContent = cur.kind === "daily" ? "Daily" : "Level " + cur.n;
  const board = $("board"); board.textContent = ""; const P = g.P;
  for (const t of P.tiles) {
    if (!g.alive[t.id]) continue;
    const el = tileEl(t, { revealed: g.revealed[t.id], thawed: g.thawed[t.id], open: t.sp === "lock" ? !!g.cleared[P.tiles[t.key].type] : true });
    el.style.left = (geo.ox + (t.x - geo.minX) / 2 * geo.tw - t.z * geo.dx).toFixed(1) + "px";
    el.style.top = (geo.oy + (t.y - geo.minY) / 2 * geo.th - t.z * geo.dy).toFixed(1) + "px";
    el.style.zIndex = String(t.z * 100 + t.y);
    if (!isFree(g, t.id)) el.classList.add("covered");
    if (hintId === t.id) el.classList.add("hint");
    board.appendChild(el);
  }
  const tray = $("tray"); const prev = new Set([...tray.querySelectorAll(".tile")].map(e => e.dataset.id)); tray.textContent = ""; tray.classList.toggle("cap8", g.cap > 7);
  const items = shownTray || g.tray.map(id => ({ id }));
  for (let k = 0; k < g.cap; k++) { const slot = document.createElement("div"); slot.className = "slot"; const it = items[k];
    if (it) { const el = tileEl(P.tiles[it.id], null); if (!prev.has(String(it.id))) el.classList.add("new"); if (it.matched) el.classList.add("matched"); slot.appendChild(el); }
    tray.appendChild(slot); }
  for (const b of document.querySelectorAll(".boost")) { const n = free[b.dataset.b] + save.inv[b.dataset.b]; b.querySelector(".badge").textContent = n; b.classList.toggle("empty", n <= 0);
    if (ART_MODE === "squid") { const im = b.querySelector(".ico img"); const want = sq("ui/boosters/booster_" + b.dataset.b + (n <= 0 ? "_disabled" : "") + ".png"); if (im && !im.src.endsWith(want)) im.src = want; } }
  renderSound();
}
function renderSound() { $("bSound").innerHTML = isMuted() ? '<svg viewBox="0 0 24 24"><path d="M4 9h4l5-4v14l-5-4H4z" fill="currentColor"/><path d="M16 9l5 6M21 9l-5 6" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>' : '<svg viewBox="0 0 24 24"><path d="M4 9h4l5-4v14l-5-4H4z" fill="currentColor"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>'; }

const REASONS = { covered: "Blocked: another tile is on top of it.", side: "Blocked: its left or right side must be open.", frozen: "This tile is frozen. Match a set right next to it to thaw it.", locked: "This tile is locked. Clear the set with the key tile first." };
function tapTile(id) {
  if (busy || g.status !== "playing") return false;
  const why = blockedReason(g, id); if (why) { if (why !== "covered" && why !== "side") sfx.nope(); if (REASONS[why]) toast(REASONS[why]); return false; } // blocked taps do nothing but a soft message
  history.push(cloneGame(g)); if (history.length > 200) history.shift();
  hintId = null; const ev0 = g.events.length; const capBefore = g.cap;
  const trayBefore = g.tray.slice();
  pick(g, id); taps++; sfx.tap();
  const evs = g.events.slice(ev0);
  if (evs.length) {
    // combo = matches close together, counted in taps (no timers): the next match within 3 taps keeps the streak going
    streak = (taps - lastClearTap <= 3) ? streak + 1 : 1; lastClearTap = taps;
    if (streak >= 2) { const x = Math.min(streak, 5), bonus = x - 1; earned += bonus; showCombo(x, bonus); }
    if (evs.some(e => e.via === "bomb")) toast("Bomb! It cleared another set.");
    else if (evs.some(e => e.via === "wild")) toast("The wild tile finished a pair.");
    if (g.cap > capBefore) toast("Extra slot! Your tray has 8 spaces now.");
    // briefly show the matched tiles
    const P = g.P; const ty = evs[0].type; const shown = trayBefore.concat([id]).map(k => ({ id: k, matched: P.tiles[k].type === ty || P.tiles[k].type === "wild" }));
    busy = true; render(shown.slice(0, g.cap));
    setTimeout(() => { busy = false; sfx.clear(); render(); after(); }, save.settings.motion ? 60 : 280);
  } else { render(); after(); }
  return true;
}
let comboT = 0; function showCombo(x, bonus) { const c = $("combo"); c.textContent = "Combo x" + x + "  +" + bonus; if (ART_MODE === "squid") document.documentElement.style.setProperty("--sq-combo", 'url("' + sq("ui/combo/combo_plate_x" + x + ".png") + '")'); c.classList.add("show"); clearTimeout(comboT); comboT = setTimeout(() => c.classList.remove("show"), 1100); }
function starsFor() { const helpers = used + undos; if (helpers === 0) return 3; if (helpers <= 2) return 2; return 1; }
function after() {
  if (g.status === "won") {
    const st = starsFor(); sfx.win();
    let gain = earned, txt = "";
    if (cur.kind === "level") { const prev = save.stars[cur.n] || 0; if (st > prev) { gain += 10 * (st - prev); save.stars[cur.n] = st; } save.unlocked = Math.max(save.unlocked, Math.min(LEVELS.length, cur.n + 1)); txt = "You cleared level " + cur.n + "."; $("bNext").style.display = cur.n < LEVELS.length ? "" : "none"; $("winTitle").textContent = "Level complete!"; }
    else { if (!save.daily[cur.n]) gain += 30; save.daily[cur.n] = Math.max(save.daily[cur.n] || 0, st); txt = "Today's puzzle is done!"; $("bNext").style.display = "none"; $("winTitle").textContent = "Daily complete!"; }
    save.coins += gain; persist();
    $("winStars").innerHTML = "★".repeat(st) + '<span class="e">' + "★".repeat(3 - st) + "</span>";
    $("winText").textContent = txt + " +" + gain + " coins.";
    setTimeout(() => show("ovWin"), 300);
  } else if (g.status === "lost") { sfx.lose(); setTimeout(() => show("ovLose"), 300); }
}
function useBoost(name) {
  if (busy || g.status !== "playing") return;
  const have = free[name] + save.inv[name]; if (have <= 0) { sfx.nope(); toast("Out of " + name + ". Get more in the Shop."); return; }
  if (name === "undo") { if (!history.length) { sfx.nope(); return; } g = history.pop(); undos++; }
  else if (name === "shuffle") { const g2 = shuffleFaces(g, mulberry32(Date.now() >>> 0)); if (!g2) { toast("Couldn't find a better mix."); return; } history.push(cloneGame(g)); g = g2; used++; }
  else if (name === "magnet") { const s = cloneGame(g); if (!magnet(g)) { sfx.nope(); toast("Nothing for the magnet to pull."); return; } history.push(s); used++; }
  else if (name === "hint") { const r = solveOne(g, 15000); hintId = r.picks && r.picks.length ? r.picks[0] : (tappable(g)[0] ?? null); if (hintId == null) return; used++; }
  if (free[name] > 0) free[name]--; else { save.inv[name]--; persist(); }
  sfx.boost(); render(); after();
}
function continueWithUndo() { for (let k = 0; k < 3 && history.length; k++) g = history.pop(); g.status = "playing"; hide("ovLose"); render(); }

function showCard(id) {
  const c = CARDS[id]; $("cardTitle").textContent = c[0]; $("cardText").textContent = c[1];
  const art = $("cardArt"); art.textContent = "";
  const t = { id: -1, type: "f0", sp: c[2] === "facedown" ? null : c[2] === "wild" ? "wild" : c[2] };
  if (c[2] === "wild") t.type = "wild";
  const st = { revealed: c[2] !== "facedown", thawed: c[2] !== "frozen", open: false };
  if (ART_MODE === "squid" && c[2]) { const big = { bomb: "bomb", wild: "wild", frozen: "ice", lock: "lock", slot: "slot", facedown: "hidden" }[c[2]]; art.appendChild(img(sq("ui/cards/card_bigtile_" + big + ".png"))); art.firstChild.style.width = "100%"; }
  else art.appendChild(tileEl(t, st));
  save.seen[id] = true; persist(); show("ovCard");
}

// ---------- shop & settings ----------
function renderShop() {
  $("shopCoins").textContent = save.coins; const sb = $("shopBoosts"); sb.textContent = "";
  for (const k of Object.keys(PRICES)) { const row = document.createElement("div"); row.className = "row"; row.innerHTML = "<span>" + k[0].toUpperCase() + k.slice(1) + " +1 <small>(have " + save.inv[k] + ")</small></span>";
    const b = document.createElement("button"); b.textContent = PRICES[k] + " coins"; b.disabled = save.coins < PRICES[k]; b.onclick = () => { if (save.coins >= PRICES[k]) { save.coins -= PRICES[k]; save.inv[k]++; persist(); sfx.boost(); renderShop(); if (g) render(); } }; row.appendChild(b); sb.appendChild(row); }
  const stars = totalStars();
  const thumbs = (box, list, key) => { box.textContent = ""; for (const it of list) { const d = document.createElement("button"); const locked = stars < it.stars; d.className = "thumb" + (save[key] === it.id ? " sel" : "") + (locked ? " lock" : "");
      d.innerHTML = '<span class="sw" style="background:' + it.sw + '"></span>' + it.name + (locked ? "<small>★ " + it.stars + "</small>" : "");
      if (ART_MODE === "squid") d.querySelector(".sw").style.background = 'url("' + sq("ui/shop/thumb_" + (key === "skin" ? "skin_" : "bg_") + it.id + ".png") + '") center/cover';
      d.onclick = () => { if (locked) { toast("Unlocks at " + it.stars + " stars."); return; } save[key] = it.id; persist(); applyLook(); renderShop(); }; box.appendChild(d); } };
  thumbs($("shopSkins"), SKINS, "skin"); thumbs($("shopBgs"), BGS, "bg");
}
function applyLook() {
  const b = document.body; SKINS.forEach(s => b.classList.toggle("skin-" + s.id, save.skin === s.id && s.id !== "classic")); BGS.forEach(s => b.classList.toggle("bg-" + s.id, save.bg === s.id && s.id !== "teal"));
  b.classList.toggle("large", !!save.settings.large); b.classList.toggle("reduce-motion", !!save.settings.motion); setMuted(!save.settings.sound);
  if (ART_MODE === "squid") {
    const st = document.documentElement.style;
    st.setProperty("--sq-bg", 'url("' + SQ + (save.bg === "teal" ? "ui/background/bg_full_portrait@3x.png" : "ui/background/themes/bg_" + save.bg + "_full_portrait@3x.png") + '")');
    const skinDir = save.skin === "classic" ? "tiles/base/" : "tiles/skins/" + save.skin + "/" + save.skin + "_";
    st.setProperty("--sq-blocked", 'url("' + sq(skinDir + "overlay_blocked.png") + '")'); st.setProperty("--sq-hint", 'url("' + sq(skinDir + "overlay_hint.png") + '")'); st.setProperty("--sq-select", 'url("' + sq(skinDir + "overlay_select.png") + '")');
  }
  if (g && $("scrGame").classList.contains("show")) { layoutBoard(); render(); }
}
function openSettings() { $("sSound").checked = !!save.settings.sound; $("sLarge").checked = !!save.settings.large; $("sMotion").checked = !!save.settings.motion; show("ovSettings"); }

function applySquidChrome() {
  document.body.classList.add("art-squid"); const st = document.documentElement.style;
  const vars = { "--sq-tray": "ui/tray/tray_frame.png", "--sq-slot": "ui/tray/tray_slot.png", "--sq-plate": "ui/header/level_plate.png", "--sq-badge": "ui/boosters/badge_blank.png",
    "--sq-win": "ui/panels/panel_win_9slice.png", "--sq-lose": "ui/panels/panel_lose_9slice.png", "--sq-stars": "ui/panels/panel_overlay_stars.png", "--sq-traypic": "ui/panels/panel_overlay_tray.png",
    "--sq-btn-green": "ui/panels/btn_green_blank.png", "--sq-btn-orange": "ui/panels/btn_orange_blank.png", "--sq-btn-blue": "ui/panels/btn_blue_blank.png",
    "--sq-coinpill": "ui/coins/coin_pill.png", "--sq-coin": "ui/coins/coin_small.png", "--sq-plus": "ui/coins/btn_plus.png", "--sq-card": "ui/cards/card_9slice.png",
    "--sq-dailybg": "ui/daily/daily_bg_full_portrait.png", "--sq-dailyhead": "ui/daily/daily_header.png", "--sq-day": "ui/daily/daily_day_badge.png", "--sq-daytoday": "ui/daily/daily_day_badge_today.png",
    "--sq-daydone": "ui/daily/daily_day_badge_done.png", "--sq-daylarge": "ui/daily/daily_day_badge_large.png", "--sq-dailyicon": "ui/daily/daily_icon_dot.png", "--sq-dailydone": "ui/daily/daily_icon_done.png" };
  for (const k in vars) st.setProperty(k, 'url("' + sq(vars[k]) + '")');
  $("bBack").innerHTML = '<img alt="" src="' + sq("ui/header/btn_back.png") + '">'; $("bMenu").innerHTML = '<img alt="" src="' + sq("ui/header/btn_menu.png") + '">'; $("bDailyBack").innerHTML = '<img alt="" src="' + sq("ui/header/btn_back.png") + '">';
  document.querySelectorAll(".boost").forEach(b => b.querySelector(".ico").innerHTML = '<img alt="" src="' + sq("ui/boosters/booster_" + b.dataset.b + ".png") + '">');
  $("ovWin").querySelector(".panel").classList.add("sq-win"); $("ovLose").querySelector(".panel").classList.add("sq-lose");
  const ff = new FontFace("Fredoka", 'url("' + SQ + 'fonts/Fredoka-VariableFont_wdth,wght.ttf")', { weight: "300 700" }); ff.load().then(f => document.fonts.add(f)).catch(() => {});
}

function bind() {
  $("board").addEventListener("click", (e) => { const el = e.target.closest(".tile"); if (el) tapTile(+el.dataset.id); });
  document.querySelectorAll(".boost").forEach(b => b.addEventListener("click", () => useBoost(b.dataset.b)));
  $("bSound").onclick = () => { save.settings.sound = isMuted(); persist(); applyLook(); renderSound(); sfx.tap(); };
  $("bMenu").onclick = () => show("ovMenu"); $("mClose").onclick = () => hide("ovMenu");
  $("mRestart").onclick = () => { hideAll(); beginGame(); }; $("mHow").onclick = () => show("ovHow"); $("bHowClose").onclick = () => hide("ovHow");
  $("mSettings").onclick = () => { hide("ovMenu"); openSettings(); }; $("mMap").onclick = openMap; $("bBack").onclick = openMap;
  $("bSettings").onclick = openSettings; $("sClose").onclick = () => hide("ovSettings");
  $("sSound").onchange = (e) => { save.settings.sound = e.target.checked; persist(); applyLook(); };
  $("sLarge").onchange = (e) => { save.settings.large = e.target.checked; persist(); applyLook(); };
  $("sMotion").onchange = (e) => { save.settings.motion = e.target.checked; persist(); applyLook(); };
  const openShop = () => { renderShop(); show("ovShop"); }; $("bShop").onclick = openShop; $("bShopTop").onclick = openShop; $("bShopClose").onclick = () => { hide("ovShop"); renderMap(); };
  $("bDaily").onclick = () => { renderDaily(); showScreen("scrDaily"); }; $("bDailyBack").onclick = openMap; $("bDailyPlay").onclick = startDaily;
  $("bCardOk").onclick = () => hide("ovCard");
  $("bNext").onclick = () => { hideAll(); startLevel(cur.n + 1); }; $("bWinMap").onclick = openMap; $("bLoseMap").onclick = openMap;
  $("bRetry").onclick = () => { hideAll(); beginGame(); }; $("bContinue").onclick = continueWithUndo;
  addEventListener("resize", () => { if (g && $("scrGame").classList.contains("show")) { layoutBoard(); render(); } });
}

async function main() {
  load();
  const [lv, dl, faces] = await Promise.all([fetch("levels.json").then(r => r.json()), fetch("daily.json").then(r => r.json()).catch(() => ({ pool: [] })), ART_MODE === "squid" ? fetch(SQ + "faces.json").then(r => r.json()) : fetch("art/faces.json").then(r => r.json())]);
  LEVELS = lv.levels.map(decode); DAILY = dl.pool || [];
  if (ART_MODE === "squid") { SQFACES = Object.fromEntries(faces.faces.map(f => [f.id, f.face])); FACE_LIST = faces.faces.map(f => f.id); applySquidChrome(); }
  else FACE_LIST = Object.keys(faces.faces);
  bind(); applyLook();
  if (params.has("level")) startLevel(Math.max(1, Math.min(LEVELS.length, +params.get("level"))));
  else if (params.has("daily")) startDaily();
  else openMap();
  window.__mm = { artMode: ART_MODE, get g() { return g; }, get cur() { return cur; }, tapTile, useBoost, startLevel, startDaily, openMap, showCard, solve: () => solveOne(g, 60000), tappable: () => tappable(g), blocked: (i) => blockedReason(g, i), levels: () => LEVELS, save: () => save };
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("./sw.js", { scope: "./" }).catch(() => {});
}
main();
