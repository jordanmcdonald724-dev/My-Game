// Definitions and tuning. Change numbers here; ids are saved, so never rename an id.
export const TUNE = {
  walk: 3.4, sprint: 6.2, swim: 2.1, jump: 5.4, gravity: 15, stepUp: .55, maxSlope: 1.25,
  hungerPerMin: 3.4, starveDamage: .7, hungerWarn: 25, regenPerSec: .55, regenAbove: 40, staminaUse: 14, staminaGain: 20, staminaDelay: .8,
  carrySlots: 20, chestSlots: 24, bagSlots: 60, respawnHealth: 60, respawnFood: 50, dayMinutes: 20,
  reach: 3.1, refund: .5, fuelPerWood: 70, startFuel: 120, fuelMax: 900, cookSeconds: 1.2,
  regrowDays: { tree: 8, boulder: 6, ore: 5, pick: 3 }, autosaveSeconds: 45, benchRange: 9, shipBenchRange: 120 };
export const ITEMS = { // stable id: name, category, stack limit
  wood: { name: 'Wood', cat: 'resource', stack: 40, col: '#a9784a' }, stone: { name: 'Stone', cat: 'resource', stack: 40, col: '#a3a6a8' }, iron_ore: { name: 'Iron ore', cat: 'resource', stack: 20, col: '#c4774f' },
  berries: { name: 'Berries', cat: 'food', stack: 20, col: '#c42a46', eat: { food: 10, hp: 2 } }, raw_meat: { name: 'Raw meat', cat: 'food', stack: 10, col: '#c4504a', eat: { food: 6, hp: -8 } }, roast_meat: { name: 'Roast meat', cat: 'food', stack: 10, col: '#a8602c', eat: { food: 40, hp: 15 } },
  stone_axe: { name: 'Stone axe', cat: 'tool', stack: 1, col: '#9aa0a4', tool: 'axe', chop: 1, dmg: 14 }, iron_axe: { name: 'Iron axe', cat: 'tool', stack: 1, col: '#d5dade', tool: 'ironaxe', chop: 2.4, dmg: 24 },
  stone_maul: { name: 'Stone maul', cat: 'tool', stack: 1, col: '#85898c', tool: 'hammer', mine: 1, dmg: 16 }, spear: { name: 'Spear', cat: 'weapon', stack: 1, col: '#cbb88f', tool: 'spear', dmg: 26, reach: 3.3 } };
export const RECIPES = [
  { id: 'stone_axe', out: 'stone_axe', cost: { wood: 4, stone: 3 }, d: 'Fells trees for plenty of wood.' }, { id: 'stone_maul', out: 'stone_maul', cost: { wood: 5, stone: 6 }, d: 'Breaks boulders and iron ore.' }, { id: 'spear', out: 'spear', cost: { wood: 6, stone: 2 }, d: 'Keeps wolves at a distance.' },
  { id: 'iron_axe', out: 'iron_axe', station: 'workbench', cost: { iron_ore: 6, wood: 4 }, d: 'Fells trees more than twice as fast.' }];
