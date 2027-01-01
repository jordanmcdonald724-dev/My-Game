// Three fires may burn near you, and every surface asks after each of them at every point. Where a fire does not reach, or none is lit, the sum is skipped
import * as THREE from 'three';
const C = THREE.ShaderChunk, a = C.lights_fragment_begin, i = a.indexOf('NUM_POINT_LIGHTS'), j = a.indexOf('RE_Direct( directLight', i); if (i > 0 && j > i) C.lights_fragment_begin = a.slice(0, j) + 'if ( directLight.visible ) ' + a.slice(j);
