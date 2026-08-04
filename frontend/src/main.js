// Frontend main (Three.js based tactical field)
const canvas = document.getElementById('fieldCanvas');
const statusText = document.getElementById('statusText');
const clockText = document.getElementById('clockText');
const resetBtn = document.getElementById('resetBtn');
const toggleViewBtn = document.getElementById('toggleViewBtn');
const fieldWrapper = document.getElementById('fieldWrapper');
const canvas2D = document.getElementById('field2dCanvas');
const ctx2D = canvas2D ? canvas2D.getContext('2d') : null;

const FIELD_W = 105;
const FIELD_H = 68;
const PLAYER_RADIUS = 3.2;

let players = [];
let selectedId = null;
let viewMode = '3d';
let playerVisuals = {};
let renderingLoopStarted = false;

function initialPlayers() {
  return [
    { id: 1, team: 'A', x: 10, y: 34, label: '1', color: 0xfacc15 },
    { id: 2, team: 'A', x: 20, y: 10, label: '2', color: 0xfacc15 },
    { id: 3, team: 'A', x: 20, y: 26, label: '3', color: 0xfacc15 },
    { id: 4, team: 'A', x: 20, y: 42, label: '4', color: 0xfacc15 },
    { id: 5, team: 'A', x: 20, y: 58, label: '5', color: 0xfacc15 },
    { id: 6, team: 'A', x: 35, y: 18, label: '6', color: 0xfacc15 },
    { id: 7, team: 'A', x: 35, y: 34, label: '7', color: 0xfacc15 },
    { id: 8, team: 'A', x: 35, y: 50, label: '8', color: 0xfacc15 },
    { id: 9, team: 'A', x: 48, y: 12, label: '9', color: 0xfacc15 },
    { id: 10, team: 'A', x: 48, y: 34, label: '10', color: 0xfacc15 },
    { id: 11, team: 'A', x: 48, y: 56, label: '11', color: 0xfacc15 },

    { id: 12, team: 'B', x: 95, y: 34, label: '1', color: 0x38bdf8 },
    { id: 13, team: 'B', x: 85, y: 58, label: '2', color: 0x38bdf8 },
    { id: 14, team: 'B', x: 85, y: 42, label: '3', color: 0x38bdf8 },
    { id: 15, team: 'B', x: 85, y: 26, label: '4', color: 0x38bdf8 },
    { id: 16, team: 'B', x: 85, y: 10, label: '5', color: 0x38bdf8 },
    { id: 17, team: 'B', x: 70, y: 50, label: '6', color: 0x38bdf8 },
    { id: 18, team: 'B', x: 70, y: 34, label: '7', color: 0x38bdf8 },
    { id: 19, team: 'B', x: 70, y: 18, label: '8', color: 0x38bdf8 },
    { id: 20, team: 'B', x: 57, y: 56, label: '9', color: 0x38bdf8 },
    { id: 21, team: 'B', x: 57, y: 34, label: '10', color: 0x38bdf8 },
    { id: 22, team: 'B', x: 57, y: 12, label: '11', color: 0x38bdf8 },
  ];
}

function updateStatus(text) {
  if (statusText) statusText.textContent = text;
}

// Modal elements
const teamModal = document.getElementById('teamModal');
const teamForm = document.getElementById('teamForm');
const teamAInput = document.getElementById('teamAInput');
const teamBInput = document.getElementById('teamBInput');
const teamANameElem = document.getElementById('teamAName');
const teamBNameElem = document.getElementById('teamBName');
const teamNamesDiv = document.getElementById('teamNames');

// Three.js globals
let scene, camera, renderer, controls;
let playerMeshes = [];
let threeInitialized = false;

function drawField() {
  // ensure canvas available
  if (!canvas) return;
  const width = canvas.clientWidth || canvas.width || 800;
  const height = canvas.clientHeight || canvas.height || 600;

  if (!threeInitialized) {
    init3D(width, height);
    threeInitialized = true;
  }

  if (renderer) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    renderer.setPixelRatio(dpr);
    renderer.setSize(width, height, false);
    if (camera) {
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    }
  }

  // ensure player meshes match players array
  syncPlayerMeshes();
  draw2DOverlay();
}

