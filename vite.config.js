import { cpSync } from 'node:fs';
export default {
  base: './',
  plugins: [{ name: 'game-server', apply: 'build', closeBundle() { cpSync('server', 'dist/server', { recursive: true }); } }], // Patch runs dist/server/room.js
  build: { target: 'es2022', assetsInlineLimit: 0, modulePreload: { polyfill: false }, chunkSizeWarningLimit: 2000, license: { fileName: 'THIRD-PARTY-NOTICES.md' } },
};
