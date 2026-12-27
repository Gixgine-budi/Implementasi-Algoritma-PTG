import * as THREE from "three";

const PALETTE = [
  "#f4efe4", "#7ee0d6", "#f0b36a", "#9aa7ff",
  "#ef8b9a", "#c6e27a", "#d2a6ff", "#6ec8ff",
  "#ffd36e", "#8fd3a8",
];

const canvas = document.getElementById("scene");
const planeCanvas = document.getElementById("plane");
const planeCtx = planeCanvas.getContext("2d");
const faceLegend = document.getElementById("face-legend");
const statusEl = document.getElementById("status");
const matrixInput = document.getElementById("matrix-input");
const directedSwitch = document.getElementById("directed-switch");
const hudMode = document.getElementById("hud-mode");
const hudCount = document.getElementById("hud-count");
const hudFacts = document.getElementById("hud-facts");
const hudColors = document.getElementById("hud-colors");
const hudColorCount = document.getElementById("hud-color-count");
const hudSwatches = document.getElementById("hud-swatches");
const editHint = document.getElementById("edit-hint");
const panelResizer = document.getElementById("panel-resizer");

const EDIT_HINTS = {
  navigate: "Drag a vertex to move it. Drag empty space to orbit.",
  "add-vertex": "Click empty space to place a vertex.",
  "remove-vertex": "Click a vertex to remove it.",
  "add-edge": "Click the source vertex, then the target, or drag from source to target.",
  "remove-edge": "Click an edge, click two vertices, or drag between vertices, to remove an edge.",
};

const state = {
  directed: false,
  n: 0,
  matrix: [],
  selected: null,
  linkFrom: null,
  lastResult: null,
  animating: false,
  editMode: "navigate",
  planeView: false,
  highlightFace: null,
};

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setClearColor(0x05060a, 1);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x05060a, 0.045);

const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 100);
camera.position.set(0, 1.4, 7.2);

const ambient = new THREE.AmbientLight(0x9fb0d0, 0.55);
const key = new THREE.PointLight(0x8be7dc, 18, 30);
key.position.set(4, 5, 6);
const fill = new THREE.PointLight(0xf0c27a, 8, 24);
fill.position.set(-5, -2, 3);
scene.add(ambient, key, fill);

const dustGeo = new THREE.BufferGeometry();
const dustCount = 420;
const dustPos = new Float32Array(dustCount * 3);
for (let i = 0; i < dustCount; i += 1) {
  dustPos[i * 3] = (Math.random() - 0.5) * 18;
  dustPos[i * 3 + 1] = (Math.random() - 0.5) * 12;
  dustPos[i * 3 + 2] = (Math.random() - 0.5) * 18;
}
dustGeo.setAttribute("position", new THREE.BufferAttribute(dustPos, 3));
scene.add(new THREE.Points(
  dustGeo,
  new THREE.PointsMaterial({ color: 0x8aa0c8, size: 0.025, transparent: true, opacity: 0.45 }),
));

const graphGroup = new THREE.Group();
scene.add(graphGroup);

const vertices = [];
const edgeMeshes = [];
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
const dragPlane = new THREE.Plane();
const hitPoint = new THREE.Vector3();

let orbiting = false;
let dragging = null;
let linkingDrag = null;
let dragged = false;
let lastX = 0;
let lastY = 0;
let yaw = 0.28;
let pitch = 0.42;
let radius = 7.2;
let animToken = 0;
let factsToken = 0;
let previewLine = null;
let resizingPanel = false;

function setStatus(text) {
  statusEl.textContent = text;
}

function emptyMatrix(n) {
  return Array.from({ length: n }, () => Array(n).fill(0));
}

function matrixToText(matrix) {
  return matrix.map((row) => row.join(" ")).join("\n");
}

function parseMatrix(text) {
  const rows = text.trim().split(/\n+/).filter(Boolean).map((line) => line.trim().split(/\s+/).map(Number));
  if (!rows.length) throw new Error("Matrix is empty.");
  const n = rows.length;
  if (rows.some((row) => row.length !== n || row.some((v) => !Number.isInteger(v) || v < 0))) {
    throw new Error("Matrix must be square with nonnegative integers.");
  }
  return rows;
}

function hideColorHud() {
  hudColors.hidden = true;
  hudSwatches.replaceChildren();
}

function hidePlaneView() {
  state.planeView = false;
  state.highlightFace = null;
  planeCanvas.hidden = true;
  canvas.hidden = false;
  faceLegend.hidden = true;
  faceLegend.replaceChildren();
}

function showPlaneView() {
  state.planeView = true;
  planeCanvas.hidden = false;
  canvas.hidden = true;
  resizePlane();
}

function showColorHud(colors) {
  const used = [...new Set(colors.filter((color) => color >= 0))].sort((a, b) => a - b);
  hudColors.hidden = false;
  hudColorCount.textContent = `${used.length} color${used.length === 1 ? "" : "s"}`;
  hudSwatches.replaceChildren(...used.map((color) => {
    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.background = PALETTE[color % PALETTE.length];
    swatch.title = `Color ${color}`;
    return swatch;
  }));
}

function hideFactsHud() {
  hudFacts.hidden = true;
  hudFacts.textContent = "";
}

