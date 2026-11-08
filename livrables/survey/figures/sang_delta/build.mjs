// Hình isometric "máy sàng δ": ngưỡng hỗ trợ δ khi khai phá tập phổ biến (FI) trên VNTC-10.
// Vặn núm → vít me kéo cửa trượt → mở thêm lỗ sàng → hộp hứng đầy thêm. Mọi số đọc từ fi_curve.csv
// (đường cong elbow của t2v.choose_delta, word, k = 50); thang mức đầy và vị trí cửa là log10(số FI).
// Chạy: node build.mjs [--light]
import { readFileSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const SKILL = join(homedir(), ".claude/skills/anatomy");
const k = await import(pathToFileURL(join(SKILL, "kit/iso-kit.mjs")).href);
const G = await import(pathToFileURL(join(SKILL, "kit/lathe.mjs")).href);
const { kitScript } = await import(pathToFileURL(join(SKILL, "scripts/inline-kit.mjs")).href);

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "../../../..");
const theme = process.argv.includes("--light") ? "light" : "dark";

// ---------------------------------------------------------------- mô hình (số thật)
const N_TRAIN = 33759;
const rows = readFileSync(join(ROOT, "src/experiments/results/fi_curve.csv"), "utf8").trim().split("\n").slice(1)
  .map((line) => line.split(",").map((cell) => cell.trim())).filter((c) => c[0] === "word" && c[1] === "50");
const seen = new Set();
const CURVE = rows.filter((c) => !seen.has(c[2]) && seen.add(c[2]))
  .map((c) => ({ delta: +c[2], n: +c[3], chosen: c[4] === "True" }))
  .sort((a, b) => b.delta - a.delta); // δ cao (sàng chặt) → δ thấp (sàng thưa)
if (CURVE.length !== 15 || CURVE.filter((c) => c.chosen).length !== 1) throw new Error("fi_curve.csv không như mong đợi");
const gOf = (n) => (Math.log10(n) - 1) / 4; // 10 … 100.000 FI → 0 … 1
const ELBOW = CURVE.findIndex((c) => c.chosen);

// ---------------------------------------------------------------- hình học (đơn vị thế giới ≈ px)
const WIDTH = 600, HEIGHT = 390;
const PLATE = { x: -128, y: -62, w: 262, d: 124, r: 8 };
const PLATE_H = 10, FOOT_H = 5;
const BIN = { x: -96, y: -34, w: 88, d: 58, r: 3 }, BIN_H = 70;
const FRAME = { x: -102, y: -40, w: 108, d: 70, r: 3 }, TOP = 76;
const TABLE = { x: 6, y: -40, w: 104, d: 70, r: 2 };
const FAR = { x: -102, y: -40, w: 212, d: 6, r: 1 }, NEAR = { x: -102, y: 24, w: 212, d: 6, r: 1 }, GUIDE_H = 4;
const GTOP = TOP + GUIDE_H;
const SHUT = { x: -96, y: -34, w: 102, d: 58, r: 1.5 }, SHUT_H = 2;
const ROD_Y = -37, ROD_Z = 87, ROD_R = 1.5;
const ENDP = { x: 104, y: -40, w: 6, d: 70, r: 1.2 };
const TRAVEL = 92; // cửa mở hết (g = 1) dịch 92 đơn vị
const WIN = { x0: -86, x1: -26, z0: 10, z1: 62 }, FACE_Y = BIN.y + BIN.d;
const zOf = (g) => WIN.z0 + (WIN.z1 - WIN.z0) * g;
const STOPS = CURVE.map((c) => TRAVEL * gOf(c.n));

const P = k.fitProjection(
  [...k.boxCorners(PLATE, -PLATE_H - FOOT_H, 0), [PLATE.x, PLATE.y, ROD_Z + 8], [ENDP.x + 18, ROD_Y, ROD_Z + 9], [ENDP.x + 18, 30, 0]],
  WIDTH, HEIGHT, { pad: 26, azimuth: 40 },
);
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (pts, style) => k.dotsSvg(pts, style);
const byDepth = (pts) => [...pts].sort((a, b) => k.depthOf([a[0], a[1], 0], P) - k.depthOf([b[0], b[1], 0], P));

