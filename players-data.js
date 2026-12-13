// Shared loader for the campaign's player data.
// data/players.json in the repo is the shared record; edits made on the Players
// page are kept as a draft in this browser until someone commits a new players.json.
const DRAFT_KEY = "mc-campaign-players-draft";
async function loadPlayers() {
  const saved = await fetch("data/players.json", { cache: "no-cache" }).then(r => r.json());
  let draft = null;
  try { draft = JSON.parse(localStorage.getItem(DRAFT_KEY)); } catch {}
  return { saved, players: draft || structuredClone(saved), isDraft: !!draft };
}
function saveDraft(players) { localStorage.setItem(DRAFT_KEY, JSON.stringify(players)); }
function clearDraft() { localStorage.removeItem(DRAFT_KEY); }

// Linked cards: player side schemes that use set-aside cards, and those set-aside cards. Never drawn from packs.
const LINKED_CARDS = new Set([
  "63034", "63035", "63036", "63037",           // Double-Cross + Backstab, Misdirect, Sabotage (Justice, Elektra)
  "49020", "49033", "49034", "49035", "49036",  // New Recruits + Surge, Anole, Bling!, Indra (Leadership/Basic, Magneto)
  "43021", "43034", "43035", "43036", "43037",  // Specialized Training + 4 Specialist upgrades (Basic, X-23)
]);

// Hero points each player earns after beating a villain, by the game's score.
const SCORE_TABLE = [  // [lowest score, highest score, points]
  [-Infinity, -3, 1], [-2, 0, 2], [1, 3, 3], [4, 6, 4], [7, 9, 5],
  [10, 13, 6], [14, 16, 7], [17, 19, 8], [20, 22, 9], [23, Infinity, 10],
];
const pointsForScore = score => SCORE_TABLE.find(([lo, hi]) => score >= lo && score <= hi)[2];

// Game score parts from data/scores.csv: villain (single/multiplayer), modular sets, difficulty options.
async function loadScores() {
  const text = await fetch("data/scores.csv", { cache: "no-cache" }).then(r => r.text());
  return text.trim().split("\n").slice(1).map(line => {
    const [product, kind, name, single, multi] = line.split(",");
    return { product, kind, name, single: +single, multi: +multi };
  });
}

// Yellow "unsaved changes" banner shared by pages that edit players.json.
function draftBanner(state, onDiscard) {
  const el = document.getElementById("draft");
  el.hidden = !state.isDraft;
  document.getElementById("download").onclick = () => {
    const blob = new Blob([JSON.stringify(state.players, null, 1) + "\n"], { type: "application/json" });
    const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: "players.json" });
    a.click(); URL.revokeObjectURL(a.href);
  };
  document.getElementById("discard").onclick = () => {
    if (!confirm("Throw away the changes made in this browser and go back to the saved player data?")) return;
    clearDraft(); state.players = structuredClone(state.saved); state.isDraft = false; onDiscard();
  };
}
