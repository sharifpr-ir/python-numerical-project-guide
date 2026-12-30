// Explicit heat conduction in a 50 mm steel wall, the same model as code/heat.py.
const ALPHA = 1.4e-5, WIDTH = 0.05, CELLS = 20, TIME = 20;

function solve(steps) {
  const dt = TIME / steps, dx = WIDTH / CELLS, fo = ALPHA * dt / dx ** 2;
  let t = Array(CELLS + 1).fill(100);
  t[0] = t[CELLS] = 0;
  for (let n = 0; n < steps; n++)
    t = t.map((v, i) => i % CELLS ? v + fo * (t[i + 1] - 2 * v + t[i - 1]) : 0);
  return { dt, fo, t, middle: t[CELLS / 2] };
}

if (typeof document !== "undefined") {
  const slider = document.querySelector("#steps"), out = document.querySelector("#lab-out");
  const canvas = document.querySelector("#lab-plot"), ctx = canvas.getContext("2d");
  const fa = (x, d) => x.toLocaleString("fa-IR", { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: false });

  function draw() {
    const r = solve(Number(slider.value)), bad = r.fo > 0.5;
    const values = [["گام زمانی", fa(r.dt, 4) + " ثانیه"], ["عدد فوریه", fa(r.fo, 3)], ["دمای وسط", fa(r.middle, 2) + " درجه"], ["حل دقیق", fa(42.15, 2) + " درجه"]];
    out.replaceChildren(...values.map(([name, value]) => Object.assign(document.createElement("span"), { textContent: name + ": " + value })));
    out.className = bad ? "bad" : "";

    const w = canvas.clientWidth, h = canvas.clientHeight, k = devicePixelRatio || 1;
    canvas.width = w * k; canvas.height = h * k; ctx.setTransform(k, 0, 0, k, 0, 0);
    const low = Math.min(0, ...r.t), high = Math.max(50, ...r.t), pad = 16, left = 58;
    const X = i => left + i / CELLS * (w - left - pad), Y = v => h - 26 - (v - low) / (high - low) * (h - 42);
    ctx.font = "12px Vazirmatn, Tahoma"; ctx.fillStyle = "#5a6a6e"; ctx.strokeStyle = "#d5dcd4"; ctx.textAlign = "right";
    for (const v of [low, (low + high) / 2, high]) {
      ctx.beginPath(); ctx.moveTo(left, Y(v)); ctx.lineTo(w - pad, Y(v)); ctx.stroke();
      ctx.fillText(Math.abs(v) < 1e5 ? fa(v, 0) : v.toExponential(1), left - 8, Y(v) + 4);
    }
    ctx.textAlign = "center"; ctx.fillText("فاصله از سطح: ۰ تا ۵۰ میلی‌متر", (w + left) / 2, h - 6);
    ctx.strokeStyle = ctx.fillStyle = bad ? "#b8431f" : "#0b6b61"; ctx.lineWidth = 2; ctx.beginPath();
    r.t.forEach((v, i) => i ? ctx.lineTo(X(i), Y(v)) : ctx.moveTo(X(i), Y(v))); ctx.stroke();
    r.t.forEach((v, i) => { ctx.beginPath(); ctx.arc(X(i), Y(v), 3, 0, 7); ctx.fill(); });
  }
  slider.addEventListener("input", draw); addEventListener("resize", draw); document.fonts.ready.then(draw); draw();
}
if (typeof module !== "undefined") module.exports = { solve };
