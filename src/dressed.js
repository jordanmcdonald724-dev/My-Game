// Towns with their streets, for the dressing to keep clear of
import { LANDMARKS } from './data.js'; import { TOWNS } from './cities.js';
export { LANDMARKS };
export const TOWNS_OF = () => LANDMARKS.filter(l => l.city && TOWNS[l.kind]).map(l => [l, TOWNS[l.kind]]);
