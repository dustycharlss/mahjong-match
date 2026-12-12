// Generates original placeholder tile faces (SVG, 100x125 viewBox, transparent background).
import { mkdirSync, writeFileSync } from "node:fs";
const out = new URL("../art/faces/", import.meta.url);
mkdirSync(out, { recursive: true });
const W = 100, H = 125;
const svg = (body) => '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '">' + body + '</svg>';
const RED = "#c62828", BLUE = "#1546a8", GREEN = "#137a3a", BLACK = "#1b1b1b";
// ---- dots
const dot = (x, y, r, c) => '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/><circle cx="'+x+'" cy="'+y+'" r="'+(r*0.62)+'" fill="#fff"/><circle cx="'+x+'" cy="'+y+'" r="'+(r*0.34)+'" fill="'+c+'"/>';
const dotLayouts = {
  1: [[50,62.5,30,RED]],
  2: [[50,34,20,BLUE],[50,91,20,GREEN]],
  3: [[25,28,16,BLUE],[50,62.5,16,RED],[75,97,16,GREEN]],
  4: [[28,36,17,BLUE],[72,36,17,GREEN],[28,89,17,GREEN],[72,89,17,BLUE]],
  5: [[26,30,15,BLUE],[74,30,15,GREEN],[50,62.5,15,RED],[26,95,15,GREEN],[74,95,15,BLUE]],
  6: [[30,26,14,GREEN],[70,26,14,GREEN],[30,62.5,14,RED],[70,62.5,14,RED],[30,99,14,RED],[70,99,14,RED]],
  7: [[22,20,11,GREEN],[50,32,11,GREEN],[78,44,11,GREEN],[32,74,12,RED],[68,74,12,RED],[32,103,12,RED],[68,103,12,RED]],
  8: [[30,18,11,BLUE],[70,18,11,BLUE],[30,47,11,BLUE],[70,47,11,BLUE],[30,78,11,BLUE],[70,78,11,BLUE],[30,107,11,BLUE],[70,107,11,BLUE]],
  9: [[20,24,12,BLUE],[50,24,12,BLUE],[80,24,12,BLUE],[20,62.5,12,RED],[50,62.5,12,RED],[80,62.5,12,RED],[20,101,12,GREEN],[50,101,12,GREEN],[80,101,12,GREEN]],
};
for (const n in dotLayouts) writeFileSync(new URL("dot" + n + ".svg", out), svg(dotLayouts[n].map(d => dot(...d)).join("")));
// ---- bamboo
const stick = (x, y, h, c) => { const w = 13; return '<rect x="'+(x-w/2)+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="6" fill="'+c+'"/>' +
  '<rect x="'+(x-w/2-2)+'" y="'+(y+h/2-3)+'" width="'+(w+4)+'" height="6" rx="3" fill="'+c+'" stroke="#fff" stroke-width="1.5"/>' +
  '<line x1="'+x+'" y1="'+(y+5)+'" x2="'+x+'" y2="'+(y+h-5)+'" stroke="#fff" stroke-width="2.5" opacity="0.8"/>'; };
const bamboo1 = // a simple original bird-free bamboo shoot with leaves
  '<rect x="43" y="22" width="14" height="86" rx="7" fill="'+GREEN+'"/>' +
  [44,66,88].map(y=>'<rect x="40" y="'+y+'" width="20" height="6" rx="3" fill="'+GREEN+'" stroke="#fff" stroke-width="1.5"/>').join("") +
  '<path d="M57 40 C78 28 88 34 92 22 C80 24 70 26 57 36Z" fill="'+GREEN+'"/><path d="M43 62 C22 52 14 58 8 46 C22 46 32 50 43 58Z" fill="'+GREEN+'"/>' +
  '<circle cx="50" cy="16" r="9" fill="'+RED+'"/>';
