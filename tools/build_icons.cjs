// the logo: the baseball site's ball turned into a football, white with navy laces on the light blue. node tools/build_icons.cjs writes every icon (needs playwright)
const { chromium } = require("playwright"); const OUT = __dirname + "/../icons/", BL = "#6ab6dc", NV = "#13294b", W = "#fff";
// drawn upright round (512, 512): two arcs for the ball, a stripe near each end, the laces; r is half its length
const ball = (r, k = 1) => {
  const h = r * .62, R = (r * r + h * h) / (2 * h), p = `M${512 - r} 512A${R} ${R} 0 0 1 ${512 + r} 512A${R} ${R} 0 0 1 ${512 - r} 512Z`, w = 26 * r / 372 * k; let g = "";
  for (const s of [-1, 1]) { const x = 512 + s * r * .66; g += `<path d="M${x} ${512 - h}Q${x - s * r * .13} 512 ${x} ${512 + h}" fill="none" stroke="${NV}" stroke-width="${r * .1 * k}"/>`; }
  let l = `<path d="M${512 - r * .36} 512H${512 + r * .36}" stroke="${NV}" stroke-width="${r * .07 * k}" stroke-linecap="round"/>`; const n = k > 1.25 ? 3 : 4;
  for (let i = 0; i < n; i++) { const x = 512 + r * (-.26 + .52 * i / (n - 1)); l += `<path d="M${x} ${512 - r * .13}V${512 + r * .13}" stroke="${NV}" stroke-width="${r * .07 * k}" stroke-linecap="round"/>`; }
  return `<g transform="rotate(-38 512 512)"><clipPath id="c"><path d="${p}"/></clipPath><path d="${p}" fill="${W}"/><g clip-path="url(#c)">${g}</g>${l}<path d="${p}" fill="none" stroke="${NV}" stroke-width="${w}" stroke-linejoin="round"/></g>`;
};
const sq = (rx, body) => `<rect width="1024" height="1024" rx="${rx}" fill="${BL}"/>` + body;
const mac = `<g transform="translate(100 100) scale(${824 / 1024})">${sq(1024 * .2237, ball(420))}</g>`;
const F = { "icon-512": [512, sq(0, ball(420))], "icon-192": [192, sq(0, ball(420))], "icon-180": [180, sq(0, ball(420))], "icon-32": [32, sq(200, ball(480, 1.4))], "app-512": [512, mac], "app-192": [192, mac], "logo-fg": [128, ball(465, 1.15)] };
(async () => { const b = await chromium.launch(), p = await b.newPage();
  for (const [n, [s, body]] of Object.entries(F)) { await p.setViewportSize({ width: s, height: s }); await p.setContent(`<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="${s}" height="${s}" viewBox="0 0 1024 1024" style="display:block">${body}</svg>`); await p.screenshot({ path: OUT + n + ".png", omitBackground: true }); }
  await b.close(); })();
