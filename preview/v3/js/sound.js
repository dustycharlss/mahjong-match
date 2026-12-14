// Tiny WebAudio sounds (no files). Soft volume, short envelopes.
let ctx = null, muted = false;
export function setMuted(m) { muted = !!m; }
export function isMuted() { return muted; }
function ac() { if (!ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; ctx = new C(); } if (ctx.state === "suspended") ctx.resume(); return ctx; }
function tone(freq, start, dur, type = "sine", vol = 0.18) {
  const c = ac(); if (!c) return;
  const o = c.createOscillator(), g = c.createGain();
  o.type = type; o.frequency.value = freq;
  const t = c.currentTime + start;
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g).connect(c.destination); o.start(t); o.stop(t + dur + 0.02);
}
export const sfx = {
  tap() { if (!muted) tone(620, 0, 0.09, "triangle", 0.16); },
  clear() { if (!muted) { tone(784, 0, 0.16); tone(1046, 0.09, 0.22); } },
  win() { if (!muted) [523, 659, 784, 1046].forEach((f, i) => tone(f, i * 0.12, 0.3)); },
  lose() { if (!muted) { tone(330, 0, 0.25, "triangle", 0.14); tone(262, 0.2, 0.35, "triangle", 0.14); } },
  boost() { if (!muted) tone(880, 0, 0.12, "sine", 0.14); },
  nope() { if (!muted) tone(200, 0, 0.08, "square", 0.05); },
};
