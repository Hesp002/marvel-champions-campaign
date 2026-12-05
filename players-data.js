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