async function refreshFacts() {
  const token = ++factsToken;
  hideFactsHud();
  if (!state.n) {
    return;
  }
  try {
    const facts = await post("/api/facts", { matrix: state.matrix, directed: state.directed });
    if (token !== factsToken) return;
    hudFacts.hidden = false;
    if (facts.directed) {
      const weak = facts.weakly_connected ? "weakly connected" : "not weakly connected";
      const strong = facts.strongly_connected ? "strongly connected" : "not strongly connected";
      hudFacts.textContent = `${weak} | ${strong}`;
    } else {
      const connected = facts.connected ? "connected" : "not connected";
      const tree = facts.tree ? "tree" : "not a tree";
      const planar = facts.planar ? "planar" : "not planar";
      const faces = `${facts.faces} face${facts.faces === 1 ? "" : "s"}`;
      hudFacts.textContent = `${connected} | ${tree} | ${planar} | ${faces}`;
    }
  } catch (error) {
    if (token !== factsToken) return;
    hideFactsHud();
  }
}

function syncMatrixField() {
  matrixInput.value = matrixToText(state.matrix);
  hudMode.textContent = state.directed ? "directed" : "undirected";
  hudCount.textContent = `${state.n} vertices`;
  refreshFacts();
}

function layoutRadius(n) {
  return Math.max(1.5, 1.15 + n * 0.16);
}

function circlePoint(i, n, ring = layoutRadius(n), zScale = 0.28) {
  const angle = (i / Math.max(n, 1)) * Math.PI * 2 - Math.PI / 2;
  return new THREE.Vector3(
    Math.cos(angle) * ring,
    Math.sin(angle) * ring,
    Math.sin(angle * 2) * zScale,
  );
}

function bipartitePositions(left, right) {
  const positions = [];
  const height = Math.max(left, right, 2);
  for (let i = 0; i < left; i += 1) {
    const t = left === 1 ? 0.5 : i / (left - 1);
    positions.push(new THREE.Vector3(-1.8, (0.5 - t) * height * 0.7, 0.2));
  }
  for (let i = 0; i < right; i += 1) {
    const t = right === 1 ? 0.5 : i / (right - 1);
    positions.push(new THREE.Vector3(1.8, (0.5 - t) * height * 0.7, -0.2));
  }
  return positions;
}

function petersenPositions() {
  const positions = [];
  for (let i = 0; i < 5; i += 1) positions.push(circlePoint(i, 5, 2.35, 0.22));
  for (let i = 0; i < 5; i += 1) positions.push(circlePoint(i, 5, 1.15, 0.12));
  return positions;
}

function makeVertex(index) {
  const group = new THREE.Group();
  const core = new THREE.Mesh(
    new THREE.SphereGeometry(0.16, 28, 28),
    new THREE.MeshStandardMaterial({
      color: 0xdfe7f7,
      emissive: 0x6fd8cc,
      emissiveIntensity: 0.35,
      roughness: 0.28,
      metalness: 0.15,
    }),
  );
  const halo = new THREE.Mesh(
    new THREE.SphereGeometry(0.24, 20, 20),
    new THREE.MeshBasicMaterial({ color: 0x8be7dc, transparent: true, opacity: 0.12 }),
  );
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(0.28, 0.018, 10, 36),
    new THREE.MeshBasicMaterial({ color: 0xf0c27a, transparent: true, opacity: 0 }),
  );
  const hit = new THREE.Mesh(
    new THREE.SphereGeometry(0.3, 12, 12),
    new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false }),
  );
  const label = makeLabel(String(index));
  label.position.set(0, 0.32, 0);
  group.add(core, halo, ring, hit, label);
  group.userData = {
    index,
    core,
    halo,
    ring,
    label,
    phase: Math.random() * Math.PI * 2,
    rest: new THREE.Vector3(),
  };
  graphGroup.add(group);
  return group;
}

function makeLabel(text) {
  const canvasLabel = document.createElement("canvas");
  canvasLabel.width = 128;
  canvasLabel.height = 64;
  const ctx = canvasLabel.getContext("2d");
  ctx.clearRect(0, 0, 128, 64);
  ctx.fillStyle = "#e7ecf7";
  ctx.font = "600 36px Segoe UI";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, 64, 34);
  const texture = new THREE.CanvasTexture(canvasLabel);
  const material = new THREE.SpriteMaterial({ map: texture, transparent: true, depthWrite: false });
  const sprite = new THREE.Sprite(material);
  sprite.scale.set(0.42, 0.21, 1);
  return sprite;
}

function curvePoints(a, b, bend) {
  const mid = a.clone().add(b).multiplyScalar(0.5);
  const dir = b.clone().sub(a).normalize();
  let perp = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0.2, 1, 0.1));
  if (perp.lengthSq() < 1e-6) perp = new THREE.Vector3(1, 0, 0);
  perp.normalize().multiplyScalar(bend);
  mid.add(perp);
  return new THREE.QuadraticBezierCurve3(a, mid, b).getPoints(28);
}

function edgeBend(i, j) {
  if (state.directed && state.matrix[i]?.[j] && state.matrix[j]?.[i]) return 0.5;
  return state.directed ? 0.2 : 0.34;
}

function placeArrow(cone, points) {
  const tip = points[points.length - 2];
  const end = points[points.length - 1];
  const dir = end.clone().sub(tip);
  if (dir.lengthSq() < 1e-8) dir.set(0, 1, 0);
  dir.normalize();
  cone.position.copy(end).addScaledVector(dir, -0.28);
  cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
}

