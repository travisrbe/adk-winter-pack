// Pattern tab: the pieces, the cut list, the cut layouts, the placement marks and the front zip geometry.
// A pattern, not prose: pattern.py --interactive leaves the sheet's paragraphs out.
//
// Pieces, cut-layout pieces and cut-list rows share ids (data-p); placement marks and the marks table share ids
// (data-m). Pointing at any of them lights up all of its counterparts.
import patternSvg from "../../design/drawings/pattern-interactive.svg?raw";
import { pack, type Cut } from "./data";
import { panZoom } from "./panzoom";
import { esc } from "./util";

const P = pack.pattern;
type SectionName = keyof typeof P.sections;
const sheet = new DOMParser().parseFromString(patternSvg, "image/svg+xml");

/** One part of the pattern sheet as its own drawing. */
function drawing(name: SectionName, label: string): string {
  const g = sheet.querySelector(`g[data-section="${name}"]`);
  if (!g) throw new Error(`pattern-interactive.svg has no section ${name}`);
  const box = P.sections[name].join(" ");
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${box}" class="spec pattern" role="img"
    aria-label="${esc(label)}">${new XMLSerializer().serializeToString(g)}</svg>`;
}

const FOAM = "Foam";
const groupOf = (c: Cut) => (/foam/.test(c.fabric) ? FOAM : c.fabric);

function cutList(): string {
  const groups = [...P.fabrics.map((f) => f.name), FOAM];
  return groups
    .map((g) => {
      const f = P.fabrics.find((x) => x.name === g);
      const head = f ? `${esc(f.name)} <span>${esc(f.color)}; ${esc(f.amount)}</span>` : `${FOAM} <span>closed-cell</span>`;
      const rows = P.cuts
        .filter((c) => groupOf(c) === g)
        .map(
          (c) => `<tr data-p="${c.id}">
            <td class="qty">${esc(c.qty)}</td>
            <td><b>${esc(c.piece)}</b>${g === FOAM ? ` <span class="fab">${esc(c.fabric)}</span>` : ""}<small>${esc(c.note)}</small></td>
            <td>${esc(c.cut)}</td>
            <td>${esc(c.finished)}</td>
          </tr>`,
        )
        .join("");
      return `<tbody><tr class="grp"><th colspan="4">${head}</th></tr>${rows}</tbody>`;
    })
    .join("");
}

function marksTable(): string {
  return P.marks
    .map(
      (m) => `<tr data-m="${m.id}">
        <td>${m.letter ? `<span class="mk">${esc(m.letter)}</span>` : ""}</td>
        <td>${esc(m.what)}</td><td>${esc(m.across)}</td><td>${esc(m.up)}</td><td>${esc(m.height)}</td>
      </tr>`,
    )
    .join("");
}

const LAYOUTS = [
  ["final", "Final fabrics"],
  ["proto", "210D prototype"],
  ["off", "Hide"],
] as const;

export function renderPattern(root: HTMLElement): void {
  root.innerHTML = `
    <p class="legend pat-legend">Inches. Solid lines are cut lines; dashed lines are seam, zip and hem stitch lines;
      dash-dot lines are folds and placement marks. A 1/2 in seam allowance is included on every edge except the zip
      edges, which are cut on the zip line (moving 3/8 off it round the curve) and fold 3/8 onto the tape, and the top edge, which folds 3/8 inside. Numbers in brackets, like [22],
      are heights on the finished pack, measured up from the ground. Finished body: 11 × 8 (38 in around) × 32 in to
      the top edge, unrolled.</p>
    <div class="pat-grid">
      <div class="pat-main">
        <h2 class="pat-h">Pieces</h2>
        <p class="pat-sub">All to the same scale. Point at a piece, a layout piece or a cut-list row to find the others.
          Ctrl + scroll, double-click or the buttons zoom; drag to pan.</p>
        <figure class="sheet">${drawing("pieces", "Pattern pieces")}</figure>
        <div class="pat-h-row">
          <h2 class="pat-h">Cut layout</h2>
          <div class="seg" role="group" aria-label="Cut layout">
            ${LAYOUTS.map(([id, label]) => `<button type="button" data-layout="${id}" aria-pressed="${id === "final"}">${label}</button>`).join("")}
          </div>
        </div>
        <p class="pat-sub" data-when="final proto">Each piece placed on its cloth, to check the yardage. The length runs
          left to right, selvages top and bottom; grain runs with the length unless marked turned. Reversed pieces are
          mirror images. Pieces sit about 1/8 in apart.</p>
        <figure class="sheet" data-when="final">${drawing("layout-final", "Cut layout, final fabrics")}</figure>
        <figure class="sheet pat-proto" data-when="proto" hidden>${drawing("layout-proto", "Cut layout, 210D prototype")}</figure>
      </div>
      <aside class="pat-side">
        <h2 class="pat-h">Cut list</h2>
        <table class="cuts">
          <thead><tr><th>Qty</th><th>Piece</th><th>Cut, W × H</th><th>Finished</th></tr></thead>
          ${cutList()}
        </table>
      </aside>
    </div>
    <h2 class="pat-h">Placement</h2>
    <p class="pat-sub">The back's harness side, drawn larger. E is on the door, M and N on the top band, P on the front,
      S and T on the sides; every mark repeats on the other side of the center line.</p>
    <div class="place-grid">
      <figure class="sheet">${drawing("placement", "Placement marks on the back")}</figure>
      <table class="marks">
        <thead><tr><th></th><th>Mark</th><th>Across, from center</th><th>Up, from cut bottom</th><th>[Pack height]</th></tr></thead>
        <tbody>${marksTable()}</tbody>
      </table>
    </div>
    <h2 class="pat-h">Front zip geometry</h2>
    <p class="pat-sub">Everything is measured off the zip line, the centerline of the teeth.</p>
    <figure class="sheet pat-zip">${drawing("zip", "Front zip geometry")}</figure>`;

  root.querySelectorAll<HTMLElement>(".pat-main figure").forEach(panZoom);

  // cut layout toggle
  root.querySelector(".seg")!.addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLElement>("[data-layout]");
    if (!b) return;
    const which = b.dataset.layout!;
    root.querySelectorAll<HTMLElement>(".seg [data-layout]").forEach((x) =>
      x.setAttribute("aria-pressed", String(x === b)),
    );
    root.querySelectorAll<HTMLElement>("[data-when]").forEach((el) => {
      el.hidden = !el.dataset.when!.split(" ").includes(which);
    });
  });

  // counterpart highlighting
  let current = "";
  const light = (el: Element | null) => {
    const t = el?.closest("[data-m], [data-p]");
    const attr = t?.hasAttribute("data-m") ? "data-m" : "data-p";
    const ids = t?.getAttribute(attr)?.split(" ") ?? [];
    const key = `${attr}:${ids.join(" ")}`;
    if (key === current) return;
    current = key;
    root.querySelectorAll(".hl").forEach((e) => e.classList.remove("hl"));
    for (const id of ids) root.querySelectorAll(`[${attr}~="${id}"]`).forEach((e) => e.classList.add("hl"));
  };
  root.addEventListener("pointerover", (e) => {
    if (!(e.target as Element).closest(".dragging")) light(e.target as Element);
  });
  root.addEventListener("pointerleave", () => light(null));
}