function setViewMode(mode) {
  viewMode = mode;
  if (fieldWrapper) {
    fieldWrapper.classList.toggle('view-mode-2d', mode === '2d');
    fieldWrapper.classList.toggle('view-mode-3d', mode === '3d');
  }
  if (toggleViewBtn) {
    toggleViewBtn.textContent = mode === '2d' ? 'Visão 3D' : 'Visão 2D';
  }
  draw2DOverlay();
}

function formatPlayerColor(color) {
  if (typeof color === 'string') return color;
  return `#${color.toString(16).padStart(6, '0')}`;
}

function drawPitchLines(ctx, width, height) {
  const fieldScale = Math.min(width / FIELD_W, height / FIELD_H);
  const fieldWidthPx = FIELD_W * fieldScale;
  const fieldHeightPx = FIELD_H * fieldScale;
  const offsetX = (width - fieldWidthPx) / 2;
  const offsetY = (height - fieldHeightPx) / 2;
  const lineWidth = Math.max(3, fieldScale * 0.08);
  const arcLineWidth = Math.max(4, fieldScale * 0.10);
  const centerX = offsetX + fieldWidthPx / 2;
  const centerY = offsetY + fieldHeightPx / 2;
  const circleRadius = 9.15 * fieldScale;
  const penaltyDepthPx = 16.5 * fieldScale;
  const penaltyWidthPx = 40.32 * fieldScale;
  const goalDepthPx = 5.5 * fieldScale;
  const goalWidthPx = 18.32 * fieldScale;
  const leftSpotX = offsetX + 11 * fieldScale;
  const rightSpotX = offsetX + (FIELD_W - 11) * fieldScale;
  const spotRadius = Math.max(2, fieldScale * 0.35);
  const cornerRadius = 1 * fieldScale;
  const penaltyClipDistance = penaltyDepthPx - 11 * fieldScale;
  const penaltyArcAngle = Math.acos(penaltyClipDistance / circleRadius);

  const drawArc = (cx, cy, radius, start, end, width = lineWidth) => {
    ctx.lineWidth = width;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, start, end);
    ctx.stroke();
    ctx.lineWidth = lineWidth;
  };

  ctx.fillStyle = '#14532d';
  ctx.fillRect(0, 0, width, height);
  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = lineWidth;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  ctx.strokeRect(offsetX + lineWidth / 2, offsetY + lineWidth / 2, fieldWidthPx - lineWidth, fieldHeightPx - lineWidth);

  ctx.beginPath();
  ctx.moveTo(centerX, offsetY + lineWidth / 2);
  ctx.lineTo(centerX, offsetY + fieldHeightPx - lineWidth / 2);
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(centerX, centerY, circleRadius, 0, Math.PI * 2);
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(centerX, centerY, spotRadius, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeRect(offsetX + lineWidth / 2, centerY - penaltyWidthPx / 2, penaltyDepthPx, penaltyWidthPx);
  ctx.strokeRect(offsetX + fieldWidthPx - penaltyDepthPx - lineWidth / 2, centerY - penaltyWidthPx / 2, penaltyDepthPx, penaltyWidthPx);
  ctx.strokeRect(offsetX + lineWidth / 2, centerY - goalWidthPx / 2, goalDepthPx, goalWidthPx);
  ctx.strokeRect(offsetX + fieldWidthPx - goalDepthPx - lineWidth / 2, centerY - goalWidthPx / 2, goalDepthPx, goalWidthPx);

  drawArc(leftSpotX, centerY, circleRadius, -penaltyArcAngle, penaltyArcAngle, arcLineWidth);
  drawArc(rightSpotX, centerY, circleRadius, Math.PI - penaltyArcAngle, Math.PI + penaltyArcAngle, arcLineWidth);

  ctx.beginPath();
  ctx.arc(leftSpotX, centerY, spotRadius, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.arc(rightSpotX, centerY, spotRadius, 0, Math.PI * 2);
  ctx.fill();

  drawArc(offsetX + cornerRadius, offsetY + cornerRadius, cornerRadius, Math.PI, Math.PI * 1.5);
  drawArc(offsetX + fieldWidthPx - cornerRadius, offsetY + cornerRadius, cornerRadius, Math.PI * 1.5, 0);
  drawArc(offsetX + fieldWidthPx - cornerRadius, offsetY + fieldHeightPx - cornerRadius, cornerRadius, 0, Math.PI * 0.5);
  drawArc(offsetX + cornerRadius, offsetY + fieldHeightPx - cornerRadius, cornerRadius, Math.PI * 0.5, Math.PI);

  return {
    fieldScale,
    offsetX,
    offsetY,
    lineWidth,
    fieldWidthPx,
    fieldHeightPx,
    centerX,
    centerY,
    leftSpotX,
    rightSpotX,
    circleRadius,
    spotRadius,
  };
}

function draw2DOverlay() {
  if (!ctx2D || !canvas2D) return;
  const width = canvas2D.clientWidth || canvas2D.width || 1100;
  const height = canvas2D.clientHeight || canvas2D.height || 700;
  canvas2D.width = width;
  canvas2D.height = height;
  ctx2D.clearRect(0, 0, width, height);

  const mapping = drawPitchLines(ctx2D, width, height);
  const toX = (x) => mapping.offsetX + x * mapping.fieldScale;
  const toY = (y) => mapping.offsetY + y * mapping.fieldScale;

  players.forEach((player) => {
    const vis = playerVisuals[player.id] || { x: player.x, y: player.y };
    const x = toX(vis.x);
    const y = toY(vis.y);
    const color = formatPlayerColor(player.color);
    ctx2D.beginPath();
    ctx2D.fillStyle = color;
    ctx2D.arc(x, y, 10, 0, Math.PI * 2);
    ctx2D.fill();
    if (player.id === selectedId) {
      ctx2D.strokeStyle = '#fef08a';
      ctx2D.lineWidth = 4;
      ctx2D.stroke();
    }
    ctx2D.fillStyle = '#111827';
    ctx2D.font = `${Math.max(12, width * 0.014)}px sans-serif`;
    ctx2D.textAlign = 'center';
    ctx2D.fillText(player.label, x, y + 5);
  });
}

function startRenderLoop() {
  if (renderingLoopStarted) return;
  renderingLoopStarted = true;

  function loop() {
    // 3D render
    if (threeInitialized && renderer && scene && camera) {
      if (controls) controls.update();
      renderer.render(scene, camera);
    }

    // Smoothly interpolate visual positions toward target players
    let need2DRedraw = false;
    for (const p of players) {
      const targetX = p.x;
      const targetY = p.y;
      const vis = playerVisuals[p.id] || { x: targetX, y: targetY };
      const dx = targetX - vis.x;
      const dy = targetY - vis.y;
      const dist = Math.hypot(dx, dy);
      if (dist > 0.01) {
        // lerp factor controls slide smoothness
        const t = 0.28;
        vis.x += dx * t;
        vis.y += dy * t;
        playerVisuals[p.id] = vis;
        need2DRedraw = true;
      }
    }

    if (viewMode === '2d' || need2DRedraw) {
      draw2DOverlay();
    }

    requestAnimationFrame(loop);
  }

  requestAnimationFrame(loop);
}

function init3D(width, height) {
  renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
  renderer.setClearColor(0x14532d);
  renderer.setSize(width, height);

  scene = new THREE.Scene();

  camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 2000);
  camera.position.set(0, 80, 0.1);
  camera.lookAt(0, 0, 0);

  const OrbitCtr = (window && window.OrbitControlsModule) ? window.OrbitControlsModule : (THREE && THREE.OrbitControls);
  controls = new OrbitCtr(camera, renderer.domElement);
  controls.target.set(0, 0, 0);
  controls.enablePan = false;
  // Limit horizontal rotation to 180 degrees total (±90°)
  controls.minAzimuthAngle = -Math.PI / 2;
  controls.maxAzimuthAngle = Math.PI / 2;
  // Limit vertical tilt so user sees field from above
  controls.minPolarAngle = 0; // directly above
  controls.maxPolarAngle = Math.PI / 2; // down to horizon
  controls.update();

  // Lights
  const amb = new THREE.AmbientLight(0xffffff, 0.6);
  scene.add(amb);
  const dir = new THREE.DirectionalLight(0xffffff, 0.6);
  dir.position.set(0, 100, 50);
  scene.add(dir);

  // Field plane (XZ plane)
  const fieldMat = new THREE.MeshPhongMaterial({ color: 0x14532d });
  const fieldGeo = new THREE.PlaneGeometry(FIELD_W, FIELD_H);
  const fieldMesh = new THREE.Mesh(fieldGeo, fieldMat);
  fieldMesh.rotation.x = -Math.PI / 2;
  scene.add(fieldMesh);

  const lineMat = new THREE.LineBasicMaterial({ color: 0xffffff, toneMapped: false });
  const fieldLines = new THREE.Group();
  const addLine = (points, closed = false) => {
    const count = points.length + (closed ? 1 : 0);
    const positions = new Float32Array(count * 3);
    points.forEach((p, i) => {
      positions[i * 3] = p[0];
      positions[i * 3 + 1] = 0.02;
      positions[i * 3 + 2] = p[1];
    });
    if (closed) {
      const first = points[0];
      positions[points.length * 3] = first[0];
      positions[points.length * 3 + 1] = 0.02;
      positions[points.length * 3 + 2] = first[1];
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    const line = new THREE.Line(geometry, lineMat);
    fieldLines.add(line);
  };

  const arcPoints = (cx, cz, radius, start, end, segments = 64) => {
    const points = [];
    for (let i = 0; i <= segments; i += 1) {
      const angle = start + (i / segments) * (end - start);
      points.push([cx + Math.cos(angle) * radius, cz + Math.sin(angle) * radius]);
    }
    return points;
  };

  const halfWidth = FIELD_W / 2;
  const halfHeight = FIELD_H / 2;
  const penaltyDepth = 16.5;
  const penaltyWidth = 40.32;
  const goalDepth = 5.5;
  const goalWidth = 18.32;
  const circleRadius = 9.15;
  const leftSpotX = -halfWidth + 11;
  const rightSpotX = halfWidth - 11;
  const penaltyClipDistance = penaltyDepth - 11;
  const penaltyArcAngle = Math.acos(penaltyClipDistance / circleRadius);

  addLine([[-halfWidth, -halfHeight], [halfWidth, -halfHeight], [halfWidth, halfHeight], [-halfWidth, halfHeight]], true);
  addLine([[0, -halfHeight], [0, halfHeight]]);
  addLine([[-halfWidth, -penaltyWidth / 2], [-halfWidth + penaltyDepth, -penaltyWidth / 2], [-halfWidth + penaltyDepth, penaltyWidth / 2], [-halfWidth, penaltyWidth / 2]], true);
  addLine([[halfWidth, -penaltyWidth / 2], [halfWidth - penaltyDepth, -penaltyWidth / 2], [halfWidth - penaltyDepth, penaltyWidth / 2], [halfWidth, penaltyWidth / 2]], true);
  addLine([[-halfWidth, -goalWidth / 2], [-halfWidth + goalDepth, -goalWidth / 2], [-halfWidth + goalDepth, goalWidth / 2], [-halfWidth, goalWidth / 2]], true);
  addLine([[halfWidth, -goalWidth / 2], [halfWidth - goalDepth, -goalWidth / 2], [halfWidth - goalDepth, goalWidth / 2], [halfWidth, goalWidth / 2]], true);
  addLine(arcPoints(0, 0, circleRadius, 0, Math.PI * 2));
  addLine(arcPoints(leftSpotX, 0, circleRadius, -penaltyArcAngle, penaltyArcAngle));
  addLine(arcPoints(rightSpotX, 0, circleRadius, Math.PI - penaltyArcAngle, Math.PI + penaltyArcAngle));
  addLine(arcPoints(-halfWidth + 1, -halfHeight + 1, 1, 0, Math.PI / 2));
  addLine(arcPoints(halfWidth - 1, -halfHeight + 1, 1, Math.PI / 2, Math.PI));
  addLine(arcPoints(halfWidth - 1, halfHeight - 1, 1, Math.PI, Math.PI * 1.5));
  addLine(arcPoints(-halfWidth + 1, halfHeight - 1, 1, Math.PI * 1.5, Math.PI * 2));

  scene.add(fieldLines);

  const spotMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const spotGeo = new THREE.CircleGeometry(0.2, 16);
  const leftPenaltySpot = new THREE.Mesh(spotGeo, spotMat);
  leftPenaltySpot.rotation.x = -Math.PI / 2;
  leftPenaltySpot.position.set(leftSpotX, 0.03, 0);
  scene.add(leftPenaltySpot);
  const rightPenaltySpot = leftPenaltySpot.clone();
  rightPenaltySpot.position.set(rightSpotX, 0.03, 0);
  scene.add(rightPenaltySpot);

  const centerSpot = new THREE.Mesh(spotGeo, spotMat);
  centerSpot.rotation.x = -Math.PI / 2;
  centerSpot.position.set(0, 0.03, 0);
  scene.add(centerSpot);

  // Start unified render loop
  startRenderLoop();

  // create initial player meshes for current players
  syncPlayerMeshes();
}

function syncPlayerMeshes() {
  if (!scene) return;
  // Remove existing
  playerMeshes.forEach((p) => {
    if (p.mesh) scene.remove(p.mesh);
  });
  playerMeshes = [];

  // Create meshes for players array
  const sphereGeo = new THREE.SphereGeometry(1.2, 16, 12);
  players.forEach((p) => {
    const mat = new THREE.MeshPhongMaterial({ color: p.color });
    const m = new THREE.Mesh(sphereGeo, mat);
    m.position.set(p.x - FIELD_W / 2, 1.2, p.y - FIELD_H / 2);
    scene.add(m);
    playerMeshes.push({ id: p.id, mesh: m });
    // ensure visual positions exist for smooth 2D drawing
    if (!playerVisuals[p.id]) playerVisuals[p.id] = { x: p.x, y: p.y };
  });
}

function updatePlayerMeshes() {
  players.forEach((p) => {
    const entry = playerMeshes.find((m) => m.id === p.id);
    if (entry && entry.mesh) {
      entry.mesh.position.set(p.x - FIELD_W / 2, 1.2, p.y - FIELD_H / 2);
    }
  });
}

function toFieldCoords(clientX, clientY) {
  const rect = canvas.getBoundingClientRect();
  const scaleX = FIELD_W / rect.width;
  const scaleY = FIELD_H / rect.height;
  const x = (clientX - rect.left) * scaleX;
  const y = (clientY - rect.top) * scaleY;
  return { x, y };
}

async function loadMatch() {
  try {
    const response = await fetch('/api/match');
    const data = await response.json();
    players = data.players || initialPlayers();
    // initialize visual positions for smooth animation
    players.forEach((p) => {
      playerVisuals[p.id] = { x: p.x, y: p.y };
    });
    updateStatus(`Partida carregada · ${players.length} jogadores`);
    if (!teamModal || teamModal.style.display === 'none') {
      // only draw/sync if modal is hidden (user already provided names)
      if (threeInitialized) syncPlayerMeshes();
      drawField();
    } else {
      updateStatus(`Partida carregada · ${players.length} jogadores (aguardando nomes)`);
    }
    if (clockText) clockText.textContent = `Última atualização: ${new Date(data.updatedAt).toLocaleTimeString('pt-BR')}`;
  } catch (error) {
    console.error(error);
    players = initialPlayers();
    updateStatus('Falha ao carregar a partida, usando estado local.');
  }
}

async function sendPlayerPosition(player) {
  try {
    const response = await fetch('/api/match/player-position', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: player.id, x: player.x, y: player.y }),
    });
    const data = await response.json();
    if (clockText) clockText.textContent = `Última atualização: ${new Date(data.updatedAt).toLocaleTimeString('pt-BR')}`;
  } catch (error) {
    console.error(error);
  }
}

