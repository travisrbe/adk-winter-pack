// Sew tab: the sewing order, as a list of every step in its groups, and step by step in large type.
// #sew shows the list; #step-13 shows one step. The step last shown is remembered, so "Step by step" picks up
// there. Not a checklist: nothing is marked done.
import { cutById, pack, steps } from "./data";
import { wire } from "./highlight";
import { esc, num } from "./util";

const KEY = "sew-step";

// Detail drawings, one per step that has one: design/drawings/details/step-NN.svg (draw_details.py).
const files = import.meta.glob("../../design/drawings/details/step-*.svg", { query: "?raw", import: "default", eager: true });
const detail = new Map<number, string>();
for (const [file, svg] of Object.entries(files)) {
  const n = Number(file.match(/step-(\d+)\.svg$/)![1]);
  // the site sizes it; class "spec" gives it the drawings' font, highlighting and dark-theme colors
  detail.set(n, (svg as string).replace(/<svg ([^>]*?) width="\d+" height="\d+"/, '<svg class="spec detail" $1'));
}
// Progress diagrams, the body after each step of its build: design/drawings/details/progress-NN.svg. They sit below
// the step's own drawing.
const progFiles = import.meta.glob("../../design/drawings/details/progress-*.svg", { query: "?raw", import: "default", eager: true });
const progress = new Map<number, string>();
for (const [file, svg] of Object.entries(progFiles)) {
  const n = Number(file.match(/progress-(\d+)\.svg$/)![1]);
  progress.set(n, (svg as string).replace(/<svg ([^>]*?) width="\d+" height="\d+"/, '<svg class="spec detail" $1'));
}
// The double-welt seam, drawn once (seam.svg): every step that double-welts sews it this way.
const seamSvg = Object.values(import.meta.glob("../../design/drawings/details/seam.svg", { query: "?raw", import: "default", eager: true }))[0] as string;
const seam = seamSvg.replace(/<svg ([^>]*?) width="\d+" height="\d+"/, '<svg class="spec detail" $1');
// Each drawing defines its own pattern (the UltraGrid fill, id "chiliD"), and the same drawing sits in both views. A
// url(#id) resolves to the first element with that id in the page, which may be in a hidden view and then paints
// nothing, so every copy gets its own ids.
let copies = 0;
function figure(n: number): string | undefined {
  const svg = detail.get(n);
  if (!svg) return undefined;
  const tag = `-d${++copies}`;
  return svg.replace(/id="([^"]+)"/g, `id="$1${tag}"`).replace(/url\(#([^)]+)\)/g, `url(#$1${tag})`);
}
const callFor = new Map(pack.sew.calls.map((c) => [c.step, c]));

function lastStep(): number {
  const n = Number(localStorage.getItem(KEY));
  return n >= 1 && n <= steps.length ? n : 1;
}

/** The feature numbers and pattern pieces a step works on. */
function uses(s: (typeof steps)[number]): string {
  const feats = s.features.length
    ? `<span class="chips">${s.features.map((n) => num(n, "button")).join("")}</span>` : "";
  const pieces = s.pieces.map((id) => `<span class="piece">${esc(cutById.get(id)!.piece)}</span>`).join("");
  return feats || pieces
    ? `<div class="uses">${feats}${pieces ? `<span class="pieces">${pieces}</span>` : ""}</div>` : "";
}

function call(n: number): string {
  const c = callFor.get(n);
  return c ? `<p class="call"><span>At the machine</span> <b>${esc(c.title)}:</b> ${c.html}</p>` : "";
}

// A titled step's sub-list is its actions, in order: numbered. An untitled step's is a plain list.
const sub = (s: (typeof steps)[number]) => {
  if (!s.sub.length) return "";
  const tag = s.title ? "ol" : "ul";
  return `<${tag} class="${s.title ? "acts" : ""}">${s.sub.map((x) => `<li>${x}</li>`).join("")}</${tag}>`;
};
/** The step's text in the list: its title in bold with any lead, or the whole paragraph. */
const head = (s: (typeof steps)[number]) =>
  s.title ? `<p><b class="step-title">${s.title}</b>${s.html ? ` <span class="lead">${s.html}</span>` : ""}</p>` : `<p>${s.html}</p>`;

