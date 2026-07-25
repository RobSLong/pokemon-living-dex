import json

with open('living_dex_data.json', encoding='utf-8') as f:
    shiny_records = json.load(f)
with open('living_dex_regular_data.json', encoding='utf-8') as f:
    regular_records = json.load(f)

GENS = [
    (1, 'Gen 1 — Kanto', 1, 151),
    (2, 'Gen 2 — Johto', 152, 251),
    (3, 'Gen 3 — Hoenn', 252, 386),
    (4, 'Gen 4 — Sinnoh', 387, 493),
    (5, 'Gen 5 — Unova', 494, 649),
    (6, 'Gen 6 — Kalos', 650, 721),
    (7, 'Gen 7 — Alola', 722, 809),
    (8, 'Gen 8 — Galar', 810, 905),
    (9, 'Gen 9 — Paldea', 906, 1025),
]

shiny_json = json.dumps(shiny_records, ensure_ascii=False)
regular_json = json.dumps(regular_records, ensure_ascii=False)
gens_json = json.dumps([{'id': g, 'label': l, 'lo': lo, 'hi': hi} for g, l, lo, hi in GENS], ensure_ascii=False)

html = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Living Dex — Progress Viewer</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #0a0a0a;
    --bg-elevated: #121513;
    --bg-elevated-2: #171b19;
    --border: rgba(255,255,255,0.09);
    --border-strong: rgba(255,255,255,0.16);
    --text: #d4d4d4;
    --text-dim: #8a8f8c;
    --heading: #f0fdf4;
    --accent-1: #4ade80;
    --accent-2: #10b981;
    --danger: #f87171;
    --unavailable: #f59e0b;
    --neutral-bar: #52525b;
    --font-body: 'Manrope', "Segoe UI", sans-serif;
    --font-heading: 'Lora', Georgia, serif;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: var(--font-body);
    background: var(--bg);
    color: var(--text);
  }
  header {
    padding: 36px 32px 30px;
    border-bottom: 1px solid var(--border);
    background: radial-gradient(ellipse at top left, rgba(74,222,128,0.07), transparent 60%);
  }
  header h1 {
    margin: 0 0 8px 0;
    font-family: var(--font-heading);
    font-weight: 500;
    font-size: 34px;
    color: var(--heading);
  }
  header p { margin: 0; color: var(--text-dim); font-size: 14px; }

  .toggle {
    display: inline-flex;
    margin-top: 18px;
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 4px;
    gap: 4px;
  }
  .toggle button {
    border: none;
    background: transparent;
    color: var(--text-dim);
    font-family: var(--font-body);
    font-weight: 700;
    font-size: 13.5px;
    padding: 9px 20px;
    border-radius: 999px;
    cursor: pointer;
    transition: all 0.2s;
  }
  .toggle button.active {
    background: linear-gradient(to right, var(--accent-1), var(--accent-2));
    color: #0a0a0a;
  }
  .toggle button:not(.active):hover { color: var(--heading); }

  .container { max-width: 1300px; margin: 0 auto; padding: 28px 32px 60px; }

  .overview {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
    margin-bottom: 32px;
  }
  .stat-card {
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 20px;
    text-align: center;
  }
  .stat-card .num { font-family: var(--font-heading); font-size: 32px; font-weight: 600; color: var(--heading); }
  .stat-card .lbl { font-size: 12.5px; color: var(--text-dim); margin-top: 4px; letter-spacing: 0.02em; text-transform: uppercase; }
  .stat-card.caught .num { color: var(--accent-1); }
  .stat-card.missing .num { color: var(--danger); }
  .stat-card.unavailable .num { color: var(--unavailable); }

  h2.section-title {
    font-family: var(--font-heading);
    font-weight: 500;
    font-size: 21px;
    color: var(--heading);
    border-bottom: 2px solid var(--accent-2);
    padding-bottom: 8px;
    margin: 40px 0 18px;
    display: inline-block;
    cursor: pointer;
    user-select: none;
  }
  h2.section-title .collapse-arrow {
    display: inline-block;
    margin-left: 8px;
    font-size: 13px;
    color: var(--text-dim);
    transition: transform 0.2s;
  }
  h2.section-title.collapsed .collapse-arrow { transform: rotate(-90deg); }
  #genGrid.collapsed, #gameChartBody.collapsed, #boxViewerBody.collapsed, #fullDexBody.collapsed { display: none; }

  .gen-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
    gap: 18px;
  }
  .gen-card {
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 18px 18px;
  }
  .gen-card h3 {
    margin: 0 0 12px 0;
    font-family: var(--font-heading);
    font-weight: 600;
    font-size: 16px;
    color: var(--heading);
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }
  .gen-card h3 .range { font-family: var(--font-body); font-weight: 400; color: var(--text-dim); font-size: 12px; }
  .bar-row { display: flex; align-items: center; margin-bottom: 8px; font-size: 12.5px; }
  .bar-row .bar-label { width: 92px; flex-shrink: 0; color: var(--text-dim); white-space: nowrap; }
  .bar-track {
    flex: 1;
    background: rgba(255,255,255,0.06);
    border-radius: 4px;
    height: 20px;
    position: relative;
    overflow: hidden;
    margin-right: 8px;
  }
  .bar-fill { height: 100%; border-radius: 4px 0 0 4px; }
  .bar-fill.caught { background: linear-gradient(to right, var(--accent-1), var(--accent-2)); }
  .bar-fill.missing { background: var(--danger); }
  .bar-fill.unavailable { background: var(--unavailable); }
  .bar-fill.total { background: var(--neutral-bar); }
  .bar-text { width: 92px; flex-shrink: 0; text-align: right; color: var(--text); font-variant-numeric: tabular-nums; white-space: nowrap; }

  .controls {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 14px;
    align-items: center;
  }
  .controls input[type="text"], .controls select {
    padding: 9px 12px;
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    font-size: 14px;
    background: var(--bg-elevated);
    color: var(--text);
    font-family: var(--font-body);
  }
  .controls input[type="text"]::placeholder { color: var(--text-dim); }
  .controls input[type="text"] { flex: 1; min-width: 200px; }
  .controls .count { margin-left: auto; font-size: 13px; color: var(--text-dim); }

  table {
    width: 100%;
    border-collapse: collapse;
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    font-size: 13px;
  }
  thead th {
    background: var(--bg-elevated-2);
    color: var(--heading);
    font-family: var(--font-body);
    font-weight: 700;
    padding: 10px 8px;
    text-align: left;
    cursor: pointer;
    user-select: none;
    white-space: nowrap;
    position: sticky;
    top: 0;
    border-bottom: 1px solid var(--border-strong);
  }
  thead th:hover { color: var(--accent-1); }
  thead th .arrow { font-size: 10px; opacity: 0.7; margin-left: 3px; }
  tbody td {
    padding: 7px 8px;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
    color: var(--text);
  }
  tbody tr.caught { background: rgba(74,222,128,0.05); }
  tbody tr.missing { background: transparent; }
  tbody tr.unavailable { background: rgba(245,158,11,0.07); }
  tbody tr:hover { background: rgba(255,255,255,0.04); }
  td.name { font-weight: 700; color: var(--heading); }
  td.sprite-cell { padding: 2px 8px; width: 44px; }
  img.sprite {
    width: 36px; height: 36px; image-rendering: pixelated; display: block;
    cursor: zoom-in; transition: transform 0.12s ease;
  }
  img.sprite:hover { transform: scale(1.9); position: relative; z-index: 5; }
  .sprite-modal {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.78);
    align-items: center;
    justify-content: center;
    z-index: 1000;
    cursor: zoom-out;
  }
  .sprite-modal.open { display: flex; }
  .sprite-modal .modal-box {
    background: var(--bg-elevated);
    border: 1px solid var(--border-strong);
    border-radius: 14px;
    padding: 24px 28px;
    text-align: center;
    box-shadow: 0 20px 60px rgba(0,0,0,0.5);
  }
  .sprite-modal img {
    width: 220px;
    height: 220px;
    image-rendering: pixelated;
    display: block;
    margin: 0 auto 12px;
  }
  .sprite-modal .modal-name {
    font-family: var(--font-heading);
    color: var(--heading);
    font-size: 18px;
    font-weight: 700;
  }
  .sprite-modal .modal-hint {
    font-family: var(--font-body);
    color: var(--text-dim);
    font-size: 12px;
    margin-top: 4px;
  }
  td.code { font-variant-numeric: tabular-nums; color: var(--text); }
  td.dash { color: var(--text-dim); }
  .table-wrap { max-height: 640px; overflow: auto; border-radius: 10px; }
  .badge {
    display: inline-block;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 10px;
    font-weight: 700;
  }
  .badge.yes { background: rgba(74,222,128,0.15); color: var(--accent-1); }
  .badge.no { background: rgba(248,113,113,0.15); color: var(--danger); }
  .badge.unavail { background: rgba(245,158,11,0.15); color: var(--unavailable); }
  footer { text-align: center; color: var(--text-dim); font-size: 12px; padding: 24px; }

  ::-webkit-scrollbar { width: 10px; height: 10px; }
  ::-webkit-scrollbar-track { background: var(--bg-elevated); }
  ::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 6px; }

  .box-viewer { margin-bottom: 8px; }
  .box-minimap-wrap { margin-bottom: 14px; }
  .box-minimap-label { font-size: 12px; color: var(--text-dim); margin-bottom: 6px; }
  .box-minimap {
    display: flex; gap: 2px; height: 40px; align-items: flex-end;
    background: var(--bg-elevated); border: 1px solid var(--border); border-radius: 8px; padding: 6px;
  }
  .box-mini-bar { flex: 1; min-width: 2px; border-radius: 2px 2px 0 0; cursor: pointer; background: var(--neutral-bar); }
  .box-mini-bar.partial { background: var(--unavailable); opacity: 0.55; }
  .box-mini-bar.full { background: linear-gradient(to top, var(--accent-2), var(--accent-1)); }
  .box-mini-bar.active { outline: 2px solid var(--heading); outline-offset: 1px; }
  .box-gen-pills { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
  .box-gen-pills button {
    font-family: var(--font-body); font-size: 12px; font-weight: 700; color: var(--text-dim);
    background: var(--bg-elevated); border: 1px solid var(--border-strong); border-radius: 999px;
    padding: 5px 12px; cursor: pointer;
  }
  .box-gen-pills button:hover { color: var(--accent-1); border-color: var(--accent-1); }
  .box-nav { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; flex-wrap: wrap; gap: 10px; }
  .box-nav button {
    width: 32px; height: 32px; border-radius: 8px; border: 1px solid var(--border-strong);
    background: var(--bg-elevated); color: var(--text); cursor: pointer; font-size: 14px; font-family: var(--font-body);
  }
  .box-nav button:hover { color: var(--accent-1); border-color: var(--accent-1); }
  .box-nav-label { font-size: 13px; color: var(--text-dim); display: flex; align-items: center; gap: 8px; }
  .box-nav-sep { color: var(--border-strong); }
  .box-nav-label input[type="number"] {
    width: 56px; padding: 5px 6px; border: 1px solid var(--border-strong); border-radius: 6px;
    background: var(--bg-elevated); color: var(--text); font-family: var(--font-body); font-size: 13px; text-align: center;
  }
  .box-detail-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
  .box-card { background: var(--bg-elevated); border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px 14px; }
  .box-card-header { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }
  .box-card-title { font-family: var(--font-heading); font-weight: 600; font-size: 14px; color: var(--heading); }
  .box-card-count { font-size: 11.5px; color: var(--text-dim); }
  .box-card-grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 5px; }
  .box-slot {
    aspect-ratio: 1; border-radius: 4px; display: flex; align-items: center; justify-content: center;
    position: relative; background: rgba(255,255,255,0.04); border: 1px solid var(--border);
  }
  .box-slot.caught { background: rgba(74,222,128,0.12); border-color: rgba(74,222,128,0.3); }
  .box-slot.missing { background: rgba(82,82,91,0.35); border-color: rgba(82,82,91,0.6); }
  .box-slot.unavailable { background: rgba(245,158,11,0.15); border-color: rgba(245,158,11,0.4); }
  .box-slot.empty { background: transparent; border: 1px dashed var(--border); opacity: 0.4; }
  .box-slot img.sprite { width: 26px; height: 26px; }
  .box-slot-mark { font-size: 13px; color: var(--text-dim); font-weight: 700; }
  .box-slot.unavailable .box-slot-mark { color: var(--unavailable); }
  .box-slot-overlay {
    position: absolute; top: 1px; right: 1px; width: 7px; height: 7px; border-radius: 50%;
    background: var(--unavailable);
  }
  @media (max-width: 900px) {
    .box-detail-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }

  .game-legend { display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 18px; }
  .game-legend-item { display: flex; align-items: center; gap: 6px; font-size: 12.5px; color: var(--text-dim); }
  .game-swatch { width: 10px; height: 10px; border-radius: 3px; display: inline-block; flex-shrink: 0; }
  .game-legend-count { color: var(--text); font-variant-numeric: tabular-nums; }
  .game-gen-list { display: flex; flex-direction: column; gap: 10px; background: var(--bg-elevated); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }
  .game-gen-row { display: flex; align-items: center; gap: 12px; font-size: 12.5px; }
  .game-gen-label { width: 170px; flex-shrink: 0; color: var(--text-dim); white-space: nowrap; }
  .stacked-bar { flex: 1; height: 20px; border-radius: 4px; background: rgba(255,255,255,0.06); display: flex; overflow: hidden; }
  .stacked-seg { height: 100%; }
  .stacked-seg.not-caught { background: repeating-linear-gradient(135deg, rgba(255,255,255,0.10) 0px, rgba(255,255,255,0.10) 5px, rgba(255,255,255,0.03) 5px, rgba(255,255,255,0.03) 10px); }
  .stacked-seg-empty { width: 100%; }
  .game-swatch.not-caught { background: repeating-linear-gradient(135deg, rgba(255,255,255,0.22) 0px, rgba(255,255,255,0.22) 3px, rgba(255,255,255,0.06) 3px, rgba(255,255,255,0.06) 6px); }
  .game-gen-count { width: 110px; flex-shrink: 0; text-align: right; color: var(--text); font-variant-numeric: tabular-nums; white-space: nowrap; }
  @media (max-width: 700px) {
    .game-gen-label { width: 110px; font-size: 11.5px; }
    .game-gen-count { width: 80px; font-size: 11.5px; }
  }
