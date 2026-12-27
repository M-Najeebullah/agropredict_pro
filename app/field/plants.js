// Draws each of the 22 crops as itself. Base of the plant at (0, 0), about 100 units tall, y points up as negative.
const TAU = Math.PI * 2;

function blob(c, x, y, rx, ry, fill, rot = 0) {
  c.fillStyle = fill; c.beginPath(); c.ellipse(x, y, rx, ry, rot, 0, TAU); c.fill();
}
function line(c, pts, w, stroke) {            // smooth line through [x, y] points
  c.strokeStyle = stroke; c.lineWidth = w; c.lineCap = "round"; c.beginPath(); c.moveTo(...pts[0]);
  if (pts.length === 3) c.quadraticCurveTo(...pts[1], ...pts[2]); else pts.slice(1).forEach(p => c.lineTo(...p));
  c.stroke();
}
function leaf(c, x, y, len, wid, rot, fill) {  // pointed leaf that starts at (x, y)
  c.save(); c.translate(x, y); c.rotate(rot); c.fillStyle = fill; c.beginPath(); c.moveTo(0, 0);
  c.quadraticCurveTo(len * .45, -wid, len, 0); c.quadraticCurveTo(len * .45, wid, 0, 0); c.fill(); c.restore();
}

const G = ["#2F7A3E", "#46A04F", "#6CC25F"];    // dark, middle, light green

function tree(c, fruit, shape = "round") {
  line(c, [[0, 0], [-1, -20], [1, -42]], 8, "#7A5236"); line(c, [[0, -30], [14, -48]], 4, "#7A5236"); line(c, [[0, -28], [-14, -46]], 4, "#7A5236");
  [[-20, -52, 21], [20, -53, 21], [0, -46, 22]].forEach(([x, y, r]) => blob(c, x, y, r, r * .85, G[0]));
  [[-13, -66, 20], [14, -68, 20], [0, -78, 18]].forEach(([x, y, r]) => blob(c, x, y, r, r * .9, G[1]));
  [[-7, -76, 10], [12, -76, 8], [-20, -60, 7]].forEach(([x, y, r]) => blob(c, x, y, r, r * .7, G[2]));
  [[-24, -50], [-8, -56], [9, -48], [25, -56], [-15, -72], [6, -72], [19, -74]].forEach(([x, y]) => {
    if (shape === "long") blob(c, x, y + 2, 4.6, 6.6, fruit, .3); else blob(c, x, y, 5.6, 5.6, fruit);
    if (shape === "crown") { c.fillStyle = fruit; c.beginPath(); c.moveTo(x - 3, y + 4); c.lineTo(x - 3.5, y + 10); c.lineTo(x, y + 7); c.lineTo(x + 3.5, y + 10); c.lineTo(x + 3, y + 4); c.fill(); }
    blob(c, x - 1.6, y - 1.8, 1.5, 1.5, "rgba(255,255,255,.55)");
  });
}
function pulse(c, pod, curve = 4, bloom = null) {
  [[0, 0, -4, -30, 0, -62], [0, -8, -16, -26, -24, -46], [0, -8, 16, -26, 24, -48]].forEach(p => line(c, [[p[0], p[1]], [p[2], p[3]], [p[4], p[5]]], 3, G[0]));
  [[0, -62], [-24, -46], [24, -48], [-12, -34], [13, -36], [-2, -48], [-8, -20], [9, -22]].forEach(([x, y], i) => {
    leaf(c, x, y, 17, 8, -.5, G[1 + i % 2]); leaf(c, x, y, 17, 8, Math.PI + .5, G[1]); leaf(c, x, y, 16, 8, -Math.PI / 2, G[2 - i % 2]);
  });
  [[-17, -36], [-5, -26], [8, -38], [19, -36], [2, -50]].forEach(([x, y]) => {
    line(c, [[x, y], [x + curve, y + 9], [x + curve * .4, y + 19]], 6, pod); line(c, [[x + 1, y + 3], [x + curve, y + 9], [x + curve * .5, y + 15]], 1.4, "rgba(255,255,255,.4)");
  });
  if (bloom) [[0, -70], [-25, -55], [25, -57]].forEach(([x, y]) => blob(c, x, y, 4.5, 4.5, bloom));
}
function melon(c, rind, stripe, net) {
  line(c, [[-42, -3], [-10, -14], [40, -4]], 3, G[0]);
  [[-36, -8, -2.5], [-20, -14, -1.9], [30, -12, -.8], [40, -5, -.3], [6, -34, -1.3], [-8, -30, -2]].forEach(([x, y, r]) => leaf(c, x, y, 22, 13, r, G[1]));
  blob(c, 4, -17, 25, 18, rind);
  c.save(); c.beginPath(); c.ellipse(4, -17, 25, 18, 0, 0, TAU); c.clip();
  if (net) { c.strokeStyle = stripe; c.lineWidth = 1.2; for (let i = -40; i < 60; i += 8) { c.beginPath(); c.moveTo(i, -40); c.lineTo(i + 24, 4); c.moveTo(i + 24, -40); c.lineTo(i, 4); c.stroke(); } }
  else [-15, -5, 5, 15].forEach(d => line(c, [[4 + d * .3, -36], [4 + d * 1.9, -17], [4 + d * .3, 2]], 4, stripe));
  blob(c, -4, -25, 7, 4, "rgba(255,255,255,.3)", -.4); c.restore();
}

