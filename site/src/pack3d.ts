// The 3D tab: the pack packed full and rolled closed, built from simple shapes in inches, to the drawings' numbers.
// Loaded on demand (main.ts imports it when the tab first opens), so three.js stays out of the other tabs.
// Axes: +x to the right seen from the front, +y up from the ground, +z the front (the door), -z the harness side.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

type V3 = THREE.Vector3;
type Surf = (a: number, y: number) => V3;
interface SP { p: V3; n: V3 }

// ---- dimensions (inches), as design/scripts ----
const W = 5.5, D = 4.0;                        // half width, half depth: an 11 x 8 body
const YT = 23.5;                               // body top, where the closure starts to flatten
const ZX = 4.5, ZT = 19.25;                    // the door's zip: half-width, top (the hinge seam)
const ZC = ZT - (36 - 0.25 - Math.PI * ZX) / 2; // where the U's straight sides meet its half-circle
const BAND = 22, CORD_F = 2, LUMBAR = 5.5, STRAP_SEAM = 20, TOP_SEAM = 23;
const SNOW = [9, 21];                          // snowshoe straps' heights
const WEBW = 0.625;                            // 16 mm webbing

// ---- the packed-full shape: panels bulge between their seams ----
const smooth = (a: number, b: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const g = (y: number): number => smooth(0, 3.5, y) * (1 - 0.25 * smooth(19, YT, y));
const bf = (y: number) => 1.45 * g(y), bs = (y: number) => 1.0 * g(y), bb = (y: number) => 0.2 * g(y);

const front: Surf = (x, y) => new THREE.Vector3(x, y, D + bf(y) * (1 - (x / W) ** 2));
const back: Surf = (x, y) => new THREE.Vector3(x, y, -D - bb(y) * (1 - (x / W) ** 2));
const side = (sg: number): Surf => (z, y) => new THREE.Vector3(sg * (W + bs(y) * (1 - (z / D) ** 2)), y, z);
const OUT = { front: new THREE.Vector3(0, 0, 1), back: new THREE.Vector3(0, 0, -1) };
const outSide = (sg: number) => new THREE.Vector3(sg, 0, 0);

function normalAt(f: Surf, a: number, y: number, ref: V3): V3 {
  const e = 0.01;
  const da = f(a + e, y).sub(f(a - e, y)), dy = f(a, y + e).sub(f(a, y - e));
  const n = da.cross(dy).normalize();
  return n.dot(ref) < 0 ? n.negate() : n;
}
const at = (f: Surf, ref: V3, a: number, y: number, off = 0): SP => {
  const n = normalAt(f, a, y, ref);
  return { p: f(a, y).addScaledVector(n, off), n };
};
const on = (f: Surf, ref: V3, pts: [number, number][], off = 0): SP[] => pts.map(([a, y]) => at(f, ref, a, y, off));
function range(a0: number, a1: number, step = 0.12): number[] {
  const n = Math.max(1, Math.ceil(Math.abs(a1 - a0) / Math.abs(step)));
  return Array.from({ length: n + 1 }, (_, i) => a0 + ((a1 - a0) * i) / n);
}
const alongA = (a0: number, a1: number, y: number): [number, number][] => range(a0, a1).map((a) => [a, y]);
const alongY = (a: number, y0: number, y1: number): [number, number][] => range(y0, y1).map((y) => [a, y]);

// ---- textures, drawn on canvases: Ultra's grid, UltraGrid's, Cordura's weave, webbing's ribs ----
function canvas(size: number, draw: (c: CanvasRenderingContext2D, s: number) => void): HTMLCanvasElement {
  const el = document.createElement("canvas");
  el.width = el.height = size;
  draw(el.getContext("2d")!, size);
  return el;
}
function noise(c: CanvasRenderingContext2D, s: number, amt: number, seed: number): void {
  const img = c.getImageData(0, 0, s, s);
  let r = seed;
  for (let i = 0; i < img.data.length; i += 4) {
    r = (r * 16807) % 2147483647;
    const v = ((r / 2147483647) - 0.5) * amt;
    img.data[i] += v; img.data[i + 1] += v; img.data[i + 2] += v;
  }
  c.putImageData(img, 0, 0);
}
function grid(base: string, line: string, cells: number, lw: number, amt: number): (c: CanvasRenderingContext2D, s: number) => void {
  return (c, s) => {
    c.fillStyle = base; c.fillRect(0, 0, s, s);
    noise(c, s, amt, 7);
    c.strokeStyle = line; c.lineWidth = lw;
    for (let i = 0; i < cells; i++) {
      const q = (i + 0.5) * (s / cells);
      c.beginPath(); c.moveTo(q, 0); c.lineTo(q, s); c.moveTo(0, q); c.lineTo(s, q); c.stroke();
    }
  };
}
function tex(el: HTMLCanvasElement, repeat: number, color: boolean): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(el);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeat, repeat);
  t.anisotropy = 8;
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function fabric(color: HTMLCanvasElement, bump: HTMLCanvasElement, repeat: number, o: { rough: number; sheen: number; bump: number }): THREE.MeshPhysicalMaterial {
  return new THREE.MeshPhysicalMaterial({
    map: tex(color, repeat, true), bumpMap: tex(bump, repeat, false), bumpScale: o.bump,
    roughness: o.rough, metalness: 0, sheen: o.sheen, sheenRoughness: 0.7, sheenColor: new THREE.Color("#9aa3ad"),
    side: THREE.DoubleSide, envMapIntensity: 0.55,
  });
}

