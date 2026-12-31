import { cpSync, readdirSync, readFileSync, writeFileSync, rmSync, statSync } from 'node:fs'; import { gzipSync } from 'node:zlib';
// Patch sends files as they are, except name.ext.gz, which the browser unpacks by itself. So models and code go out packed.
const walk = d => readdirSync(d).flatMap(f => statSync(d + '/' + f).isDirectory() ? walk(d + '/' + f) : [d + '/' + f]);
const release = () => { cpSync('server', 'dist/server', { recursive: true }); // Patch runs dist/server/room.js
  let html = readFileSync('dist/index.html', 'utf8'); for (const f of walk('dist')) { if (f.startsWith('dist/server') || !/\.(glb|js|css)$/.test(f)) continue; writeFileSync(f + '.gz', gzipSync(readFileSync(f), { level: 9 })); rmSync(f); html = html.replace(f.slice(5) + '"', f.slice(5) + '.gz"'); } writeFileSync('dist/index.html', html); };
const unpack = s => { s.middlewares.use((q, r, n) => { const m = /\.(glb|js|css)\.gz$/.exec(q.url.split('?')[0]); if (m) { try { const b = readFileSync('dist' + q.url.split('?')[0]); r.setHeader('Content-Encoding', 'gzip'); r.setHeader('Content-Type', { glb: 'model/gltf-binary', js: 'text/javascript', css: 'text/css' }[m[1]]); return r.end(b); } catch { } } n(); }); };
export default {
  base: './',
  plugins: [{ name: 'patch-release', closeBundle() { if (this.environment?.config?.command !== 'serve') release(); }, apply: 'build' }, { name: 'patch-preview', configurePreviewServer: unpack }],
  build: { target: 'es2022', assetsInlineLimit: 0, modulePreload: { polyfill: false }, chunkSizeWarningLimit: 2000, license: { fileName: 'THIRD-PARTY-NOTICES.md' } },
};