function rebuildEdges() {
  for (const mesh of edgeMeshes) graphGroup.remove(mesh);
  edgeMeshes.length = 0;
  for (let i = 0; i < state.n; i += 1) {
    for (let j = 0; j < state.n; j += 1) {
      const weight = state.matrix[i][j];
      if (!weight) continue;
      if (!state.directed && j < i) continue;
      const a = vertices[i].position;
      const b = vertices[j].position;
      if (i === j) {
        const loop = new THREE.Mesh(
          new THREE.TorusGeometry(0.22, 0.015, 10, 32),
          new THREE.MeshBasicMaterial({ color: 0x8aa0c8, transparent: true, opacity: 0.7 }),
        );
        loop.position.copy(a).add(new THREE.Vector3(0.22, 0.18, 0));
        loop.userData = { i, j, loop: true };
        graphGroup.add(loop);
        edgeMeshes.push(loop);
        continue;
      }
      const bend = edgeBend(i, j);
      const points = curvePoints(a, b, bend);
      const geometry = new THREE.BufferGeometry().setFromPoints(points);
      const line = new THREE.Line(
        geometry,
        new THREE.LineBasicMaterial({ color: 0x8ea0c4, transparent: true, opacity: 0.55 }),
      );
      line.userData = { i, j, bend };
      graphGroup.add(line);
      edgeMeshes.push(line);
      if (state.directed) {
        const cone = new THREE.Mesh(
          new THREE.ConeGeometry(0.075, 0.2, 12),
          new THREE.MeshBasicMaterial({ color: 0xf0c27a }),
        );
        placeArrow(cone, points);
        cone.userData = { i, j, arrow: true };
        graphGroup.add(cone);
        edgeMeshes.push(cone);
      }
    }
  }
}

function updateEdges() {
  for (const mesh of edgeMeshes) {
    const { i, j, bend, loop, arrow } = mesh.userData;
    if (vertices[i] == null || vertices[j] == null) continue;
    const a = vertices[i].position;
    const b = vertices[j].position;
    if (loop) {
      mesh.position.copy(a).add(new THREE.Vector3(0.22, 0.18, 0));
      continue;
    }
    const points = curvePoints(a, b, edgeBend(i, j));
    if (arrow) {
      placeArrow(mesh, points);
      continue;
    }
    mesh.userData.bend = edgeBend(i, j);
    mesh.geometry.setFromPoints(points);
    mesh.geometry.attributes.position.needsUpdate = true;
  }
}

function applyLinkHighlight() {
  vertices.forEach((vertex, i) => {
    const active = state.linkFrom === i;
    vertex.userData.halo.material.opacity = active ? 0.5 : 0.12;
    vertex.userData.halo.material.color.set(active ? 0xf0c27a : 0x8be7dc);
    vertex.userData.ring.material.opacity = active ? 0.95 : 0;
  });
}

function setLinkFrom(index) {
  state.linkFrom = index;
  applyLinkHighlight();
}

function clearPreview() {
  if (!previewLine) return;
  graphGroup.remove(previewLine);
  previewLine.geometry.dispose();
  previewLine.material.dispose();
  previewLine = null;
}

function updatePreview(fromIndex, event) {
  if (fromIndex == null || !vertices[fromIndex]) return;
  const end = placePointFromEvent(event);
  if (!end) return;
  const start = vertices[fromIndex].position;
  const points = curvePoints(start, end, 0.12);
  if (!previewLine) {
    previewLine = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(points),
      new THREE.LineBasicMaterial({ color: 0xf0c27a, transparent: true, opacity: 0.9 }),
    );
    graphGroup.add(previewLine);
  } else {
    previewLine.geometry.setFromPoints(points);
  }
}

function rebuildGraph(keepPositions = false, positions = null) {
  const old = keepPositions ? vertices.map((v) => v.userData.rest.clone()) : [];
  while (vertices.length) {
    graphGroup.remove(vertices.pop());
  }
  for (let i = 0; i < state.n; i += 1) {
    const vertex = makeVertex(i);
    vertex.position.copy(positions?.[i] || old[i] || circlePoint(i, state.n));
    vertex.userData.rest.copy(vertex.position);
    vertices.push(vertex);
  }
  rebuildEdges();
  applyLinkHighlight();
  syncMatrixField();
}

function fitCamera() {
  radius = Math.max(7.2, layoutRadius(state.n) * 2.6);
}

function setGraph(matrix, directed = state.directed, positions = null) {
  state.directed = directed;
  directedSwitch.setAttribute("aria-pressed", directed ? "true" : "false");
  state.matrix = matrix.map((row) => row.slice());
  state.n = matrix.length;
  state.selected = null;
  setLinkFrom(null);
  hideColorHud();
  hidePlaneView();
  rebuildGraph(false, positions);
  fitCamera();
}

function addVertex(position = null) {
  const next = state.n + 1;
  const matrix = emptyMatrix(next);
  for (let i = 0; i < state.n; i += 1) {
    for (let j = 0; j < state.n; j += 1) matrix[i][j] = state.matrix[i][j];
  }
  state.matrix = matrix;
  state.n = next;
  hideColorHud();
  hidePlaneView();
  rebuildGraph(true);
  if (position) {
    vertices[next - 1].position.copy(position);
    vertices[next - 1].userData.rest.copy(position);
    rebuildEdges();
  }
  setStatus(`Added vertex ${next - 1}.`);
}

function deleteVertex(remove) {
  const kept = [];
  const matrix = [];
  for (let i = 0; i < state.n; i += 1) {
    if (i === remove) continue;
    kept.push(vertices[i].userData.rest.clone());
    const row = [];
    for (let j = 0; j < state.n; j += 1) {
      if (j === remove) continue;
      row.push(state.matrix[i][j]);
    }
    matrix.push(row);
  }
  state.matrix = matrix.length ? matrix : emptyMatrix(0);
  state.n = matrix.length;
  state.selected = null;
  setLinkFrom(null);
  hideColorHud();
  hidePlaneView();
  rebuildGraph(false);
  kept.forEach((pos, i) => {
    vertices[i].position.copy(pos);
    vertices[i].userData.rest.copy(pos);
  });
  rebuildEdges();
  syncMatrixField();
  setStatus(`Removed vertex ${remove}.`);
}

