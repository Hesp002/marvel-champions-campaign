// Shared loader for the campaign's player data.
// data/players.json in the repo is the shared record; edits made on the Players
// page are kept as a draft in this browser until someone commits a new players.json.
const DRAFT_KEY = "mc-campaign-players-draft";
// Today's date as YYYY-MM-DD in the browser's own time zone (toISOString would give UTC, a day ahead in the evening).
const localDate = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };
async function loadPlayers() {
  const saved = await fetch("data/players.json", { cache: "no-cache" }).then(r => r.json());
  let draft = null;
  try { draft = JSON.parse(localStorage.getItem(DRAFT_KEY)); } catch {}
  return { saved, players: draft || structuredClone(saved), isDraft: !!draft };
}
function saveDraft(players) { localStorage.setItem(DRAFT_KEY, JSON.stringify(players)); }
function clearDraft() { localStorage.removeItem(DRAFT_KEY); }

// Limited (rules 2.0): Energy, Genius and Strength. Max 3 Limited cards per deck in any mix
// (3 Strength, or 1 of each...), so each one's own deck limit is 3, not the printed 1.
const LIMITED_CARDS = new Set(["01088", "01089", "01090"]);
// "Max 2 per deck" (The Power of Aggression) is a deck limit. "Max 1 per player" (Combat Training,
// Avengers Mansion...) only limits copies in play, so it doesn't change the deck limit.
const textLimit = c => { const m = /Max (\d+) per deck/.exec(c.text || ""); return m ? +m[1] : Infinity; };
const deckLimit = c => LIMITED_CARDS.has(c.code) ? 3 : Math.min(c.limit ?? 3, textLimit(c));

// Linked cards carry the Linked keyword ("Linked (Captain America upgrade)."): they are set aside
// and fetched by the card they name. Never drawn from packs; the card that fetches them still is.
const isLinked = c => /^Linked \(/.test(c.text || "");

// Hero points each player earns after beating a villain, by the game's score.
const SCORE_TABLE = [  // [lowest score, highest score, points]
  [-Infinity, -3, 1], [-2, 0, 2], [1, 3, 3], [4, 6, 4], [7, 9, 5],
  [10, 13, 6], [14, 16, 7], [17, 19, 8], [20, 22, 9], [23, Infinity, 10],
];
const pointsForScore = score => SCORE_TABLE.find(([lo, hi]) => score >= lo && score <= hi)[2];

// Campaign boxes: beating every scenario in one gives each player BOX_BONUS extra hero points, once.
// Names match the product names in data/scenarios.json ("Core Set 2.0" counts once its scenarios are listed).
const BOX_BONUS = 5;
const CAMPAIGN_BOXES = ["Core Set", "The Rise of Red Skull", "The Galaxy's Most Wanted", "The Mad Titan's Shadow",
  "Sinister Motives", "Mutant Genesis", "NeXt Evolution", "Age of Apocalypse", "Agents of S.H.I.E.L.D.",
  "Civil War", "Fear No Evil", "Core Set 2.0"];
function boxProgress(data, list) {  // [{box, beaten, total, awarded}] for boxes that have scenarios listed
  const beaten = data.beaten || {}, awards = data.awards || [];
  return CAMPAIGN_BOXES.map(box => {
    const rows = list.filter(s => s.product === box);
    return { box, total: rows.length, beaten: rows.filter(s => beaten[s.n]).length, awarded: awards.find(a => a.box === box) };
  }).filter(b => b.total);
}
// Award the bonus for every box that is now fully beaten and hasn't had it yet. Returns the boxes awarded.
function grantBoxBonuses(data, list) {
  const due = boxProgress(data, list).filter(b => b.beaten === b.total && !b.awarded).map(b => b.box);
  const date = localDate();
  for (const box of due) {
    data.players.forEach(p => p.heroPoints = (p.heroPoints || 0) + BOX_BONUS);
    (data.awards ||= []).push({ date, points: BOX_BONUS, box, note: `Campaign box beaten: ${box}` });
  }
  return due;
}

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