const col = (n) => { const out = []; return out; };
const bamLayouts = {
  2: [[50,10,50,GREEN],[50,66,50,GREEN]],
  3: [[50,10,50,GREEN],[28,66,50,GREEN],[72,66,50,GREEN]],
  4: [[30,10,50,GREEN],[70,10,50,GREEN],[30,66,50,BLUE],[70,66,50,BLUE]],
  5: [[24,10,50,GREEN],[76,10,50,GREEN],[50,38,50,RED],[24,66,50,BLUE],[76,66,50,BLUE]],
  6: [[22,10,50,GREEN],[50,10,50,GREEN],[78,10,50,GREEN],[22,66,50,BLUE],[50,66,50,BLUE],[78,66,50,BLUE]],
  7: [[50,6,34,RED],[22,44,36,GREEN],[50,44,36,GREEN],[78,44,36,GREEN],[22,84,36,GREEN],[50,84,36,GREEN],[78,84,36,GREEN]],
  8: [[20,8,50,GREEN],[40,8,50,GREEN],[60,8,50,GREEN],[80,8,50,GREEN],[20,67,50,BLUE],[40,67,50,BLUE],[60,67,50,BLUE],[80,67,50,BLUE]],
  9: [[22,6,34,GREEN],[50,6,34,RED],[78,6,34,BLUE],[22,46,34,GREEN],[50,46,34,RED],[78,46,34,BLUE],[22,86,34,GREEN],[50,86,34,RED],[78,86,34,BLUE]],
};
writeFileSync(new URL("bam1.svg", out), svg(bamboo1));
for (const n in bamLayouts) writeFileSync(new URL("bam" + n + ".svg", out), svg(bamLayouts[n].map(d => stick(...d)).join("")));
// ---- characters (CJK numerals over 萬)
const nums = ["一","二","三","四","五","六","七","八","九"];
const font = "'Noto Serif CJK SC','Noto Serif CJK','Source Han Serif','Noto Sans CJK SC','PingFang SC','Hiragino Mincho ProN','Songti SC',serif";
nums.forEach((c, i) => writeFileSync(new URL("char" + (i + 1) + ".svg", out), svg(
  '<text x="50" y="56" font-family="'+font+'" font-weight="900" font-size="54" text-anchor="middle" fill="'+BLUE+'">' + c + '</text>' +
  '<text x="50" y="114" font-family="'+font+'" font-weight="900" font-size="52" text-anchor="middle" fill="'+RED+'">萬</text>')));