function base() {
  const out = [`<path class="iso-halo" d="${k.haloOf(PLATE, -PLATE_H - FOOT_H, PLATE_H, P)}"/>`];
  for (const [x, y] of byDepth(k.corners(PLATE, 20))) {
    out.push(S(k.cylinder(x, y, 7, -PLATE_H - FOOT_H, 1.6, P, 28), { tone: "lo" }));
    out.push(S(k.cylinder(x, y, 5.4, -PLATE_H - FOOT_H + 1.6, FOOT_H - 1.6, P, 28), { tone: "mid" }));
  }
  out.push(S(k.slabOf(PLATE, -PLATE_H, PLATE_H, P, 8, 1.6), { tone: "mid", inner: L(k.sideSeam(PLATE, -PLATE_H + 4, P, 8), { tone: "faint" }) }));
  out.push(L(k.planOutline(k.insetPlan(PLATE, 5), 0, P), { tone: "faint" }));
  const screws = k.corners(PLATE, 10);
  out.push(L(screws.map(([x, y]) => k.ring(x, y, 2.2, 0, P, 16)).join(""), { tone: "lo" }));
  out.push(D(screws.map(([x, y]) => at([x, y, 0])), { size: 0.5 }));
  // thước vạch dọc mép trước
  const strip = { x: -60, y: PLATE.y + PLATE.d - 12, w: 180, d: 7, r: 1 };
  out.push(S(k.slabOf(strip, 0, 0.6, P, 3), { tone: "lo", crease: "none" }));
  const ticks = k.topTicks(strip.x + 4, strip.x + strip.w - 4, 4, 5, strip.y + 0.8, 0.6, [2, 3.6], P);
  out.push(L(ticks.minor, { tone: "lo" }), L(ticks.major, { tone: "mid" }));
  out.push(D([at([strip.x + 2, strip.y + 3.5, 0.6]), at([strip.x + strip.w - 2, strip.y + 3.5, 0.6])], { size: 0.45 }));
  // nhãn khắc phía trước bên trái
  const label = { x: -116, y: 36, w: 46, d: 16, r: 1.5 };
  out.push(S(k.slabOf(label, 0, 0.8, P, 4), { tone: "lo", crease: "none" }));
  out.push(L(k.planOutline(k.insetPlan(label, 1.6), 0.8, P, 4), { tone: "faint" }));
  [[30], [22], [26]].forEach(([w], i) => out.push(L(k.lineOnTop([label.x + 5, label.y + 4.5 + i * 3.5], [label.x + 5 + w, label.y + 4.5 + i * 3.5], 0.8, P), { tone: "lo", free: true })));
  out.push(D([at([label.x + 2.6, label.y + 8, 0.8]), at([label.x + label.w - 2.6, label.y + 8, 0.8])], { size: 0.4 }));
  return out.join("");
}

function posts() {
  const out = [];
  for (const y of [-34, 24]) {
    const x = 100;
    out.push(S(k.cylinder(x, y, 5, 0, 3, P, 28), { tone: "mid" }));
    out.push(D([at([x + 3.6, y, 3]), at([x - 3.6, y, 3])], { size: 0.4 }));
    out.push(S(k.cylinder(x, y, 3, 3, TOP - 6 - 3, P, 24), { tone: "mid", crease: "none", inner: L(k.sideArc(x, y, 3, 36, P, 14), { tone: "faint" }) }));
    out.push(S(k.cylinder(x, y, 4.2, TOP - 6 - 3, 3, P, 24), { tone: "mid" }));
  }
  return out.join("");
}