const DRAW = {
  rice: c => { for (let i = -3; i <= 3; i++) { const x = i * 5; line(c, [[x * .4, 0], [x * .9, -38], [x * 2.4, -66]], 2.6, G[i & 1 ? 1 : 2]);
      const ex = x * 2.4, s = i < 0 ? -1 : 1; line(c, [[ex, -66], [ex + 5 * s, -78], [ex + 14 * s, -68]], 1.6, "#C9B458");
      for (let k = 0; k < 7; k++) blob(c, ex + (3 + k * 1.8) * s, -72 + Math.pow(k - 2, 2) * .5, 2.5, 3.6, "#EBD26A", .6 * s); } },
  maize: c => { line(c, [[0, 0], [1, -45], [0, -88]], 5, G[1]);
      [[-16, -.55], [-30, Math.PI + .5], [-44, -.7], [-58, Math.PI + .7], [-70, -1]].forEach(([y, r], i) => leaf(c, 0, y, 38 - i * 3, 8, r, G[i % 2 + 1]));
      blob(c, 9, -46, 7, 15, "#FFD23F", .25); c.strokeStyle = "rgba(160,110,0,.35)"; c.lineWidth = 1; for (let k = -10; k < 11; k += 4) { c.beginPath(); c.moveTo(3, -46 + k); c.lineTo(15, -45 + k); c.stroke(); }
      leaf(c, 6, -30, 26, 6, -1.05, G[2]); for (let k = -2; k < 3; k++) line(c, [[0, -86], [k * 6, -100]], 1.8, "#E5C36B"); },
  chickpea: c => pulse(c, "#D9B27A", 1, "#D9A5E8"), kidneybeans: c => pulse(c, "#C8493B", 6), pigeonpeas: c => pulse(c, "#A8C957", 3, "#FFD23F"),
  mothbeans: c => pulse(c, "#A9744F", -3, "#FFE27A"), mungbean: c => pulse(c, "#7FD06B", 2), blackgram: c => pulse(c, "#59607D", 3, "#FFE27A"), lentil: c => pulse(c, "#EC8F52", 1, "#CFE3FF"),
  apple: c => tree(c, "#EF4B3C"), orange: c => tree(c, "#FF8A1E"), mango: c => tree(c, "#FFB52E", "long"), pomegranate: c => tree(c, "#D6336C", "crown"),
  papaya: c => { line(c, [[0, 0], [2, -40], [0, -72]], 7, "#9A8A62"); for (let i = 0; i < 8; i++) { const a = -Math.PI * (.02 + i * .137), x = Math.cos(a) * 24, y = -74 + Math.sin(a) * 20; line(c, [[0, -72], [x, y]], 2, G[1]); [-.7, 0, .7].forEach(d => leaf(c, x, y, 15, 6, a + d, G[1 + i % 2])); }
      [[-6, -58], [6, -60], [-5, -46], [7, -48], [1, -53]].forEach(([x, y]) => blob(c, x, y, 5.5, 8.5, "#FF9B5E")); },
  banana: c => { line(c, [[0, 0], [2, -26], [0, -50]], 11, "#8DA35A"); [-2.75, -2.2, -1.75, -1.35, -.9, -.4].forEach((r, i) => leaf(c, 0, -48, 46, 11, r, G[1 + i % 2]));
      for (let r = 0; r < 3; r++) for (let k = -1; k < 2; k++) line(c, [[12 + k * 4, -40 + r * 8], [15 + k * 5, -34 + r * 8], [13 + k * 5, -30 + r * 8]], 4, "#FFE24D"); },
  coconut: c => { line(c, [[0, 0], [10, -40], [4, -78]], 7, "#A07A54"); [-3.3, -2.8, -2.3, -1.57, -.85, -.35, .15].forEach((r, i) => leaf(c, 4, -78, 42, 7, r, G[1 + i % 2])); [[-2, -73], [7, -71], [3, -67]].forEach(([x, y]) => blob(c, x, y, 5.5, 6, "#8B5E3C")); },
  grapes: c => { line(c, [[0, 0], [0, -74]], 5, "#7A5236"); line(c, [[-38, -66], [38, -66]], 3, "#8A6A4A"); [[-30, -68], [-14, -74], [2, -76], [18, -72], [32, -68], [-22, -60], [24, -60]].forEach(([x, y], i) => blob(c, x, y, 11, 9, G[1 + i % 2]));
      [[-20, -50], [16, -50]].forEach(([x, y]) => [[-6, 0], [0, 0], [6, 0], [-3, 6], [3, 6], [-1, 12], [4, 11], [0, 18]].forEach(([a, b]) => { blob(c, x + a, y + b, 4.4, 4.4, "#9A63D6"); blob(c, x + a - 1.2, y + b - 1.4, 1.2, 1.2, "rgba(255,255,255,.5)"); })); },
  watermelon: c => melon(c, "#3E9F57", "#1E5B33", false), muskmelon: c => melon(c, "#F0BC78", "#FFE4B8", true),
  cotton: c => { line(c, [[0, 0], [2, -36], [0, -74]], 3.4, "#7B5A3C"); [[-22, -50], [22, -54], [-16, -28], [18, -32]].forEach(([x, y]) => line(c, [[0, y + 18], [x, y]], 2.4, "#7B5A3C"));
      [[-9, -40, 3], [10, -44, 0], [-8, -20, 3], [9, -18, 0], [-6, -62, 2.6]].forEach(([x, y, r]) => leaf(c, x, y, 16, 9, r, G[1]));
      [[0, -78], [-23, -54], [23, -58], [-17, -32], [19, -36]].forEach(([x, y]) => { [[-5, 0], [5, 0], [0, -5], [0, 4]].forEach(([a, b]) => blob(c, x + a, y + b, 6, 5.6, "#F7F6F0")); }); },
  jute: c => { [-16, -8, 0, 8, 16].forEach((x, i) => { const h = 78 + (i % 3) * 9; line(c, [[x * .6, 0], [x, -h * .5], [x * 1.15, -h]], 2.6, "#8FA64F"); for (let k = 1; k < 7; k++) leaf(c, x * (.6 + k * .09), -h * k / 6.4, 14, 4.6, k & 1 ? -.55 : Math.PI + .55, G[1 + k % 2]); }); },
  coffee: c => { line(c, [[0, 0], [0, -78]], 4, "#7A5236"); for (let r = 0; r < 6; r++) { const y = -14 - r * 12, w = 34 - r * 4.4; [0, Math.PI].forEach((s, i) => { const d = i ? -1 : 1; line(c, [[0, y], [d * w * .6, y - 5]], 2, "#7A5236"); leaf(c, d * w * .3, y - 2, w * .8, 8, s - .25 * d, G[(r + i) % 3]); leaf(c, 0, y, w * .7, 7, s + .25 * d, G[1]); [.3, .5, .7].forEach(f => blob(c, d * w * f, y + 1, 3.3, 3.3, "#D93A33")); }); } },
};

// One pre-drawn picture per crop. Drawing 100 plants a frame is then just 100 image copies.
const SPRITES = {};
function sprite(crop) {
  if (!SPRITES[crop]) {
    const s = document.createElement("canvas"); s.width = 260; s.height = 260;
    const c = s.getContext("2d"); c.translate(130, 250); c.scale(2.3, 2.3); DRAW[crop](c); SPRITES[crop] = s;
  }
  return SPRITES[crop];
}
// Copy the sprite with its base at (x, y). `lean` bends it sideways, `grow` goes from 0 (bare soil) to 1.
function plant(ctx, crop, x, y, size, lean = 0, grow = 1) {
  if (grow <= .02) return;
  ctx.save(); ctx.translate(x, y); ctx.transform(1, 0, -lean, 1, 0, 0);
  const s = size / 230 * grow; ctx.scale(s, s); ctx.drawImage(sprite(crop), -130, -250); ctx.restore();
}
