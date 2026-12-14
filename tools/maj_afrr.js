// Moyenne des prix de capacité aFRR (produits journaliers de 4 h Swissgrid) pour la page GitHub du simulateur BESS.
// Usage : node tools/maj_afrr.js <dossier des CSV Balancing Services> <début ISO> <fin ISO>
// Écrit afrr.json à la racine du dépôt ; la page le lit au démarrage (même calcul que la mise à jour par connecteur de l'artefact).
const fs = require('fs'), path = require('path');
const [dir, startIso, endIso] = process.argv.slice(2);
if (!dir || !startIso || !endIso) { console.error('usage : node tools/maj_afrr.js <dossier csv> <début ISO> <fin ISO>'); process.exit(1); }
let head = null; const rows = new Set();
for (const f of fs.readdirSync(dir).filter(x => x.endsWith('.csv')).sort()) {
  const ls = fs.readFileSync(path.join(dir, f), 'utf8').split(/\r?\n/).filter(l => l && !/^Usage:/i.test(l));
  const h = ls.shift(); if (!h) continue; if (!head) head = h; else if (h !== head) throw new Error('en-tête différent dans ' + f);
  for (const l of ls) rows.add(l);   // un produit à cheval sur deux tranches n'est compté qu'une fois
}
if (!head) throw new Error('aucun CSV');
const h = head.split(','), ix = n => h.indexOf(n);
const iD = ix('direction'), iS = ix('periodStartAt'), iE = ix('periodEndAt'), iP = ix('pricePerMwPerHour'), iC = ix('currency');
if ([iD, iS, iE, iP].some(i => i < 0)) throw new Error('colonnes inattendues : ' + head);
const acc = { up: [0, 0], down: [0, 0] }; let last = 0;
const hs = { up: Array.from({ length: 24 }, () => [0, 0]), down: Array.from({ length: 24 }, () => [0, 0]) };
const hz = new Intl.DateTimeFormat('fr-CH', { timeZone: 'Europe/Zurich', hour: 'numeric', hourCycle: 'h23' });
for (const l of rows) {
  const c = l.split(','), dir = c[iD];
  if (!acc[dir] || (iC >= 0 && c[iC] !== 'CHF')) continue;
  const t0 = Date.parse(c[iS]), t1 = Date.parse(c[iE]), pr = parseFloat(c[iP]), hrs = (t1 - t0) / 3.6e6;
  if (!isFinite(pr) || !(hrs > 3.5 && hrs < 4.5)) continue;   // produits journaliers de 4 h seulement
  acc[dir][0] += pr * hrs; acc[dir][1] += hrs; if (t1 > last) last = t1;
  for (let t = t0; t < t1; t += 3.6e6) { const k = parseInt(hz.format(new Date(t)), 10) % 24; hs[dir][k][0] += pr; hs[dir][k][1]++; }
}
if (!acc.up[1] || !acc.down[1]) throw new Error('aucun produit de 4 h');
const shape = a => { const m = a.map(([s, n]) => n ? s / n : null); if (m.some(x => x == null)) return Array(24).fill(1); const avg = m.reduce((x, y) => x + y, 0) / 24; return m.map(x => Math.round(x / avg * 1e4) / 1e4); };
const r2 = x => Math.round(x * 100) / 100;
const out = { maj: new Date().toISOString(), debut: startIso, fin: new Date(Math.min(last, Date.parse(endIso))).toISOString(),
  up: r2(acc.up[0] / acc.up[1]), dn: r2(acc.down[0] / acc.down[1]), shUp: shape(hs.up), shDn: shape(hs.down), produits: (acc.up[1] + acc.down[1]) / 4,
  source: 'Swissgrid, produits journaliers aFRR de 4 h, via Balancing Services' };
fs.writeFileSync(path.join(__dirname, '..', 'afrr.json'), JSON.stringify(out, null, 1) + '\n');
console.log(`SRL+ ${out.up} · SRL− ${out.dn} CHF/MW/h · ${out.debut.slice(0, 10)} → ${out.fin.slice(0, 10)} · ${out.produits} produits`);