function materials() {
  // Ultra 200X: black, with its fine grid (about 1/4 in) showing; 1 texture tile per inch
  const ultra = fabric(canvas(256, grid("#26282c", "#2e3035", 4, 2, 8)), canvas(256, grid("#000", "#777", 4, 3, 0)), 1,
    { rough: 0.7, sheen: 0.5, bump: 0.35 });
  // UltraGrid, Dark Chili: the straps, hipbelt, storm flap and wedges; a 5 mm grid
  const chili = fabric(canvas(256, grid("#7a2f20", "#66261a", 5, 2, 10)), canvas(256, grid("#000", "#888", 5, 3, 0)), 1,
    { rough: 0.78, sheen: 0.35, bump: 0.35 });
  // 1000D Cordura, brick red: a coarse basket weave, 2 tiles per inch
  const weave = (base: string, a: string, b: string) => (c: CanvasRenderingContext2D, s: number) => {
    c.fillStyle = base; c.fillRect(0, 0, s, s);
    const k = s / 16;
    for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) {
      c.fillStyle = (i + j) % 2 ? a : b;
      c.fillRect(i * k + 1, j * k + 1, k - 2, k - 2);
    }
    noise(c, s, 14, 3);
  };
  const cordura = fabric(canvas(256, weave("#6e2a1e", "#8c3a2a", "#843627")), canvas(256, weave("#000", "#bbb", "#fff")), 2,
    { rough: 0.9, sheen: 0.25, bump: 0.8 });
  // webbing: black, ribbed along its length (u runs along the webbing)
  const ribs = (base: string, line: string) => (c: CanvasRenderingContext2D, s: number) => {
    c.fillStyle = base; c.fillRect(0, 0, s, s);
    c.fillStyle = line;
    for (let i = 0; i < s; i += 8) c.fillRect(0, i, s, 3);
    noise(c, s, 8, 5);
  };
  const web = fabric(canvas(128, ribs("#1b1b1c", "#2b2b2d")), canvas(128, ribs("#000", "#fff")), 3,
    { rough: 0.85, sheen: 0.3, bump: 0.5 });
  const plastic = new THREE.MeshStandardMaterial({ color: "#121314", roughness: 0.45, metalness: 0, envMapIntensity: 0.8 });
  const metal = new THREE.MeshStandardMaterial({ color: "#b4b9bf", roughness: 0.3, metalness: 0.9, envMapIntensity: 1.2 });
  const thread = new THREE.MeshStandardMaterial({ color: "#c9cdd3", roughness: 0.55, envMapIntensity: 0.6 });
  const cord = new THREE.MeshStandardMaterial({ color: "#2c2f33", roughness: 0.6 });
  return { ultra, chili, cordura, web, plastic, metal, thread, cord };
}

