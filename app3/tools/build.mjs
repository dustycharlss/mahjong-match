// Copy the static app into <repo>/<target> and write sw.js with the precache list.
// usage: node tools/build.mjs <repoDir> preview/v1
import { cpSync, mkdirSync, readdirSync, statSync, readFileSync, writeFileSync, rmSync } from "node:fs";
import { join, relative } from "node:path";
const app = new URL("..", import.meta.url).pathname;
const [repo, target] = process.argv.slice(2);
const dest = join(repo, target);
rmSync(dest, { recursive: true, force: true }); mkdirSync(dest, { recursive: true });
for (const f of ["index.html", "styles.css", "manifest.webmanifest", "js", "art", "icons", "ART-SPEC.md", "levels.json", "daily.json"]) cpSync(join(app, f), join(dest, f), { recursive: true });
// precache everything the game shows; for Squid's folder only the @2x runtime art (+ full backgrounds @3x, fonts, icons, json)
const precache = (r) => { if (!r.startsWith("art/squid/")) return true; const q = r.slice(10);
  if (["_src/", "preview/", "check/", "atlas/"].some(d => q.startsWith(d))) return false; if (q.endsWith(".json") || q.startsWith("fonts/") && q.endsWith(".ttf") || q.startsWith("icons/")) return true;
  if (/bg_.*full_portrait@3x.png$/.test(q)) return true; return q.endsWith("@2x.png"); };
const files = [];
(function walk(d) { for (const f of readdirSync(d)) { const p = join(d, f); if (statSync(p).isDirectory()) walk(p); else if (!p.endsWith(".md") && precache(relative(dest, p))) files.push("./" + relative(dest, p)); } })(dest);
files.unshift("./"); // Squid's art (art/squid/, ~7 MB incl. sources) is not precached; it is cached on first use with ?art=squid
const version = new Date().toISOString().replace(/[-:T]/g, "").slice(0, 12);
writeFileSync(join(dest, "sw.js"), readFileSync(join(app, "sw.template.js"), "utf8").replace("__VERSION__", version).replace("__FILES__", JSON.stringify(files, null, 0)));
console.log("built", dest, files.length, "files, version", version);
