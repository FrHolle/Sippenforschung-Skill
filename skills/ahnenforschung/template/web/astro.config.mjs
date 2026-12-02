import { defineConfig } from 'astro/config';

// OFFLINE=1 (npm run offline): alle Skripte und Stile direkt in die HTML-Seiten schreiben, damit die Website auch
// per Doppelklick (file://) funktioniert – Browser laden dort keine Modul-Skripte aus Dateien nach.
const offline = process.env.OFFLINE === '1';

export default defineConfig({
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: offline ? 'always' : 'auto' },
  outDir: offline ? './dist-offline' : './dist',
  vite: offline ? { build: { assetsInlineLimit: 100_000_000 } } : {},
});