function bin() {
  const out = [`<path class="iso-halo" d="${k.haloOf(k.insetPlan(BIN, -2), 0, 0.2, P)}" style="filter:blur(3px)"/>`];
  out.push(S(k.slabOf(BIN, 0, BIN_H, P, 4, 0.8), {
    tone: "mid",
    inner: [6, BIN_H - 4].map((z) => L(k.sideSeam(BIN, z, P, 4), { tone: "faint" })).join(""),
  }));
  // đinh tán dọc hai đường viền
  const rivets = [];
  for (let x = BIN.x + 8; x < BIN.x + BIN.w - 4; x += 10) rivets.push(at([x, FACE_Y, 3]), at([x, FACE_Y, BIN_H - 2]));
  out.push(D(rivets, { size: 0.4, tone: "lo" }));
  const xF = BIN.x + BIN.w;
  const slot = (y0, y1, z0, z1) => k.pathOf([[xF, y0, z0], [xF, y1, z0], [xF, y1, z1], [xF, y0, z1]].map(at), true);
  out.push(L([0, 1, 2].map((i) => slot(BIN.y + 10, BIN.y + 42, 46 + i * 5, 48 + i * 5)).join(""), { tone: "lo" }));
  out.push(S(k.slabOf({ x: xF, y: BIN.y + 12, w: 0.8, d: 28, r: 0.4 }, 14, 18, P, 2), { tone: "lo", crease: "none" }));
  out.push(L([0, 1, 2].map((i) => k.segment([xF + 0.8, BIN.y + 16, 27 - i * 4], [xF + 0.8, BIN.y + 16 + [20, 14, 17][i], 27 - i * 4], P)).join(""), { tone: "lo", free: true }));
  out.push(D([at([xF + 0.8, BIN.y + 14, 16]), at([xF + 0.8, BIN.y + 38, 16]), at([xF + 0.8, BIN.y + 14, 30]), at([xF + 0.8, BIN.y + 38, 30])], { size: 0.4 }));
  return out.join("");
}

// mức đầy trong cửa kính: một tấm mỏng sau khung, dựng lại mỗi khung hình
const levelSvg = (g) => {
  const top = zOf(g), grains = [];
  for (let z = WIN.z0 + 2; z < top - 1; z += 2.6) for (let x = WIN.x0 + 2 + ((z / 2.6) % 2) * 1.3; x < WIN.x1 - 1.5; x += 2.6) grains.push(k.iso([x, FACE_Y + 0.7, z], P));
  return k.solidSvg(k.slabOf({ x: WIN.x0 + 0.6, y: FACE_Y - 0.4, w: WIN.x1 - WIN.x0 - 1.2, d: 1, r: 0 }, WIN.z0, top - WIN.z0, P, 2), { tone: "hi", lit: true, crease: "none" })
    + k.dotsSvg(grains, { size: 0.55, tone: "hi" });
};

function windowFrame() {
  const out = [];
  // đáy tối của cửa kính (lòng hộp)
  const glass = [[WIN.x0, FACE_Y, WIN.z0], [WIN.x1, FACE_Y, WIN.z0], [WIN.x1, FACE_Y, WIN.z1], [WIN.x0, FACE_Y, WIN.z1]].map(at);
  out.push(`<path class="iso-fill" d="${k.pathOf(glass, true)}" style="fill:var(--anatomy-lo);fill-opacity:.28"/>`);
  return out.join("");
}

function bezel() {
  const out = [];
  const bar = (x, w, z, h) => S(k.slabOf({ x, y: FACE_Y, w, d: 1.4, r: 0.4 }, z, h, P, 2), { tone: "mid" });
  out.push(bar(WIN.x0 - 3, 3, WIN.z0 - 3, WIN.z1 - WIN.z0 + 6));
  out.push(bar(WIN.x1, 3, WIN.z0 - 3, WIN.z1 - WIN.z0 + 6));
  out.push(bar(WIN.x0, WIN.x1 - WIN.x0, WIN.z0 - 3, 3));
  out.push(bar(WIN.x0, WIN.x1 - WIN.x0, WIN.z1, 3));
  out.push(D([[WIN.x0 - 1.5, WIN.z0 - 1.5], [WIN.x1 + 1.5, WIN.z0 - 1.5], [WIN.x0 - 1.5, WIN.z1 + 1.5], [WIN.x1 + 1.5, WIN.z1 + 1.5]].map(([x, z]) => at([x, FACE_Y + 1.4, z])), { size: 0.45 }));
  // thước log: vạch lớn ở 10, 100, …, 100.000 FI; vạch nhỏ ở 2–9
  const strip = { x: WIN.x1 + 6, w: 7 };
  out.push(S(k.slabOf({ x: strip.x, y: FACE_Y, w: strip.w, d: 0.8, r: 0.3 }, WIN.z0 - 3, WIN.z1 - WIN.z0 + 6, P, 2), { tone: "lo", crease: "none" }));
  const minor = [], major = [];
  for (let e = 1; e <= 5; e++) for (let m = 1; m <= 9; m++) {
    const n = m * 10 ** e;
    if (n > 1e5) break;
    const z = zOf(gOf(n));
    const len = m === 1 ? 4.4 : 2.2;
    (m === 1 ? major : minor).push(k.segment([strip.x, FACE_Y + 0.8, z], [strip.x + len, FACE_Y + 0.8, z], P));
  }
  out.push(L(minor.join(""), { tone: "lo" }), L(major.join(""), { tone: "mid" }));
  out.push(D([at([strip.x + strip.w - 1.6, FACE_Y + 0.8, WIN.z0 - 1]), at([strip.x + strip.w - 1.6, FACE_Y + 0.8, WIN.z1 + 1])], { size: 0.4 }));
  return out.join("");
}