function setEdge(a, b, present) {
  if (a === b) {
    state.matrix[a][b] = present ? 1 : 0;
  } else if (state.directed) {
    state.matrix[a][b] = present ? 1 : 0;
  } else {
    state.matrix[a][b] = present ? 1 : 0;
    state.matrix[b][a] = present ? 1 : 0;
  }
  hideColorHud();
  hidePlaneView();
  rebuildEdges();
  syncMatrixField();
}

function setEditMode(mode) {
  state.editMode = mode;
  setLinkFrom(null);
  clearPreview();
  linkingDrag = null;
  document.querySelectorAll("[data-edit]").forEach((button) => {
    button.setAttribute("aria-pressed", button.dataset.edit === mode ? "true" : "false");
  });
  const hint = mode === "add-edge" && !state.directed
    ? "Click two vertices, or drag from one vertex to another, to add an edge."
    : mode === "remove-edge" && !state.directed
      ? "Click an edge, click two vertices, or drag between vertices, to remove an edge."
      : EDIT_HINTS[mode];
  editHint.textContent = hint;
  canvas.style.cursor = mode === "navigate" ? "grab" : "crosshair";
  setStatus(EDIT_HINTS[mode]);
}

function placePointFromEvent(event) {
  pointerToNdc(event);
  raycaster.setFromCamera(pointer, camera);
  const plane = new THREE.Plane(camera.position.clone().normalize(), 0);
  const point = new THREE.Vector3();
  if (!raycaster.ray.intersectPlane(plane, point)) return null;
  return point;
}

function paintVertex(index, color, pulse = false) {
  const vertex = vertices[index];
  if (!vertex) return;
  const hex = color < 0 ? "#dfe7f7" : PALETTE[color % PALETTE.length];
  vertex.userData.core.material.color.set(hex);
  vertex.userData.core.material.emissive.set(hex);
  vertex.userData.halo.material.color.set(hex);
  if (pulse) vertex.scale.setScalar(1.28);
}

function resetAppearance() {
  vertices.forEach((_, i) => paintVertex(i, -1));
  rebuildEdges();
  applyLinkHighlight();
}

function highlightEdge(u, v, color = 0xf0c27a) {
  for (const mesh of edgeMeshes) {
    if (mesh.userData.i === u && mesh.userData.j === v) {
      mesh.material.color.set(color);
      mesh.material.opacity = 1;
    }
    if (!state.directed && mesh.userData.i === v && mesh.userData.j === u) {
      mesh.material.color.set(color);
      mesh.material.opacity = 1;
    }
  }
}

function stageSize() {
  const stage = document.getElementById("stage");
  return { width: stage.clientWidth, height: stage.clientHeight };
}

function resizePlane() {
  const { width, height } = stageSize();
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  planeCanvas.width = Math.max(1, Math.floor(width * ratio));
  planeCanvas.height = Math.max(1, Math.floor(height * ratio));
  planeCtx.setTransform(ratio, 0, 0, ratio, 0, 0);
  if (state.planeView && state.lastResult && state.lastResult.kind === "planar") {
    drawPlane(state.lastResult, state.lastResult.face_regions ? state.lastResult.face_regions.length : 0);
  }
}

function resize() {
  const { width, height } = stageSize();
  renderer.setSize(width, height, false);
  camera.aspect = width / Math.max(height, 1);
  camera.updateProjectionMatrix();
  resizePlane();
}

function planeTransform(result) {
  const { width, height } = stageSize();
  const positions = result.positions || [];
  const xs = positions.map((point) => point[0]);
  const ys = positions.map((point) => point[1]);
  const minX = xs.length ? Math.min(...xs) : -1;
  const maxX = xs.length ? Math.max(...xs) : 1;
  const minY = ys.length ? Math.min(...ys) : -1;
  const maxY = ys.length ? Math.max(...ys) : 1;
  const pad = 72;
  const spanX = Math.max(maxX - minX, 0.6);
  const spanY = Math.max(maxY - minY, 0.6);
  const scale = Math.min((width - pad * 2) / spanX, (height - pad * 2) / spanY);
  const cx = width / 2;
  const cy = height / 2;
  const mx = (minX + maxX) / 2;
  const my = (minY + maxY) / 2;
  return (point) => [cx + (point[0] - mx) * scale, cy - (point[1] - my) * scale];
}

function fillFace(ctx, points, color, alpha) {
  if (points.length < 3) return;
  ctx.beginPath();
  ctx.moveTo(points[0][0], points[0][1]);
  for (let i = 1; i < points.length; i += 1) ctx.lineTo(points[i][0], points[i][1]);
  ctx.closePath();
  ctx.fillStyle = color;
  ctx.globalAlpha = alpha;
  ctx.fill();
  ctx.globalAlpha = 1;
}

