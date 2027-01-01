// How each person looks. model picks the body; the rest is dye, hair and clothes.
export const CAST = {
  harald: { model: 'knight', scale: .97, wear: ['coat', 'plates', 'hair'], dye: 0x74201e, plate: 0xdca04c, hair: 0x8a7a62, beard: 0x8f7f68, long: 1.75, tie: 2, crown: 1, cloak: 0x3a1416, fur: 0x9a8a72, broad: 1.42, alt: { model: 'm3', shirt: 0x6e2a24, tunic: 0x7a2e26, ref: .2, legs: 0x3a2f28, hair: 0x8f8778, beard: 0x9a9080, long: 1.8, wide: 1.13, cloak: 0x3a2a24, fur: 0x9a8a72, sash: 0xb08a3a } },
  signy: { model: 'w4', shirt: 0x7a2e26, skirt: 0x3c3a42, hair: 0x5a3422, cloak: 0x4a2a26, fur: 0x8a7a64, pose: 'hip' },
  gudrun: { model: 'w2', gown: 0x4c5a44, hair: 0xc0b8a8, apron: 0xa89a78, cloak: 0x5a4a34, pose: 'cross' },
  hrolf: { model: 'm3', shirt: 0x7a6e58, tunic: 0x5c5444, ref: .2, legs: 0x453c30, hair: 0xa39a88, beard: 0xaaa190, long: 1.7, wide: 1.1, cloak: 0x4c4236, fur: 0x7d7059 },
  astrid: { model: 'w1', gown: 0x56686e, hair: 0x9a6a3a, apron: 0xb9a582, pose: 'hip' },
  halvard: { model: 'knight', scale: .91, broad: 1.3, wear: ['coat', 'shirt', 'crop', 'bag'], dye: 0x7a5a34, shirt: 0xc8bca0, hair: 0x5a3820, beard: 0x5c3a22, long: .8, cloak: 0x5a2c26, fur: 0x6a543c, pose: 'cross', alt: { model: 'm1', scale: .93, shirt: 0x7a5a34, tunic: 0x7a5a34, legs: 0x3b332b, hair: 0x5a3820, beard: 0x5c3a22, cloak: 0x5a2c26, fur: 0x6a543c, pose: 'cross' } },
  ragna: { model: 'w1', gown: 0x7c4a2c, hair: 0x33241a, cloak: 0x3d4a3a, pose: 'cross', scale: 1.03 },
  torsten: { model: 'm3', shirt: 0x8d8468, tunic: 0x857b60, ref: .2, legs: 0x4d4436, hair: 0xb9b4aa, beard: 0xc4bfb4, long: 1.9, wide: 1.12 },
  ylva: { model: 'w1', gown: 0x55603a, hair: 0xb08a52, cloak: 0x4a3626, fur: 0x8a7a66, scale: 1.01 },
  eirik: { model: 'knight', scale: .95, broad: 1.35, wear: ['mail', 'shag'], hair: 0x6b4226, beard: 0x84512c, long: 1.3, tie: 1, cloak: 0x39424a, fur: 0x55504a, pose: 'cross', alt: { model: 'm2', shirt: 0x44505a, tunic: 0x3e4a54, legs: 0x3a3028, hair: 0x6b4226, beard: 0x84512c, long: 1.3, cloak: 0x39424a, fur: 0x55504a, wide: 1.14, pose: 'cross' } },
  sigga: { model: 'w2', gown: 0x694048, hair: 0xa9a49c, apron: 0x8f8468, cloak: 0x4b4640, scale: .96 } };