export function renderSew(root: HTMLElement, open: (id: string, note: string | null) => void): void {
  const list = pack.sew.groups
    .map(
      (g) => `<h2>${esc(g.name)}${g.note ? ` <span>(${esc(g.note)})</span>` : ""}</h2>
        <ol class="steps">${g.steps
          .map((s) => {
            const st = steps[s.n - 1];
            const fig = figure(s.n);
            const pr = progress.get(s.n);
            const link = (inner: string, cls = "") =>
              `<a class="sheet step-fig${cls}" href="#step-${s.n}" title="Step ${s.n}, step by step">${inner}</a>`;
            return `<li id="sew-${s.n}" class="${fig || pr ? "has-fig" : ""}">
              <a class="step-n" href="#step-${s.n}" title="Step ${s.n}, step by step">${s.n}</a>
              <div class="step-text">${head(st)}${sub(st)}${call(s.n)}${uses(st)}</div>
              ${fig || pr ? `<div class="step-figs">${fig ? link(fig) : ""}${pr ? link(pr, " step-prog") : ""}</div>` : ""}
            </li>`;
          })
          .join("")}</ol>`,
    )
    .join("");

  const rail = pack.sew.groups
    .map(
      (g) => `<div class="rail-group"><h4>${esc(g.name)}</h4>
        ${g.steps.map((s) => `<a href="#step-${s.n}" data-n="${s.n}" class="${callFor.has(s.n) ? "has-call" : ""}">${s.n}</a>`).join("")}
      </div>`,
    )
    .join("");

  root.innerHTML = `
    <nav class="subtabs" aria-label="Sew views">
      <a href="#sew" data-view="list">Sewing order</a>
      <a href="#step-${lastStep()}" data-view="step">Step by step</a>
    </nav>
    <div class="view view-list">
      <p class="intro">${pack.sew.introHtml}</p>
      <div class="before"><p><b>Before sewing.</b> ${pack.sew.beforeHtml}</p>
        <figure class="sheet seam-def">${seam.replace(/id="([^"]+)"/g, 'id="$1-seam"').replace(/url\(#([^)]+)\)/g, "url(#$1-seam)")}</figure></div>
      ${list}
    </div>
    <div class="view view-step">
      <nav class="rail" aria-label="Steps">${rail}</nav>
      <article class="step-card" aria-live="polite"></article>
    </div>`;
  wire(root, open);

  document.addEventListener("keydown", (e) => {
    if (root.hidden || root.dataset.view !== "step" || e.altKey || e.ctrlKey || e.metaKey) return;
    if ((e.target as Element).closest("input, textarea, select")) return;
    if (document.body.classList.contains("drawer-open")) return;
    const n = Number(root.dataset.step);
    if (e.key === "ArrowRight" && n < steps.length) location.hash = `step-${n + 1}`;
    else if (e.key === "ArrowLeft" && n > 1) location.hash = `step-${n - 1}`;
  });
}

export function showSew(root: HTMLElement, step: number | null): void {
  root.dataset.view = step ? "step" : "list";
  root.querySelectorAll<HTMLElement>(".subtabs a").forEach((a) =>
    a.classList.toggle("active", a.dataset.view === root.dataset.view));
  if (!step) return;

  const s = steps[step - 1];
  root.dataset.step = String(step);
  localStorage.setItem(KEY, String(step));
  root.querySelector<HTMLAnchorElement>('.subtabs a[data-view="step"]')!.href = `#step-${step}`;
  root.querySelectorAll<HTMLElement>(".rail a").forEach((a) => {
    const on = a.dataset.n === String(step);
    a.classList.toggle("active", on);
    if (on) a.setAttribute("aria-current", "step");
    else a.removeAttribute("aria-current");
  });
  const prev = step > 1 ? `<a class="btn" href="#step-${step - 1}" rel="prev">← Step ${step - 1}</a>` : `<span></span>`;
  const next = step < steps.length ? `<a class="btn primary" href="#step-${step + 1}" rel="next">Step ${step + 1} →</a>` : `<span></span>`;
  root.querySelector(".step-card")!.innerHTML = `
    <p class="where">${esc(s.group)} · step ${step} of ${steps.length}</p>
    <h2><span class="big-n">${step}</span> <span>${s.title ?? s.html}</span></h2>
    ${s.title && s.html ? `<p class="lead">${s.html}</p>` : ""}
    ${sub(s)}
    ${call(step)}
    ${uses(s)}
    ${detail.has(step) ? `<figure class="sheet step-fig">${figure(step)}</figure>` : ""}
    ${progress.has(step) ? `<figure class="sheet step-fig step-prog">${progress.get(step)}</figure>` : ""}
    <nav class="step-nav">${prev}${next}</nav>
    <p class="hint">← and → keys step through.</p>`;
}