function drawPlane(result, visibleFaces) {
  const { width, height } = stageSize();
  planeCtx.clearRect(0, 0, width, height);
  planeCtx.fillStyle = "#05060a";
  planeCtx.fillRect(0, 0, width, height);

  const project = planeTransform(result);
  const faces = result.face_regions || [];
  const shown = faces.slice(0, Math.max(visibleFaces, 0));
  const outer = shown.find((face) => face.outer);
  if (outer) {
    planeCtx.fillStyle = outer.color;
    planeCtx.globalAlpha = state.highlightFace && state.highlightFace !== outer.id ? 0.08 : 0.16;
    planeCtx.fillRect(0, 0, width, height);
    planeCtx.globalAlpha = 1;
  }

  shown.filter((face) => !face.outer).forEach((face) => {
    const points = (face.walk || []).map((vertex) => project(result.positions[vertex]));
    const active = !state.highlightFace || state.highlightFace === face.id;
    fillFace(planeCtx, points, face.color, active ? 0.42 : 0.12);
    planeCtx.strokeStyle = face.color;
    planeCtx.globalAlpha = active ? 0.9 : 0.25;
    planeCtx.lineWidth = active ? 2 : 1;
    if (points.length >= 3) {
      planeCtx.beginPath();
      planeCtx.moveTo(points[0][0], points[0][1]);
      for (let i = 1; i < points.length; i += 1) planeCtx.lineTo(points[i][0], points[i][1]);
      planeCtx.closePath();
      planeCtx.stroke();
    }
    planeCtx.globalAlpha = 1;
  });

  planeCtx.strokeStyle = "rgba(214, 226, 255, 0.72)";
  planeCtx.lineWidth = 1.6;
  (result.drawing_edges || []).forEach(([u, v]) => {
    const a = project(result.positions[u]);
    const b = project(result.positions[v]);
    planeCtx.beginPath();
    planeCtx.moveTo(a[0], a[1]);
    planeCtx.lineTo(b[0], b[1]);
    planeCtx.stroke();
  });

  shown.forEach((face) => {
    const [x, y] = project(face.centroid || [0, 0]);
    planeCtx.fillStyle = face.color;
    planeCtx.font = "600 13px Segoe UI, sans-serif";
    planeCtx.textAlign = "center";
    planeCtx.textBaseline = "middle";
    const tag = face.outer ? `${face.label} outer` : face.label;
    planeCtx.fillText(tag, x, y);
  });

  (result.positions || []).forEach((point, index) => {
    const [x, y] = project(point);
    planeCtx.beginPath();
    planeCtx.fillStyle = "#dfe7f7";
    planeCtx.arc(x, y, 11, 0, Math.PI * 2);
    planeCtx.fill();
    const label = String(index);
    planeCtx.fillStyle = "#05060a";
    planeCtx.font = "600 11px Segoe UI, sans-serif";
    planeCtx.textAlign = "center";
    planeCtx.textBaseline = "alphabetic";
    const metrics = planeCtx.measureText(label);
    const textY = y + (metrics.actualBoundingBoxAscent - metrics.actualBoundingBoxDescent) / 2;
    planeCtx.fillText(label, x, textY);
  });
}

function renderFaceLegend(result) {
  const faces = result.face_regions || [];
  faceLegend.replaceChildren();
  if (!faces.length) {
    faceLegend.hidden = true;
    return;
  }
  const title = document.createElement("strong");
  title.textContent = "Faces";
  faceLegend.append(title);
  faces.forEach((face) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "face-chip";
    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.background = face.color;
    const text = document.createElement("span");
    const verts = (face.vertices || []).join("-");
    text.textContent = face.outer ? `${face.label} outer ${verts}` : `${face.label} ${verts}`;
    chip.append(swatch, text);
    chip.addEventListener("click", () => {
      state.highlightFace = state.highlightFace === face.id ? null : face.id;
      drawPlane(result, faces.length);
    });
    faceLegend.append(chip);
  });
  faceLegend.hidden = false;
}

async function animatePlanar(result) {
  const token = ++animToken;
  resetAppearance();
  hideColorHud();
  showPlaneView();
  const faces = result.face_regions || [];
  renderFaceLegend(result);
  if (!result.planar) {
    drawPlane(result, 0);
    setStatus(result.message);
    return;
  }
  for (let i = 1; i <= faces.length; i += 1) {
    if (token !== animToken) return;
    drawPlane(result, i);
    const face = faces[i - 1];
    setStatus(`Drawing ${face.label}${face.outer ? " (outer face)" : ""}.`);
    await wait(420);
  }
  drawPlane(result, faces.length);
  setStatus(result.message);
}

function updateCamera() {
  camera.position.set(
    radius * Math.cos(pitch) * Math.sin(yaw),
    radius * Math.sin(pitch),
    radius * Math.cos(pitch) * Math.cos(yaw),
  );
  camera.lookAt(0, 0, 0);
}

function pointerToNdc(event) {
  const rect = canvas.getBoundingClientRect();
  pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
}

function pickVertex(event) {
  pointerToNdc(event);
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(vertices, true);
  if (!hits.length) return null;
  let obj = hits[0].object;
  while (obj && obj.userData.index == null) obj = obj.parent;
  return obj ? obj.userData.index : null;
}

function pickEdge(event) {
  pointerToNdc(event);
  raycaster.setFromCamera(pointer, camera);
  raycaster.params.Line = { threshold: 0.12 };
  const hits = raycaster.intersectObjects(edgeMeshes, false);
  if (!hits.length) return null;
  return hits[0].object.userData;
}

function edgeModeActive() {
  return state.editMode === "add-edge" || state.editMode === "remove-edge";
}

function onPointerDown(event) {
  if (resizingPanel) return;
  lastX = event.clientX;
  lastY = event.clientY;
  const index = pickVertex(event);
  dragged = false;
  if (state.editMode === "navigate" && index != null) {
    dragging = index;
    state.selected = index;
    const camDir = camera.position.clone().normalize();
    dragPlane.setFromNormalAndCoplanarPoint(camDir, vertices[index].userData.rest);
  } else if (edgeModeActive() && index != null) {
    linkingDrag = index;
  } else if (index == null) {
    orbiting = state.editMode === "navigate" || state.editMode === "add-vertex";
  }
}