function deck() {
  const out = [];
  out.push(S(k.slabOf(FRAME, BIN_H, TOP - BIN_H, P, 4, 0.6), { tone: "mid" }));
  out.push(S(k.slabOf(TABLE, BIN_H, TOP - BIN_H, P, 3, 0.6), { tone: "mid" }));
  out.push(L(k.planOutline({ x: -94, y: -32, w: 94, d: 54, r: 1 }, TOP, P, 3), { tone: "faint" }));
  const holes = k.dotGrid(-90, -28, 16, 10, 5.6, TOP, P);
  out.push(D(holes, { size: 0.75, tone: "lo" }));
  out.push(D([[-99, -37], [3, -37], [-99, 27], [3, 27], [107, -37], [107, 27]].map(([x, y]) => at([x, y, TOP])), { size: 0.45 }));
  return out.join("");
}

function farSide() {
  const out = [];
  out.push(S(k.slabOf(FAR, TOP, GUIDE_H, P, 3, 0.4), { tone: "mid" }));
  const F = G.frameAlong([-100, ROD_Y, ROD_Z], [1, 0, 0]);
  out.push(S(G.disc(0, 206, ROD_R, F, P), { tone: "hi", crease: "none" }));
  out.push(S(k.slabOf({ x: -100, y: -41, w: 7, d: 8, r: 1 }, GTOP, ROD_Z + 4 - GTOP, P, 3, 0.4), { tone: "mid" }));
  out.push(D([at([-96.5, -39, ROD_Z + 4]), at([-96.5, -35, ROD_Z + 4])], { size: 0.4 }));
  return out.join("");
}

function nearGuide() {
  const out = [S(k.slabOf(NEAR, TOP, GUIDE_H, P, 3, 0.4), { tone: "mid" })];
  // 15 nấc δ: vạch dài ở điểm elbow
  const minor = [], major = [];
  STOPS.forEach((o, i) => {
    const x = SHUT.x + SHUT.w + o;
    (i === ELBOW ? major : minor).push(k.lineOnTop([x, NEAR.y + NEAR.d - 0.2], [x, NEAR.y + NEAR.d - (i === ELBOW ? 4.6 : 2.4)], GTOP, P));
  });
  out.push(L(minor.join(""), { tone: "lo" }), L(major.join(""), { tone: "hi" }));
  return out.join("");
}

function shutter() {
  const out = [];
  out.push(S(k.slabOf(SHUT, TOP, SHUT_H, P, 2, 0.4), { tone: "hi", crease: "lo" }));
  out.push(L(k.planOutline(k.insetPlan(SHUT, 3), TOP + SHUT_H, P, 2), { tone: "faint" }));
  const x1 = SHUT.x + SHUT.w;
  // cổ nối lên đai ốc vít me (phía xa) và lưỡi chỉ vạch (phía gần)
  out.push(S(k.slabOf({ x: x1 - 7, y: -35, w: 6, d: 3, r: 0.5 }, TOP + SHUT_H, ROD_Z - 4 - TOP - SHUT_H, P, 2), { tone: "mid" }));
  out.push(S(k.slabOf({ x: x1 - 8, y: -41, w: 8, d: 8, r: 1 }, ROD_Z - 4, 8, P, 3, 0.4), { tone: "mid" }));
  out.push(D([at([x1 - 4, -37, ROD_Z + 4])], { size: 0.45 }));
  out.push(S(k.slabOf({ x: x1 - 3, y: SHUT.y + SHUT.d - 1, w: 3, d: 8, r: 0.4 }, GTOP + 0.2, 1, P, 2), { tone: "hi", lit: true }));
  return out.join("");
}

