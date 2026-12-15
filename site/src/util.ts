export const esc = (s: string): string =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/** A feature number in its circle, as on the drawings. Hovering it highlights the feature; clicking opens it. */
export const num = (id: number | string, tag: "span" | "button" = "span"): string =>
  tag === "button"
    ? `<button type="button" class="num" data-key="${id}" aria-label="Feature ${id}">${id}</button>`
    : `<span class="num" data-key="${id}">${id}</span>`;