export const COOK = { raw_meat: 'roast_meat' };
export const PIECES = { // building pieces: cost, solid boxes [x, z, half width, half depth, y0, y1]
  foundation: { name: 'Foundation', cost: { wood: 5, stone: 4 }, d: 'Everything else stands on this.', solid: [[0, 0, 1.5, 1.5, -2.6, 0]], floor: 0 },
  floor: { name: 'Upper floor', cost: { wood: 5 }, d: 'Rests on the top of a wall, or against another upper floor.', solid: [], floor: 0, flat: .2 },
  stairs: { name: 'Stairs', cost: { wood: 6 }, d: 'Fills one square and climbs to the next level.', solid: [] },
  wall: { name: 'Wall', cost: { wood: 5 }, d: 'Snaps to a foundation edge or another wall.', solid: [[0, 0, 1.5, .1, 0, 2.6]] },
  window: { name: 'Window wall', cost: { wood: 5 }, d: 'A wall with a shutter opening.', solid: [[0, 0, 1.5, .1, 0, 2.6]] },
  doorway: { name: 'Doorway', cost: { wood: 5 }, d: 'Leaves room for a door.', solid: [[-1.05, 0, .45, .1, 0, 2.6], [1.05, 0, .45, .1, 0, 2.6]] },
  door: { name: 'Door', cost: { wood: 4 }, d: 'Hangs in a doorway.', solid: [[.59, 0, .6, .07, 0, 2.1]] },
  roof: { name: 'Roof', cost: { wood: 6 }, d: 'Thatch. Snaps to the top of a wall.', solid: [] },
  gable: { name: 'Gable', cost: { wood: 3 }, d: 'Fills the end of a pitched roof.', solid: [] },
  campfire: { name: 'Campfire', cost: { wood: 4, stone: 5 }, d: 'Cooks meat and lights the dark. Burns wood.', free: .8, solid: [[0, 0, .45, .45, 0, .4]] },
  chest: { name: 'Storage chest', cost: { wood: 10 }, d: 'Holds 24 stacks.', free: .75, solid: [[0, 0, .55, .35, 0, .8]] },
  workbench: { name: 'Workbench', cost: { wood: 12, stone: 4 }, d: 'For iron tools and boatbuilding.', free: 1.15, solid: [[0, 0, 1, .5, 0, 1]] },
  bed: { name: 'Bed', cost: { wood: 8 }, d: 'Your home marker. Sleep here, and wake here if you fall.', free: 1.15, solid: [[0, 0, .55, 1.05, 0, .45]] } };
export const VESSELS = {
  faering: { name: 'Small boat', cost: { wood: 24 }, d: 'Four oars and a small sail. Holds 10 stacks.', cargo: 10 },
  longship: { name: 'Longship', cost: { wood: 80, iron_ore: 12 }, d: 'Twenty-three metres. Fast, steady, and holds 40 stacks.', cargo: 40 } };
export const WOLF = { hp: 60, dmg: 11, aware: 17, leash: 55, speed: 6.6, windup: .5, recover: 1.1, range: 1.9, meat: 2, respawnDays: 3 };
// Hand-placed wolf encounters [x, z, how many]. None within 250 m of the first home site.
export const PACKS = [[-1640, 1180, 2], [-420, 180, 2], [900, 300, 3], [1900, -250, 2], [-1900, -900, 2], [-1200, -980, 2], [300, -1350, 2], [1550, 820, 1], [560, -260, 2]];
export const HERDS = [[-420, 480, 3], [-900, -200, 4], [-1500, 100, 3], [700, -200, 3], [1400, -900, 3], [-800, -1000, 4]];
export const REGIONS = [['Southern Bay', -380, 720, 330], ['Western Lowlands', -1080, -780, 520], ['Eastern Forest', 1040, -440, 560], ['Northern Highlands', 60, -1800, 640], ['Central Fjord', 96, -480, 260], ['Quarry Isle', -1748, 1232, 380], ['Watchtower Isle', -988, 1652, 300], ['Stronghold Isle', 2212, 804, 320], ['Twin Skerries', 1240, 1700, 360], ['Heron Isle', -2132, 40, 220]];
// Landmarks: what you find there and what it's worth. x,z are moved to the nearest good ground.
export const LANDMARKS = [
  { id: 'hut', name: 'Fishing hut', x: -540, z: 460, loot: [['wood', 8], ['berries', 6]], note: 'Nets still hang inside. Whoever lived here left in good weather, and meant to come back.' },
  { id: 'quarry', name: 'Old quarry', x: -1640, z: 1236, loot: [['iron_ore', 6], ['stone', 20]], note: 'Cut blocks wait for a ship that never came. The red seams in the rock are iron.' },
  { id: 'tower', name: 'Watchtower', x: -960, z: 1652, loot: [['iron_ore', 5], ['roast_meat', 3]], note: 'From the top you could count every sail in the bay.' },
  { id: 'keep', name: 'Broken stronghold', x: 2212, z: 804, loot: [['iron_ore', 12], ['spear', 1]], note: 'The gate fell inwards. The hearth is cold, but the stores were never taken.' },
  { id: 'ruin', name: 'Lowland hall', x: -1220, z: -1228, loot: [['iron_ore', 6], ['wood', 30]], note: 'A great hall once. The farms below paid it in barley.' },
  { id: 'farm', name: 'Deserted farm', x: -996, z: -60, loot: [['berries', 15], ['wood', 20]], note: 'The field walls still stand. Good level ground, close to water.' },
  { id: 'hof', name: 'Empty village', x: -1168, z: -580, loot: [['roast_meat', 4], ['stone', 25]], note: 'Four roofs and nobody under them. The doors were closed with care.' },
  { id: 'barrow', name: 'Burial stones', x: 1332, z: -148, loot: [['iron_ore', 8]], note: 'Seven stones for seven names. The bog has kept their secret.' },
  { id: 'tarn', name: 'Mirror Tarn', x: 1330, z: -640, loot: [['roast_meat', 3], ['iron_ore', 4]], note: 'Someone camped here for a whole summer. You can see why.' },
  { id: 'summit', name: 'Summit cairn', x: -60, z: -1908, loot: [['iron_ore', 15]], note: 'The whole region lies below: bay, fjord, forest and the ships between.' }];
