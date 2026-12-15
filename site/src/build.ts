// Build tab: the construction notes in spec order with each item's parts, and the shopping list.
import { pack, partById } from "./data";
import { wire } from "./highlight";
import { esc, num } from "./util";

export function renderBuild(root: HTMLElement, open: (id: string, note: string | null) => void): void {
  const groups = [...new Set(pack.features.map((f) => f.group))];
  const notes = groups
    .map(
      (g) => `<h2>${esc(g)}</h2>` +
        pack.features
          .filter((f) => f.group === g)
          .map((f) => {
            const parts = f.parts.map((id) => `<li>${esc(partById.get(id)!.name)}</li>`).join("");
            return `<article class="item" id="build-${f.id}">
              <h3>${num(f.id, "button")} ${esc(f.name)}</h3>
              <div class="note">${f.noteHtml}</div>
              ${parts ? `<div class="parts"><h4>Parts</h4><ul>${parts}</ul></div>` : ""}
            </article>`;
          })
          .join(""),
    )
    .join("");

  const shopping = pack.sections
    .map((s) => {
      const rows = pack.parts
        .filter((p) => p.section === s.id)
        .map(
          (p) => `<tr>
            <td class="part-name">${esc(p.name)}</td>
            <td class="qty">${esc(p.qty)}</td>
            <td class="for">${esc(p.use)}${p.features.length ? `<span class="chips">${p.features.map((n) => num(n, "button")).join("")}</span>` : ""}</td>
          </tr>`,
        )
        .join("");
      return `<h3>${esc(s.name)}</h3>${s.note ? `<p class="section-note">${esc(s.note)}</p>` : ""}
        <table class="parts-table">
          <thead><tr><th>Part</th><th>Amount</th><th>For</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>`;
    })
    .join("");

  root.innerHTML = `
    <nav class="subtabs" aria-label="Build views">
      <a href="#build" data-view="notes">Construction notes</a>
      <a href="#shopping" data-view="shopping">Shopping list</a>
    </nav>
    <div class="view view-notes">
      <p class="intro">How each feature is built, numbered to match the drawings, with the parts it uses.</p>
      ${notes}
    </div>
    <div class="view view-shopping">
      <div class="intro">${pack.partsIntroHtml}</div>
      ${shopping}
    </div>`;
  wire(root, open);
}

export function showBuildView(root: HTMLElement, view: "notes" | "shopping"): void {
  root.dataset.view = view;
  root.querySelectorAll<HTMLElement>(".subtabs a").forEach((a) => a.classList.toggle("active", a.dataset.view === view));
}
