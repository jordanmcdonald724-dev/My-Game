// The game is one object built from many files: a method that hides another by accident breaks something far away. Every shared name must call the one it covers, or be listed here
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
const MEANT = new Set(['constructor', 'update', 'reset', 'die', 'explain', 'covered', 'slain', 'spawn', 'effects']);
test('no two parts of the game use the same method name by accident', () => {
  const seen = new Map(), bad = []; for (const f of ['places', 'homely', 'build', 'caves', 'fishing', 'people', 'villagers', 'raiders', 'draugr', 'fenrir', 'mobs', 'combat', 'works', 'wheel', 'seafaring', 'stock', 'townlife', 'shipyard', 'harbour', 'harvest', 'aquarium', 'riding', 'avatar', 'persist', 'growth', 'borders', 'secrets', 'armoury', 'solid', 'touches', 'guide', 'camps', 'dressing', 'training', 'dealing', 'staff', 'game', 'lobby', 'rescue', 'online']) { let mixin = false; const own = new Set(), T = readFileSync(new URL(`../src/${f}.js`, import.meta.url), 'utf8'); for (const line of T.split('\n')) { const c = /class (\w+)?.*\{/.exec(line); if (/^(export )?(const \w+ = Base =>|class|export class)/.test(line) && c) mixin = /Base => class|class (Game|World) /.test(line); const m = mixin && /^  (?:async )?(\w+)\([^)]*\) \{/.exec(line); if (!m || own.has(m[1]) || MEANT.has(m[1])) continue; own.add(m[1]); if (seen.has(m[1]) && !T.includes('super.' + m[1] + '(')) bad.push(`${m[1]}: ${seen.get(m[1])} and ${f}`); seen.set(m[1], f); } }
  assert.ok(seen.size > 200, 'found ' + seen.size); assert.deepEqual(bad, []); });

test('no two people share an id or a name, so meeting one never counts as meeting another', async () => {
  const { FOLK, VILLAGERS } = await import('../src/folk.js'), all = [...FOLK, ...VILLAGERS]; for (const k of ['id', 'name']) { const seen = new Set(), twice = all.map(v => v[k]).filter(v => seen.size === seen.add(v).size); assert.deepEqual(twice, [], k); }
});
