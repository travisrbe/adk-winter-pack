// Hash routes: #design, #pattern, #build, #sew, #3d, #step-13 (one sewing step), #shopping, #build-12 (an item's construction notes), #item-12 / #item-14c (drawer).
import "@fontsource-variable/inter";
import "./style.css";
import { renderBuild, showBuildView } from "./build";
import { renderDesign } from "./design";
import { steps } from "./data";
import { closeDrawer, onDrawerClose, openDrawer } from "./drawer";
import { renderPattern } from "./pattern";
import { renderSew, showSew } from "./sew";
import { initTheme, themeDrawings } from "./theme";

type Tab = "design" | "pattern" | "build" | "sew" | "3d";

const tabs: Record<Tab, HTMLElement> = {
  design: document.getElementById("tab-design")!,
  pattern: document.getElementById("tab-pattern")!,
  build: document.getElementById("tab-build")!,
  sew: document.getElementById("tab-sew")!,
  "3d": document.getElementById("tab-3d")!,
};
// the 3D view loads three.js on first use, and only draws while its tab is showing
let view3d: Promise<{ setActive(on: boolean): void }> | null = null;
let tab: Tab = "design";
let pendingNote: { id: string; note: string | null } | null = null;

function open(id: string, note: string | null): void {
  pendingNote = { id, note };
  if (location.hash === `#item-${id}`) route();
  else location.hash = `item-${id}`;
}

renderDesign(tabs.design, open);
renderPattern(tabs.pattern);
renderBuild(tabs.build, open);
renderSew(tabs.sew, open);
initTheme();
themeDrawings();

function show(t: Tab): void {
  tab = t;
  if (t === "3d") view3d ??= import("./pack3d").then((m) => m.mount(tabs["3d"]));
  view3d?.then((v) => v.setActive(tab === "3d"));
  for (const [name, el] of Object.entries(tabs)) el.hidden = name !== t;
  document.body.dataset.tab = t;
  document.querySelectorAll<HTMLElement>(".tabs a").forEach((a) => {
    a.classList.toggle("active", a.dataset.tab === t);
    if (a.dataset.tab === t) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
}

function route(): void {
  const h = decodeURIComponent(location.hash.slice(1));
  let m: RegExpMatchArray | null;
  if ((m = h.match(/^item-(\w+)$/))) {
    const note = pendingNote?.id === m[1] ? pendingNote.note : null;
    pendingNote = null;
    if (openDrawer(m[1], note)) {
      show(tab);
      return;
    }
  }
  closeDrawer();
  if (h === "build" || h === "shopping" || /^build-\d+$/.test(h)) {
    show("build");
    showBuildView(tabs.build, h === "shopping" ? "shopping" : "notes");
    if (h.startsWith("build-")) document.getElementById(h)?.scrollIntoView({ block: "start" });
    else window.scrollTo({ top: 0 });
  } else if (h === "sew" || /^step-\d+$/.test(h)) {
    const n = h === "sew" ? null : Number(h.slice(5));
    show("sew");
    showSew(tabs.sew, n && n >= 1 && n <= steps.length ? n : null);
    window.scrollTo({ top: 0 });
  } else if (h === "pattern") {
    show("pattern");
  } else if (h === "3d") {
    show("3d");
  } else {
    show("design");
  }
}

onDrawerClose(() => {
  const back =
    tab === "build" ? (tabs.build.dataset.view === "shopping" ? "shopping" : "build")
    : tab === "sew" && tabs.sew.dataset.view === "step" ? `step-${tabs.sew.dataset.step}`
    : tab;
  history.replaceState(null, "", `#${back}`);
  route();
});
window.addEventListener("hashchange", route);
route();
