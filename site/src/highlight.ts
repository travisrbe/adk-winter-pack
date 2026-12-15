// Feature highlighting shared by the drawings and the HTML keys. A feature id is "12", or "14a"-"14g" for the
// hipbelt's parts. Highlighting "14" also lights up every hipbelt part.

const tip = document.getElementById("tip")!;
let current: string[] = [];
let pinned: string | null = null;
const rest = () => (pinned ? [pinned] : []);

function targetsFor(id: string): string {
  const parts = [`[data-f="${id}"]`, `.callout[data-callout="${id}"]`, `[data-key="${id}"]`];
  if (id === "14") parts.push(`[data-f^="14"]`, `.callout[data-callout^="14"]`);
  return parts.join(",");
}

export function highlight(ids: string[]): void {
  if (ids.join() === current.join()) return;
  document.querySelectorAll(".hl").forEach((e) => e.classList.remove("hl"));
  for (const id of ids) document.querySelectorAll(targetsFor(id)).forEach((e) => e.classList.add("hl"));
  current = ids;
}

/** The feature an element in a drawing or key belongs to, and the note on the part under the pointer. */
export function hit(el: Element | null): { id: string | null; note: string | null } {
  if (!el) return { id: null, note: null };
  const c = el.closest<HTMLElement>(".callout, [data-key]");
  if (c) return { id: c.dataset.callout ?? c.dataset.key ?? null, note: null };
  const g = el.closest<HTMLElement>("[data-f]");
  return { id: g?.dataset.f ?? null, note: el.closest<HTMLElement>("[data-note]")?.dataset.note ?? null };
}

/** Hover highlighting (mouse only) with the part's note as a tooltip; click or tap calls `open`. */
export function wire(root: HTMLElement, open: (id: string, note: string | null) => void): void {
  root.addEventListener("pointerover", (e) => {
    if (e.pointerType !== "mouse") return;
    const { id, note } = hit(e.target as Element);
    highlight(id ? [id] : rest());
    tip.textContent = note ?? "";
    tip.classList.toggle("show", !!note);
  });
  root.addEventListener("pointermove", (e) => {
    if (!tip.classList.contains("show")) return;
    const x = Math.min(e.clientX + 16, window.innerWidth - tip.offsetWidth - 8);
    tip.style.transform = `translate(${x}px, ${e.clientY + 18}px)`;
  });
  root.addEventListener("pointerleave", () => {
    highlight(rest());
    tip.classList.remove("show");
  });
  root.addEventListener("click", (e) => {
    const { id, note } = hit(e.target as Element);
    if (id) open(id, note);
  });
  root.addEventListener("keydown", (e) => {
    const k = (e.target as HTMLElement).closest<HTMLElement>("[data-key]");
    if (k && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      open(k.dataset.key!, null);
    }
  });
}

/** Keep the highlight on while the drawer shows a feature, after the pointer leaves. */
export function pin(id: string | null): void {
  pinned = id;
  highlight(rest());
}
