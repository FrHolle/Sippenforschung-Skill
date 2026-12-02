// `npm run daten`: startet ../tools/export_web.py mit dem ersten funktionierenden Python 3.
// Linux/macOS: python3; Windows: python oder py -3 („python3“ ist dort oft nur ein Platzhalter aus dem Microsoft Store).
// -X utf8: mit -I wird PYTHONUTF8 ignoriert; unter Windows wären Ausgabe und Dateien sonst cp1252.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

// Astro 7 braucht Node ≥ 22.12 – das gleich verständlich sagen, nicht erst als Fehler bei `astro build`.
const [maj, min] = process.versions.node.split(".").map(Number);
if (maj < 22 || (maj === 22 && min < 12)) {
  console.error(`FEHLER: Die Website braucht Node 22.12 oder neuer, hier ist ${process.versions.node}. Bitte aktuelles ` +
    "Node LTS installieren (Linux: nodejs.org oder Paketquelle, Windows: winget install OpenJS.NodeJS.LTS, danach Claude Code neu starten).");
  process.exit(1);
}

const script = fileURLToPath(new URL("../../tools/export_web.py", import.meta.url));
const candidates = process.platform === "win32"
  ? [["python"], ["py", "-3"], ["python3"]]
  : [["python3"], ["python"]];

for (const [cmd, ...pre] of candidates) {
  const probe = spawnSync(cmd, [...pre, "-c", "import sys; sys.exit(sys.version_info < (3, 9))"], { stdio: "ignore" });
  if (probe.status !== 0) continue;
  const run = spawnSync(cmd, [...pre, "-I", "-X", "utf8", script, ...process.argv.slice(2)], { stdio: "inherit" });
  process.exit(run.status ?? 1);
}
console.error("Kein Python 3.9+ gefunden (python3, python oder py -3). Bitte installieren (python.org) und erneut versuchen.");
process.exit(1);
