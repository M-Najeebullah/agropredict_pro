// The main page. Python sends the network's answer in `data`; this file draws it and sends the readings back.
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const rgb = (c, a = 1) => `rgba(${c.map(Math.round).join(",")},${a})`;
const SKIES = { cold: [[14, 26, 52], [52, 86, 130], [172, 200, 220]], mild: [[17, 38, 72], [70, 112, 152], [248, 208, 148]], hot: [[46, 24, 62], [178, 74, 72], [255, 178, 84]], unknown: [[18, 30, 40], [44, 62, 74], [104, 124, 134]] };
const random = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;

function createScene(root) {
  const $ = q => root.querySelector(q), canvas = $(".scene > canvas"), ctx = canvas.getContext("2d");
  const still = matchMedia("(prefers-reduced-motion: reduce)"), rnd = random(77);
  let data, send, field = null, known = {}, value = {}, example = null, timer = null, lastSent = 0, frame = 0, W = 0, H = 0, wasTime = 0;

  // 100 fixed places in 7 rows; the far rows are smaller. `order` decides which place changes crop first.
  const places = [];
  [18, 17, 15, 14, 13, 12, 11].forEach((n, r) => { for (let i = 0; i < n; i++) places.push({ r: r / 6, u: (i + .5) / n + (rnd() - .5) * .012, phase: rnd() * 6, crop: null, next: null, grow: 0, wait: 0 }); });
  const order = places.map((_, i) => i).sort(() => rnd() - .5);
  const drops = Array.from({ length: 260 }, () => ({ x: rnd(), y: rnd(), v: .8 + rnd() * .6 })), clouds = Array.from({ length: 9 }, () => ({ x: rnd(), y: .04 + rnd() * .2, s: .6 + rnd() * .9 }));
  // One soft cloud, drawn once from faint overlapping puffs.
  const cloud = document.createElement("canvas"); cloud.width = 520; cloud.height = 200;
  { const c = cloud.getContext("2d"); for (let i = 0; i < 70; i++) { const u = rnd() * 2 - 1, r = 26 + (1 - Math.abs(u)) * 46 * rnd() + 8, x = 260 + u * 185, y = 118 - (1 - u * u) * 46 * rnd(), g = c.createRadialGradient(x, y - r * .2, 0, x, y, r); g.addColorStop(0, `rgba(${150 + rnd() * 40},${165 + rnd() * 35},${182 + rnd() * 30},.2)`); g.addColorStop(1, "rgba(130,146,166,0)"); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); } }
  const now = { sky: SKIES.unknown.map(c => [...c]), rain: 0, haze: 0, sun: 0 };

  // ---------------------------------------------------------------- weather, from the readings
  function target() {
    const t = known.temperature ? (value.temperature - 8) / 36 : null;
    const sky = t === null ? SKIES.unknown : t < .5 ? SKIES.cold.map((c, i) => mix(c, SKIES.mild[i], t * 2)) : SKIES.mild.map((c, i) => mix(c, SKIES.hot[i], t * 2 - 1));
    return { sky, sun: t === null ? 0 : .45 + t * .55, rain: known.rainfall ? Math.max(0, (value.rainfall - 40) / 260) : 0, haze: known.humidity ? Math.max(0, (value.humidity - 45) / 55) : 0 };
  }

  function paint(time) {
    const dt = Math.min(.05, (time - wasTime) / 1000 || 0), quick = still.matches; wasTime = time;
    const goal = target(), k = quick ? 1 : 1 - Math.exp(-dt * 5);
    now.sky = now.sky.map((c, i) => mix(c, goal.sky[i], k)); for (const p of ["rain", "haze", "sun"]) now[p] += (goal[p] - now[p]) * k;
    const t = quick ? 0 : time / 1000, horizon = H * .5;

    const sky = ctx.createLinearGradient(0, 0, 0, horizon); sky.addColorStop(0, rgb(now.sky[0])); sky.addColorStop(.6, rgb(now.sky[1])); sky.addColorStop(1, rgb(now.sky[2]));
    ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);
    if (now.sun > .02) { const x = W * .8, y = horizon - H * .07, r = H * .055; const glow = ctx.createRadialGradient(x, y, 0, x, y, H * .42); glow.addColorStop(0, `rgba(255,232,170,${.75 * now.sun})`); glow.addColorStop(1, "rgba(255,210,130,0)"); ctx.fillStyle = glow; ctx.fillRect(0, 0, W, horizon + H * .1); blob(ctx, x, y, r, r, `rgba(255,246,214,${Math.min(1, now.sun * 1.3)})`); }
    clouds.forEach((c, i) => {
      const a = Math.max(0, Math.min(1, now.rain * 12 - i)) * .8; if (a <= 0) return;
      const s = c.s * H * .36; ctx.globalAlpha = a; ctx.drawImage(cloud, ((c.x + t * .006 * c.s) % 1.4 - .3) * W, c.y * H - s * .4, s * 2.6, s);
    }); ctx.globalAlpha = 1;

    [[.1, .055, .35], [.03, .035, .6]].forEach(([lift, amp, dark], j) => { ctx.fillStyle = rgb(mix(now.sky[2], [22, 52, 44], dark + .1)); ctx.beginPath(); ctx.moveTo(0, H); for (let x = 0; x <= W + 8; x += 8) ctx.lineTo(x, horizon - H * lift * .6 - Math.sin(x / W * 7 + j * 2) * H * amp * .5 - Math.sin(x / W * 17 + j) * H * amp * .2); ctx.lineTo(W, H); ctx.fill(); });
    const soil = ctx.createLinearGradient(0, horizon, 0, H); soil.addColorStop(0, "#6E7B45"); soil.addColorStop(.16, "#6B4F35"); soil.addColorStop(1, "#33231B"); ctx.fillStyle = soil; ctx.fillRect(0, horizon, W, H);
    ctx.fillStyle = "rgba(20,12,8,.22)"; for (let r = 0; r < 7; r++) { const y = rowY(r / 6); ctx.beginPath(); ctx.ellipse(W / 2, y + 2, W * .62, 3 + r * 1.3, 0, 0, TAU); ctx.fill(); }

    const base = Math.min(W * .115, H * .2);
    for (const p of places) {
      if (p.wait > 0) p.wait -= dt;
      else if (p.crop !== p.next) { p.grow -= quick ? 1 : dt * 4.5; if (p.grow <= 0) { p.crop = p.next; p.grow = 0; } }
      else if (p.crop && p.grow < 1) p.grow = Math.min(1, p.grow + (quick ? 1 : dt * 2.4));
      if (!p.crop) continue;
      const near = p.r, side = .05 - near * .035, x = W * (side + p.u * (1 - side * 2)), wind = .035 + now.rain * .06, lean = quick ? 0 : Math.sin(t * 1.4 + p.phase + p.u * 5) * wind + now.rain * .05;
      const g = p.grow < 1 ? 1 - Math.pow(1 - p.grow, 3) : 1;
      plant(ctx, p.crop, x, rowY(near), base * (.42 + near * .62), lean, g);
    }
    if (now.haze > .01) { const h = ctx.createLinearGradient(0, horizon - H * .16, 0, H * .82); h.addColorStop(0, "rgba(220,232,236,0)"); h.addColorStop(.35, `rgba(220,232,236,${now.haze * .42})`); h.addColorStop(1, "rgba(220,232,236,0)"); ctx.fillStyle = h; ctx.fillRect(0, horizon - H * .16, W, H * .6); }
    const n = Math.round(now.rain * drops.length); ctx.strokeStyle = "rgba(200,225,245,.5)"; ctx.lineWidth = 1.2; ctx.beginPath();
    for (let i = 0; i < n; i++) { const d = drops[i]; if (!quick) d.y = (d.y + dt * d.v * 1.5) % 1; const x = (d.x + d.y * .08) % 1 * W, y = d.y * H; ctx.moveTo(x, y); ctx.lineTo(x + 2, y + H * .028); } ctx.stroke();
    const small = W < 560, shade = ctx.createLinearGradient(0, 0, W * (small ? 1.6 : .72), 0); shade.addColorStop(0, `rgba(8,16,26,${small ? .74 : .62})`); shade.addColorStop(1, "rgba(8,16,26,0)"); ctx.fillStyle = shade; ctx.fillRect(0, 0, W, horizon);
    if (!quick) frame = requestAnimationFrame(paint);
  }
  const rowY = r => H * (.575 + Math.pow(r, 1.25) * .3);
  const redraw = () => { if (still.matches) { cancelAnimationFrame(frame); frame = requestAnimationFrame(t => { places.forEach(p => { p.wait = 0; p.crop = p.next; p.grow = 1; }); paint(t); }); } };
  const size = new ResizeObserver(() => { const b = $(".scene").getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); if (!b.width) return; W = b.width; H = b.height; canvas.width = W * d; canvas.height = H * d; ctx.setTransform(d, 0, 0, d, 0, 0); redraw(); });

  // ---------------------------------------------------------------- readings
  const show = (f, v) => { const m = data.features[f]; return v.toFixed(m.step < 1 ? 1 : 0) + (m.unit === "%" ? "%" : m.unit ? " " + m.unit : ""); };
  function report() {                          // at most one message every 110 ms while dragging, and always the last one
    clearTimeout(timer);
    const go = () => { lastSent = performance.now(); send("field", Object.fromEntries(Object.keys(data.features).map(f => [f, known[f] ? value[f] : null]))); };
    const left = 110 - (performance.now() - lastSent); if (left <= 0) go(); else timer = setTimeout(go, left);
  }
  function syncRow(f) {
    const row = $(`[data-f="${f}"]`), range = row.querySelector("[type=range]"); row.classList.toggle("off", !known[f]);
    row.querySelector("[type=checkbox]").checked = known[f]; range.value = value[f];
    const text = known[f] ? show(f, value[f]) : "Not measured"; row.querySelector("output").textContent = text; range.setAttribute("aria-valuetext", text);
  }
  function changed(f) { example = null; markExample(); syncRow(f); report(); redraw(); }
  const markExample = () => root.querySelectorAll(".examples button").forEach(b => b.setAttribute("aria-pressed", b.textContent === example));
  function load(readings) { for (const f in data.features) { known[f] = readings[f] != null; if (known[f]) value[f] = readings[f]; else value[f] ??= data.features[f].start; syncRow(f); } }

  function build() {
    $(".rows").replaceChildren(...Object.entries(data.features).map(([f, m]) => {
      const row = document.createElement("div"); row.className = "row"; row.dataset.f = f;
      row.innerHTML = `<div class="top"><label><input type="checkbox"><span></span></label><output></output></div><input type="range" min="${m.min}" max="${m.max}" step="${m.step}">`;
      row.querySelector("span").textContent = m.name;
      const box = row.querySelector("[type=checkbox]"), range = row.querySelector("[type=range]"); range.setAttribute("aria-label", m.name + " value");
      box.onchange = () => { known[f] = box.checked; changed(f); };
      range.oninput = () => { known[f] = true; value[f] = +range.value; changed(f); };      // dragging an unknown reading switches it on
      return row;
    }));
    const note = document.createElement("p"); note.className = "legend"; note.textContent = "Track colour: the crop that would lead at that value."; $(".rows").append(note);
    $(".examples").replaceChildren(...Object.keys(data.examples).map(name => { const b = document.createElement("button"); b.type = "button"; b.textContent = name; b.onclick = () => { load(data.examples[name]); example = name; markExample(); report(); redraw(); }; return b; }));
  }

  // ---------------------------------------------------------------- the network's answer
  function answer() {
    const set = (q, t) => { if ($(q).textContent !== t) $(q).textContent = t; };
    set(".crop", data.headline); set(".say", data.say); set(".warn", data.warn); $(".warn").hidden = !data.warn;
    const next = []; data.shares.forEach(s => { for (let i = 0; i < s.count; i++) next.push(s.crop); });
    // Keep every plant that can stay. Only the difference is pulled out and replanted.
    const spare = {}; next.forEach(c => spare[c] = (spare[c] || 0) + 1); const free = [];
    for (const i of order) { const p = places[i]; if (p.next && spare[p.next] > 0) spare[p.next]--; else free.push(p); }
    const add = Object.entries(spare).flatMap(([c, n]) => Array(n).fill(c)); free.forEach((p, i) => { p.next = add[i] ?? null; p.wait = i * .006; });

    $(".shares").replaceChildren(...data.shares.filter(s => s.count).slice(0, 4).map(s => { const li = document.createElement("li"), c = document.createElement("canvas"); c.width = c.height = 68; plant(c.getContext("2d"), s.crop, 34, 66, 62); const n = document.createElement("span"), b = document.createElement("b"); n.textContent = s.name; b.textContent = s.count; li.append(c, n, b); return li; }));
    for (const [f, runs] of Object.entries(data.tracks)) $(`[data-f="${f}"] [type=range]`).style.setProperty("--track", `linear-gradient(90deg, ${runs.map(([color, a, b]) => `${color} ${a}% ${b}%`).join(", ")})`);
    set(".hint", data.hint);
    const tests = $(".tests"), had = root.activeElement?.dataset?.test;
    if (tests.children.length !== data.next.length) tests.replaceChildren(...data.next.map(() => { const b = document.createElement("button"); b.type = "button"; b.append(document.createElement("span"), document.createElement("b"), document.createElement("i")); return b; }));
    data.next.forEach((n, i) => { const b = tests.children[i]; b.dataset.test = n.feature; b.children[0].textContent = "Add " + n.name; b.children[1].textContent = Math.round(n.after * 100) + "%"; b.children[2].style.transform = `scaleX(${n.after})`;
      b.onclick = () => { known[n.feature] = true; value[n.feature] = n.typical; changed(n.feature); $(`[data-f="${n.feature}"] [type=range]`).focus({ preventScroll: true }); }; });
    if (had && !root.activeElement) tests.firstChild?.focus();
    redraw();
  }

  return {
    update(c) { const first = !data; data = c.data; send = c.setStateValue; if (first) { build(); load(data.field); example = data.example; markExample(); size.observe($(".scene")); if (!still.matches) frame = requestAnimationFrame(paint); } answer(); },
    stop() { cancelAnimationFrame(frame); size.disconnect(); clearTimeout(timer); },
  };
}

const scenes = new WeakMap();
export default function (component) {
  const root = component.parentElement;
  if (!scenes.has(root)) scenes.set(root, createScene(root));
  scenes.get(root).update(component);
  return () => { scenes.get(root)?.stop(); scenes.delete(root); };
}
