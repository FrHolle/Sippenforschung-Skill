// Daten aus dem Forschungsprojekt, erzeugt von tools/export_web.py (nach Änderungen `npm run daten`).
import site from '../data/site.json';

export const { people, families, lines, stats, issues, hypotheses, docs, config } = site;
/** Anzahl der Linien als Wort für Überschriften („Acht Linien“). */
export const linesTitle = (n) => (['Keine Linie', 'Eine Linie', 'Zwei Linien', 'Drei Linien', 'Vier Linien', 'Fünf Linien', 'Sechs Linien', 'Sieben Linien', 'Acht Linien'][n] ?? `${n} Linien`);
export const root = people[site.root];
export const records = Object.fromEntries(site.records.map((r) => [r.key, r]));
export const recordList = site.records;
export const byK = Object.fromEntries([
  ...Object.values(people).map((p) => [p.k, p]),
  ...Object.entries(site.aliases ?? {}).map(([k, slug]) => [Number(k), people[slug]]),
]);
export const lineByK = Object.fromEntries(Object.values(lines).map((l) => [l.k, l]));

export const href = {
  person: (slug) => `/person/${slug}/`,
  family: (id) => `/familie/${id}/`,
  line: (slug) => `/linie/${slug}/`,
  record: (key) => `/quelle/${key}/`,
};

/** Sortierbare Zahl aus Daten wie "12.5.1811", "12. 5. 1811", "3/1867", "1797". */
export function dateKey(date) {
  const y = (date.match(/\d{4}/) || ['9999'])[0];
  const parts = date.replace(y, '').match(/\d+/g) || [];
  const [d, m] = parts.length >= 2 ? [parts[0], parts[1]] : [0, parts[0] || 0];
  return Number(y) * 10000 + Number(m) * 100 + Number(d);
}

export const genName = (g) =>
  ['Ausgangsperson', 'Eltern', 'Großeltern', 'Urgroßeltern'][g] ?? `${g}. Generation (${g - 2}× Urgroßeltern)`;

export const statusClass = (st) => ({ doc: 'st-doc', prob: 'st-prob', fam: 'st-fam', mh: 'st-mh' })[st] ?? 'st-unk';