// Pointer interactions: simple 2D mapping to field coords for dragging
let dragId = null;
canvas.addEventListener('pointerdown', (event) => {
  const coords = toFieldCoords(event.clientX, event.clientY);
  const hit = players.find((player) => {
    const dx = player.x - coords.x;
    const dy = player.y - coords.y;
    return Math.hypot(dx, dy) <= PLAYER_RADIUS * 2;
  });

  if (hit) {
    dragId = hit.id;
    selectedId = hit.id;
    setViewMode('2d');
    updateStatus(`Jogador ${hit.label} selecionado — visão 2D`);
  } else {
    dragId = null;
    selectedId = null;
  }
  draw2DOverlay();
});
canvas.addEventListener('pointermove', (event) => {
  if (!dragId) return;
  const coords = toFieldCoords(event.clientX, event.clientY);
  players = players.map((player) => {
    if (player.id !== dragId) return player;
    return {
      ...player,
      x: Math.max(0, Math.min(FIELD_W, coords.x)),
      y: Math.max(0, Math.min(FIELD_H, coords.y)),
    };
  });
  if (threeInitialized) updatePlayerMeshes();
  const movedPlayer = players.find((p) => p.id === dragId);
  if (movedPlayer) sendPlayerPosition(movedPlayer);
});
canvas.addEventListener('pointerup', () => { dragId = null; });
canvas.addEventListener('pointerleave', () => { dragId = null; });