// ---- flowers
const petals = (cx, cy, n, r, pr, c, center) => { let s = ""; for (let k = 0; k < n; k++) { const a = (k / n) * Math.PI * 2 - Math.PI / 2; s += '<ellipse cx="'+(cx+Math.cos(a)*r).toFixed(1)+'" cy="'+(cy+Math.sin(a)*r).toFixed(1)+'" rx="'+pr+'" ry="'+(pr*1.35).toFixed(1)+'" transform="rotate('+((a*180/Math.PI)+90).toFixed(1)+' '+(cx+Math.cos(a)*r).toFixed(1)+' '+(cy+Math.sin(a)*r).toFixed(1)+')" fill="'+c+'"/>'; } return s + '<circle cx="'+cx+'" cy="'+cy+'" r="'+(pr*0.8)+'" fill="'+center+'"/>'; };
const stem = '<path d="M50 80 C48 95 52 105 50 118" stroke="'+GREEN+'" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M50 100 C62 92 72 96 76 88 C66 86 56 90 50 98Z" fill="'+GREEN+'"/>';
writeFileSync(new URL("flower-plum.svg", out), svg(stem + petals(50, 52, 5, 18, 13, "#d81b60", "#ffd54f")));
writeFileSync(new URL("flower-orchid.svg", out), svg(stem + petals(50, 52, 3, 20, 14, "#7b1fa2", "#ffffff") + petals(50, 52, 3, 0.1, 9, "#ba68c8", "#ffd54f").replace(/rotate\(([-\d.]+)/g,(m,a)=>"rotate("+(+a+60))));
writeFileSync(new URL("flower-mum.svg", out), svg(stem + petals(50, 52, 12, 20, 7, "#ef6c00", "#6d4c41") + petals(50, 52, 8, 10, 6, "#ffa726", "#5d4037")));
writeFileSync(new URL("flower-lotus.svg", out), svg(
  '<path d="M14 92 Q50 112 86 92 Q50 100 14 92Z" fill="'+GREEN+'"/>' +
  '<path d="M50 30 C62 50 62 76 50 92 C38 76 38 50 50 30Z" fill="#ec407a"/>' +
  '<path d="M50 92 C30 86 20 66 24 48 C38 56 46 72 50 92Z" fill="#f06292"/><path d="M50 92 C70 86 80 66 76 48 C62 56 54 72 50 92Z" fill="#f06292"/>' +
  '<path d="M50 92 C28 94 14 84 10 72 C26 70 40 78 50 92Z" fill="#f48fb1"/><path d="M50 92 C72 94 86 84 90 72 C74 70 60 78 50 92Z" fill="#f48fb1"/>'));
// ---- fruit
writeFileSync(new URL("fruit-watermelon.svg", out), svg(
  '<path d="M8 50 A42 42 0 0 0 92 50 Z" fill="'+GREEN+'"/><path d="M15 50 A35 35 0 0 0 85 50 Z" fill="#fff"/><path d="M19 50 A31 31 0 0 0 81 50 Z" fill="#e53935"/>' +
  [[35,60],[50,66],[65,60],[42,74],[58,74]].map(([x,y])=>'<ellipse cx="'+x+'" cy="'+y+'" rx="3" ry="5" fill="'+BLACK+'"/>').join("") +
  '<path d="M8 50 A42 42 0 0 0 92 50" transform="translate(0 4)" fill="none"/>' +
  '<text x="50" y="118" font-size="0">.</text>').replace('<path d="M8 50', '<g transform="translate(0 20)"><path d="M8 50').replace('<text', '</g><text'));
writeFileSync(new URL("fruit-cherry.svg", out), svg(
  '<path d="M34 86 C38 60 48 40 64 22 M66 88 C64 62 66 42 64 22" stroke="#5d4037" stroke-width="4" fill="none" stroke-linecap="round"/>' +
  '<path d="M64 22 C74 14 86 18 90 26 C80 30 70 28 64 22Z" fill="'+GREEN+'"/>' +
  '<circle cx="32" cy="94" r="18" fill="#c62828"/><circle cx="68" cy="96" r="18" fill="#c62828"/><circle cx="26" cy="88" r="5" fill="#fff" opacity=".7"/><circle cx="62" cy="90" r="5" fill="#fff" opacity=".7"/>'));
writeFileSync(new URL("fruit-orange.svg", out), svg(
  '<circle cx="50" cy="70" r="36" fill="#fb8c00"/><circle cx="50" cy="70" r="36" fill="none" stroke="#e65100" stroke-width="3"/>' +
  '<path d="M50 34 C46 26 48 20 52 16" stroke="#5d4037" stroke-width="4" fill="none"/><path d="M52 30 C64 18 78 22 82 28 C70 34 60 34 52 30Z" fill="'+GREEN+'"/><circle cx="38" cy="58" r="6" fill="#fff" opacity=".5"/>'));
writeFileSync(new URL("fruit-grapes.svg", out), svg(
  '<path d="M50 18 L50 34" stroke="#5d4037" stroke-width="4"/><path d="M52 26 C64 14 78 18 84 24 C72 30 62 30 52 26Z" fill="'+GREEN+'"/>' +
  [[36,44],[52,42],[68,44],[30,62],[46,62],[62,62],[74,60],[38,80],[54,80],[68,78],[46,97],[60,96],[52,112]].map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="10" fill="#6a1b9a" stroke="#4a148c" stroke-width="2"/>').join("")));
writeFileSync(new URL("fruit-pear.svg", out), svg(
  '<path d="M50 30 C40 30 38 46 40 56 C28 66 22 82 30 98 C38 114 62 114 70 98 C78 82 72 66 60 56 C62 46 60 30 50 30Z" fill="#c0ca33" stroke="#827717" stroke-width="3"/>' +
  '<path d="M50 30 C50 22 52 16 56 12" stroke="#5d4037" stroke-width="4" fill="none"/><path d="M54 22 C64 12 76 14 80 20 C70 26 62 26 54 22Z" fill="'+GREEN+'"/>'));
writeFileSync(new URL("fruit-strawberry.svg", out), svg(
  '<path d="M50 112 C30 100 16 76 20 56 C24 42 40 38 50 44 C60 38 76 42 80 56 C84 76 70 100 50 112Z" fill="#e53935"/>' +
  [[36,60],[50,58],[64,60],[42,76],[58,76],[50,92],[32,80],[68,80]].map(([x,y])=>'<ellipse cx="'+x+'" cy="'+y+'" rx="2.4" ry="3.6" fill="#ffeb3b"/>').join("") +
  '<path d="M30 46 L40 36 L44 46 L50 32 L56 46 L60 36 L70 46 C60 52 40 52 30 46Z" fill="'+GREEN+'"/>'));
console.log("faces written");
