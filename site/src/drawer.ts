// The feature drawer: what a feature is (its spec line) and the sewing steps that work on it. Opened by #item-12 or #item-14c.
import { beltById, featureById, steps } from "./data";
import { pin } from "./highlight";
import { esc, num } from "./util";

const drawer = document.getElementById("drawer")!;
const body = drawer.querySelector<HTMLElement>(".drawer-body")!;

function sewn(id: number): string {
  const ns = steps.filter((s) => s.features.includes(id)).map((s) => s.n);
  return ns.length
    ? `<p class="sewn"><span>Sewn in</span> ${ns.map((n) => `<a href="#step-${n}">step ${n}</a>`).join(", ")}</p>` : "";
}

export function openDrawer(id: string, note: string | null): boolean {
  const f = featureById.get(id);
  const b = beltById.get(id);
  if (!f && !b) return false;
  const partNote = note ? `<p class="part-note"><span>This part</span> ${esc(note)}</p>` : "";
  body.innerHTML = f
    ? `<h2>${num(f.id)} ${esc(f.name)}</h2>
       <p class="spec">${esc(f.spec)}</p>
       ${partNote}
       ${sewn(f.id)}
       <p class="more"><a href="#build-${f.id}">How it's built →</a></p>`
    : `<h2>${num(b!.id)} Hipbelt</h2>
       <p class="spec">${esc(b!.label)}</p>
       <p class="detail">${esc(b!.spec)}</p>
       ${partNote}
       <p class="more"><a href="#item-14">The hipbelt (14) →</a></p>`;
  drawer.classList.add("open");
  document.body.classList.add("drawer-open");
  drawer.setAttribute("aria-hidden", "false");
  drawer.setAttribute("aria-label", f ? `Feature ${f.id}: ${f.name}` : `Hipbelt part ${b!.id}`);
  pin(id);
  return true;
}

export function closeDrawer(): void {
  drawer.classList.remove("open");
  document.body.classList.remove("drawer-open");
  drawer.setAttribute("aria-hidden", "true");
  pin(null);
}

export function onDrawerClose(cb: () => void): void {
  drawer.querySelector(".drawer-close")!.addEventListener("click", cb);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && drawer.classList.contains("open")) cb();
  });
}
