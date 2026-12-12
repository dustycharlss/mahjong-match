// Placeholder special-tile art (original SVG). Badges sit in a tile corner; overlays cover the whole 100x125 face.
import { mkdirSync, writeFileSync } from "node:fs";
const out = new URL("../art/special/", import.meta.url); mkdirSync(out, { recursive: true });
const svg = (vb, body) => '<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + vb + '">' + body + '</svg>';
const w = (n, b) => writeFileSync(new URL(n, out), b);
// badges (100x100), drawn with a white ring so they read on any face
w("badge-bomb.svg", svg("0 0 100 100", '<circle cx="50" cy="50" r="48" fill="#fff"/><circle cx="46" cy="56" r="30" fill="#222"/><rect x="52" y="16" width="14" height="16" rx="3" fill="#555" transform="rotate(30 59 24)"/><path d="M68 14 q8 -8 16 -2" stroke="#e65100" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="86" cy="12" r="7" fill="#ffb300"/><circle cx="36" cy="46" r="7" fill="#fff" opacity=".6"/>'));
w("badge-key.svg", svg("0 0 100 100", '<circle cx="50" cy="50" r="48" fill="#fff"/><circle cx="34" cy="50" r="17" fill="none" stroke="#b8860b" stroke-width="10"/><path d="M50 50 h34 M74 50 v14 M84 50 v10" stroke="#b8860b" stroke-width="10" stroke-linecap="round"/>'));
w("badge-lock.svg", svg("0 0 100 100", '<circle cx="50" cy="50" r="48" fill="#fff"/><path d="M32 46 v-10 a18 18 0 0 1 36 0 v10" fill="none" stroke="#37474f" stroke-width="9"/><rect x="22" y="44" width="56" height="40" rx="8" fill="#37474f"/><circle cx="50" cy="62" r="6" fill="#fff"/><rect x="47" y="62" width="6" height="12" fill="#fff"/>'));
w("badge-lock-open.svg", svg("0 0 100 100", '<circle cx="50" cy="50" r="48" fill="#fff"/><path d="M32 46 v-14 a18 18 0 0 1 34 -6" fill="none" stroke="#2e7d32" stroke-width="9"/><rect x="22" y="44" width="56" height="40" rx="8" fill="#2e7d32"/>'));
w("badge-slot.svg", svg("0 0 100 100", '<circle cx="50" cy="50" r="48" fill="#fff"/><circle cx="50" cy="50" r="40" fill="#1565c0"/><text x="50" y="66" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="44" text-anchor="middle" fill="#fff">+1</text>'));
w("badge-ice.svg", svg("0 0 100 100", '<circle cx="50" cy="50" r="48" fill="#fff"/><g stroke="#0277bd" stroke-width="8" stroke-linecap="round"><path d="M50 14v72M19 32l62 36M19 68l62-36"/></g>'));
// overlays (100x125)
w("ice.svg", svg("0 0 100 125", '<rect x="0" y="0" width="100" height="125" rx="10" fill="#b3e5fc" opacity=".55"/><rect x="3" y="3" width="94" height="119" rx="9" fill="none" stroke="#e1f5fe" stroke-width="6"/><path d="M8 10 l18 28 M92 18 l-14 22 M14 112 l20 -20" stroke="#ffffff" stroke-width="5" opacity=".9" stroke-linecap="round"/>'));
// wild face + face-down back
w("wild.svg", svg("0 0 100 125", ['#c62828','#ef6c00','#f9a825','#2e7d32','#1565c0','#6a1b9a'].map((c, i) => '<path d="M14 92 A36 36 0 0 1 86 92" transform="translate(0 ' + (-0) + ')" fill="none" stroke="' + c + '" stroke-width="7" stroke-dasharray="0" style="transform:scale(' + (1 - i * 0.13) + ');transform-origin:50px 92px"/>').join('') + '<text x="50" y="118" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="22" text-anchor="middle" fill="#1b1b1b">WILD</text>'));
w("back.svg", svg("0 0 100 125", '<rect x="0" y="0" width="100" height="125" rx="10" fill="#1f6e5a"/><rect x="8" y="8" width="84" height="109" rx="8" fill="none" stroke="#e9d3a6" stroke-width="4"/><text x="50" y="80" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="54" text-anchor="middle" fill="#e9d3a6">?</text>'));
console.log("special art ok");