// ---- geometry builders ----
/** A panel patch: f over a in [a0, a1], y in [y0, y1]; uv in inches. */
function patch(f: Surf, a0: number, a1: number, y0: number, y1: number, na: number, ny: number): THREE.BufferGeometry {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= na; i++) {
    const a = a0 + ((a1 - a0) * i) / na, y = y0 + ((y1 - y0) * j) / ny;
    const p = f(a, y);
    pos.push(p.x, p.y, p.z); uv.push(a, y);
  }
  for (let j = 0; j < ny; j++) for (let i = 0; i < na; i++) {
    const k = j * (na + 1) + i;
    idx.push(k, k + 1, k + na + 2, k, k + na + 2, k + na + 1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

/** A superellipse ring in a cross-section: hw across, ht through, p the squareness. */
function ring(hw: number, ht: number, k = 16, p = 4): [number, number][] {
  return Array.from({ length: k }, (_, i) => {
    const t = (2 * Math.PI * i) / k, c = Math.cos(t), s = Math.sin(t);
    return [hw * Math.sign(c) * Math.abs(c) ** (2 / p), ht * Math.sign(s) * Math.abs(s) ** (2 / p)] as [number, number];
  });
}

/** Sweep a cross-section along a path. frames give each point's across (w) and through (n) directions; prof(i, t)
 *  the section there, in (w, n). Both ends capped. uv: u along the path in inches, v round the section. */
function sweep(pts: V3[], frames: { w: V3; n: V3 }[], prof: (i: number, t: number) => [number, number][]): THREE.BufferGeometry {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  let s = 0, k = 0;
  pts.forEach((p, i) => {
    if (i) s += p.distanceTo(pts[i - 1]);
    const sec = prof(i, i / (pts.length - 1));
    k = sec.length;
    sec.forEach(([a, b], j) => {
      const q = p.clone().addScaledVector(frames[i].w, a).addScaledVector(frames[i].n, b);
      pos.push(q.x, q.y, q.z); uv.push(s, j / k);
    });
  });
  for (let i = 0; i < pts.length - 1; i++) for (let j = 0; j < k; j++) {
    const a = i * k + j, b = i * k + ((j + 1) % k), c = a + k, d = b + k;
    idx.push(a, b, d, a, d, c);
  }
  for (const [i, flip] of [[0, true], [pts.length - 1, false]] as [number, boolean][]) {   // caps
    const c = pos.length / 3;
    pos.push(pts[i].x, pts[i].y, pts[i].z); uv.push(0, 0);
    for (let j = 0; j < k; j++) {
      const a = i * k + j, b = i * k + ((j + 1) % k);
      idx.push(...(flip ? [c, b, a] : [c, a, b]));
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

/** Frames along a path lying on a surface: n the surface normal, w across the path in the surface. */
function surfFrames(sps: SP[], across?: V3): { pts: V3[]; frames: { w: V3; n: V3 }[] } {
  const pts = sps.map((s) => s.p);
  const frames = sps.map((s, i) => {
    const t = pts[Math.min(i + 1, pts.length - 1)].clone().sub(pts[Math.max(i - 1, 0)]).normalize();
    const w = across ? across.clone() : new THREE.Vector3().crossVectors(s.n, t).normalize();
    const n = across ? new THREE.Vector3().crossVectors(t, w).normalize() : s.n.clone();
    if (across && n.dot(s.n) < 0) n.negate();
    return { w, n };
  });
  return { pts, frames };
}

/** Flat webbing along a path on a surface, lifted off by its own half thickness. */
function webbing(sps: SP[], width = WEBW, thick = 0.07, across?: V3): THREE.BufferGeometry {
  const { pts, frames } = surfFrames(sps.map((s) => ({ p: s.p.clone().addScaledVector(s.n, thick / 2), n: s.n })), across);
  return sweep(pts, frames, () => ring(width / 2, thick / 2, 12, 10));
}

/** Resample a polyline at an even spacing. */
function resample(pts: V3[], step: number): V3[] {
  const out = [pts[0].clone()];
  let carry = 0;
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i], L = a.distanceTo(b);
    let d = step - carry;
    while (d <= L) { out.push(a.clone().lerp(b, d / L)); d += step; }
    carry = L - (d - step);
  }
  return out;
}

// ---- the scene ----
export interface Pack3D { setActive(on: boolean): void }

export function mount(host: HTMLElement): Pack3D {
  host.innerHTML = `
    <div class="v3d">
      <div class="v3d-stage" role="img" aria-label="The Winter Peak Pack in 3D, packed full and rolled closed; drag to turn it">
        <div class="v3d-bar">
          <span class="v3d-views">
            <button type="button" data-v="q">3/4 front</button><button type="button" data-v="f">Front</button><button type="button" data-v="s">Side</button><button type="button" data-v="b">Back</button><button type="button" data-v="qb">3/4 back</button>
          </span>
          <label class="v3d-toggle"><input type="checkbox" data-t="stitch" checked> Stitching</label>
        </div>
        <p class="v3d-hint">Drag to turn · scroll to zoom · right-drag to pan</p>
      </div>
      <p class="v3d-note">Packed full and rolled closed, to the drawings' dimensions: 11 × 8 in, the roll-top rolled down and its ends clipped
        together at the front top. Simplified: no door pocket, belly band or stays (all inside), and the shoulder straps and hipbelt
        hang as if just set down.</p>
    </div>`;
  const stage = host.querySelector<HTMLElement>(".v3d-stage")!;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  stage.prepend(renderer.domElement);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  // lighting: a soft sky fill, a warm key from the upper front left casting the shadows, a cool rim from behind
  // right to lift the black fabric's silhouette, a low fill from the right to open the shadow side, and a soft
  // neutral fill from behind left so the harness side reads in its own colors, not the rim's blue
  scene.add(new THREE.HemisphereLight("#e4ecf7", "#4a4038", 0.9));
  const key = new THREE.DirectionalLight("#fff0dc", 2.6);
  key.position.set(-28, 46, 34);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -24, right: 24, top: 36, bottom: -8, near: 10, far: 120 });
  key.shadow.bias = -0.0004;
  key.shadow.normalBias = 0.04;
  key.target.position.set(0, 12, 0);
  scene.add(key, key.target);
  const rim = new THREE.DirectionalLight("#d6e4ff", 1.3);
  rim.position.set(26, 30, -42);
  scene.add(rim);
  const fill = new THREE.DirectionalLight("#ffffff", 0.6);
  fill.position.set(38, 8, 18);
  const backFill = new THREE.DirectionalLight("#fff6ec", 1.4);
  backFill.position.set(-34, 20, -30);
  scene.add(fill, backFill);

  const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShadowMaterial({ opacity: 0.3 }));
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  scene.add(ground);

  const M = materials();
  const pack = new THREE.Group();
  scene.add(pack);
  const put = (geo: THREE.BufferGeometry, mat: THREE.Material): THREE.Mesh => {
    const m = new THREE.Mesh(geo, mat);
    m.castShadow = m.receiveShadow = true;
    pack.add(m);
    return m;
  };
  const box = (sx: number, sy: number, sz: number, p: V3, look: V3 | null, mat: THREE.Material, up?: V3): THREE.Mesh => {
    const m = put(new THREE.BoxGeometry(sx, sy, sz), mat);
    m.position.copy(p);
    if (look) {
      const mx = new THREE.Matrix4().lookAt(p, p.clone().add(look), up ?? new THREE.Vector3(0, 1, 0));
      m.quaternion.setFromRotationMatrix(mx);
    }
    return m;
  };

  // stitches: every row is short 3D stitches, instanced
  const stitches: THREE.Matrix4[] = [];
  const Y = new THREE.Vector3(0, 1, 0);
  function stitchRow(sps: SP[], off = 0.03, len = 0.16, gap = 0.09): void {
    const pts = resample(sps.map((s) => s.p), len + gap);
    const ns = resample(sps.map((s) => s.p.clone().add(s.n)), len + gap);
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], dir = pts[i + 1].clone().sub(a).normalize();
      const n = ns[Math.min(i, ns.length - 1)].clone().sub(a).normalize();
      const mid = a.clone().addScaledVector(dir, len / 2).addScaledVector(n, off);
      const q = new THREE.Quaternion().setFromUnitVectors(Y, dir);
      stitches.push(new THREE.Matrix4().compose(mid, q, new THREE.Vector3(1, len, 1)));
    }
  }
  const row = (f: Surf, ref: V3, pts: [number, number][], off = 0.03) => stitchRow(on(f, ref, pts), off);
  const barTack = (s: SP, along: V3, len = 0.62, off = 0.1): void => {
    const q = new THREE.Quaternion().setFromUnitVectors(Y, along.clone().normalize());
    for (let k = -3; k <= 3; k++) {
      const p = s.p.clone().addScaledVector(s.n, off).addScaledVector(new THREE.Vector3().crossVectors(s.n, along).normalize(), k * 0.035);
      stitches.push(new THREE.Matrix4().compose(p, q, new THREE.Vector3(0.75, len, 0.75)));
    }
  };

  // ---- body panels ----
  const sides = [-1, 1];
  put(patch(front, -W, W, 0, CORD_F, 32, 6), M.cordura);                 // the Cordura's wrap-up
  put(patch(front, -W, W, CORD_F, YT, 32, 60), M.ultra);                // the front, and the top band above 22
  put(patch(back, -W, W, 0, LUMBAR, 32, 14), M.cordura);                // the lumbar panel
  put(patch(back, -W, W, LUMBAR, YT, 32, 50), M.ultra);
  for (const sg of sides) put(patch(side(sg), -D, D, 0, YT, 24, 64), M.ultra);
  const base = put(new THREE.PlaneGeometry(2 * W, 2 * D), M.cordura);   // the base, flat on the ground
  base.rotation.x = Math.PI / 2;
  base.position.y = 0.01;

  // ---- the closure: the top gathers into the roll, rolled down 2-3 times; the roll's ends bent round so it lies
  //      flat on top as a loop, clipped together at the front top (rolled toward the front) ----
  {
    const N = 22, K = 14, YP = 25.0;                                   // the roll's center height
    const RA = 4.3, RB = 2.7, RZ = -0.2;                               // the loop: half across, half front to back
    const top: V3[] = [];
    const add = (f: Surf, a0: number, a1: number) => {
      for (let i = 0; i < N; i++) top.push(f(a0 + ((a1 - a0) * i) / N, YT));
    };
    add(front, -W, W); add(side(1), D, -D); add(back, W, -W); add(side(-1), -D, D);
    // each point gathers in toward the loop's inside edge, round the same way
    const pin = top.map((p) => {
      const th = Math.atan2(p.z / D, p.x / W);
      return new THREE.Vector3((RA - 0.45) * Math.cos(th), YP - 0.35, RZ + (RB - 0.45) * Math.sin(th));
    });
    const ringPts: V3[][] = [];
    for (let j = 0; j <= K; j++) {
      const t = j / K, e = t * t * (3 - 2 * t);
      ringPts.push(top.map((a, i) => {
        const p = a.clone().lerp(pin[i], e);
        p.y = YT + (YP - 0.35 - YT) * Math.sin((Math.PI / 2) * t);      // rounds over, like a stuffed top
        const h = new THREE.Vector3(p.x, 0, p.z - RZ).normalize().multiplyScalar(Math.sin(Math.PI * t) * 0.35);
        return p.add(h);
      }));
    }
    const M4 = top.length, pos: number[] = [], uv: number[] = [], idx: number[] = [];
    ringPts.forEach((r, j) => r.forEach((p, i) => { pos.push(p.x, p.y, p.z); uv.push((i / M4) * 38, YT + j * 0.4); }));
    for (let j = 0; j < K; j++) for (let i = 0; i < M4; i++) {
      const a = j * M4 + i, b = j * M4 + ((i + 1) % M4);
      idx.push(a, b, b + M4, a, b + M4, a + M4);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    put(geo, M.ultra);
    // inside the loop: the gathered fabric, a low dome
    const dome = put(new THREE.SphereGeometry(1, 40, 16, 0, Math.PI * 2, 0, Math.PI / 2), M.ultra);
    dome.scale.set(RA - 0.4, 0.55, RB - 0.4);
    dome.position.set(0, YP - 0.4, RZ);
    // the roll: a loop lying on the top, its two ends meeting at the front in the buckle
    const loop = new THREE.CatmullRomCurve3(Array.from({ length: 64 }, (_, i) => {
      const t = Math.PI / 2 + 0.17 + ((2 * Math.PI - 0.34) * i) / 63;
      return new THREE.Vector3(RA * Math.cos(t), YP, RZ + RB * Math.sin(t));
    }));
    put(new THREE.TubeGeometry(loop, 160, 0.62, 20, false), M.ultra);
    stitchRow(loop.getPoints(160).map((p) => ({ p: p.clone().add(new THREE.Vector3(0, 0.62, 0)), n: new THREE.Vector3(0, 1, 0) })), 0.0);
    const zb = RZ + RB;                                                // the side-release buckle, at the front top
    box(0.75, 0.55, 0.95, new THREE.Vector3(-0.42, YP, zb), null, M.plastic);
    box(0.9, 0.45, 0.8, new THREE.Vector3(0.45, YP, zb), null, M.plastic);
    box(0.5, 0.25, 0.7, new THREE.Vector3(-1.0, YP, zb - 0.05), null, M.web);
    box(0.5, 0.25, 0.7, new THREE.Vector3(1.05, YP, zb - 0.05), null, M.web);
  }

  // ---- the door: the storm flap over the U-zip, the hinge seam across the top ----
  const uPath = (d: number, ext = 0): [number, number][] => {
    const r = ZX + d, out: [number, number][] = [];
    for (const y of range(ZT + ext, ZC, 0.15)) out.push([-r, y]);
    for (let i = 1; i < 60; i++) { const t = Math.PI + (Math.PI * i) / 60; out.push([r * Math.cos(t), ZC + r * Math.sin(t)]); }
    for (const y of range(ZC, ZT + ext, 0.15)) out.push([r, y]);
    return out;
  };
  put(webbing(on(front, OUT.front, uPath(0.25, 0.45), 0.03), 0.95, 0.05), M.chili);  // storm flap, its fold outward
  put(sweep(on(front, OUT.front, uPath(0.0, 0.1), 0.05).map((s) => s.p),
    on(front, OUT.front, uPath(0.0, 0.1), 0.05).map((s) => ({ w: new THREE.Vector3(1, 0, 0), n: s.n })),
    () => ring(0.09, 0.07, 8)), M.plastic);                                         // the zip's teeth, mostly under it
  row(front, OUT.front, uPath(-0.12, 0.4), 0.09);                    // door, flap: their two rows
  row(front, OUT.front, uPath(-0.42, 0.0), 0.04);
  row(front, OUT.front, uPath(0.12, 0.4), 0.09);                     // the flap's Rigilene channel
  row(front, OUT.front, uPath(0.85, 0.0), 0.03);                     // the front onto the zip's other tape
  row(front, OUT.front, alongA(-ZX + 0.5, ZX - 0.5, ZT));            // hinge seam: plain, then onto the door
  row(front, OUT.front, alongA(-ZX + 0.5, ZX - 0.5, ZT - 0.25));
  for (const sg of sides) barTack(at(front, OUT.front, sg * (ZX + 0.25), ZT + 0.375), new THREE.Vector3(1, 0, 0), 0.8, 0.14);
  {                                                                  // the zip's slider, its pull out past the flap
    const s = at(front, OUT.front, ZX + 0.95, ZT - 2.2, 0.12);
    box(0.28, 0.9, 0.1, s.p, s.n, M.metal);
    const c = new THREE.CatmullRomCurve3([s.p.clone().add(new THREE.Vector3(0, -0.4, 0)), s.p.clone().add(new THREE.Vector3(0.15, -1.3, 0.05)),
      s.p.clone().add(new THREE.Vector3(-0.1, -1.9, 0.08))]);
    put(new THREE.TubeGeometry(c, 16, 0.05, 6, false), M.cord);
  }

  // ---- seams: each double-welted seam's two rows, row 2 on its A ----
  row(front, OUT.front, alongA(-W, W, CORD_F));                       // Cordura seam: the front as A, the roll up
  row(front, OUT.front, alongA(-W, W, CORD_F + 0.25));
  row(front, OUT.front, alongA(-W, W, BAND));                         // band seam: the roll pressed down
  row(front, OUT.front, alongA(-W, W, BAND - 0.25));
  for (const sg of sides) {
    row(side(sg), outSide(sg), alongA(-D, D, BAND));
    row(side(sg), outSide(sg), alongA(-D, D, BAND - 0.25));
    row(front, OUT.front, alongY(sg * (W - 0.04), 0, BAND));          // front corners: the front as A
    row(front, OUT.front, alongY(sg * (W - 0.25), 0.3, BAND));
    row(back, OUT.back, alongY(sg * (W - 0.04), 0, YT));              // back corners: the backs as A
    row(back, OUT.back, alongY(sg * (W - 0.25), 0.3, YT));
    row(side(sg), outSide(sg), alongA(-D, D, 0.05));                  // side bottom seams: the side as A
    row(side(sg), outSide(sg), alongA(-D, D, 0.28));
  }
  row(back, OUT.back, alongA(-W, W, 0.05));                           // bottom seam: the backs as A, roll up
  row(back, OUT.back, alongA(-W, W, 0.28));
  row(back, OUT.back, alongA(-W, W, LUMBAR));                         // lumbar seam: the main piece as A, roll up
  row(back, OUT.back, alongA(-W, W, LUMBAR + 0.25));
  row(back, OUT.back, alongA(-W, W, TOP_SEAM - 0.15));                // the exterior's top edge, two rows
  row(back, OUT.back, alongA(-W, W, TOP_SEAM - 0.4));
  // strap seam: bound with webbing, topstitched down: the binding shows as a ridge
  put(webbing(on(back, OUT.back, alongA(-W + 0.05, W - 0.05, STRAP_SEAM + 0.25), 0.0), 0.55, 0.1, new THREE.Vector3(0, 1, 0)), M.web);
  row(back, OUT.back, alongA(-W, W, STRAP_SEAM + 0.25), 0.11);

  // ---- snowshoe straps, both sides: tab, base, daisy chain, strap, G-hooks ----
  for (const sg of sides) for (const h of SNOW) {
    const f = side(sg), o = outSide(sg);
    put(webbing(on(f, o, alongA(-D + 0.05, D - 0.05, h), 0.01)), M.web);                // the base
    const z0 = D - 2.75, L3 = 2.75 / 3;                                                 // the daisy chain, a little loose
    const daisy = range(z0, D - 0.06, 0.05).map((z) => at(f, o, z, h, 0.06 + 0.28 * Math.sin(Math.PI * (((z - z0) / L3) % 1))));
    put(webbing(daisy), M.web);
    for (let i = 0; i <= 3; i++) barTack(at(f, o, z0 + i * L3 - (i === 3 ? 0.1 : 0), h), new THREE.Vector3(0, 1, 0), 0.66, 0.12);
    put(webbing(on(f, o, alongA(-D + 0.02, -D + 2.0, h + 0.05), 0.1)), M.web);         // the tab, out of the corner seam
    const gh = at(f, o, -D + 1.85, h, 0.3);                                             // gated G-hook, plastic
    box(0.55, 1.0, 0.24, gh.p, gh.n, M.plastic);
    put(webbing(on(f, o, alongA(-D + 2.0, D - 1.05, h), 0.36)), M.web);                 // the strap, snug across
    const fh = at(f, o, D - 0.95, h, 0.42);                                             // flat metal G-hook
    box(0.5, 0.82, 0.08, fh.p, fh.n, M.metal);
    put(webbing(range(0, 1, 0.05).map((t) => at(f, o, -D + 1.85 + 1.2 * t, h - 0.45 - 3.4 * t, 0.33 - 0.15 * t))), M.web);  // pull tail
  }

  // ---- shoulder straps: S-shaped, padded, UltraGrid; daisy chains, load lifters, sternum strap, lower webbing ----
  for (const sg of sides) {
    const sp = new THREE.SplineCurve([[3.5, 20.3], [3.05, 16.5], [3.4, 12], [4.2, 8], [4.5, 6.2]].map(([x, y]) => new THREE.Vector2(sg * x, y)));
    const N = 64, cl = sp.getPoints(N);
    const sps = cl.map((v) => at(back, OUT.back, v.x, v.y, 0.34));
    const { pts, frames } = surfFrames(sps);
    put(sweep(pts, frames, (_, t) => {
      const hw = 1.5 - 0.5 * t, tip = t > 0.93 ? Math.sqrt(Math.max(0.05, 1 - ((t - 0.93) / 0.07) ** 2)) : 1;
      return ring(hw * tip, 0.3 * (0.6 + 0.4 * tip), 20, 3.5);
    }), M.chili);
    // the edge seam round the strap
    for (const e of [-1, 1]) stitchRow(sps.map((s, i) => {
      const t = i / N, hw = 1.5 - 0.5 * t - 0.12;
      return { p: s.p.clone().addScaledVector(frames[i].w, e * hw).addScaledVector(s.n, 0.28), n: s.n };
    }).slice(0, N - 3), 0.0);
    // the daisy chain down its face, bar-tacked about every inch
    const dz = cl.slice(3, 44).map((v) => at(back, OUT.back, v.x, v.y, 0.66));
    put(webbing(dz), M.web);
    for (let i = 0; i < dz.length; i += 6) {
      const tn = dz[Math.min(i + 1, dz.length - 1)].p.clone().sub(dz[Math.max(i - 1, 0)].p);
      barTack(dz[i], new THREE.Vector3().crossVectors(dz[i].n, tn).normalize(), 0.7, 0.08);
    }
    // load lifter: off the strap's top, up to its buckle on the tab over the stay top, and the pull tail
    const lb = at(back, OUT.back, sg * 3.0, TOP_SEAM + 0.75, 0.2);
    put(webbing(range(0, 1, 0.05).map((t) => at(back, OUT.back, sg * (3.2 - 0.2 * t), 18.2 + (TOP_SEAM + 0.6 - 18.2) * t, 0.72 - 0.5 * t))), M.web);
    put(webbing(on(back, OUT.back, alongY(sg * 3.0, TOP_SEAM - 0.3, TOP_SEAM + 0.75), 0.05)), M.web);   // the buckle's tab
    box(0.85, 0.45, 0.18, lb.p, lb.n, M.plastic);
    put(webbing(range(0, 1, 0.05).map((t) => at(back, OUT.back, sg * (3.35 + 0.5 * t), TOP_SEAM + 0.6 - 3.0 * t, 0.85 - 0.1 * t))), M.web);
    // lower strap webbing: from the wedge in the back corner seam at 9 to the adjust buckle at the strap's end
    const wd = at(back, OUT.back, sg * (W - 0.45), SNOW[0], 0.12);
    box(0.9, 1.0, 0.2, wd.p, wd.n, M.chili);
    put(webbing(range(0, 1, 0.05).map((t) => at(back, OUT.back, sg * (W - 0.5 - 0.6 * t), SNOW[0] - 0.2 - 2.4 * t, 0.2 + 0.1 * t))), M.web);
    const ab = at(back, OUT.back, sg * 4.55, 6.1, 0.42);
    box(0.95, 0.5, 0.2, ab.p, ab.n, M.plastic);
    put(webbing(range(0, 1, 0.05).map((t) => at(back, OUT.back, sg * (4.5 + 0.2 * t), 5.8 - 2.6 * t, 0.42 - 0.12 * t))), M.web);   // its tail
  }
  // sternum strap across the daisy chains, its buckle in the middle
  put(webbing(on(back, OUT.back, alongA(-3.0, 3.0, 14.5), 0.78), WEBW, 0.07, new THREE.Vector3(0, 1, 0)), M.web);
  const sb = at(back, OUT.back, 0, 14.5, 0.84);
  box(1.3, 0.75, 0.24, sb.p, sb.n, M.plastic);
  // grab handle: a loop standing up out of the exterior's top edge, between the lifter tabs
  {
    const z = back(0, TOP_SEAM).z - 0.12;
    const c = new THREE.CatmullRomCurve3([[-1.4, TOP_SEAM - 0.3], [-1.35, TOP_SEAM + 1.1], [0, TOP_SEAM + 1.9], [1.35, TOP_SEAM + 1.1],
      [1.4, TOP_SEAM - 0.3]].map(([x, y]) => new THREE.Vector3(x, y, z)));
    const sps = c.getPoints(40).map((p) => ({ p, n: new THREE.Vector3(0, 0, -1) }));
    const { pts, frames } = surfFrames(sps, new THREE.Vector3(0, 0, 1));
    put(sweep(pts, frames, () => ring(0.45, 0.04, 12, 10)), M.web);
  }

  // ---- hipbelt: padded, wrapping round the wearer from the lumbar panel; its 38 mm webbing and buckle ----
  {
    const R = 7.2, ZC0 = -D - 0.62, YB = 2.8, HALF = 12.5;
    const path = (u: number, lift = 0): { p: V3; n: V3; t: V3 } => {
      const a = Math.abs(u), sg = Math.sign(u) || 1;
      if (a <= W) return { p: new THREE.Vector3(u, YB, ZC0 + lift), n: new THREE.Vector3(0, 0, 1), t: new THREE.Vector3(1, 0, 0) };
      const th = (a - W) / R, r = R + lift;
      const p = new THREE.Vector3(sg * (W + r * Math.sin(th)), YB, ZC0 - R + r * Math.cos(th));
      return { p, n: new THREE.Vector3(sg * Math.sin(th), 0, Math.cos(th)), t: new THREE.Vector3(sg * Math.cos(th), 0, -Math.sin(th)) };
    };
    const us = range(-HALF, HALF, 0.15);
    const pts = us.map((u) => path(u).p);
    const frames = us.map((u) => { const q = path(u); return { w: new THREE.Vector3(0, 1, 0), n: q.n }; });
    put(sweep(pts, frames, (i) => {
      const a = Math.abs(us[i]);
      const h = a < 3.6 ? 2.25 : 2.25 - 0.75 * ((a - 3.6) / (HALF - 3.6));
      const tip = a > HALF - 0.5 ? Math.sqrt(Math.max(0.04, 1 - ((a - (HALF - 0.5)) / 0.5) ** 2)) : 1;
      return ring(h * (0.4 + 0.6 * tip), 0.38 * (0.5 + 0.5 * tip), 22, 3.2);
    }), M.chili);
    for (const e of [-1, 1]) stitchRow(us.slice(3, -3).map((u) => {               // the edge seam, top and bottom
      const a = Math.abs(u), h = (a < 3.6 ? 2.25 : 2.25 - 0.75 * ((a - 3.6) / (HALF - 3.6))) - 0.15;
      const q = path(u, 0.36);
      return { p: q.p.add(new THREE.Vector3(0, e * h, 0)), n: q.n };
    }), 0.0);
    stitchRow(range(-2.375, 2.375).map((u) => ({ p: path(u, 0.4).p.add(new THREE.Vector3(0, -1.9, 0)), n: new THREE.Vector3(0, 0, 1) })), 0);
    for (const sg of sides) {
      // the webbing rides free over the wing, held near its front by a fixed G-hook, then runs on to the buckle
      const ws = range(sg * 6.2, sg * (HALF + 3.5), 0.15).map((u) => {
        const q = path(u, 0.42);
        return { p: q.p, n: q.n };
      });
      put(webbing(ws, 1.5, 0.08, new THREE.Vector3(0, 1, 0)), M.web);
      const gq = path(sg * (HALF - 1.2), 0.5);
      box(0.25, 1.7, 0.7, gq.p, gq.t, M.metal);
      const bq = path(sg * (HALF + 3.9), 0.42);
      box(1.7, 1.15, 0.38, bq.p, bq.n, M.plastic);
    }
  }

  // ---- the front: ice axe loop over the Cordura, the shaft loops at the band seam with their cord and hook ----
  {
    const u: [number, number][] = [];
    for (const y of range(CORD_F + 0.15, 0.95, 0.1)) u.push([-0.5, y]);
    for (let i = 1; i < 16; i++) { const t = Math.PI + (Math.PI * i) / 16; u.push([0.5 * Math.cos(t), 0.95 + 0.5 * Math.sin(t)]); }
    for (const y of range(0.95, CORD_F + 0.15, 0.1)) u.push([0.5, y]);
    put(webbing(on(front, OUT.front, u, 0.02)), M.web);
    for (const x of [-0.55, 0.55]) put(webbing(range(0, 1, 0.1).map((t) => at(front, OUT.front, x, BAND - 0.1 + 0.85 * t, 0.03 + 0.12 * Math.sin(Math.PI * t)))), M.web);
    const c = new THREE.CatmullRomCurve3([at(front, OUT.front, -0.55, BAND + 0.45, 0.2).p, at(front, OUT.front, 0, BAND + 0.3, 0.25).p,
      at(front, OUT.front, 0.45, BAND + 0.45, 0.2).p]);
    put(new THREE.TubeGeometry(c, 12, 0.06, 6, false), M.cord);
    const hk = at(front, OUT.front, 0.55, BAND + 0.45, 0.22);
    box(0.22, 0.5, 0.1, hk.p, hk.n, M.metal);
  }

  // all the stitches, one instanced mesh
  const stitchMesh = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.024, 0.024, 1, 5), M.thread, stitches.length);
  stitches.forEach((m, i) => stitchMesh.setMatrixAt(i, m));
  stitchMesh.castShadow = false;
  pack.add(stitchMesh);

  // ---- camera, controls, views ----
  const camera = new THREE.PerspectiveCamera(32, 1, 1, 400);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.minDistance = 14;
  controls.maxDistance = 140;
  controls.maxPolarAngle = Math.PI * 0.56;   // just under the ground: enough to see the base
  const target = new THREE.Vector3(0, 12.5, -1.5);
  const views: Record<string, [number, number, number]> = {
    q: [36, 24, 50], f: [0, 16, 66], s: [66, 16, 0], b: [0, 18, -66], qb: [-40, 26, -48],
  };
  const setView = (v: string): void => {
    camera.position.set(...views[v]);
    controls.target.copy(target);
    controls.update();
  };
  const v0 = sessionStorage.getItem("v3d");                 // the last view picked, this visit
  setView(v0 && v0 in views ? v0 : "q");
  host.querySelectorAll<HTMLButtonElement>("[data-v]").forEach((b) => b.addEventListener("click", () => {
    sessionStorage.setItem("v3d", b.dataset.v!);
    setView(b.dataset.v!);
  }));
  host.querySelector<HTMLInputElement>('[data-t="stitch"]')!.addEventListener("change", (e) => {
    stitchMesh.visible = (e.target as HTMLInputElement).checked;
  });

  const resize = (): void => {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  };
  new ResizeObserver(resize).observe(stage);
  resize();

  let running = false;
  const frame = (): void => {
    if (!running) return;
    controls.update();
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  };
  return {
    setActive(on: boolean): void {
      if (on === running) return;
      running = on;
      if (on) { resize(); requestAnimationFrame(frame); }
    },
  };
}