function onPointerMove(event) {
  if (resizingPanel) {
    const width = Math.max(260, Math.min(560, event.clientX));
    document.documentElement.style.setProperty("--panel-width", `${width}px`);
    resize();
    return;
  }
  const dx = event.clientX - lastX;
  const dy = event.clientY - lastY;
  lastX = event.clientX;
  lastY = event.clientY;
  if (Math.abs(dx) + Math.abs(dy) > 3) dragged = true;
  if (dragging != null) {
    pointerToNdc(event);
    raycaster.setFromCamera(pointer, camera);
    if (raycaster.ray.intersectPlane(dragPlane, hitPoint)) {
      vertices[dragging].userData.rest.copy(hitPoint);
      vertices[dragging].position.copy(hitPoint);
      updateEdges();
    }
    return;
  }
  if (linkingDrag != null && dragged) {
    setLinkFrom(linkingDrag);
    updatePreview(linkingDrag, event);
    return;
  }
  if (orbiting && dragged) {
    yaw -= dx * 0.005;
    pitch = Math.max(-1.1, Math.min(1.1, pitch + dy * 0.005));
  }
}

function handleEdgeClicks(index, present) {
  if (state.linkFrom == null) {
    setLinkFrom(index);
    setStatus(`Vertex ${index} selected. Click or drag to another vertex.`);
    return;
  }
  setEdge(state.linkFrom, index, present);
  setStatus(`${present ? "Added" : "Removed"} edge ${state.linkFrom} -> ${index}.`);
  setLinkFrom(null);
}

function finishEdgeDrag(target, present) {
  if (linkingDrag == null || target == null || target === linkingDrag) return false;
  setEdge(linkingDrag, target, present);
  setStatus(`${present ? "Added" : "Removed"} edge ${linkingDrag} -> ${target}.`);
  setLinkFrom(null);
  return true;
}

function onPointerUp(event) {
  if (resizingPanel) {
    resizingPanel = false;
    panelResizer.classList.remove("dragging");
    return;
  }
  const index = pickVertex(event);
  if (linkingDrag != null && dragged) {
    const present = state.editMode === "add-edge";
    if (!finishEdgeDrag(index, present)) {
      setLinkFrom(null);
      setStatus(EDIT_HINTS[state.editMode]);
    }
  } else if (!dragged) {
    if (state.editMode === "add-vertex" && index == null) {
      const point = placePointFromEvent(event);
      if (point) addVertex(point);
    } else if (state.editMode === "remove-vertex" && index != null) {
      deleteVertex(index);
    } else if (state.editMode === "add-edge" && index != null) {
      handleEdgeClicks(index, true);
    } else if (state.editMode === "remove-edge") {
      const edge = pickEdge(event);
      if (edge) {
        setEdge(edge.i, edge.j, false);
        setStatus(`Removed edge ${edge.i} -> ${edge.j}.`);
        setLinkFrom(null);
      } else if (index != null) {
        handleEdgeClicks(index, false);
      }
    }
  }
  dragging = null;
  linkingDrag = null;
  orbiting = false;
  clearPreview();
}

function onWheel(event) {
  radius = Math.max(3.4, Math.min(18, radius + event.deltaY * 0.004));
}

async function post(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}

function wait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function animateEuler(result) {
  const token = ++animToken;
  hidePlaneView();
  resetAppearance();
  hideColorHud();
  if (!result.eulerian) {
    setStatus(result.message);
    return;
  }
  setStatus(`Drawing circuit: ${result.circuit.join(" -> ")}`);
  for (let i = 0; i < result.circuit.length; i += 1) {
    if (token !== animToken) return;
    const v = result.circuit[i];
    paintVertex(v, 1, true);
    if (i > 0) highlightEdge(result.circuit[i - 1], v);
    await wait(380);
    if (vertices[v]) vertices[v].scale.setScalar(1);
  }
  setStatus(result.message);
}

async function animateColoring(result) {
  const token = ++animToken;
  hidePlaneView();
  resetAppearance();
  const painted = Array(state.n).fill(-1);
  showColorHud(painted);
  setStatus(`${result.label}: order ${result.ordering.join(", ")}`);
  for (const step of result.steps) {
    if (token !== animToken) return;
    painted[step.vertex] = step.color;
    paintVertex(step.vertex, step.color, true);
    showColorHud(painted);
    await wait(420);
    if (vertices[step.vertex]) vertices[step.vertex].scale.setScalar(1);
  }
  showColorHud(result.colors);
  setStatus(result.message);
}

async function runAlgorithm(kind) {
  if (!state.n) {
    setStatus("Build a graph first.");
    return;
  }
  try {
    if (kind === "euler") {
      const result = await post("/api/euler", { matrix: state.matrix, directed: state.directed });
      state.lastResult = result;
      await animateEuler(result);
    } else if (kind === "tree") {
      hidePlaneView();
      if (state.directed) {
        setStatus("Tree check uses an undirected graph.");
        return;
      }
      const facts = await post("/api/facts", { matrix: state.matrix, directed: false });
      setStatus(facts.tree ? "The graph is a tree." : "The graph is not a tree.");
    } else if (kind === "faces") {
      if (state.directed) {
        setStatus("Face counting uses an undirected graph.");
        return;
      }
      const result = await post("/api/planar", { matrix: state.matrix, directed: false });
      state.lastResult = result;
      await animatePlanar(result);
    } else {
      if (state.directed) {
        setStatus("Vertex coloring uses an undirected graph.");
        return;
      }
      const result = await post("/api/color", { matrix: state.matrix, method: kind });
      state.lastResult = result;
      await animateColoring(result);
    }
  } catch (error) {
    setStatus(error.message);
  }
}

