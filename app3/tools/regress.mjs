import { readFileSync, readdirSync } from "node:fs";
import { countClasses, STATS } from "../js/engine2.js";
import { decodeRec } from "../js/levelgen.js";
const dir = process.argv[2]; let bad = 0, n = 0, t0 = Date.now();
for (const f of readdirSync(dir)) if (f.endsWith(".jsonl")) for (const l of readFileSync(dir + "/" + f, "utf8").split("\n")) { if (!l.trim()) continue; const r = JSON.parse(l); if (r.fail) continue; const tiles = decodeRec(r);
  STATS.capped = 0; const lvl = tiles.some(t => t.type === "wild" || t.sp === "bomb") ? { tiles, wildPlain: true } : { tiles }; const c = countClasses(lvl, { budget: 400000 }); n++; if (c.count !== r.solutionCount) { bad++; console.log("MISMATCH", r.n, r.solutionCount, c.count); } }
console.log("checked", n, "bad", bad, "ms", Date.now() - t0);
