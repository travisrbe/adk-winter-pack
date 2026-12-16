// Light / dark theme. The choice (auto, light or dark) is kept in localStorage; auto follows the system.
// index.html sets data-theme before first paint, so the page never flashes the wrong theme.
//
// The drawings are generated for paper and hard-code their colors, so each gets a dark twin here,
// as screen-only rules (print stays on white paper; the SVG files are untouched):
//  - Design drawings (spec, hipbelt) depict the real pack, so the fabric and hardware keep their true
//    colors (the body stays black, the UltraGrid chili); only the paper and the annotation (text,
//    callouts, leaders, dimensions, ground line) are swapped for the dark theme's.
//  - The pattern sheet is a diagram: every color has its lightness turned over in OKLab (dark ink
//    becomes light ink, paper becomes the dark sheet) while hue and chroma stay, so the fabric codes
//    and the blue / green marks keep their identity.

type Pref = "auto" | "light" | "dark";
const KEY = "theme";
const media = matchMedia("(prefers-color-scheme: dark)");

function pref(): Pref {
  const p = localStorage.getItem(KEY);
  return p === "light" || p === "dark" ? p : "auto";
}

function apply(): void {
  const p = pref();
  const dark = p === "dark" || (p === "auto" && media.matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  document.querySelectorAll<HTMLButtonElement>(".theme button").forEach((b) => {
    b.setAttribute("aria-pressed", String(b.dataset.pref === p));
  });
}

// ---- color math (sRGB <-> OKLab) ------------------------------------------------------------
const toLin = (c: number) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const toGam = (c: number) => (c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055);

function oklab(r: number, g: number, b: number): [number, number, number] {
  [r, g, b] = [toLin(r), toLin(g), toLin(b)];
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  return [
    0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s,
    1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
    0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s,
  ];
}

function srgb(L: number, a: number, b: number): [number, number, number] {
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  return [
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
  ].map((c) => Math.round(Math.min(1, Math.max(0, toGam(c))) * 255)) as [number, number, number];
}

function parse(c: string): [number, number, number] | null {
  let h = c.trim().toLowerCase();
  if (h === "white") h = "#fff";
  if (h === "black") h = "#000";
  if (!/^#([0-9a-f]{3}|[0-9a-f]{6})$/.test(h)) return null;
  if (h.length === 4) h = "#" + [...h.slice(1)].map((x) => x + x).join("");
  return [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255) as [number, number, number];
}

// Lightness turned over: the drawings' paper (#FAF8F5) lands on the dark sheet and their ink
// (#1F2328) on the dark theme's ink, with everything between on the same straight line.
function darkTwin(c: string): string | null {
  const rgb = parse(c);
  if (!rgb) return null;
  const [L, a, b] = oklab(...rgb);
  const L2 = Math.min(0.96, Math.max(0.16, 1.101 - 0.884 * L));
  const [r, g, bl] = srgb(L2, a, b);
  return "#" + [r, g, bl].map((x) => x.toString(16).padStart(2, "0")).join("");
}

const PROPS = ["fill", "stroke", "stop-color", "flood-color"] as const;
const DARK = ':root[data-theme="dark"]';
const PAPER = "#FAF8F5";

// Design drawings: the annotation colors only. Everything else is the pack itself.
const ANNOTATION: string[] = [
  `[fill="${PAPER}"] { fill: var(--sheet); }`,
  `[stroke="${PAPER}"] { stroke: var(--sheet); }`,
  `[fill="#1F2328"] { fill: var(--ink); }`,
  `[stroke="#1F2328"] { stroke: var(--ink); }`,
  `circle[fill="#FFFFFF"] { fill: var(--chip); }`,
  `text[fill="#6B6F76"] { fill: var(--muted); }`,
  `text[fill="#8A8F98"] { fill: #858a92; }`,
  `[stroke="#D9D4CC"], [stroke="#CFC8BE"] { stroke: var(--edge); }`,
];

/** Call once every drawing is in the page: writes the dark-theme rules for the colors they use. */
export function themeDrawings(): void {
  const rules = ANNOTATION.map((r) => `${DARK} svg.spec:not(.pattern) :where(${r.replace(" {", ") {")}`);
  const seen = new Map<string, Set<string>>(PROPS.map((p) => [p, new Set<string>()]));
  for (const p of PROPS) {
    document.querySelectorAll(`svg.pattern [${p}]`).forEach((el) => seen.get(p)!.add(el.getAttribute(p)!));
  }
  for (const [p, colors] of seen) {
    for (const c of colors) {
      const twin = c.toUpperCase() === PAPER ? "var(--sheet)" : darkTwin(c);
      if (twin) rules.push(`${DARK} svg.pattern :where([${p}="${c}"]) { ${p}: ${twin}; }`);
    }
  }
  // shapes with no fill of their own default to black: give them the theme's ink
  rules.push(`${DARK} svg.pattern { fill: var(--ink); }`);
  const style = document.createElement("style");
  style.id = "drawing-dark";
  style.textContent = `@media screen {\n${rules.join("\n")}\n}`;
  document.head.append(style);
}

/** The Auto / Light / Dark switch, in the header. */
export function initTheme(): void {
  const head = document.querySelector(".site-head")!;
  const box = document.createElement("div");
  box.className = "theme";
  box.innerHTML = `<div class="seg" role="group" aria-label="Theme">
    <button type="button" data-pref="auto" title="Follow the system setting">Auto</button>
    <button type="button" data-pref="light">Light</button>
    <button type="button" data-pref="dark">Dark</button></div>`;
  head.append(box);
  box.addEventListener("click", (e) => {
    const b = (e.target as Element).closest<HTMLButtonElement>("button[data-pref]");
    if (!b) return;
    if (b.dataset.pref === "auto") localStorage.removeItem(KEY);
    else localStorage.setItem(KEY, b.dataset.pref!);
    apply();
  });
  media.addEventListener("change", apply);
  apply();
}