function readInt(id, min, max) {
  const value = Number(document.getElementById(id).value);
  if (!Number.isInteger(value) || value < min || value > max) {
    throw new Error(`Enter an integer from ${min} to ${max}.`);
  }
  return value;
}

function addUndirected(matrix, i, j) {
  if (i === j) return;
  matrix[i][j] = 1;
  matrix[j][i] = 1;
}

function maybeDirect(matrix) {
  if (!state.directed) return matrix;
  return matrix;
}

function cycleMatrix(n, directed = state.directed) {
  const matrix = emptyMatrix(n);
  for (let i = 0; i < n; i += 1) {
    const j = (i + 1) % n;
    if (directed) matrix[i][j] = 1;
    else addUndirected(matrix, i, j);
  }
  return matrix;
}

function completeMatrix(n) {
  const matrix = emptyMatrix(n);
  for (let i = 0; i < n; i += 1) {
    for (let j = 0; j < n; j += 1) {
      if (i === j) continue;
      if (state.directed || j > i) matrix[i][j] = 1;
      if (!state.directed && j > i) matrix[j][i] = 1;
    }
  }
  return matrix;
}

function bipartiteMatrix(left, right) {
  const n = left + right;
  const matrix = emptyMatrix(n);
  for (let i = 0; i < left; i += 1) {
    for (let j = 0; j < right; j += 1) {
      const b = left + j;
      if (state.directed) {
        matrix[i][b] = 1;
        matrix[b][i] = 1;
      } else {
        addUndirected(matrix, i, b);
      }
    }
  }
  return matrix;
}

function shuffle(values) {
  for (let i = values.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [values[i], values[j]] = [values[j], values[i]];
  }
  return values;
}

function circulantRegular(n, k) {
  const order = shuffle([...Array(n).keys()]);
  const matrix = emptyMatrix(n);
  const half = Math.floor(k / 2);
  for (let step = 1; step <= half; step += 1) {
    for (let i = 0; i < n; i += 1) addUndirected(matrix, order[i], order[(i + step) % n]);
  }
  if (k % 2 === 1) {
    for (let i = 0; i < n / 2; i += 1) addUndirected(matrix, order[i], order[i + n / 2]);
  }
  return matrix;
}

function pairingRegular(n, k) {
  for (let attempt = 0; attempt < 80; attempt += 1) {
    const stubs = [];
    for (let v = 0; v < n; v += 1) {
      for (let d = 0; d < k; d += 1) stubs.push(v);
    }
    shuffle(stubs);
    const matrix = emptyMatrix(n);
    let ok = true;
    for (let i = 0; i < stubs.length; i += 2) {
      const a = stubs[i];
      const b = stubs[i + 1];
      if (a === b || matrix[a][b]) {
        ok = false;
        break;
      }
      addUndirected(matrix, a, b);
    }
    if (ok) return matrix;
  }
  return circulantRegular(n, k);
}

function randomMatrix(n) {
  const matrix = emptyMatrix(n);
  const p = 0.42;
  for (let i = 0; i < n; i += 1) {
    for (let j = 0; j < n; j += 1) {
      if (i === j) continue;
      if (state.directed) {
        if (Math.random() < p) matrix[i][j] = 1;
      } else if (j > i && Math.random() < p) {
        addUndirected(matrix, i, j);
      }
    }
  }
  return matrix;
}

function houseMatrix() {
  return [
    [0, 1, 0, 1, 0],
    [1, 0, 1, 1, 1],
    [0, 1, 0, 1, 0],
    [1, 1, 1, 0, 1],
    [0, 1, 0, 1, 0],
  ];
}

function petersenMatrix() {
  const matrix = emptyMatrix(10);
  for (let i = 0; i < 5; i += 1) {
    addUndirected(matrix, i, (i + 1) % 5);
    addUndirected(matrix, i, i + 5);
    addUndirected(matrix, i + 5, ((i + 2) % 5) + 5);
  }
  return matrix;
}

function utilityMatrix() {
  return bipartiteMatrix(3, 3);
}

function octahedralMatrix() {
  const matrix = completeMatrix(6);
  for (let i = 0; i < 3; i += 1) {
    matrix[i][i + 3] = 0;
    matrix[i + 3][i] = 0;
  }
  return matrix;
}

function loadPreset(name) {
  if (name === "cycle") {
    setGraph(cycleMatrix(5), state.directed);
  } else if (name === "k4") {
    setGraph(completeMatrix(4), state.directed);
  } else if (name === "house") {
    setGraph(maybeDirect(houseMatrix()), false);
  } else if (name === "petersen") {
    setGraph(petersenMatrix(), false, petersenPositions());
  } else if (name === "utility") {
    setGraph(utilityMatrix(), false, bipartitePositions(3, 3));
  } else if (name === "octahedral") {
    setGraph(octahedralMatrix(), false);
  } else if (name === "directed") {
    setGraph(cycleMatrix(3, true), true);
  }
  setStatus(`Loaded preset ${name}.`);
}

