// usage: node tools/gen-daily.mjs <worker> <workers> <outfile> [poolSize=48]  -> verified daily pool records (same format as campaign levels)
import { writeFileSync, appendFileSync } from "node:fs";
import { makeLevel, evaluate } from "../js/levelgen.js";
import { mulberry32 } from "../js/engine2.js";
const [w, W, out] = [+process.argv[2], +process.argv[3], process.argv[4]]; const N = +(process.argv[5] || 48);
const SP = ["facedown", "wild", "frozen", "lock", "bomb", "slot"];
writeFileSync(out, "");
for (let k = 0; k < N; k++) {
  if (k % W !== w) continue;
  const plan = { tiles: 45 + 3 * (k % 4), layers: 3, cap: 5 + (k % 2), specials: [SP[k % 6]] };
  const rng = mulberry32(900000 + k * 7919 + (+(process.env.SEEDOFF || 0)) * 104729); let best = null, tries = 0; const t0 = Date.now();
  while (!best && tries < 300 && Date.now() - t0 < 600000) {
    tries++; const lv = makeLevel(plan, rng); if (!lv) continue;
    const e = evaluate(lv, +(process.env.BUDGET || 30000), +(process.env.MAXC || 8)); if (e.ok) best = { lv, e };
  }
  if (!best) { appendFileSync(out, JSON.stringify({ k, fail: true, tries }) + "\n"); console.log(k, "FAIL"); continue; }
  const { lv, e } = best;
  appendFileSync(out, JSON.stringify({ k, shape: lv.shape, specials: plan.specials, solutionCount: e.count, tiles: lv.tiles.map(t => { const o = [t.x, t.y, t.z, t.type]; if (t.sp) o.push(t.sp); if (t.key != null) o.push(t.key); return o; }), solution: e.solution }) + "\n");
  console.log(k, "ok count", e.count, "tiles", lv.tiles.length, "tries", tries, Math.round((Date.now() - t0) / 1000) + "s");
}
