// Shrinks library humans for the game: drops glasses, thins the meshes, and resizes textures to WebP.
// Usage (from a folder with @gltf-transform/{core,extensions,functions}, meshoptimizer and sharp installed): node people.mjs in.glb out.glb
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions'; import { prune, dedup, weld, simplifyPrimitive, resample } from '@gltf-transform/functions'; import { MeshoptSimplifier, MeshoptDecoder } from 'meshoptimizer'; import sharp from 'sharp';
await MeshoptSimplifier.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), doc = await io.read(process.argv[2]), root = doc.getRoot();
for (const n of root.listNodes()) { const m = n.getMesh(); if (m && /Glasses|eyelashes/i.test(m.getName())) { m.dispose(); n.dispose(); } }
await doc.transform(weld());
const keep = { body: .34, kimono: .5, sweater: .5, shoes: .16, boots: .16, long: .7, ponytail: .55, short: .8, bob: .9, 'high-poly': .25 };
for (const m of root.listMeshes()) for (const p of m.listPrimitives()) { const n = m.getName() + ' ' + p.getMaterial().getName(), k = Object.keys(keep).find(k => n.includes(k)) || ''; for (const s of p.listSemantics()) if (/TANGENT|TEXCOORD_1|COLOR|_1$/.test(s)) p.setAttribute(s, null); for (const t of p.listTargets()) p.removeTarget(t); if (k) simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: keep[k], error: .004, lockBorder: k !== 'body' }); }
const webp = doc.createExtension(EXTTextureWebP).setRequired(true), size = new Map();
for (const m of root.listMaterials()) { const n = m.getName(), body = /body/.test(n), s = body ? 1024 : /kimono|sweater|long|ponytail|short|bob/.test(n) ? 512 : 256; m.setMetallicRoughnessTexture(null).setOcclusionTexture(null).setMetallicFactor(0).setRoughnessFactor(body ? .62 : .9); if (!body && !/kimono|sweater/.test(n)) m.setNormalTexture(null); for (const t of [m.getBaseColorTexture(), m.getNormalTexture()]) if (t) size.set(t, Math.max(size.get(t) || 0, t === m.getNormalTexture() ? Math.min(s, 512) : s)); }
for (const [t, s] of size) { t.setImage(new Uint8Array(await sharp(t.getImage()).resize(s, s, { fit: 'inside', withoutEnlargement: true }).webp({ quality: 82, alphaQuality: 90 }).toBuffer())).setMimeType('image/webp'); }
await doc.transform(dedup(), prune()); await io.write(process.argv[3], doc);
let tri = 0; for (const m of root.listMeshes()) for (const p of m.listPrimitives()) tri += p.getIndices().getCount() / 3; console.log(process.argv[3], tri, 'triangles');