resetBtn.addEventListener('click', async () => {
  players = initialPlayers();
  if (threeInitialized) syncPlayerMeshes();
  updateStatus('Posições resetadas.');
  await fetch('/api/match/player-position', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ reset: true }),
  });
});

// Modal show/hide helpers
function showModal() {
  if (teamModal) teamModal.style.display = 'flex';
  if (canvas) {
    canvas.style.pointerEvents = 'none';
    canvas.style.filter = 'blur(3px)';
  }
  if (teamNamesDiv) teamNamesDiv.style.display = 'none';
}
function hideModal() {
  if (teamModal) teamModal.style.display = 'none';
  if (canvas) {
    canvas.style.pointerEvents = '';
    canvas.style.filter = '';
  }
  if (teamNamesDiv) teamNamesDiv.style.display = '';
}

if (toggleViewBtn) {
  toggleViewBtn.addEventListener('click', () => {
    setViewMode(viewMode === '3d' ? '2d' : '3d');
  });
}

if (teamForm) {
  teamForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const a = (teamAInput && teamAInput.value.trim()) || (teamAInput && teamAInput.placeholder) || 'Time A';
    const b = (teamBInput && teamBInput.value.trim()) || (teamBInput && teamBInput.placeholder) || 'Time B';
    if (teamANameElem) teamANameElem.textContent = a;
    if (teamBNameElem) teamBNameElem.textContent = b;
    updateStatus(`Partida: ${a} vs ${b}`);
    hideModal();
    // Give browser a frame to layout canvas
    requestAnimationFrame(() => {
      drawField();
    });
  });
}

function boot() {
  players = initialPlayers();
  players.forEach((p) => {
    playerVisuals[p.id] = { x: p.x, y: p.y };
  });
  updateStatus('Aguardando nomes dos times...');
  loadMatch();
  startRenderLoop();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', boot);
} else {
  boot();
}

// Show modal initially (index.html already visible, but ensure styles)
showModal();
