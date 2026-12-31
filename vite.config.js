import { cpSync, readdirSync, readFileSync, writeFileSync, rmSync, statSync } from 'node:fs'; import { gzipSync } from 'node:zlib';
// Models are packed into the release as name.gz; src/util.js unpacks them
const walk = d => readdirSync(d).flatMap(f => statSync(d + '/' + f).isDirectory() ? walk(d + '/' + f) : [d + '/' + f]);
const release = () => { cpSync('server', 'dist/server', { recursive: true }); for (const f of walk('dist/models')) if (f.endsWith('.glb')) { writeFileSync(f.slice(0, -3) + 'gz', gzipSync(readFileSync(f), { level: 9 })); rmSync(f); } }; // Patch runs dist/server/room.js
export default {
  base: './',
  plugins: [{ name: 'patch-release', apply: 'build', closeBundle: release }],
  build: { target: 'es2022', assetsInlineLimit: 0, modulePreload: { polyfill: false }, chunkSizeWarningLimit: 2000, license: { fileName: 'THIRD-PARTY-NOTICES.md' } },
};
