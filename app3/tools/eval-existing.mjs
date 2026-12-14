// node tools/eval-existing.mjs <worker> <workers> : re-evaluate the stored campaign levels under the current rules
import { readFileSync } from "node:fs";
import { evaluate } from "../js/levelgen.js";
import { STATS } from "../js/engine2.js";
const [w, W] = [+process.argv[2], +process.argv[3]];
const data = JSON.parse(readFileSync(new URL("../levels.json", import.meta.url)));
const decode = (rec) => rec.tiles.map(a => { const t = { x: a[0], y: a[1], z: a[2], type: a[3] }; if (a[4]) t.sp = a[4]; if (a[5] != null) t.key = a[5]; return t; });
for (const rec of data.levels) { if (rec.n % W !== w) continue;
  const t0 = Date.now(); STATS.capped = 0; const e = evaluate({ tiles: decode(rec) }, 300000);
  console.log(JSON.stringify({ n: rec.n, old: rec.solutionCount, count: e.count, ok: e.ok, states: e.states, capped: STATS.capped, ms: Date.now() - t0 }));
}