function endPlate() {
  const out = [S(k.slabOf(ENDP, TOP, ROD_Z + 7 - TOP, P, 3, 0.5), { tone: "mid", inner: L(k.sideSeam(ENDP, TOP + 4, P, 3), { tone: "faint" }) })];
  out.push(D([[-36], [26]].map(([y]) => at([ENDP.x + ENDP.w, y, TOP + 3])), { size: 0.45 }));
  const F = G.frameAlong([ENDP.x + ENDP.w, ROD_Y, ROD_Z], [1, 0, 0]);
  out.push(S(G.disc(0, 2, 4.6, F, P), { tone: "mid" }));
  out.push(S(G.disc(2, 4, 2.4, F, P), { tone: "mid" }));
  out.push(S(G.disc(4, 5.4, 8, F, P), { tone: "mid" }));
  out.push(S(G.disc(5.4, 12, 7, F, P), { tone: "hi", inner: k.fadedSvg(G.ribsOf(F, 5.4, 12, 7, 44, P, { fade: [0.05, 0.4] }), { tone: "lo" }) }));
  out.push(L(G.circleOf(F, 12, 2.2, P), { tone: "lo" }));
  return out.join("");
}

const KNOB_FACE = ENDP.x + ENDP.w + 12;
const knobPointer = (turn) => {
  const a = turn * Math.PI * 2;
  return k.segment([KNOB_FACE + 0.1, ROD_Y + Math.sin(a) * 2.6, ROD_Z + Math.cos(a) * 2.6], [KNOB_FACE + 0.1, ROD_Y + Math.sin(a) * 6, ROD_Z + Math.cos(a) * 6], P);
};
const TURNS_PER_UNIT = 1 / 24; // vít me bước 24: mỗi vòng núm kéo cửa 24 đơn vị

const g0 = gOf(CURVE[ELBOW].n);
const svg = k.figureSvg({
  width: WIDTH, height: HEIGHT,
  label: "Máy sàng trên đế: hộp hứng có cửa kính và thước log, sàng đục lỗ phía trên, một cửa trượt che lỗ sàng chạy trên hai ray, kéo bằng vít me từ núm khía ở đầu máy. Vặn núm sang δ thấp hơn thì cửa trượt mở thêm lỗ sàng và mức trong hộp hứng dâng lên đúng bằng log10 số tập phổ biến ở δ đó.",
  body: [
    base(), posts(), bin(), windowFrame(),
    `<g data-part="level">${levelSvg(g0)}</g>`,
    bezel(), deck(), farSide(), nearGuide(),
    `<g data-part="shutter" transform="${k.translateAlong(P, [STOPS[ELBOW], 0, 0])}">${shutter()}</g>`,
    endPlate(),
    `<path data-part="pointer" class="iso-line" data-tone="hi" data-free="end" d="${knobPointer(STOPS[ELBOW] * TURNS_PER_UNIT)}" style="stroke-width:0.9"/>`,
  ],
});

const vn = (x, d) => x.toFixed(d).replace(".", ",");
const th = (n) => n.toLocaleString("de-DE");
const textOf = (c) => `δ ${vn(c.delta * 100, c.delta < 0.01 ? 3 : 2)}% · ≥ ${th(Math.ceil(c.delta * N_TRAIN - 1e-9))} bài · ${th(c.n)} FI${c.chosen ? " · elbow" : ""}`;

