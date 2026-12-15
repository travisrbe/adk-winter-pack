// Design tab: the spec views and the hipbelt sheet, with their keys, hover highlighting and layer toggles.
import specSvg from "../../design/drawings/spec-interactive.svg?raw";
import beltSvg from "../../design/drawings/hipbelt-interactive.svg?raw";
import { pack } from "./data";
import { wire } from "./highlight";
import { esc, num } from "./util";

// Each toggle hides one or more of the drawings' layers (data-layer values), space-separated.
const LAYERS = [
  ["seams", "Seams"],
  ["webbing hardware", "Webbing and hardware"],
  ["dims", "Dimensions"],
  ["items", "Items carried"],
] as const;

export function renderDesign(root: HTMLElement, open: (id: string, note: string | null) => void): void {
  const key = pack.features
    .map((f) => `<li data-key="${f.id}" tabindex="0">${num(f.id)}<span>${esc(f.spec)}</span></li>`)
    .join("");
  const beltKey = pack.belt
    .map((b) => `<li data-key="${b.id}" tabindex="0">${num(b.id)}<span>${esc(b.label)}</span></li>`)
    .join("");

  root.innerHTML = `
    <div class="toolbar" role="group" aria-label="Layers">
      <span class="toolbar-label">Layers</span>
      ${LAYERS.map(([id, label]) => `<label><input type="checkbox" data-toggle="${id}" checked> ${label}</label>`).join("")}
    </div>
    <figure class="sheet">${specSvg}</figure>
    <p class="legend">Dashed gray items are carried gear; light dashed lines are hidden internal parts.
      Point at a part to see what it is, or click it for more.</p>
    <ol class="key">${key}</ol>
    <h2 class="sheet-title">${num(14)} Hipbelt</h2>
    <figure class="sheet">${beltSvg}</figure>
    <ol class="key key-belt">${beltKey}</ol>`;

  root.querySelectorAll("svg.spec").forEach((svg) => {
    svg.setAttribute("role", "img");
    svg.removeAttribute("width");
    svg.removeAttribute("height");
  });

  for (const cb of root.querySelectorAll<HTMLInputElement>("input[data-toggle]")) {
    cb.addEventListener("change", () => {
      for (const l of cb.dataset.toggle!.split(" ")) document.body.classList.toggle(`hide-${l}`, !cb.checked);
    });
  }
  wire(root, open);
}