</style>
</head>
<body>

<header>
  <h1 id="pageTitle">Living Dex — Progress Viewer</h1>
  <p id="pageSubtitle"></p>
  <div class="toggle">
    <button id="btnShiny" class="active">Shiny Living Dex</button>
    <button id="btnRegular">Living Dex</button>
  </div>
</header>

<div class="container">

  <div class="overview" id="overview"></div>

  <h2 class="section-title" data-collapse-target="genGrid">Progress by Generation<span class="collapse-arrow">&#9662;</span></h2>
  <div class="gen-grid" id="genGrid"></div>

  <h2 class="section-title" data-collapse-target="gameChartBody">Catches by Game<span class="collapse-arrow">&#9662;</span></h2>
  <div id="gameChartBody"></div>

  <h2 class="section-title" data-collapse-target="boxViewerBody">Box Viewer<span class="collapse-arrow">&#9662;</span></h2>
  <div class="box-viewer" id="boxViewerBody">
    <div class="box-minimap-wrap">
      <div class="box-minimap-label">All boxes — click a bar to jump</div>
      <div class="box-minimap" id="boxMinimap"></div>
    </div>
    <div class="box-gen-pills" id="boxGenPills"></div>
    <div class="box-nav">
      <button id="boxPrevBtn" aria-label="Previous boxes">&larr;</button>
      <div class="box-nav-label">
        <span id="boxNavLabel"></span>
        <span class="box-nav-sep">·</span>
        <span>jump to</span>
        <input type="number" id="boxJumpInput" min="1" value="1">
      </div>
      <button id="boxNextBtn" aria-label="Next boxes">&rarr;</button>
    </div>
    <div class="box-detail-grid" id="boxDetailGrid"></div>
  </div>

  <h2 class="section-title" data-collapse-target="fullDexBody">Full Living Dex<span class="collapse-arrow">&#9662;</span></h2>
  <div id="fullDexBody">
  <div class="controls">
    <input type="text" id="searchBox" placeholder="Search by Pokémon name or dex #...">
    <select id="genFilter"><option value="all">All Generations</option></select>
    <select id="statusFilter">
      <option value="all">All (Caught + Missing + Unavailable)</option>
      <option value="caught">Caught only</option>
      <option value="missing">Missing only</option>
      <option value="unavailable">Unavailable only</option>
    </select>
    <select id="gameFilter">
      <option value="all">All Games</option>
      <option value="lgpe">LGPE (Let's Go Kanto)</option>
      <option value="swsh">SwSh (Galar/IoA/Crown Tundra)</option>
      <option value="bdsp">BDSP (Sinnoh)</option>
      <option value="pla">LArceus (Hisui)</option>
      <option value="sv">SV (Paldea/Teal Mask/Indigo Disk)</option>
      <option value="lza">LZA (Legends Z-A)</option>
    </select>
    <span class="count" id="rowCount"></span>
  </div>
  <div class="table-wrap">
    <table id="dexTable">
      <thead>
        <tr>
          <th data-key="box">Box</th>
          <th data-key="pos">Pos</th>
          <th data-key="dex">Dex #</th>
          <th data-key="gen">Gen</th>
          <th>Sprite</th>
          <th data-key="name">Pokémon</th>
          <th data-key="form">Form</th>
          <th data-key="gender">Gender</th>
          <th data-key="caughtIn">Caught In</th>
          <th data-key="lgpe">LGPE</th>
          <th data-key="swsh">SwSh</th>
          <th data-key="bdsp">BDSP</th>
          <th data-key="pla">LArceus</th>
          <th data-key="sv">SV</th>
          <th data-key="lza">LZA</th>
        </tr>
      </thead>
      <tbody id="dexBody"></tbody>
    </table>
  </div>
  </div>

  <footer>Static snapshot — regenerate this page any time from an updated spreadsheet export.</footer>
</div>

<div class="sprite-modal" id="spriteModal">
  <div class="modal-box">
    <img id="spriteModalImg" src="" alt="">
    <div class="modal-name" id="spriteModalName"></div>
    <div class="modal-hint">Click anywhere to close</div>
  </div>
</div>

<script>
const SHINY = ''' + shiny_json + r''';
const REGULAR = ''' + regular_json + r''';
const GENS = ''' + gens_json + r''';

let activeDataset = 'shiny';

function currentRecords() { return activeDataset === 'shiny' ? SHINY : REGULAR; }

function fmt(n) { return n.toLocaleString(); }
function pct(a, b) { return b === 0 ? 0 : Math.round((a / b) * 1000) / 10; }

function renderHeader() {
  const isShiny = activeDataset === 'shiny';
  document.getElementById('pageTitle').textContent = isShiny ? 'Living Dex — Shiny Progress' : 'Living Dex — Progress';
  const total = currentRecords().length;
  document.getElementById('pageSubtitle').textContent =
    `Generated from ${isShiny ? 'Shiny Living Dex' : 'Living Dex'} · ${total} tracked entries across 9 generations`;
  document.getElementById('btnShiny').classList.toggle('active', isShiny);
  document.getElementById('btnRegular').classList.toggle('active', !isShiny);
}

function renderOverview() {
  const records = currentRecords();
  const total = records.length;
  const caught = records.filter(r => r.status === 'caught').length;
  const missing = records.filter(r => r.status === 'missing').length;
  const unavailable = records.filter(r => r.status === 'unavailable').length;
  const p = pct(caught, total);
  const el = document.getElementById('overview');
  el.innerHTML = `
    <div class="stat-card"><div class="num">${fmt(total)}</div><div class="lbl">Total Slots</div></div>
    <div class="stat-card caught"><div class="num">${fmt(caught)}</div><div class="lbl">Caught</div></div>
    <div class="stat-card missing"><div class="num">${fmt(missing)}</div><div class="lbl">Missing</div></div>
    <div class="stat-card unavailable"><div class="num">${fmt(unavailable)}</div><div class="lbl">Unavailable</div></div>
    <div class="stat-card"><div class="num">${p}%</div><div class="lbl">Overall Complete</div></div>
  `;
}

function renderGenGrid() {
  const records = currentRecords();
  const grid = document.getElementById('genGrid');
  grid.innerHTML = GENS.map(g => {
    const rows = records.filter(r => r.gen === g.id);
    const total = rows.length;
    const caught = rows.filter(r => r.status === 'caught').length;
    const missing = rows.filter(r => r.status === 'missing').length;
    const unavailable = rows.filter(r => r.status === 'unavailable').length;
    const caughtPct = pct(caught, total);
    const missingPct = pct(missing, total);
    const unavailablePct = pct(unavailable, total);
    return `
      <div class="gen-card">
        <h3>${g.label} <span class="range">#${g.lo}–${g.hi}</span></h3>
        <div class="bar-row">
          <div class="bar-label">Caught</div>
          <div class="bar-track"><div class="bar-fill caught" style="width:${caughtPct}%"></div></div>
          <div class="bar-text">${fmt(caught)} (${caughtPct}%)</div>
        </div>
        <div class="bar-row">
          <div class="bar-label">Missing</div>
          <div class="bar-track"><div class="bar-fill missing" style="width:${missingPct}%"></div></div>
          <div class="bar-text">${fmt(missing)} (${missingPct}%)</div>
        </div>
        ${unavailable > 0 ? `
        <div class="bar-row">
          <div class="bar-label">Unavailable</div>
          <div class="bar-track"><div class="bar-fill unavailable" style="width:${unavailablePct}%"></div></div>
          <div class="bar-text">${fmt(unavailable)} (${unavailablePct}%)</div>
        </div>` : ''}
        <div class="bar-row">
          <div class="bar-label">Total</div>
          <div class="bar-track"><div class="bar-fill total" style="width:100%"></div></div>
          <div class="bar-text">${fmt(total)} (100%)</div>
        </div>
      </div>
    `;
  }).join('');
}

const GAME_META = [
  { id: 'lgpe', label: 'LGPE', color: '#fb923c' },
  { id: 'swsh', label: 'SwSh', color: '#60a5fa' },
  { id: 'bdsp', label: 'BDSP', color: '#c084fc' },
  { id: 'pla', label: 'LArceus', color: '#34d399' },
  { id: 'sv', label: 'SV', color: '#f472b6' },
  { id: 'lza', label: 'LZA', color: '#facc15' },
];

function gameGroupFromCaughtIn(caughtIn) {
  if (!caughtIn) return null;
  const c = String(caughtIn).toLowerCase();
  if (c.includes('pikachu') || c.includes('eevee')) return 'lgpe';
  if (c.includes('sword') || c.includes('shield')) return 'swsh';
  if (c.includes('brilliant diamond') || c.includes('shining pearl')) return 'bdsp';
  if (c.includes('arceus')) return 'pla';
  if (c.includes('scarlet') || c.includes('violet')) return 'sv';
  if (c.includes('legends z') || c.includes('mega dimension')) return 'lza';
  return null;
}

function renderGameChart() {
  const records = currentRecords();
  const caughtRecords = records.filter(r => r.status === 'caught');

  const overallCounts = {};
  GAME_META.forEach(g => { overallCounts[g.id] = 0; });
  let overallUnrecognized = 0;
  caughtRecords.forEach(r => {
    const g = gameGroupFromCaughtIn(r.caughtIn);
    if (g) overallCounts[g]++;
    else overallUnrecognized++;
  });
  const overallNotCaught = records.length - caughtRecords.length;

  const legendHtml = GAME_META.map(g => `
    <div class="game-legend-item">
      <span class="game-swatch" style="background:${g.color}"></span>
      <span class="game-legend-label">${g.label}</span>
      <span class="game-legend-count">${fmt(overallCounts[g.id])}</span>
    </div>
  `).join('') + (overallUnrecognized > 0 ? `
    <div class="game-legend-item">
      <span class="game-swatch" style="background:var(--neutral-bar)"></span>
      <span class="game-legend-label">Other/Unrecognized</span>
      <span class="game-legend-count">${fmt(overallUnrecognized)}</span>
    </div>` : '') + `
    <div class="game-legend-item">
      <span class="game-swatch not-caught"></span>
      <span class="game-legend-label">Not Caught Yet</span>
      <span class="game-legend-count">${fmt(overallNotCaught)}</span>
    </div>`;

  const rowsHtml = GENS.map(gen => {
    const genRecords = records.filter(r => r.gen === gen.id);
    const total = genRecords.length;
    const caught = genRecords.filter(r => r.status === 'caught');
    const caughtTotal = caught.length;
    const notCaught = total - caughtTotal;
    const counts = {};
    GAME_META.forEach(g => { counts[g.id] = 0; });
    let unaccounted = 0;
    caught.forEach(r => {
      const g = gameGroupFromCaughtIn(r.caughtIn);
      if (g) counts[g]++;
      else unaccounted++;
    });

    let segHtml = '';
    if (total > 0) {
      GAME_META.forEach(g => {
        const c = counts[g.id];
        if (c > 0) {
          const w = (c / total) * 100;
          segHtml += `<div class="stacked-seg" style="width:${w}%;background:${g.color}" title="${g.label}: ${fmt(c)} (${pct(c, total)}%)"></div>`;
        }
      });
      if (unaccounted > 0) {
        const w = (unaccounted / total) * 100;
        segHtml += `<div class="stacked-seg" style="width:${w}%;background:var(--neutral-bar)" title="Other/Unrecognized: ${fmt(unaccounted)} (${pct(unaccounted, total)}%)"></div>`;
      }
      if (notCaught > 0) {
        const w = (notCaught / total) * 100;
        segHtml += `<div class="stacked-seg not-caught" style="width:${w}%" title="Not Caught Yet: ${fmt(notCaught)} (${pct(notCaught, total)}%)"></div>`;
      }
    }

    return `
      <div class="game-gen-row">
        <div class="game-gen-label">${gen.label}</div>
        <div class="stacked-bar">${segHtml || '<div class="stacked-seg-empty"></div>'}</div>
        <div class="game-gen-count">${fmt(caughtTotal)} / ${fmt(total)} caught</div>
      </div>
    `;
  }).join('');

  const el = document.getElementById('gameChartBody');
  el.innerHTML = `
    <div class="game-legend">${legendHtml}</div>
    <div class="game-gen-list">${rowsHtml}</div>
  `;
}

const BOXES_PER_PAGE = 6;
let boxPageStart = 1;

function buildBoxIndex(records) {
  const byBoxPos = {};
  const maxPosByBox = {};
  const minBoxOfGen = {};
  let maxBox = 0;
  for (const r of records) {
    const key = r.box + '_' + r.pos;
    (byBoxPos[key] = byBoxPos[key] || []).push(r);
    if (!maxPosByBox[r.box] || r.pos > maxPosByBox[r.box]) maxPosByBox[r.box] = r.pos;
    if (minBoxOfGen[r.gen] === undefined || r.box < minBoxOfGen[r.gen]) minBoxOfGen[r.gen] = r.box;
    if (r.box > maxBox) maxBox = r.box;
  }
  return { byBoxPos, maxPosByBox, minBoxOfGen, maxBox };
}

function slotPrimaryAndOverlay(entries) {
  if (!entries || entries.length === 0) return { primary: null, overlay: [] };
  if (entries.length === 1) return { primary: entries[0], overlay: [] };
  const nonUnavail = entries.filter(e => e.status !== 'unavailable');
  const primary = nonUnavail.length ? nonUnavail[0] : entries[0];
  const overlay = entries.filter(e => e !== primary);
  return { primary, overlay };
}

function boxSlotHTML(entries) {
  if (!entries || entries.length === 0) {
    return '<div class="box-slot empty"></div>';
  }
  const { primary, overlay } = slotPrimaryAndOverlay(entries);
  const cls = 'box-slot ' + primary.status;
  const inner = `<img class="sprite" src="${primary.img}" alt="${primary.name}" data-name="${primary.name}${primary.form ? ' (' + primary.form + ')' : ''}" loading="lazy" onerror="this.outerHTML='<span class=&quot;box-slot-mark&quot;>&times;</span>'">`;
  const overlayMark = overlay.length
    ? `<span class="box-slot-overlay" title="also here: ${overlay.map(o => o.name).join(', ')}"></span>`
    : '';
  const title = '#' + primary.dex + ' ' + primary.name + (primary.form ? ' (' + primary.form + ')' : '') +
    (overlay.length ? ' + ' + overlay.map(o => o.name).join(', ') : '');
  return `<div class="${cls}" title="${title}">${inner}${overlayMark}</div>`;
}

function renderBoxCard(boxNum, byBoxPos, maxPosByBox) {
  const maxPos = maxPosByBox[boxNum] || 0;
  let caught = 0, total = 0;
  let cellsHtml = '';
  for (let p = 1; p <= 30; p++) {
    if (p <= maxPos) {
      const entries = byBoxPos[boxNum + '_' + p] || [];
      if (entries.length) {
        total++;
        const { primary } = slotPrimaryAndOverlay(entries);
        if (primary.status === 'caught') caught++;
      }
      cellsHtml += boxSlotHTML(entries);
    } else {
      cellsHtml += '<div class="box-slot empty"></div>';
    }
  }
  return `
    <div class="box-card">
      <div class="box-card-header">
        <span class="box-card-title">Box ${boxNum}</span>
        <span class="box-card-count">${caught}/${total}</span>
      </div>
      <div class="box-card-grid">${cellsHtml}</div>
    </div>
  `;
}

function renderBoxView() {
  const records = currentRecords();
  const { byBoxPos, maxPosByBox, maxBox } = buildBoxIndex(records);

  if (!maxBox) return;
  if (boxPageStart < 1) boxPageStart = 1;
  if (boxPageStart > maxBox) boxPageStart = maxBox;

  const minimap = document.getElementById('boxMinimap');
  let mmHtml = '';
  for (let b = 1; b <= maxBox; b++) {
    const maxPos = maxPosByBox[b] || 0;
    let caught = 0, total = 0;
    for (let p = 1; p <= maxPos; p++) {
      const entries = byBoxPos[b + '_' + p] || [];
      if (entries.length) {
        total++;
        const { primary } = slotPrimaryAndOverlay(entries);
        if (primary.status === 'caught') caught++;
      }
    }
    const pct = total ? caught / total : 0;
    const heightPct = Math.max(Math.round(pct * 100), 4);
    const isActive = (b >= boxPageStart && b < boxPageStart + BOXES_PER_PAGE);
    const fillClass = pct >= 0.9 ? 'full' : (pct > 0 ? 'partial' : '');
    mmHtml += `<div class="box-mini-bar ${fillClass}${isActive ? ' active' : ''}" style="height:${heightPct}%" data-box="${b}" title="Box ${b}: ${caught}/${total} caught"></div>`;
  }
  minimap.innerHTML = mmHtml;

  const endBox = Math.min(boxPageStart + BOXES_PER_PAGE - 1, maxBox);
  document.getElementById('boxNavLabel').textContent = `Boxes ${boxPageStart}–${endBox} of ${maxBox}`;
  const jumpInput = document.getElementById('boxJumpInput');
  jumpInput.value = boxPageStart;
  jumpInput.max = maxBox;

  const grid = document.getElementById('boxDetailGrid');
  let gridHtml = '';
  for (let b = boxPageStart; b <= endBox; b++) {
    gridHtml += renderBoxCard(b, byBoxPos, maxPosByBox);
  }
  grid.innerHTML = gridHtml;
}

function populateBoxGenPills() {
  const wrap = document.getElementById('boxGenPills');
  wrap.innerHTML = GENS.map(g => `<button type="button" data-gen="${g.id}">Gen ${g.id}</button>`).join('');
}

let sortKey = 'dex';
let sortDir = 1;

function cellHTML(val) {
  if (val === '—' || val === '' || val === undefined) return '<td class="dash">—</td>';
  return `<td class="code">${val}</td>`;
}

function renderTable() {
  const records = currentRecords();
  const search = document.getElementById('searchBox').value.trim().toLowerCase();
  const genVal = document.getElementById('genFilter').value;
  const statusVal = document.getElementById('statusFilter').value;
  const gameVal = document.getElementById('gameFilter').value;

  let rows = records.filter(r => {
    if (search) {
      const hay = (r.name + ' ' + r.dex).toLowerCase();
      if (!hay.includes(search)) return false;
    }
    if (genVal !== 'all' && String(r.gen) !== genVal) return false;
    if (statusVal === 'caught' && r.status !== 'caught') return false;
    if (statusVal === 'missing' && r.status !== 'missing') return false;
    if (statusVal === 'unavailable' && r.status !== 'unavailable') return false;
    if (gameVal !== 'all') {
      const gv = r[gameVal];
      if (!gv || gv === '—') return false;
    }
    return true;
  });

  rows = rows.slice().sort((a, b) => {
    let av = a[sortKey], bv = b[sortKey];
    if (typeof av === 'string') av = av.toLowerCase();
    if (typeof bv === 'string') bv = bv.toLowerCase();
    if (av < bv) return -1 * sortDir;
    if (av > bv) return 1 * sortDir;
    return 0;
  });

  document.getElementById('rowCount').textContent = `${rows.length.toLocaleString()} of ${records.length.toLocaleString()} entries`;

  const body = document.getElementById('dexBody');
  function statusBadge(r) {
    if (r.status === 'caught') return `<span class="badge yes">${r.caughtIn}</span>`;
    if (r.status === 'unavailable') return `<span class="badge unavail">Unavailable</span>`;
    return `<span class="badge no">Missing</span>`;
  }

  body.innerHTML = rows.map(r => `
    <tr class="${r.status}">
      <td>${r.box}</td>
      <td>${r.pos}</td>
      <td>${r.dex}</td>
      <td>${r.gen}</td>
      <td class="sprite-cell"><img class="sprite" src="${r.img}" alt="${r.name}" data-name="${r.name}${r.form ? ' (' + r.form + ')' : ''}" loading="lazy" onerror="this.style.visibility='hidden'"></td>
      <td class="name">${r.name}</td>
      <td>${r.form || ''}</td>
      <td>${r.gender || ''}</td>
      <td>${statusBadge(r)}</td>
      ${cellHTML(r.lgpe)}
      ${cellHTML(r.swsh)}
      ${cellHTML(r.bdsp)}
      ${cellHTML(r.pla)}
      ${cellHTML(r.sv)}
      ${cellHTML(r.lza)}
    </tr>
  `).join('');

  document.querySelectorAll('#dexTable thead th').forEach(th => {
    const existing = th.querySelector('.arrow');
    if (existing) existing.remove();
    if (th.dataset.key === sortKey) {
      th.insertAdjacentHTML('beforeend', `<span class="arrow">${sortDir === 1 ? '▲' : '▼'}</span>`);
    }
  });
}

function renderAll() {
  renderHeader();
  renderOverview();
  renderGenGrid();
  renderGameChart();
  renderBoxView();
  renderTable();
}

function populateGenFilter() {
  const sel = document.getElementById('genFilter');
  GENS.forEach(g => {
    const opt = document.createElement('option');
    opt.value = g.id;
    opt.textContent = g.label;
    sel.appendChild(opt);
  });
}

document.querySelectorAll('#dexTable thead th').forEach(th => {
  th.addEventListener('click', () => {
    const key = th.dataset.key;
    if (sortKey === key) { sortDir *= -1; } else { sortKey = key; sortDir = 1; }
    renderTable();
  });
});

document.getElementById('searchBox').addEventListener('input', renderTable);
document.getElementById('genFilter').addEventListener('change', renderTable);
document.getElementById('statusFilter').addEventListener('change', renderTable);
document.getElementById('gameFilter').addEventListener('change', renderTable);

document.getElementById('boxMinimap').addEventListener('click', (e) => {
  const bar = e.target.closest('.box-mini-bar');
  if (!bar) return;
  const box = parseInt(bar.dataset.box, 10);
  const { maxBox } = buildBoxIndex(currentRecords());
  boxPageStart = Math.min(box, Math.max(1, maxBox - BOXES_PER_PAGE + 1));
  renderBoxView();
});

document.getElementById('boxGenPills').addEventListener('click', (e) => {
  const btn = e.target.closest('button');
  if (!btn) return;
  const gen = parseInt(btn.dataset.gen, 10);
  const { minBoxOfGen, maxBox } = buildBoxIndex(currentRecords());
  const target = minBoxOfGen[gen] || 1;
  boxPageStart = Math.min(target, Math.max(1, maxBox - BOXES_PER_PAGE + 1));
  renderBoxView();
});

document.getElementById('boxPrevBtn').addEventListener('click', () => {
  boxPageStart -= BOXES_PER_PAGE;
  if (boxPageStart < 1) boxPageStart = 1;
  renderBoxView();
});
document.getElementById('boxNextBtn').addEventListener('click', () => {
  const { maxBox } = buildBoxIndex(currentRecords());
  boxPageStart += BOXES_PER_PAGE;
  if (boxPageStart > maxBox) boxPageStart = Math.max(1, maxBox - BOXES_PER_PAGE + 1);
  renderBoxView();
});
document.getElementById('boxJumpInput').addEventListener('change', (e) => {
  let v = parseInt(e.target.value, 10);
  if (isNaN(v) || v < 1) v = 1;
  boxPageStart = v;
  renderBoxView();
});

document.getElementById('boxDetailGrid').addEventListener('click', (e) => {
  const img = e.target.closest('img.sprite');
  if (!img) return;
  openSpriteModal(img.src, img.dataset.name || img.alt);
});

const spriteModal = document.getElementById('spriteModal');
const spriteModalImg = document.getElementById('spriteModalImg');
const spriteModalName = document.getElementById('spriteModalName');

function openSpriteModal(src, name) {
  spriteModalImg.src = src;
  spriteModalImg.alt = name;
  spriteModalName.textContent = name;
  spriteModal.classList.add('open');
}
function closeSpriteModal() {
  spriteModal.classList.remove('open');
}

document.getElementById('dexBody').addEventListener('click', (e) => {
  const img = e.target.closest('img.sprite');
  if (!img) return;
  openSpriteModal(img.src, img.dataset.name || img.alt);
});
spriteModal.addEventListener('click', closeSpriteModal);
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeSpriteModal();
});

document.getElementById('btnShiny').addEventListener('click', () => {
  if (activeDataset === 'shiny') return;
  activeDataset = 'shiny';
  renderAll();
});
document.getElementById('btnRegular').addEventListener('click', () => {
  if (activeDataset === 'regular') return;
  activeDataset = 'regular';
  renderAll();
});

document.querySelectorAll('.section-title[data-collapse-target]').forEach(h => {
  h.addEventListener('click', () => {
    const target = document.getElementById(h.dataset.collapseTarget);
    if (!target) return;
    const collapsed = target.classList.toggle('collapsed');
    h.classList.toggle('collapsed', collapsed);
  });
});

populateGenFilter();
populateBoxGenPills();
renderAll();
</script>
</body>
</html>
'''

with open('living_dex_viewer.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('written, size:', len(html))
