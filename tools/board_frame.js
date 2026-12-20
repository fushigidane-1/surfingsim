// Steps 3-4 of ANALYSIS.md: put each tracked frame into the board's frame and take per-move medians.
// Run in the browser tab that holds `window.poses` (from poselab.html) and `window.labels` ({time: label}).
// Output: entries for CAPTURED in the game file. Frame: +X towards the back foot, +Y up from the soles, +Z heel side.

const S = (a, b) => a.map((v, i) => v - b[i]), M = (a, b) => a.map((v, i) => (v + b[i]) / 2);
const L = a => Math.hypot(...a), U = a => { const l = L(a); return a.map(v => v / l); };
const D = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const AVATAR_LEG = .87, ANKLE_H = .08;
const NAMES = {nose: 0, lSh: 11, rSh: 12, lEl: 13, rEl: 14, lWr: 15, rWr: 16, lHip: 23, rHip: 24, lKn: 25, rKn: 26, lAn: 27, rAn: 28};

// One frame in the board frame, or null when it can't define the board.
// minVis: lowest visibility allowed for hips, knees and ankles (0.5; 0.3 for top turns and snaps; 0.2 for cutbacks).
// Also rejected: ankles closer than 0.35 m (after scaling) - he's seen end-on and the nose direction is guesswork -
// and hips below 0.3 m (a failed fit).
function boardPose(t, minVis = .5) {
  const p = window.poses[t]; if (!p || !p.ok) return null;
  if (Math.min(...[23, 24, 25, 26, 27, 28].map(i => p.img[i][2])) < minVis) return null;
  const w = i => { const v = p.world[i]; return [v[0], -v[1], -v[2]]; };   // tracker: y down, z away -> up, towards camera
  const an = M(w(27), w(28));
  let fwd = S(w(27), w(28)); fwd[1] = 0; fwd = U(fwd);                    // back ankle -> front (left) ankle = towards the nose
  const up = [0, 1, 0], side = X(up, fwd);                                  // side = heel side for a regular-foot rider
  const J = {};
  for (const k in NAMES) { const d = S(w(NAMES[k]), an); J[k] = [-D(d, fwd), D(d, up), D(d, side)]; }
  { const d = S(M(w(7), w(8)), an); J.earM = [-D(d, fwd), D(d, up), D(d, side)]; }
  const leg = (L(S(J.lHip, J.lKn)) + L(S(J.lKn, J.lAn)) + L(S(J.rHip, J.rKn)) + L(S(J.rKn, J.rAn))) / 2, s = AVATAR_LEG / leg;
  for (const k in J) J[k] = [J[k][0] * s, J[k][1] * s + ANKLE_H, J[k][2] * s];
  const stance = Math.hypot(J.lAn[0] - J.rAn[0], J.lAn[2] - J.rAn[2]);
  return stance >= .35 && J.lHip[1] > .3 ? J : null;
}

const median = a => { const s = [...a].sort((x, y) => x - y), n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
const KEYS = ['nose', 'earM', 'lSh', 'rSh', 'lEl', 'rEl', 'lWr', 'rWr', 'lHip', 'rHip', 'lKn', 'rKn'];

// Median pose over a list of frame times
function medianPose(times, minVis = .5) {
  const fr = times.map(t => [t, boardPose(t, minVis)]).filter(x => x[1]);
  const o = {}; for (const k of KEYS) o[k] = [0, 1, 2].map(i => +median(fr.map(x => x[1][k][i])).toFixed(2));
  return {frames: fr.map(x => x[0]), pose: o};
}

// Knee angle per frame (used to split trim / tall / ride and bottom / project)
function knee(J) {
  const ang = (a, b) => Math.acos(Math.max(-1, Math.min(1, D(U(a), U(b))))) * 180 / Math.PI;
  return (ang(S(J.lHip, J.lKn), S(J.lAn, J.lKn)) + ang(S(J.rHip, J.rKn), S(J.rAn, J.rKn))) / 2;
}

// Example: the groups used in v16
// const lab = t => window.labels[t], all = Object.keys(window.poses).map(Number);
// const kneeAt = t => { const J = boardPose(t); return J ? knee(J) : null; };
// medianPose(all.filter(t => lab(t) === 'T'))                          -> trim
// medianPose(all.filter(t => lab(t) === 'T' && kneeAt(t) >= 155))      -> tall, pumpUp
// medianPose(all.filter(t => lab(t) === 'T' && kneeAt(t) < 148))       -> ride, exit
// medianPose([42, 58.5, 88, 92, 100.5, 104, 116.5, 123, 133, 137, 140], .3) -> top
// Then the corrections listed in ANALYSIS.md (rail tilt, top-turn lift, bottom-turn lean).
