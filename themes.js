/* themes.js: the football site's copy of the baseball site's color schemes. Loaded in <head> before fb.css, so the scheme's colors are on <html> as
   --name properties before the first paint; fb.css's :root values are only the fallback. Every key it saves starts with "fb." (both sites live on
   seanvarg13.github.io and share one localStorage). A device that hasn't picked here follows what the baseball site has on it. */
window.FB_DEFAULTS = Object.assign({ scheme: "unc-main", font: "studio", theme: "system", view: "auto" }, window.FB_DEFAULTS || {});
document.documentElement.classList.add("tsans");   // the tables' one dress: 13px type in roomy rows, as on the baseball site
window.FB_THEMES = (function () {
  const W = "rgba(255, 255, 255, ";
  // type on a dark fill / on a light fill
  const onDark = (ink) => ({ "accent-2-ink": "#ffffff", "accent-2-dim": W + "0.82)", "on-fill-wash": W + "0.12)", "on-fill-wash-2": W + "0.22)", "on-fill-line": W + "0.4)", "tab-ink": ink || "#ffffff" });

  // Each scheme: light = the full token set; dark = only what changes (overlaid on light when the page is dark). Token names are the
  // custom property names without "--". A scheme with flat: true gets data-flat on <html> (the stylesheet takes every outline off under it).
  const S = {
    // the baseball site's two uniforms, word for word (1 Jan 2027: "make the theme and everything identical")
    "unc-main": {
      name: "UNC", uni: "unc", blurb: "Carolina blue and white, navy type and thin navy outlines, the helmet's argyle for every double line.",
      light: { "flat-ink": "#13294b", phsep: "#ffffff", accent: "#13294b", "accent-2": "#6ab6dc", ...onDark(), "accent-2-text": "#13294b", pop: "#ffffff", rule: "#13294b", "stripe-line": "transparent", "accent-wash": "rgba(106, 182, 220, 0.14)",
               ink: "#13294b", "ink-2": "#3a4a66", hover: "#eef7fc", page: "#ffffff", surface: "#ffffff", "surface-2": "#ffffff", hair: "#cfdce5", rail: "#a9bcc8", stripe: "#ffffff", band: "#6ab6dc", plate: "#cfdce5", muted: "#56647d",
               btn: "#ffffff", "btn-ink": "#13294b", "btn-line": "#13294b", "tab-fill": "#ffffff", "tab-ink": "#13294b",
               ground: "#ffffff", "line-soft": "#cfdce5", frame: "#13294b", secrule: "#13294b", "accent-ink": "#13294b", "band-ink": "#ffffff", svtext: "#13294b", svrule: "#cfdce5", pctrack: "#e4edf3", outline: "#13294b" },
      dark: { phsep: "#182026", accent: "#ffffff", "accent-2": "#6ab6dc", "accent-2-text": "#9fd4ee", pop: "#1b242b", rule: "#ffffff", ink: "#ffffff", "ink-2": "#d2dbe1", hover: "#23303a", "accent-wash": "rgba(106, 182, 220, 0.18)",
              page: "#0f1418", surface: "#182026", "surface-2": "#1f2a32", hair: "#33434e", rail: "#4a5e6b", stripe: "#141b20", band: "#182026", plate: "#33434e", muted: "#a5b4be",
              btn: "#ffffff", "btn-ink": "#13294b", "btn-line": "#ffffff", "tab-fill": "#ffffff", "tab-ink": "#13294b", ground: "#0f1418", "line-soft": "#33434e", frame: "#4a5e6b", secrule: "#ffffff", pctrack: "#33434e", svrule: "#33434e",
              svtext: "#ffffff", "accent-ink": "#ffffff", "flat-ink": "#ffffff" },
    },
    cowboys: {
      name: "Cowboys", uni: "cowboys", blurb: "White headers with navy stripes, the navy jersey's type and buttons.",   /* the default for 22 Dec 2026 */
      light: { "flat-ink": "#1f2a44", phsep: "#ffffff", accent: "#1f2a44", "accent-2": "#1f2a44", ...onDark(), "accent-2-text": "#1f2a44", pop: "#ffffff", rule: "#1f2a44", "stripe-line": "transparent", "accent-wash": "rgba(31, 42, 68, 0.06)",
               ink: "#1f2a44", "ink-2": "#414b62", hover: "#f3f4f7", page: "#ffffff", surface: "#ffffff", "surface-2": "#ffffff", hair: "#cfd4dd", rail: "#aeb6c4", stripe: "#ffffff", band: "#1f2a44", plate: "#cfd4dd", muted: "#5d6679",
               btn: "#ffffff", "btn-ink": "#1f2a44", "btn-line": "#1f2a44", "tab-fill": "#ffffff", "tab-ink": "#1f2a44",
               ground: "#ffffff", "line-soft": "#cfd4dd", frame: "#1f2a44", secrule: "#1f2a44", "accent-ink": "#1f2a44", "band-ink": "#ffffff", svtext: "#1f2a44", svrule: "#cfd4dd", pctrack: "#e6e9ef", outline: "#1f2a44" },
      dark: { phsep: "#1f2a44", accent: "#ffffff", "accent-2": "#1f2a44", "accent-2-text": "#ffffff", pop: "#ffffff", rule: "#ffffff", ink: "#ffffff", "ink-2": "#d3d9e4", hover: "#2b3858", "accent-wash": "rgba(255, 255, 255, 0.1)",
              page: "#141c30", surface: "#1f2a44", "surface-2": "#26334f", hair: "#3c4965", rail: "#55627f", stripe: "#1b253d", band: "#1f2a44", plate: "#3c4965", muted: "#aeb8cb",
              btn: "#ffffff", "btn-ink": "#1f2a44", "btn-line": "#ffffff", "tab-fill": "#ffffff", "tab-ink": "#1f2a44", ground: "#141c30", "line-soft": "#3c4965", frame: "#55627f", secrule: "#ffffff", pctrack: "#3c4965", svrule: "#3c4965",
              svtext: "#ffffff", "accent-ink": "#ffffff", "flat-ink": "#ffffff" },
    },
  };

  // the site's type: Barlow Condensed for headings, names and big numbers, Source Sans 3 for everything else; Roboto Condensed 700 is the
  // percentile bubbles' digits only. The files are in fonts/, named at the top of fb.css.
  const F = {
    studio: { name: "Barlow Condensed + Source Sans 3", blurb: "Condensed headings, an easy-reading text face — the same on every page and device.",
              display: '"Barlow Condensed", "Arial Narrow", "Helvetica Neue", Arial, sans-serif',
              body: '"Source Sans 3", "Source Sans Pro", -apple-system, "Segoe UI", Helvetica, Arial, sans-serif' },
  };

  const LS = { scheme: "fb.scheme", font: "fb.font", theme: "fb.theme", view: "fb.view" };   // JSON-encoded strings, like fb.js's store
  const DEFAULTS = window.FB_DEFAULTS;
  if (!S[DEFAULTS.scheme]) DEFAULTS.scheme = "unc-main";
  if (!F[DEFAULTS.font]) DEFAULTS.font = "studio";
  // this site's own pick, else the baseball site's on this device (the same keys under "draft2027."; both sites share one origin), so
  // the two look alike until he picks something different here
  const own = (k) => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : null; } catch { return null; } };
  const get = (k) => { const v = own(k); if (v != null) return v; try { const b = localStorage.getItem("draft2027." + k.slice(3)); return b ? JSON.parse(b) : null; } catch { return null; } };
  const put = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode */ } };
  const root = document.documentElement;
  // every device moves to the baseball site's look once (1 Jan 2027); what he picks after that stays
  try { if (!localStorage.getItem("fb.uniform1")) { localStorage.setItem("fb.uniform1", "1"); localStorage.removeItem(LS.scheme); } } catch { /* private mode */ }
  const current = () => ({
    scheme: S[get(LS.scheme)] ? get(LS.scheme) : DEFAULTS.scheme,
    font: F[get(LS.font)] ? get(LS.font) : DEFAULTS.font,
    theme: ["light", "dark"].includes(get(LS.theme)) ? get(LS.theme) : "system",
  });
  const isDark = () => root.dataset.theme === "dark" || (root.dataset.theme !== "light" && matchMedia("(prefers-color-scheme: dark)").matches);
  let setKeys = [];
  const lumOf = (hex) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return null; const v = [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16) / 255).map((x) => (x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4))); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  // the first candidate that reads at 4.5:1 on bg, else the best of them
  const pickInk = (bg, cands) => { const lb = lumOf(bg); if (lb == null) return cands[0]; let best = cands[0], bc = 0;
    for (const c of cands) { const l = lumOf(c); if (l == null) continue; const r = (Math.max(l, lb) + 0.05) / (Math.min(l, lb) + 0.05); if (r >= 4.5) return c; if (r > bc) { bc = r; best = c; } } return best; };

  function apply() {
    const cur = current();
    if (cur.theme !== "system" && root.dataset.theme !== cur.theme) root.dataset.theme = cur.theme;   // explicit choice; "system" leaves the OS value alone
    const sc = S[cur.scheme];
    const tokens = Object.assign({}, sc.light, isDark() ? sc.dark : {});
    for (const k of setKeys) if (!(k in tokens)) root.style.removeProperty("--" + k);
    for (const [k, v] of Object.entries(tokens)) root.style.setProperty("--" + k, v);
    setKeys = Object.keys(tokens);
    // the light palette's ink in dark mode too: a white box on the band (the header's pages, Filters, the Settings tabs) writes in it
    root.style.setProperty("--ink-day", sc.light.ink);
    // the ink for type set straight on the band colour (accent-2): the band ink where it reads (4.5:1), else the light ink, white or near-black
    root.style.setProperty("--band2-ink", pickInk(tokens["accent-2"], [tokens["band-ink"], sc.light.ink, "#ffffff", "#141414"]));
    root.dataset.scheme = cur.scheme;
    if (sc.uni) root.dataset.uni = sc.uni;
    root.toggleAttribute("data-dk", isDark());
    const f = F[cur.font];
    root.style.setProperty("--display", f.display);
    root.style.setProperty("--body", f.body);
    root.dataset.font = cur.font;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = tokens.phsep;
  }
  // Mobile / desktop layout: "auto" follows the screen; "desktop" on a phone widens the viewport so the full layout shows zoomed out
  const viewPref = () => (["mobile", "desktop"].includes(get(LS.view)) ? get(LS.view) : (["mobile", "desktop"].includes(DEFAULTS.view) ? DEFAULTS.view : "auto"));
  const hasOwn = () => [LS.scheme, LS.font, LS.theme, LS.view].some((k) => own(k) != null);
  const useDefaults = () => { for (const k of [LS.scheme, LS.font, LS.theme, LS.view]) { try { localStorage.removeItem(k); } catch { /* */ } } delete root.dataset.theme; apply(); applyView(); };
  const smallScreen = () => matchMedia("(max-width: 700px)").matches || (navigator.maxTouchPoints > 1 && Math.min(screen.width, screen.height) <= 700);
  function applyView() {
    const pref = viewPref(), small = smallScreen();
    const view = pref === "auto" ? (small ? "mobile" : "desktop") : pref;
    root.dataset.view = view;   // the stylesheet keys its phone rules on :root[data-view="mobile"], not on a media query
    const vp = document.querySelector('meta[name="viewport"]');
    if (vp) vp.content = view === "desktop" && small ? "width=1100, viewport-fit=cover" : "width=device-width, initial-scale=1, viewport-fit=cover";
    return view;
  }
  function setView(v) { put(LS.view, v); applyView(); }
  function set(changes) {
    if (changes.scheme && S[changes.scheme]) put(LS.scheme, changes.scheme);
    if (changes.font && F[changes.font]) put(LS.font, changes.font);
    if (changes.theme) { put(LS.theme, changes.theme); if (changes.theme === "system") delete root.dataset.theme; }
    apply();
  }
  apply(); applyView();
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", apply);
  new MutationObserver(apply).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  window.addEventListener("resize", () => { if (viewPref() === "auto") applyView(); });
  return { schemes: S, fonts: F, defaults: DEFAULTS, current, isDark, apply, set, viewPref, applyView, setView, view: () => root.dataset.view, hasOwn, useDefaults };
})();