function buildGenerated(kind) {
  try {
    if (kind === "cycle") {
      const n = readInt("cycle-n", 3, 40);
      setGraph(cycleMatrix(n), state.directed);
      setStatus(`Built cycle on ${n} vertices.`);
    } else if (kind === "complete") {
      const n = readInt("complete-n", 1, 24);
      setGraph(completeMatrix(n), state.directed);
      setStatus(`Built complete graph on ${n} vertices.`);
    } else if (kind === "bipartite") {
      const left = readInt("bipartite-m", 1, 20);
      const right = readInt("bipartite-n", 1, 20);
      setGraph(bipartiteMatrix(left, right), state.directed, bipartitePositions(left, right));
      setStatus(`Built complete bipartite graph K${left},${right}.`);
    } else if (kind === "regular") {
      const n = readInt("regular-n", 2, 30);
      const k = readInt("regular-k", 0, 29);
      if (k >= n) throw new Error("k must be smaller than n.");
      if ((n * k) % 2 !== 0) throw new Error("n times k must be even for a k-regular graph.");
      const matrix = pairingRegular(n, k);
      if (state.directed) {
        for (let i = 0; i < n; i += 1) {
          for (let j = i + 1; j < n; j += 1) {
            if (matrix[i][j]) matrix[j][i] = 1;
          }
        }
      }
      setGraph(matrix, state.directed);
      setStatus(`Built a random ${k}-regular graph on ${n} vertices.`);
    } else if (kind === "random") {
      const n = readInt("random-n", 1, 40);
      setGraph(randomMatrix(n), state.directed);
      setStatus(`Built a random graph on ${n} vertices.`);
    }
  } catch (error) {
    setStatus(error.message);
  }
}

function tick(time) {
  const t = time * 0.001;
  vertices.forEach((vertex, i) => {
    const phase = vertex.userData.phase;
    const bob = dragging === i ? 0 : Math.sin(t * 1.4 + phase) * 0.045;
    vertex.position.set(
      vertex.userData.rest.x,
      vertex.userData.rest.y + bob,
      vertex.userData.rest.z,
    );
    vertex.userData.ring.rotation.x = Math.PI / 2;
    vertex.userData.ring.rotation.z = t * 1.6;
    const selected = state.linkFrom === i;
    const target = selected ? 1.18 : (vertex.scale.x > 1.01 && !selected ? 1 : 1 + Math.sin(t * 2 + phase) * 0.015);
    vertex.scale.lerp(new THREE.Vector3(target, target, target), 0.12);
  });
  if (previewLine && linkingDrag != null && vertices[linkingDrag]) {
    const start = vertices[linkingDrag].position;
    const current = previewLine.geometry.attributes.position;
    if (current) {
      const end = new THREE.Vector3(
        current.getX(current.count - 1),
        current.getY(current.count - 1),
        current.getZ(current.count - 1),
      );
      previewLine.geometry.setFromPoints(curvePoints(start, end, 0.12));
    }
  }
  updateEdges();
  updateCamera();
  renderer.render(scene, camera);
  requestAnimationFrame(tick);
}

document.querySelectorAll("[data-edit]").forEach((button) => {
  button.addEventListener("click", () => {
    const next = button.dataset.edit;
    setEditMode(state.editMode === next && next !== "navigate" ? "navigate" : next);
  });
});
document.getElementById("clear-graph").addEventListener("click", () => {
  setGraph(emptyMatrix(0), state.directed);
  setStatus("Cleared.");
});
document.getElementById("apply-matrix").addEventListener("click", () => {
  try {
    setGraph(parseMatrix(matrixInput.value), state.directed);
    setStatus("Matrix applied.");
  } catch (error) {
    setStatus(error.message);
  }
});
directedSwitch.addEventListener("click", () => {
  state.directed = !state.directed;
  directedSwitch.setAttribute("aria-pressed", state.directed ? "true" : "false");
  if (!state.directed) {
    for (let i = 0; i < state.n; i += 1) {
      for (let j = i + 1; j < state.n; j += 1) {
        const value = state.matrix[i][j] || state.matrix[j][i] ? 1 : 0;
        state.matrix[i][j] = value;
        state.matrix[j][i] = value;
      }
    }
  }
  hideColorHud();
  hidePlaneView();
  rebuildEdges();
  syncMatrixField();
});
document.querySelectorAll("[data-preset]").forEach((button) => {
  button.addEventListener("click", () => loadPreset(button.dataset.preset));
});
document.querySelectorAll("[data-gen]").forEach((button) => {
  button.addEventListener("click", () => buildGenerated(button.dataset.gen));
});
document.querySelectorAll("[data-run]").forEach((button) => {
  button.addEventListener("click", () => runAlgorithm(button.dataset.run));
});
document.getElementById("replay").addEventListener("click", () => {
  if (!state.lastResult) {
    setStatus("Run an algorithm first.");
    return;
  }
  if (state.lastResult.kind === "euler") animateEuler(state.lastResult);
  else if (state.lastResult.kind === "planar") animatePlanar(state.lastResult);
  else animateColoring(state.lastResult);
});
document.getElementById("reset-view").addEventListener("click", () => {
  yaw = 0.28;
  pitch = 0.42;
  fitCamera();
  rebuildGraph(false);
  resetAppearance();
  hideColorHud();
  hidePlaneView();
});

panelResizer.addEventListener("pointerdown", (event) => {
  resizingPanel = true;
  panelResizer.classList.add("dragging");
  panelResizer.setPointerCapture(event.pointerId);
});

canvas.addEventListener("pointerdown", onPointerDown);
window.addEventListener("pointermove", onPointerMove);
window.addEventListener("pointerup", onPointerUp);
canvas.addEventListener("wheel", onWheel, { passive: true });
window.addEventListener("resize", resize);

resize();
loadPreset("cycle");
requestAnimationFrame(tick);
