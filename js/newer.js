// An open page, or one out of the browser's store, never notices a new version. So it looks, and starts anew. The rules: HANDOFF.md, end of section 2
const MIN = 6e4, born = Date.now(), KEY = location.pathname;
let MINE = Date.parse(document.lastModified), may, word, keep, how, k, up, seen, since, news, told, x, y, was = born, pause = MIN, idle = 9, asked = Math.abs(born - MINE) > 2e3 ? 0 : NaN;          // NaN, never: without a date it says "now"
/** kept over a start. k: a release must be newer, minus: none counts. up: the last page that got up, or minus the starts that did not */
const save = (...a) => { [k, up] = sessionStorage[KEY] = a; if (sessionStorage[KEY] != a) throw 0; }, touch = ({ type, clientX: a, clientY: b }) => { if (type === 'pointerover') { if (Math.hypot(a - x, b - y) < 40) return; x = a; y = b; } idle = 0; };          // the pointer of a controller never lies still
async function look(t) {
  asked = t; pause = MIN; news = 0; try {          // while it loads, a page out of the store gets known addresses from there. GitHub's servers agree about a date to some seconds only
    const r = await fetch(may ? location : '?' + t, { cache: 'no-store', signal: AbortSignal.timeout(8e3) }), date = n => Date.parse(r.headers.get(n)), out = date('last-modified'), due = date('date') - 20 * MIN;
    if (!(await r.text()).includes('js/main.js') || asked !== t || !due) return; pause = 20 * MIN; if (out === MINE || k < -1 && out === seen) k = Math.abs(k); seen = out;
    if (k > 0 && out > k && out > MINE + MIN) { if (out > due) pause = Math.max(MIN, out - due); else { news = out; since = due; pause = MIN; newer(); } }
  } catch { }
}
/** nothing can be pressed until the new page is there. If it stays away, the old one goes on */
const hold = () => { document.body.inert = true; setTimeout(() => { window.stop(); document.body.inert = false; save(1, 0); }, 9e3); };
function anew() { news = 0; pause = 20 * MIN; keep?.(); save(-since, Math.min(up, 0) - 1); if (may) hold(); location.reload(); }
/** h: 2 it may start anew, 1 a line can be read */
export function newer() {
  const t = Date.now(), h = !may ? document.getElementById('load') ? 2 : 0 : may() && !document.hidden ? 2 : +word(); if (h > how || Math.abs(t - was) > 3e4) pause = MIN; how = h; was = t; if (!h || !navigator.onLine) return;
  if (Math.abs(t - asked) >= pause) look(t); else if (news) h < 2 ? !(Math.abs(news - told) < MIN) && word(told = news) : (!may || idle > 5) && anew();
}
export const heed = (...a) => { [may, word, keep] = a; since ? hold() : MINE && save(k, MINE); };
try {
  const { type } = performance.getEntriesByType('navigation')[0]; [k, up] = (sessionStorage[KEY] || '0,0').split(','); if (type === 'back_forward' && !(Math.abs(up - MINE) < MIN) && up > -3) k = MINE = 0;          // it never got up: its scripts may be older
  save(type === 'reload' ? +k || -1 : Math.abs(k) || 1, up); if (k < 0) asked += born - 59e3;
} catch { asked = NaN; }
const pulse = () => { idle++; newer(); };
pulse(); setInterval(pulse, 2500); for (const n of ['visibilitychange', 'pageshow']) addEventListener(n, newer); for (const n of ['pointerdown', 'pointerover', 'click', 'keydown', 'wheel', 'scroll']) addEventListener(n, touch, { capture: true, passive: true });
