// Shared game-score calculator (needs players-data.js for pointsForScore).
//
// A game record, as stored in players.json `beaten[n]`:
//   { date, mode: "multi" | "single", scenario: n, modulars: [name, ...], difficulty: { name: count } }
// Older records may only have { date, score }.

const _esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[c]);
const signed = n => (n > 0 ? "+" : "") + n;

function gameScore(rec, scores, scenarios) {
  if (!rec.mode) return { parts: [], total: rec.score ?? null, missing: [], legacy: true };
  const find = (kind, name) => scores.find(x => x.kind === kind && x.name === name);
  const parts = [], missing = [];
  const scen = scenarios.find(s => s.n === +rec.scenario);
  if (scen) {
    const v = find("villain", scen.name);
    v ? parts.push([scen.name, v[rec.mode]]) : missing.push(scen.name);
  }
  for (const m of rec.modulars || []) {
    const x = find("modular", m);
    x ? parts.push([m, x[rec.mode]]) : missing.push(m);
  }
  for (const [d, n] of Object.entries(rec.difficulty || {})) {
    const x = find("difficulty", d);
    if (x && n) parts.push([d.startsWith("Heroic") ? `Heroic ${n}` : d, x[rec.mode] * n]);
  }
  return { parts, total: parts.reduce((s, [, v]) => s + v, 0), missing };
}

function describeGame(rec) {
  if (!rec.mode) return "Sets not recorded";
  const diff = Object.entries(rec.difficulty || {}).filter(([, n]) => n)
    .map(([d, n]) => d.startsWith("Heroic") ? `Heroic ${n}` : d);
  return [rec.mode === "single" ? "Single player" : "Multiplayer",
    (rec.modulars || []).length ? rec.modulars.join(", ") : "no modular sets",
    diff.length ? diff.join(", ") : "Standard"].join(" · ");
}

// Renders a calculator into `el`. With opts.fixedScenario the scenario can't be changed.
// opts.onChange(rec, result) runs after every change. Returns { get, reset }.
function scoreCalc(el, scores, scenarios, opts = {}) {
  const blank = () => ({ mode: "multi", scenario: opts.fixedScenario ?? "", modulars: [], difficulty: {} });
  let rec = Object.assign(blank(), structuredClone(opts.initial || {}));
  if (!rec.mode) Object.assign(rec, blank());
  const villainScore = s => scores.find(x => x.kind === "villain" && x.name === s.name);
  const products = list => [...new Set(list.map(x => x.product))];
  const mods = scores.filter(x => x.kind === "modular");

  el.innerHTML = `
    <div class="pack-shop">
      <label class="field">Players <select data-c="mode"><option value="multi">Multiplayer</option><option value="single">Single player</option></select></label>
      ${opts.fixedScenario ? "" : `<label class="field">Scenario <select data-c="scenario"></select></label>`}
    </div>
    <div class="pack-shop">
      <label class="field">Modular sets <select data-c="mod">${products(mods).map(p => `<optgroup label="${_esc(p)}">${
        mods.filter(x => x.product === p).map(x => `<option value="${_esc(x.name)}">${_esc(x.name)} (${signed(x[rec.mode])})</option>`).join("")}</optgroup>`).join("")}</select></label>
      <button type="button" data-c="add">Add modular</button>
    </div>
    <div class="chips" data-c="chips"></div>
    <div class="diffs">${scores.filter(x => x.kind === "difficulty").map(x => x.name.startsWith("Heroic")
      ? `<label class="diff">Heroic level <input type="number" min="0" max="9" data-d="${_esc(x.name)}"> <span class="note">(${signed(x.multi)} each)</span></label>`
      : `<label class="diff"><input type="checkbox" data-d="${_esc(x.name)}"> ${_esc(x.name)} <span class="note">(${signed(x.multi)})</span></label>`).join("")}</div>
    <p class="breakdown" data-c="breakdown"></p>`;
  const $ = c => el.querySelector(`[data-c="${c}"]`);

  const fillScenarios = () => {
    const sel = $("scenario");
    if (!sel) return;
    sel.innerHTML = `<option value="">Choose a scenario</option>` + products(scenarios).map(p => `<optgroup label="${_esc(p)}">${
      scenarios.filter(s => s.product === p).map(s => { const v = villainScore(s);
        return `<option value="${s.n}">${_esc(s.name)} (${v ? signed(v[rec.mode]) : "no score"})</option>`; }).join("")}</optgroup>`).join("");
    sel.value = rec.scenario;
  };
  const sync = () => {
    $("mode").value = rec.mode;
    fillScenarios();
    el.querySelectorAll("[data-d]").forEach(i => {
      const n = rec.difficulty[i.dataset.d] || 0;
      i.type === "checkbox" ? i.checked = !!n : i.value = n;
    });
    update();
  };
  const update = () => {
    $("chips").innerHTML = rec.modulars.map((m, i) => { const x = mods.find(y => y.name === m);
      return `<span class="chip basic">${_esc(m)}${x ? ` (${signed(x[rec.mode])})` : ""} <button type="button" data-rm="${i}" aria-label="Remove ${_esc(m)}">×</button></span>`; }).join("");
    el.querySelectorAll("[data-rm]").forEach(b => b.onclick = () => { rec.modulars.splice(+b.dataset.rm, 1); update(); });
    const r = gameScore(rec, scores, scenarios);
    $("breakdown").innerHTML = (r.parts.length ? r.parts.map(([n, s]) => `${_esc(n)} <b>${signed(s)}</b>`).join(" · ") +
      ` = <b>score ${r.total}</b> → <b>${pointsForScore(r.total)} hero points each</b>` : "") +
      (r.missing.length ? ` <span class="warn">No score yet for ${_esc(r.missing.join(", "))}.</span>` : "");
    if (opts.onChange) opts.onChange(structuredClone(rec), r);
  };

  $("mode").onchange = e => { rec.mode = e.target.value; fillScenarios(); update(); };
  if ($("scenario")) $("scenario").onchange = e => { rec.scenario = e.target.value === "" ? "" : +e.target.value; update(); };
  $("add").onclick = () => { const m = $("mod").value; if (!rec.modulars.includes(m)) rec.modulars.push(m); update(); };
  el.querySelectorAll("[data-d]").forEach(i => i.oninput = i.onchange = () => {
    const n = i.type === "checkbox" ? (i.checked ? 1 : 0) : Math.max(0, Math.floor(+i.value || 0));
    if (n) rec.difficulty[i.dataset.d] = n; else delete rec.difficulty[i.dataset.d];
    update();
  });
  sync();
  return { get: () => structuredClone(rec), reset: () => { rec = blank(); sync(); } };
}
