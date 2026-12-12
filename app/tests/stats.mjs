import { generateLevel, newState, solve } from "../js/engine.js";
import { readFileSync } from "node:fs";
const FACE_IDS = Object.keys(JSON.parse(readFileSync(new URL("../art/faces.json", import.meta.url))).faces);
for (const L of [1,2,4,6,9,13,17,25,40]) {
  let tiles=0, layers=0, types=0, covered=0, solved=0, nodes=0, N=30; const shapes={};
  for (let s=1;s<=N;s++){ const g=generateLevel(L,s*99991,FACE_IDS); tiles+=g.tiles.length; layers+=new Set(g.tiles.map(t=>t.z)).size; types+=g.typeCount; shapes[g.shape]=(shapes[g.shape]||0)+1;
    const st=newState(g); covered+=st.coveredBy.filter(c=>c.length).length/g.tiles.length;
    const t0=Date.now(); const r=solve(st,{maxNodes:20000}); nodes+=Date.now()-t0; if(r.moves) solved++; }
  console.log("L"+L, "tiles", (tiles/N).toFixed(1), "layers", (layers/N).toFixed(1), "types", (types/N).toFixed(1), "covered%", (100*covered/N).toFixed(0), "solver", solved+"/"+N, "avg ms", (nodes/N).toFixed(0), JSON.stringify(shapes));
}