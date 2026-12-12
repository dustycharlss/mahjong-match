// Merge generator outputs into levels.json (latest record per level wins; wild levels only from runs with the final rules).
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
const dirs = process.argv.slice(3); const out = process.argv[2];
const byN = {};
for (const d of dirs) for (const f of readdirSync(d)) if (f.endsWith(".jsonl")) for (const line of readFileSync(d + "/" + f, "utf8").split("\n")) {
  if (!line.trim()) continue; const r = JSON.parse(line); if (r.fail) continue;
  const final = d === dirs[dirs.length - 1];
  if (!final && (r.specials.includes("wild") && d.endsWith("r1") || r.tiles.some(t => t[4] === "bomb"))) continue; // made with older rules
  byN[r.n] = r;
}
const levels = []; for (let n = 1; n <= 60; n++) if (byN[n]) { const r = byN[n]; levels.push({ n, tut: r.tut, specials: r.specials, shape: r.shape, solutionCount: r.solutionCount, tiles: r.tiles, solution: r.solution }); }
writeFileSync(out, JSON.stringify({ version: 2, generated: new Date().toISOString(), definition: "solutionCount = number of winning set-clear orders up to swapping neighbouring clears that commute (see notes.md)", levels }));
console.log("levels", levels.length, "missing", Array.from({ length: 60 }, (_, i) => i + 1).filter(n => !byN[n]).join(","));
