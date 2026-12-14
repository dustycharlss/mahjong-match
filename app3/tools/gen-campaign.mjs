// usage: node tools/gen-campaign.mjs <worker> <workers> <outfile>
import { writeFileSync, appendFileSync } from "node:fs";
import { planFor, makeLevel, evaluate } from "../js/levelgen.js";
import { mulberry32, STATS } from "../js/engine2.js";
const [w, W, out] = [+process.argv[2], +process.argv[3], process.argv[4]];
const only = process.argv[5] ? process.argv[5].split(",").map(Number) : null;
writeFileSync(out, "");
for (let n = 1; n <= 60; n++) {
  if (only ? !only.includes(n) || only.indexOf(n) % W !== w : n % W !== w) continue;
  const plan = planFor(n); if (process.env.TMAX) plan.tiles = Math.min(plan.tiles, +process.env.TMAX); if (process.env.CAPMAX) plan.cap = Math.min(plan.cap, +process.env.CAPMAX); const rng = mulberry32(1000 + n * 7919 + (+(process.env.SEEDOFF || 0)) * 104729);
  let best = null, tries = 0; const t0 = Date.now();
  while (!best && tries < 400 && Date.now() - t0 < 1500000) {
    tries++;
    const p2 = tries > 250 ? { ...plan, tiles: Math.max(45, plan.tiles - 6) } : plan;
    const lv = makeLevel(p2, rng); if (!lv) continue;
    const e = evaluate(lv, +(process.env.BUDGET || 60000), +(process.env.MAXC || 12));
    if (e.ok && e.count <= +(process.env.CMAX || 3)) best = { lv, e };
  }
  if (!best) { appendFileSync(out, JSON.stringify({ n, fail: true, tries }) + "\n"); console.log(n, "FAIL", tries); continue; }
  const { lv, e } = best;
  const rec = { n, shape: lv.shape, tut: plan.tut, specials: plan.specials, solutionCount: e.count, states: e.states, tries,
    tiles: lv.tiles.map(t => { const o = [t.x, t.y, t.z, t.type]; if (t.sp) o.push(t.sp); if (t.key != null) o.push(t.key); return o; }), solution: e.solution };
  appendFileSync(out, JSON.stringify(rec) + "\n");
  console.log(n, "ok count", e.count, "tiles", lv.tiles.length, "tries", tries, Math.round((Date.now() - t0) / 1000) + "s");
}
