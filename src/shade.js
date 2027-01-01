// The shadow pass draws the world a second time. Here each part says what it wants to be for that moment: fewer copies, simpler shapes, or nothing at all
const parts = []; export const inShade = f => parts.push(f);
export const REACH = 74; // metres from the eye in which anything can throw a shadow that is seen
export function wrapShade(renderer) { const s = renderer.shadowMap, old = s.render; s.render = function (lights, scene, cam) { if (!lights.length || (s.autoUpdate === false && s.needsUpdate === false)) return old.call(s, lights, scene, cam); for (const f of parts) f(true); try { old.call(s, lights, scene, cam); } finally { for (const f of parts) f(false); } }; }
// Instances whose first `near` copies are the ones close by: only those go to the shadow map
export function nearFirst(im) { let n = 0, v = true; im.userData.near = 0; inShade(on => { if (!im.castShadow) return; if (on) { n = im.count; v = im.visible; im.count = Math.min(n, im.userData.near); im.visible = v && im.count > 0; } else { im.count = n; im.visible = v; } }); }
