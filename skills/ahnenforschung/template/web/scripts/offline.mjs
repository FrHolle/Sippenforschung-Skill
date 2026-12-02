// `npm run offline`: baut die Website so, dass sie ohne Server läuft – Doppelklick auf index.html genügt.
// Ergebnis: Ordner ../website/ im Projekt (zum Weitergeben per USB-Stick, ZIP oder E-Mail).
// Unterschiede zur Vorschau mit Server: die Volltextsuche geht nur mit Server (Browser sperren sie bei file://);
// die Kartenkacheln kommen von OpenStreetMap und brauchen Internet. Alles andere funktioniert offline.
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";

const web = fileURLToPath(new URL("..", import.meta.url));
const src = join(web, "dist-offline");
const out = join(web, "..", "website");

const astro = join(web, "node_modules", "astro", "bin", "astro.mjs");
if (!existsSync(astro)) {
  console.error("FEHLER: Astro fehlt – zuerst im Ordner web/ `npm install` ausführen.");
  process.exit(1);
}
const r = spawnSync(process.execPath, [astro, "build"], { cwd: web, stdio: "inherit", env: { ...process.env, OFFLINE: "1" } });
if (r.status !== 0) process.exit(r.status ?? 1);

if (existsSync(out)) {
  const fremd = readdirSync(out).filter((f) => !f.startsWith(".") && !existsSync(join(src, f)) && f !== "LIESMICH.txt");
  if (fremd.length) {
    console.error(`FEHLER: ${out} enthält Dateien, die nicht von hier stammen (${fremd.slice(0, 5).join(", ")}) – nichts überschrieben.`);
    process.exit(1);
  }
  rmSync(out, { recursive: true, force: true });
}
cpSync(src, out, { recursive: true });
rmSync(src, { recursive: true, force: true });

// Absolute Links (/person/x/) in relative umwandeln (../../person/x/index.html), damit file:// sie findet.
const files = [];
const walk = (d) => {
  for (const f of readdirSync(d)) {
    const p = join(d, f);
    if (statSync(p).isDirectory()) walk(p);
    else if (p.endsWith(".html")) files.push(p);
  }
};
walk(out);
let moduleSrc = 0;
for (const file of files) {
  const up = relative(dirname(file), out).split(sep).filter(Boolean).map(() => "..").join("/");
  const pre = up ? up + "/" : "./";
  const fix = (url) => {
    if (!url.startsWith("/") || url.startsWith("//")) return url;
    let [path, rest = ""] = url.split(/(?=[?#])/);
    path = path.slice(1);
    if (path === "" || path.endsWith("/")) path += "index.html";
    return pre + path + rest;
  };
  let html = readFileSync(file, "utf8");
  html = html.replace(/(\s(?:href|src|data-src)=)(["'])(\/[^"']*)\2/g, (_, a, q, u) => a + q + fix(u) + q);
  html = html.replace(/(&quot;)(\/(?:person|linie|familie|quelle)\/[^&]*?)(&quot;)/g, (_, a, u, b) => a + fix(u) + b);
  moduleSrc += (html.match(/<script type="module" src=/g) || []).length;
  writeFileSync(file, html);
}
// Links im Kartenskript (Popup-Links werden zur Laufzeit gebaut) zeigen ebenfalls auf /linie/… – siehe FamilyMap.astro.
writeFileSync(join(out, "LIESMICH.txt"),
  "Familienchronik – Offline-Ausgabe\r\n\r\n" +
  "Öffnen: Doppelklick auf index.html (funktioniert in Firefox, Chrome, Edge und Safari).\r\n" +
  "Die Suche funktioniert nur über einen kleinen lokalen Server, z. B. im Ordner:  python -m http.server 8000\r\n" +
  "und dann im Browser http://localhost:8000 öffnen. Die Karte braucht Internet für die Kartenkacheln.\r\n" +
  "Weitergeben: den ganzen Ordner kopieren (USB-Stick) oder als ZIP verschicken. Enthält Familiendaten – nur an Familie weitergeben.\r\n");
console.log(`Offline-Website: ${out} (${files.length} Seiten)` + (moduleSrc ? `\nACHTUNG: ${moduleSrc} Skripte sind nicht eingebettet – Menü/Karte könnten per Doppelklick nicht gehen.` : ""));
