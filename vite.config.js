import { cpSync, readdirSync, readFileSync, writeFileSync, rmSync, statSync } from 'node:fs'; import { gzipSync } from 'node:zlib';
// Models are packed into the release as name.gz; src/util.js unpacks them
const walk = d => readdirSync(d).flatMap(f => statSync(d + '/' + f).isDirectory() ? walk(d + '/' + f) : [d + '/' + f]);
const release = () => { cpSync('server', 'dist/server', { recursive: true }); for (const f of walk('dist/models')) if (f.endsWith('.glb')) { writeFileSync(f.slice(0, -3) + 'gz', gzipSync(readFileSync(f), { level: 9 })); rmSync(f); } }; // Patch runs dist/server/room.js
// Everything the title screen waits for is asked for at once, while the code is still arriving, instead of one group after another
const first = () => { const L = [['data/world.dat', 'fetch'], ...['viking', 'wolf', 'deer', 'boar'].map(n => [`models/${n}.gz`, 'fetch']), ...readdirSync('public/tex').filter(f => /_[cn]\.jpg$/.test(f) && !/^(planks|stone)_/.test(f)).map(f => ['tex/' + f, 'image'])]; return L.map(([f, as]) => ({ tag: 'link', attrs: { rel: 'preload', as, href: './' + f, crossorigin: 'anonymous' }, injectTo: 'head' })); };
export default {
  base: './',
  plugins: [{ name: 'patch-release', apply: 'build', closeBundle: release, transformIndexHtml: first }],
  build: { target: 'es2022', assetsInlineLimit: 0, modulePreload: { polyfill: false }, chunkSizeWarningLimit: 2000, license: { fileName: 'THIRD-PARTY-NOTICES.md' } },
};
