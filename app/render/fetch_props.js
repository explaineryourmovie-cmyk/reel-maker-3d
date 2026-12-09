// fetch_props.js — Poly Pizza gap-filler for the cloud renderer (2026-12-12). Node 20, global fetch, no new deps.
// For each word the prop kit cannot cover: search poly.pizza, pick the first CC0 model under 30k tris (else CC-BY),
// download its .glb to vendor/props/poly/<word>.glb and credit it in credits.json. Words already downloaded are skipped.
// Never throws: every failure is logged and the caller continues. With an empty POLY_KEY it skips quietly.
const fs = require('fs'), path = require('path');
const DIR = path.join(__dirname, '..', 'vendor', 'props', 'poly');
const fileSafe = (w) => String(w).toLowerCase().trim().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 48) || 'prop';   // app/scene.js PG.load uses the same rule
const readCredits = () => { try { return JSON.parse(fs.readFileSync(path.join(DIR, 'credits.json'), 'utf8')); } catch (e) { return []; } };

async function candidates(word) {
  const r = await fetch('https://api.poly.pizza/v1/search/' + encodeURIComponent(word) + '?limit=8&format=glb', { headers: { 'X-Auth-Token': process.env.POLY_KEY } });
  if (!r.ok) throw new Error('poly search HTTP ' + r.status);
  const j = await r.json();
  return (j.data || j.results || []).map((m) => ({
    title: String(m.Title || m.title || word), creator: String((m.Creator && (m.Creator.Username || m.Creator.username || m.Creator.name)) || 'unknown'),
    licence: String(m.Licence || m.license || '').toUpperCase(), url: String(m.Download || m.download || m.Glb || ''),
    tris: +(m.Tricount ?? m.TriangleCount ?? m.tricount ?? -1) }));
}

async function grab(word) {
  const file = path.join(DIR, fileSafe(word) + '.glb');
  if (fs.existsSync(file)) { const c = readCredits().find((x) => x.word === word); return Object.assign({ word, cached: true }, c || {}); }
  const list = (await candidates(word)).filter((m) => m.url && (m.tris < 0 || m.tris < 30000) && (m.licence === 'CC0' || m.licence === 'CC-BY'));
  const pick = list.find((m) => m.licence === 'CC0') || list[0];
  if (!pick) throw new Error('no free model under 30k tris');
  const g = await fetch(pick.url);
  if (!g.ok) throw new Error('download HTTP ' + g.status);
  const buf = Buffer.from(await g.arrayBuffer());
  if (buf.length < 1000 || buf.slice(0, 4).toString('latin1') !== 'glTF') throw new Error('not a .glb');
  fs.mkdirSync(DIR, { recursive: true });
  fs.writeFileSync(file, buf);
  const c = readCredits(); if (!c.some((x) => x.word === word)) c.push({ word, title: pick.title, creator: pick.creator, licence: pick.licence, url: pick.url });
  fs.writeFileSync(path.join(DIR, 'credits.json'), JSON.stringify(c, null, 1));
  return { word, title: pick.title, creator: pick.creator, licence: pick.licence, url: pick.url };
}

// fetchProps(['trophy', 'spaceship']) -> { skipped, got: [{word,title,creator,licence,url,cached?}], failed: [{word,why}] }
async function fetchProps(words) {
  const got = [], failed = [];
  if (!process.env.POLY_KEY) return { skipped: true, got, failed };
  fs.mkdirSync(DIR, { recursive: true });
  for (const raw of words || []) { const word = String(raw || '').toLowerCase().trim(); if (!word) continue;
    try { const g = await grab(word); got.push(g); console.log('poly:', word, g.cached ? 'already downloaded' : '<- ' + g.title + ' by ' + g.creator + ' (' + g.licence + ')'); }
    catch (e) { failed.push({ word, why: e.message }); console.log('poly miss:', word, '-', e.message); } }
  return { skipped: false, got, failed };
}
module.exports = fetchProps;
module.exports.fetchProps = fetchProps;
