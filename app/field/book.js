
// The crop book: 22 drawings to pick from, and the recorded ranges of the one you picked.
export default function ({ parentElement: root, data, setTriggerValue }) {
  const grid = root.querySelector(".grid"), card = root.querySelector(".card");
  const picture = (crop, px) => { const c = document.createElement("canvas"); c.width = c.height = px; c.setAttribute("aria-hidden", "true"); plant(c.getContext("2d"), crop, px / 2, px * .96, px * .92); return c; };
  if (!grid.children.length) {
    grid.append(...data.crops.map(k => { const b = document.createElement("button"); b.type = "button"; b.dataset.crop = k.crop; b.append(picture(k.crop, 156), k.name); return b; }));
    card.innerHTML = `<header><span></span><h2></h2></header><div class="ranges"></div><button type="button" class="go">Load into the field</button>`;
    card.querySelector(".ranges").append(...data.features.map(() => { const d = document.createElement("div"); d.className = "range"; d.innerHTML = `<div><span></span><b></b></div><div class="bar"><i></i></div>`; return d; }));
  }
  const open = k => {
    grid.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.crop === k.crop));
    card.querySelector("header").replaceChild(picture(k.crop, 208), card.querySelector("header").firstChild); card.querySelector("h2").textContent = k.name;
    [...card.querySelectorAll(".range")].forEach((d, i) => { const r = k.ranges[i]; d.querySelector("span").textContent = data.features[i]; d.querySelector("b").textContent = r.text; const bar = d.querySelector("i"); bar.style.background = k.color; bar.style.transform = `translateX(${r.from}%) scaleX(${(r.to - r.from) / 100})`; });
    card.querySelector(".go").onclick = () => setTriggerValue("chosen", k.crop);
  };
  data.crops.forEach((k, i) => grid.children[i].onclick = () => { open(k); if (matchMedia("(max-width: 860px)").matches) card.scrollIntoView({ block: "center", behavior: "smooth" }); });
  if (!grid.querySelector('[aria-pressed="true"]')) open(data.crops.find(k => k.crop === data.start));
}