const live = `
const P = ${JSON.stringify(P)};
const STOPS = ${JSON.stringify(STOPS)};
const TEXTS = ${JSON.stringify(CURVE.map(textOf))};
const ELBOW = ${ELBOW}, TRAVEL = ${TRAVEL}, TURNS = ${TURNS_PER_UNIT};
const WIN = ${JSON.stringify(WIN)}, FACE_Y = ${FACE_Y}, KNOB_FACE = ${KNOB_FACE}, ROD_Y = ${ROD_Y}, ROD_Z = ${ROD_Z};
const zOf = (g) => WIN.z0 + (WIN.z1 - WIN.z0) * g;
const levelSvg = ${levelSvg.toString().replace(/k\./g, "")};
const knobPointer = ${knobPointer.toString().replace(/k\./g, "")};
const stage = document.querySelector(".iso-stage");
const svg = stage.querySelector("svg");
const shutter = svg.querySelector('[data-part="shutter"]');
const level = svg.querySelector('[data-part="level"]');
const pointer = svg.querySelector('[data-part="pointer"]');
const readout = document.querySelector("[data-readout]");
const still = matchMedia("(prefers-reduced-motion: reduce)");
let index = ELBOW, o = STOPS[ELBOW], frame = 0, last = 0, clock = 0, touring = true, visible = false, idle = 0;
const tour = [ELBOW, 4, 2, 0, 3, 6, 8, 10, 12, 14, 11, 9, 7];
function draw() {
  shutter.setAttribute("transform", translateAlong(P, [o, 0, 0]));
  level.innerHTML = levelSvg(Math.max(0.01, o / TRAVEL));
  pointer.setAttribute("d", knobPointer(o * TURNS));
  if (readout.textContent !== TEXTS[index]) readout.textContent = TEXTS[index];
  stage.setAttribute("aria-valuenow", String(index + 1));
  stage.setAttribute("aria-valuetext", TEXTS[index]);
}
function tick(now) {
  const dt = last ? Math.min((now - last) / 1000, 1 / 30) : 1 / 60;
  last = now;
  if (touring) { clock += dt; index = tour[Math.floor(clock / 2.4) % tour.length]; }
  const target = STOPS[index];
  o = still.matches ? target : o + (target - o) * (1 - Math.exp(-dt / 0.35));
  if (Math.abs(target - o) < 0.02) o = target;
  draw();
  frame = visible && (touring || o !== target) ? requestAnimationFrame(tick) : 0;
}
const run = () => { if (!frame && visible) { last = 0; frame = requestAnimationFrame(tick); } };
const steer = (i) => { touring = false; index = Math.max(0, Math.min(STOPS.length - 1, i)); clearTimeout(idle); idle = setTimeout(() => { touring = !still.matches; clock = 0; run(); }, 4000); run(); };
new IntersectionObserver((e) => { visible = e[e.length - 1].isIntersecting; if (visible) run(); }, { rootMargin: "120px 0px" }).observe(stage);
if (still.matches) touring = false;
stage.addEventListener("pointermove", (event) => {
  const box = svg.getBoundingClientRect();
  const share = Math.min(1, Math.max(0, ((event.clientX - box.left) / box.width - 0.2) / 0.6));
  steer(Math.round(share * (STOPS.length - 1)));
});
stage.addEventListener("keydown", (event) => {
  const step = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[event.key];
  if (event.key === "Home") steer(0); else if (event.key === "End") steer(STOPS.length - 1); else if (step) steer(index + step); else return;
  event.preventDefault();
});
draw();
`;

const body = k.plateHtml({
  fig: "Hình 1",
  title: "Máy sàng δ",
  hint: "Rê chuột để vặn núm",
  readout: textOf(CURVE[ELBOW]),
  keys: [
    { mark: "lit", label: "Mức trong hộp hứng: log10 số tập phổ biến lọt sàng" },
    { mark: "raised", label: "Cửa trượt: δ càng thấp, cửa mở càng nhiều lỗ sàng" },
  ],
  caption: `Ngưỡng hỗ trợ δ khi khai phá tập phổ biến trên ${th(N_TRAIN)} bài huấn luyện VNTC-10 (từ đã tách, k = 50). Một itemset lọt sàng khi xuất hiện trong ít nhất δ × ${th(N_TRAIN)} bài. 15 nấc trên ray là lưới δ từ 5% xuống 0,1%; số FI (độ dài ≤ 2) tăng từ ${th(CURVE[0].n)} lên ${th(CURVE[14].n)}. Vạch dài là điểm elbow mà đề tài chọn: δ = ${vn(CURVE[ELBOW].delta * 100, 3)}%, ${th(CURVE[ELBOW].n)} FI. Số liệu: src/experiments/results/fi_curve.csv.`,
  body: `<div class="iso-stage" tabindex="0" role="slider" aria-label="Máy sàng δ: phím mũi tên đổi nấc δ" aria-valuemin="1" aria-valuemax="15" aria-valuenow="${ELBOW + 1}">${svg}</div>`,
});

const out = join(HERE, theme === "light" ? "sang_delta-light.html" : "sang_delta.html");
writeFileSync(out, k.pageHtml({ title: "Máy sàng δ", theme, body, script: kitScript() + live }));
console.log("wrote", out);
