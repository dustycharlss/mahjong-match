// node tools/merge-daily.mjs daily.json <dirs...>
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
const out = process.argv[2]; const pool = {};
for (const d of process.argv.slice(3)) for (const f of readdirSync(d)) if (f.endsWith(".jsonl")) for (const l of readFileSync(d + "/" + f, "utf8").split("\n")) { if (!l.trim()) continue; const r = JSON.parse(l); if (!r.fail) pool[r.k] = r; }
const recs = Object.keys(pool).map(Number).sort((a, b) => a - b).map(k => pool[k]);
writeFileSync(out, JSON.stringify({ version: 3, pool: recs }));
console.log("daily pool", recs.length);
