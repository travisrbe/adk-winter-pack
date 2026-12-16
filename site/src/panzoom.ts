// Zoom and pan for a drawing in a <figure>, by changing its SVG's viewBox. Desktop first: Ctrl (or Cmd) + scroll
// or the buttons zoom, drag pans once zoomed in, double-click zooms in. Plain scrolling still scrolls the page.
// On touch, two fingers pinch; one finger pans once zoomed in.

const MAX_ZOOM = 10;

export function panZoom(fig: HTMLElement): void {
  const svg = fig.querySelector("svg")!;
  const [bx, by, bw, bh] = svg.getAttribute("viewBox")!.split(/\s+/).map(Number);
  const v = { x: bx, y: by, w: bw, h: bh };

  fig.classList.add("pz");
  fig.insertAdjacentHTML(
    "beforeend",
    `<div class="pz-ctl">
      <button type="button" data-z="in" aria-label="Zoom in" title="Zoom in">+</button>
      <button type="button" data-z="out" aria-label="Zoom out" title="Zoom out">−</button>
      <button type="button" data-z="fit" title="Fit the whole drawing">Fit</button>
    </div>`,
  );

  const apply = () => {
    v.w = Math.min(bw, Math.max(bw / MAX_ZOOM, v.w));
    v.h = (v.w * bh) / bw;
    v.x = Math.min(bx + bw - v.w, Math.max(bx, v.x));
    v.y = Math.min(by + bh - v.h, Math.max(by, v.y));
    svg.setAttribute("viewBox", `${v.x} ${v.y} ${v.w} ${v.h}`);
    fig.classList.toggle("zoomed", v.w < bw - 1e-6);
  };

  /** Zoom by k, keeping the drawing point under (cx, cy) in place. */
  const zoomAt = (k: number, cx: number, cy: number) => {
    const r = svg.getBoundingClientRect();
    const fx = (cx - r.left) / r.width;
    const fy = (cy - r.top) / r.height;
    const sx = v.x + fx * v.w;
    const sy = v.y + fy * v.h;
    v.w = Math.min(bw, Math.max(bw / MAX_ZOOM, v.w / k));
    v.h = (v.w * bh) / bw;
    v.x = sx - fx * v.w;
    v.y = sy - fy * v.h;
    apply();
  };
  const zoomCenter = (k: number) => {
    const r = svg.getBoundingClientRect();
    zoomAt(k, r.left + r.width / 2, r.top + r.height / 2);
  };

  fig.querySelector(".pz-ctl")!.addEventListener("click", (e) => {
    const z = (e.target as HTMLElement).closest<HTMLElement>("[data-z]")?.dataset.z;
    if (z === "in") zoomCenter(1.6);
    else if (z === "out") zoomCenter(1 / 1.6);
    else if (z === "fit") Object.assign(v, { x: bx, y: by, w: bw, h: bh }), apply();
  });

  svg.addEventListener(
    "wheel",
    (e) => {
      if (!(e.ctrlKey || e.metaKey)) return; // trackpad pinch arrives as ctrl + wheel too
      e.preventDefault();
      zoomAt(Math.exp(-e.deltaY * (e.deltaMode === 1 ? 0.05 : 0.0025)), e.clientX, e.clientY);
    },
    { passive: false },
  );
  svg.addEventListener("dblclick", (e) => zoomAt(e.shiftKey ? 1 / 2 : 2, e.clientX, e.clientY));

  // drag to pan, pinch to zoom
  const pts = new Map<number, { x: number; y: number }>();
  let last: { x: number; y: number; d: number } | null = null;
  const centroid = () => {
    const a = [...pts.values()];
    const x = a.reduce((s, p) => s + p.x, 0) / a.length;
    const y = a.reduce((s, p) => s + p.y, 0) / a.length;
    const d = a.length > 1 ? Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) : 0;
    return { x, y, d };
  };
  svg.addEventListener("pointerdown", (e) => {
    if (e.pointerType === "mouse" && (e.button !== 0 || !fig.classList.contains("zoomed"))) return;
    if (e.pointerType !== "mouse" && pts.size === 0 && !fig.classList.contains("zoomed")) {
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); // may become a pinch; the browser scrolls otherwise
      last = centroid();
      return;
    }
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    svg.setPointerCapture(e.pointerId);
    fig.classList.add("dragging");
    last = centroid();
  });
  svg.addEventListener("pointermove", (e) => {
    if (!pts.has(e.pointerId) || !last) return;
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const c = centroid();
    if (pts.size === 1 && !fig.classList.contains("zoomed")) return;
    const r = svg.getBoundingClientRect();
    if (pts.size > 1 && last.d > 0 && c.d > 0) zoomAt(c.d / last.d, c.x, c.y);
    v.x -= ((c.x - last.x) / r.width) * v.w;
    v.y -= ((c.y - last.y) / r.height) * v.h;
    apply();
    last = c;
  });
  const end = (e: PointerEvent) => {
    pts.delete(e.pointerId);
    last = pts.size ? centroid() : null;
    if (!pts.size) fig.classList.remove("dragging");
  };
  svg.addEventListener("pointerup", end);
  svg.addEventListener("pointercancel", end);
}