export const GOALS = [ // optional hints, never required
  { t: 'Washed ashore', d: 'Pick up sticks and loose stones along the beach', c: g => [Math.min(4, g.stat.wood) + Math.min(3, g.stat.stone), 7] }, { t: 'An edge', d: 'Craft a stone axe', key: 'bag', c: g => [g.ever('stone_axe'), 1] }, { t: 'A fire', d: 'Build a campfire', key: 'build', c: g => [g.built.campfire || 0, 1] },
  { t: 'A foothold', d: 'Build a shelter: foundation, walls, doorway, door and roof', c: g => [Math.min(1, g.built.foundation || 0) + Math.min(2, (g.built.wall || 0) + (g.built.window || 0)) + Math.min(1, g.built.doorway || 0) + Math.min(1, g.built.door || 0) + Math.min(1, g.built.roof || 0), 6] }, { t: 'Home', d: 'Place a bed and a storage chest inside', c: g => [Math.min(1, g.built.bed || 0) + Math.min(1, g.built.chest || 0), 2] },
  { t: 'Boatbuilding', d: 'Build a workbench, then a small boat at the shore', c: g => [Math.min(1, g.built.workbench || 0) + Math.min(1, g.built.faering || 0), 2] }, { t: 'First voyage', d: 'Craft a stone maul, then sail south-west to the quarry and mine 6 iron ore', at: 'quarry', c: g => [Math.min(6, g.stat.iron_ore), 6] }, { t: 'Worth the trip', d: 'Bring the ore home and craft an iron axe at your workbench', c: g => [g.ever('iron_axe'), 1] },
  { t: 'The longship', d: 'Gather 80 wood and 12 iron ore, then build a longship', c: g => [Math.min(1, g.built.longship || 0), 1] }, { t: 'Beyond the bay', d: 'Find every landmark in the region', c: g => [g.found.length, 10] }];
// Small places to come across: [what, x, z, half-size in m]. Each picks a spot by its id, so they never move.
export const SCENES = [['wreck', -140, 690], ['wreck', 1420, 1690], ['wreck', -2080, 120], ['wreck', 1960, 1010], ['wreck', -1210, 1330], ['wreck', 420, 260], ['upturned', -500, 610], ['upturned', -1390, 1090], ['upturned', -880, 1560], ['upturned', 260, -60], ['upturned', -470, -700], ['upturned', 1700, 330],
  ['camp', 905, -120], ['camp', -760, 260], ['camp', 1260, -760], ['camp', -1500, -420], ['camp', 480, -1250], ['camp', -640, -1420], ['camp', 1750, -700], ['camp', -1760, 1080], ['camp', 1290, 1620], ['camp', 1120, 340], ['camp', -160, 230], ['camp', 700, -500],
  ['fisher', -300, 520], ['fisher', -620, 520], ['fisher', -1250, 1200], ['fisher', 380, 330], ['farmyard', -960, -20], ['farmyard', -1120, -640], ['farmyard', -1330, -330], ['stones', -820, -900], ['stones', 1500, -220], ['stones', -1650, -640], ['stones', 640, -900], ['stones', -120, 420], ['logging', 820, -340], ['logging', -640, 180], ['logging', -1010, 330], ['logging', 1480, -480]];
